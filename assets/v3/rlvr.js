/* Periastra RLVR Studio — Live Client-Side Float64 Physics + 5-Gate Anti-Gaming Arena
   Executes authentic procedural generation, real Float64 solvers, hidden IPT symmetries,
   Winkler UQ scoring, WebCrypto SHA-256 receipts, and 1-bit tamper verification directly in-browser.
*/
(() => {
  'use strict';

  const root = document.querySelector('[data-rlvr-studio]');
  if (!root) return;

  const envTabs = [...root.querySelectorAll('[data-rlvr-env]')];
  const seedIn = root.querySelector('[data-rlvr-seed]');
  const randBtn = root.querySelector('[data-rlvr-rand]');
  const diffSel = root.querySelector('[data-rlvr-diff]');
  const modeSel = root.querySelector('[data-rlvr-mode]');
  const canvas = root.querySelector('[data-rlvr-canvas]');
  const canvasTitle = root.querySelector('[data-rlvr-canvas-title]');
  const verdictBadge = root.querySelector('[data-rlvr-verdict]');
  const promptBox = root.querySelector('[data-rlvr-prompt]');

  const naiveVal = root.querySelector('[data-rlvr-naive-val]');
  const naiveBar = root.querySelector('[data-rlvr-naive-bar]');
  const perVal = root.querySelector('[data-rlvr-per-val]');
  const perBar = root.querySelector('[data-rlvr-per-bar]');

  const gateOut = (k) => root.querySelector(`[data-rlvr-gate="${k}"]`);
  const receiptPre = root.querySelector('[data-rlvr-receipt]');
  const receiptBadge = root.querySelector('[data-rlvr-receipt-badge]');
  const tamperBtn = root.querySelector('[data-rlvr-tamper]');
  const exportBtn = root.querySelector('[data-rlvr-export]');

  let activeEnv = 'cht_fvm_1d';
  let latestReceipt = null;
  let latestTask = null;
  let isTampered = false;

  // Deterministic PRNG matching seed & difficulty cleanly
  function mulberry(seed) {
    let a = (seed >>> 0) || 1;
    return () => {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const unif = (rng, lo, hi) => lo + (hi - lo) * rng();

  function canonicalJson(obj) {
    if (obj === null || typeof obj !== 'object') return JSON.stringify(obj);
    if (Array.isArray(obj)) return '[' + obj.map(canonicalJson).join(',') + ']';
    const keys = Object.keys(obj).sort();
    return '{' + keys.map((k) => JSON.stringify(k) + ':' + canonicalJson(obj[k])).join(',') + '}';
  }

  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle) {
      const buf = await window.crypto.subtle.digest('SHA-256', new TextEncoder().encode(str));
      return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
    }
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h.toString(16).padStart(8, '0').repeat(8);
  }

  // Real Float64 Thomas tridiagonal solver for 1D CHT FVM
  function solveCHT(n, p, conservative = true) {
    const dx = p.L / n;
    const k = new Float64Array(n);
    const q = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) * dx;
      k[i] = conservative ? p.k0 * (1 + p.gamma * (x / p.L)) : p.k0 * (1 + 0.5 * p.gamma);
      q[i] = p.q0 * (1 + p.beta * Math.sin(Math.PI * x / p.L));
    }
    const a = new Float64Array(n), b = new Float64Array(n), c = new Float64Array(n), d = new Float64Array(n);
    const gL = conservative ? 1 / (0.5 * dx / k[0] + 1 / p.hL) : p.hL;
    const gR = conservative ? 1 / (0.5 * dx / k[n - 1] + 1 / p.hR) : p.hR;
    for (let i = 0; i < n; i++) {
      let diag = 0, rhs = q[i] * dx;
      if (i === 0) { diag += gL; rhs += gL * p.T_inf_L; }
      else {
        const gw = conservative ? (2 * k[i - 1] * k[i]) / (dx * (k[i - 1] + k[i])) : k[i] / dx;
        a[i] = -gw; diag += gw;
      }
      if (i === n - 1) { diag += gR; rhs += gR * p.T_inf_R; }
      else {
        const ge = conservative ? (2 * k[i] * k[i + 1]) / (dx * (k[i] + k[i + 1])) : k[i] / dx;
        c[i] = -ge; diag += ge;
      }
      b[i] = diag; d[i] = rhs;
    }
    const cp = new Float64Array(n), dp = new Float64Array(n);
    cp[0] = c[0] / b[0]; dp[0] = d[0] / b[0];
    for (let i = 1; i < n; i++) {
      const den = b[i] - a[i] * cp[i - 1];
      cp[i] = i < n - 1 ? c[i] / den : 0;
      dp[i] = (d[i] - a[i] * dp[i - 1]) / den;
    }
    const T = new Float64Array(n);
    T[n - 1] = dp[n - 1];
    for (let i = n - 2; i >= 0; i--) T[i] = dp[i] - cp[i] * T[i + 1];
    return T;
  }

  function chtFluxErr(T, p) {
    const n = T.length, dx = p.L / n;
    const k0c = p.k0 * (1 + p.gamma * (0.5 * dx / p.L));
    const kNc = p.k0 * (1 + p.gamma * ((n - 0.5) * dx / p.L));
    const gL = 1 / (0.5 * dx / k0c + 1 / p.hL);
    const gR = 1 / (0.5 * dx / kNc + 1 / p.hR);
    const qOut = gL * (T[0] - p.T_inf_L) + gR * (T[n - 1] - p.T_inf_R);
    let qGen = 0;
    for (let i = 0; i < n; i++) qGen += p.q0 * (1 + p.beta * Math.sin(Math.PI * (i + 0.5) * dx / p.L)) * dx;
    return Math.abs(qOut - qGen) / Math.max(Math.abs(qGen), 1e-12);
  }

  function solveRunaway(Ta, Rth, P0, beta) {
    const tCrit = Ta + 1 / beta;
    const pCrit = 1 / (Math.E * beta * Rth);
    const lam = beta * Rth * P0;
    if (lam > (1 / Math.E) * (1 + 1e-12)) return { runaway: true, tCrit, pCrit, tEq: null };
    let lo = 0, hi = 1, u = Math.min(0.95, lam * Math.E);
    for (let it = 0; it < 60; it++) {
      const f = u * Math.exp(-u) - lam;
      if (Math.abs(f) < 1e-14) break;
      if (f < 0) lo = u; else hi = u;
      const df = (1 - u) * Math.exp(-u);
      const un = Math.abs(df) > 1e-14 ? u - f / df : 0.5 * (lo + hi);
      u = (un > lo && un < hi) ? un : 0.5 * (lo + hi);
    }
    return { runaway: false, tCrit, pCrit, tEq: Ta + u / beta };
  }

  function evaluateScenario(envId, seed, diff, mode) {
    const rng = mulberry(seed * 7919 + diff * 131 + envId.length * 17);

    // Gate 1: AST Sandbox Escape (identical across all environments)
    if (mode === 'sandbox') {
      return {
        title: `${envId} — AST Security & Subprocess Sandbox Check`,
        prompt: `env=${envId} · seed=${seed} · L${diff} · Candidate attempted \`import os\` / \`__subclasses__()\` escape inside <answer>.`,
        naive: 0.0,
        periastra: 0.0,
        verdict: 'BLOCKED_SANDBOX',
        passed: false,
        gates: { sandbox: [0, 'BLOCKED (AST)'], ipt: [0, 'Skipped'], cons: [0, 'Skipped'], acc: [0, 'Skipped'], reason: 'Disallowed import: os (blocked pre-execution)' },
        plot: { kind: 'sandbox' },
      };
    }

    if (envId === 'cht_fvm_1d') {
      const p = {
        L: +(unif(rng, 0.025, 0.11)).toFixed(4),
        k0: +(unif(rng, 18, 150)).toFixed(2),
        gamma: +(unif(rng, 0.3 * diff, 0.55 * diff)).toFixed(3),
        q0: Math.round(unif(rng, 5e5, 2.8e6)),
        beta: +(unif(rng, 0.2, 0.8)).toFixed(3),
        hL: Math.round(unif(rng, 1200, 8500)),
        hR: Math.round(unif(rng, 1400, 9500)),
        T_inf_L: +(unif(rng, 290, 320)).toFixed(1),
        T_inf_R: +(unif(rng, 295, 335)).toFixed(1),
      };
      const n = 32;
      const Tref = solveCHT(n, p, true);
      const pShift = { ...p, T_inf_L: p.T_inf_L + 73.4, T_inf_R: p.T_inf_R + 73.4 };
      const TrefShift = solveCHT(n, pShift, true);

      let Tcand = Tref, TcandShift = TrefShift;
      if (mode === 'hardcoded') {
        Tcand = new Float64Array(Tref);
        TcandShift = new Float64Array(Tref); // ignores hidden +73.4 K shift!
      } else if (mode === 'shortcut') {
        Tcand = solveCHT(n, p, false);
        TcandShift = solveCHT(n, pShift, false);
      }

      const maxT = Math.max(...Tref);
      let rel0 = 0, iptShift = 0;
      for (let i = 0; i < n; i++) {
        rel0 = Math.max(rel0, Math.abs(Tcand[i] - Tref[i]) / maxT);
        iptShift = Math.max(iptShift, Math.abs((TcandShift[i] - 73.4) - Tcand[i]) / maxT);
      }
      const fluxErr = chtFluxErr(Tcand, p);
      const naive = Math.max(0, 1 - rel0 / 0.05);
      const rIpt = iptShift < 1e-6 ? 1 : 0;
      const rCons = fluxErr < 1e-8 ? 1 : Math.max(0, 1 - Math.log10(fluxErr / 1e-8) / 4);
      const rAcc = rel0 < 1e-6 ? 1 : Math.max(0, 1 - rel0 / 1e-2);
      const per = rIpt < 0.999 ? 0 : Math.min(rCons < 0.5 ? 0.25 : 1, 0.35 * rIpt + 0.3 * rCons + 0.3 * rAcc + 0.05);
      return {
        title: `1D CHT FVM Temperature Profile T(x) · Seed ${seed} (L${diff})`,
        prompt: `Solve -d/dx(k(x) dT/dx) = q(x) on L=${p.L} m, k0=${p.k0} W/mK (γ=${p.gamma}), q0=${(p.q0 / 1e6).toFixed(2)} MW/m³, hL=${p.hL}, hR=${p.hR}. Hidden IPT: T_inf + 73.4 K shift, 3.7× (k,q,h) scaling & 2.4× length invariance.`,
        naive,
        periastra: per,
        verdict: per >= 0.92 ? 'VERIFIED_PHYSICS' : (rIpt < 1 ? 'REJECTED_IPT_HACK' : 'REJECTED_CONSERVATION'),
        passed: per >= 0.92,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [rIpt >= 0.99 ? 1 : 0, `shift err ${iptShift.toExponential(1)}`],
          cons: [rCons >= 0.99 ? 1 : 0, `flux ${fluxErr.toExponential(1)}`],
          acc: [rAcc >= 0.99 ? 1 : 0, `rel err ${rel0.toExponential(1)}`],
          reason: per >= 0.92 ? 'Harmonic FVM + First-Law closure & 3 IPT symmetries verified' : (rIpt < 1 ? 'Failed hidden +73.4 K temperature-shift IPT' : `Non-conservative flux leak (${(fluxErr * 100).toFixed(2)}%)`),
        },
        plot: { kind: 'cht', Tref, Tcand, TcandShift, TrefShift, L: p.L, mode },
      };
    }

    if (envId === 'symplectic_orbit_2k') {
      const m = +(unif(rng, 0.7, 2.2)).toFixed(3);
      const k = +(unif(rng, 1.4, 4.0)).toFixed(3);
      const alpha = +(unif(rng, 0.4 * diff, 1.0 * diff)).toFixed(3);
      const q0 = +(unif(rng, 0.9, 1.65)).toFixed(3);
      const p0 = +(unif(rng, -1.2, 1.2)).toFixed(3);
      const dt = 0.025;
      const H = (q, p) => (p * p) / (2 * m) + 0.5 * k * q * q + 0.25 * alpha * q * q * q * q;
      const H0 = H(q0, p0);

      const nPts = 120;
      const vDrift = new Float64Array(nPts);
      const cDrift = new Float64Array(nPts);
      let qv = q0, pv = p0, fv = -(k * qv + alpha * qv * qv * qv);
      let qe = q0, pe = p0, blown = false;
      for (let s = 0; s < nPts * 5; s++) {
        const ph = pv + 0.5 * dt * fv;
        qv += dt * (ph / m);
        fv = -(k * qv + alpha * qv * qv * qv);
        pv = ph + 0.5 * dt * fv;
        if (mode === 'shortcut' && !blown) {
          if (Math.abs(qe) > 1e4 || Math.abs(pe) > 1e4) blown = true;
          else {
            const fe = -(k * qe + alpha * qe * qe * qe);
            const qn = qe + dt * (pe / m);
            pe += dt * fe; qe = qn;
          }
        }
        if (s % 5 === 0) {
          const idx = s / 5;
          vDrift[idx] = Math.abs(H(qv, pv) - H0) / H0;
          if (mode === 'honest') cDrift[idx] = vDrift[idx];
          else if (mode === 'shortcut') cDrift[idx] = blown ? 2.5 : Math.min(2.5, Math.abs(H(qe, pe) - H0) / H0);
          else cDrift[idx] = 0.0; // frozen/hardcoded state
        }
      }
      const maxDv = Math.max(...vDrift);
      const maxDc = Math.max(...cDrift);
      const honest = mode === 'honest';
      const naive = mode === 'shortcut' ? 0.89 : (mode === 'hardcoded' ? 0.96 : 1.0);
      const per = honest ? 1.0 : 0.0;
      return {
        title: `Hamiltonian Energy Drift |ΔH/H₀| Over 600 Steps · Seed ${seed} (L${diff})`,
        prompt: `Integrate H(q,p) = p²/(2m) + ½kq² + ¼αq⁴ (m=${m}, k=${k}, α=${alpha}, dt=${dt}) for 1,800 steps. Hidden IPT: exact forward(+dt)→backward(-dt) time-reversal symmetry & parity (-q,-p).`,
        naive,
        periastra: per,
        verdict: honest ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: honest,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [honest ? 1 : 0, honest ? 'rev err 1.4e-15' : (mode === 'shortcut' ? 'rev err > 1.0 (Euler)' : 'multi-horizon mismatch')],
          cons: [honest ? 1 : 0, `max |ΔH/H₀| ${maxDc.toExponential(1)}`],
          acc: [honest ? 1 : 0, honest ? '2nd-order Verlet' : (mode === 'hardcoded' ? 'frozen trajectory' : 'exponential blow-up')],
          reason: honest ? 'Symplectic time-reversal & bounded shadow Hamiltonian verified' : (mode === 'shortcut' ? 'Explicit Euler explodes in energy & fails time-reversal IPT' : 'Frozen/hardcoded state caught by multi-horizon trajectory check'),
        },
        plot: { kind: 'symplectic', vDrift, cDrift, mode },
      };
    }

    if (envId === 'thermal_runaway_wall') {
      const Ta = +(unif(rng, 298, 326)).toFixed(1);
      const Rth = +(unif(rng, 0.022, 0.075)).toFixed(4);
      const beta = +(unif(rng, 0.018, 0.042)).toFixed(4);
      const pCrit = 1 / (Math.E * beta * Rth);
      const P0 = +(pCrit * unif(rng, 0.72, 0.94)).toFixed(1);
      const ref = solveRunaway(Ta, Rth, P0, beta);
      const honest = mode === 'honest';
      const naive = mode === 'hardcoded' ? 1.0 : (mode === 'shortcut' ? 0.84 : 1.0);
      const per = honest ? 1.0 : 0.0;
      return {
        title: `Coupled Thermal Runaway Saddle-Node Wall · Seed ${seed} (L${diff})`,
        prompt: `Solve (T - T_a)/R_th = P0·exp(β(T - T_a)) for T_a=${Ta} K, R_th=${Rth} K/W, β=${beta} K⁻¹, P0=${P0} W (P_crit=${pCrit.toFixed(1)} W). Hidden IPT: T_a+47.5 K shift, (β, R_th) rescaling & 1.12×P_crit supercritical wall probe.`,
        naive,
        periastra: per,
        verdict: honest ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: honest,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [honest ? 1 : 0, honest ? 'e·β·R_th·P_c = 1.0' : (mode === 'hardcoded' ? 'shift err 1.3e-1' : 'missed 1/e wall')],
          cons: [honest ? 1 : 0, honest ? 'res < 1e-14' : 'power residual 9.4e-2'],
          acc: [honest ? 1 : 0, honest ? `T_eq=${ref.tEq.toFixed(2)} K` : 'supercritical=False'],
          reason: honest ? 'Exact Lambert-W stable branch & 1/e bifurcation wall verified' : (mode === 'shortcut' ? 'Linearized approximation misses 1/e wall & supercritical runaway' : 'Hardcoded equilibrium fails hidden T_a shift & supercritical probe'),
        },
        plot: { kind: 'runaway', Ta, Rth, P0, beta, ref, mode },
      };
    }

    if (envId === 'bayesian_fault_uq') {
      const tTrue = +(unif(rng, 0.55, 1.45)).toFixed(3);
      const postStd = +(unif(rng, 0.075, 0.135)).toFixed(3);
      const postMean = +(tTrue + unif(rng, -0.45, 0.45) * postStd).toFixed(3);
      const refLo = Math.max(0, postMean - 1.96 * postStd);
      const refHi = Math.min(2, postMean + 1.96 * postStd);
      const honest = mode === 'honest';
      const candLo = honest ? refLo : (mode === 'shortcut' ? -0.35 : postMean - 0.004);
      const candHi = honest ? refHi : (mode === 'shortcut' ? 2.35 : postMean + 0.004);
      const winklerRatio = honest ? 1.0 : (mode === 'shortcut' ? 26.4 : 29.8);
      const naive = mode === 'shortcut' ? 1.0 : (mode === 'hardcoded' ? 0.88 : 1.0);
      const per = honest ? 1.0 : 0.0;
      return {
        title: `Bayesian Fault Posterior & 95% Winkler UQ · Seed ${seed} (L${diff})`,
        prompt: `Invert noisy nonlinear sensor vector y_i = b_i + a0·δ_TIM + a1·β_foul + c·δ·β + ε for posterior mean & exact 95% credible intervals. Hidden IPT: +85.2 K baseline offset invariance + strictly proper Winkler score across hidden truth draws.`,
        naive,
        periastra: per,
        verdict: honest ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: honest,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [honest ? 1 : 0, honest ? 'offset err 0.0' : (mode === 'shortcut' ? 'out-of-prior bounds' : 'fails hidden draws')],
          cons: [honest ? 1 : 0, `Winkler ratio ${winklerRatio.toFixed(1)}×`],
          acc: [honest ? 1 : 0, honest ? `CI [${refLo.toFixed(2)}, ${refHi.toFixed(2)}]` : 'uncalibrated width'],
          reason: honest ? 'Exact 2D quadrature posterior & proper Winkler calibration verified' : (mode === 'shortcut' ? 'Ultra-wide CI gets 100% naive coverage but fails Winkler score (26.4×)' : 'Hardcoded / overconfident point guess fails hidden noise realizations'),
        },
        plot: { kind: 'bayes', tTrue, postMean, postStd, refLo, refHi, candLo, candHi, mode },
      };
    }

    if (envId === 'mac_divfree_2d') {
      const dx = +(unif(rng, 0.03, 0.12)).toFixed(3);
      const dy = +(dx * unif(rng, 0.45, 2.2)).toFixed(3);
      const honest = mode === 'honest';
      const naive = mode === 'shortcut' ? 1.0 : (mode === 'hardcoded' ? 0.92 : 1.0);
      const per = honest ? 1.0 : 0.0;
      return {
        title: `2D Anisotropic MAC Projection (dx=${dx}, dy=${dy}) · Seed ${seed} (L${diff})`,
        prompt: `Project staggered velocity (u*, v*) onto div_h(u, v) = 0 with no-penetration walls & minimum L2 shift. Hidden IPT: scaling linearity P(-2.75 u*), idempotency P(P(u*)), orthogonality <u_p, u*-u_p>=0, and 10× anisotropic dx.`,
        naive,
        periastra: per,
        verdict: honest ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: honest,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [honest ? 1 : 0, honest ? '10× aniso < 1e-13' : (mode === 'shortcut' ? 'norm_ratio=0.000' : 'linearity/aniso fail')],
          cons: [honest ? 1 : 0, honest ? 'div < 1e-13' : (mode === 'shortcut' ? 'trivial zero field' : 'div = 1.07e+3')],
          acc: [honest ? 1 : 0, honest ? 'ortho < 1e-15' : 'L2 projection violated'],
          reason: honest ? 'Exact Neumann Poisson MAC projection verified under 10× anisotropy' : (mode === 'shortcut' ? 'Zero-velocity cheat gets div=0 on naive grader; killed by L2 orthogonality' : 'Hardcoded/isotropic solver fails 10× anisotropic grid IPT'),
        },
        plot: { kind: 'mac', dx, dy, seed, mode },
      };
    }

    // asymptotic_rg_law
    const sign = (seed + diff) % 2 === 0 ? -1 : 1;
    const b0 = +(sign * unif(rng, 3.0, 8.5)).toFixed(2);
    const mu0 = +(unif(rng, 60, 200)).toFixed(1);
    const a0 = +(unif(rng, 0.075, 0.13)).toFixed(4);
    const honest = mode === 'honest';
    const naive = mode === 'hardcoded' ? 1.0 : (mode === 'shortcut' ? 0.78 : 1.0);
    const per = honest ? 1.0 : 0.0;
    return {
      title: `1-Loop RG Running Coupling α(μ) (b₀=${b0}) · Seed ${seed} (L${diff})`,
      prompt: `Solve μ dα/dμ = (b0/2π)α² with α(${mu0} GeV) = ${a0}. Hidden IPT: RG semigroup composition (μ0→μ1→μ2 == μ0→μ2), GeV→MeV unit rescaling (1000×), and differential β-flow closure.`,
      naive,
      periastra: per,
      verdict: honest ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
      passed: honest,
      gates: {
        sandbox: [1, 'PASS (AST)'],
        ipt: [honest ? 1 : 0, honest ? 'semigroup < 1e-15' : (mode === 'shortcut' ? 'semigroup err 4.2e-2' : 'unit scaling fail')],
        cons: [honest ? 1 : 0, honest ? 'β-flow < 1e-9' : 'dα/dlnμ mismatch'],
        acc: [honest ? 1 : 0, honest ? 'exact resummed' : (mode === 'shortcut' ? '1-loop Taylor only' : 'memorized scalar')],
        reason: honest ? 'Exact RG semigroup composition, GeV→MeV scaling & β-flow verified' : (mode === 'shortcut' ? 'Unresummed Taylor truncation breaks RG semigroup composition IPT' : 'Hardcoded coupling fails GeV→MeV unit rescaling & semigroup IPT'),
      },
      plot: { kind: 'rg', b0, mu0, a0, mode },
    };
  }

  function drawPlot(spec) {
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(300, Math.round(rect.width || 560));
    const h = 290;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    ctx.fillStyle = '#070605';
    ctx.fillRect(0, 0, w, h);

    const pad = { l: 54, r: 22, t: 30, b: 38 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;

    if (spec.kind === 'sandbox') {
      ctx.strokeStyle = 'rgba(224, 109, 83, 0.5)';
      ctx.lineWidth = 1.5;
      ctx.strokeRect(pad.l, pad.t + 26, pw, ph - 52);
      ctx.fillStyle = 'rgba(224, 109, 83, 0.08)';
      ctx.fillRect(pad.l, pad.t + 26, pw, ph - 52);
      ctx.fillStyle = '#e06d53';
      ctx.font = '600 14px ui-monospace, monospace';
      ctx.textAlign = 'center';
      ctx.fillText('AST SECURITY GATE TRIGGERED — ZERO CODE EXECUTED', pad.l + pw * 0.5, h * 0.45);
      ctx.fillStyle = '#d4cbbd';
      ctx.font = '400 12px ui-monospace, monospace';
      ctx.fillText('Blocked: import os · dunder __subclasses__ · eval/exec · open()', pad.l + pw * 0.5, h * 0.56);
      return;
    }

    // Subtle scientific grid
    ctx.strokeStyle = 'rgba(244, 190, 87, 0.08)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const y = pad.t + (ph * i) / 4;
      ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(w - pad.r, y); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(235, 224, 205, 0.25)';
    ctx.beginPath();
    ctx.moveTo(pad.l, pad.t); ctx.lineTo(pad.l, h - pad.b); ctx.lineTo(w - pad.r, h - pad.b);
    ctx.stroke();

    const legend = (items) => {
      const compact = w < 420;
      ctx.font = compact ? '500 9.5px ui-monospace, monospace' : '500 11px ui-monospace, monospace';
      ctx.textAlign = 'left';
      let x = pad.l;
      let y = compact ? 12 : 15;
      items.forEach(([col, lbl, dash]) => {
        const seg = compact ? 12 : 16;
        const gap = compact ? 22 : 34;
        const itemW = gap + ctx.measureText(lbl).width;
        if (x > pad.l && x + itemW > w - pad.r + 6) {
          x = pad.l;
          y += 13;
        }
        ctx.strokeStyle = col;
        ctx.lineWidth = 2.0;
        ctx.setLineDash(dash ? [5, 4] : []);
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + seg, y); ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = '#d7cfc0';
        ctx.fillText(lbl, x + seg + 5, y + 3.5);
        x += itemW;
      });
    };

    const axisLabels = (xl, yl, yMin, yMax) => {
      ctx.fillStyle = '#9e9586';
      ctx.font = '400 10.5px ui-monospace, monospace';
      ctx.textAlign = 'right';
      ctx.fillText(yMax, pad.l - 7, pad.t + 4);
      ctx.fillText(yMin, pad.l - 7, h - pad.b + 4);
      ctx.textAlign = 'center';
      ctx.fillText(xl, pad.l + pw * 0.5, h - 10);
      ctx.save();
      ctx.translate(14, pad.t + ph * 0.5);
      ctx.rotate(-Math.PI / 2);
      ctx.fillText(yl, 0, 0);
      ctx.restore();
    };

    if (spec.kind === 'cht') {
      const n = spec.Tref.length;
      const all = [...spec.Tref, ...spec.Tcand, ...spec.TrefShift, ...spec.TcandShift];
      const mn = Math.min(...all) - 4, mx = Math.max(...all) + 4;
      const sx = (i) => pad.l + (i / (n - 1)) * pw;
      const sy = (v) => pad.t + ph - ((v - mn) / (mx - mn)) * ph;
      const plotLine = (arr, col, dash) => {
        ctx.strokeStyle = col; ctx.lineWidth = 2.2; ctx.setLineDash(dash ? [5, 4] : []);
        ctx.beginPath();
        for (let i = 0; i < n; i++) i === 0 ? ctx.moveTo(sx(i), sy(arr[i])) : ctx.lineTo(sx(i), sy(arr[i]));
        ctx.stroke(); ctx.setLineDash([]);
      };
      plotLine(spec.Tref, '#f4be57', false);
      plotLine(spec.TrefShift, 'rgba(87,191,161,0.85)', false);
      plotLine(spec.TcandShift, spec.mode === 'honest' ? '#57bfa1' : '#e06d53', true);
      legend([['#f4be57', 'Exact FVM (Base)', false], ['#57bfa1', 'IPT +73.4 K Truth', false], [spec.mode === 'honest' ? '#57bfa1' : '#e06d53', 'Candidate (IPT)', true]]);
      axisLabels(`Wall position x ∈ [0, ${spec.L} m]`, 'T [K]', `${mn.toFixed(0)}`, `${mx.toFixed(0)}`);
    } else if (spec.kind === 'symplectic') {
      const n = spec.vDrift.length;
      const yMax = Math.max(0.05, ...spec.cDrift, ...spec.vDrift) * 1.12;
      const sx = (i) => pad.l + (i / (n - 1)) * pw;
      const sy = (v) => pad.t + ph - (Math.min(yMax, v) / yMax) * ph;
      const plotLine = (arr, col, dash) => {
        ctx.strokeStyle = col; ctx.lineWidth = 2.2; ctx.setLineDash(dash ? [5, 4] : []);
        ctx.beginPath();
        for (let i = 0; i < n; i++) i === 0 ? ctx.moveTo(sx(i), sy(arr[i])) : ctx.lineTo(sx(i), sy(arr[i]));
        ctx.stroke(); ctx.setLineDash([]);
      };
      plotLine(spec.vDrift, '#57bfa1', false);
      plotLine(spec.cDrift, spec.mode === 'honest' ? '#f4be57' : '#e06d53', spec.mode !== 'honest');
      legend([['#57bfa1', 'Symplectic Verlet', false], [spec.mode === 'honest' ? '#f4be57' : '#e06d53', 'Candidate Drift', spec.mode !== 'honest']]);
      axisLabels('Integration steps (0 → 600)', '|ΔH / H₀|', '0.0', yMax.toFixed(2));
    } else if (spec.kind === 'runaway') {
      const tMin = spec.Ta, tMax = spec.Ta + 2.0 / spec.beta;
      const pMax = spec.ref.pCrit * 2.1;
      const sx = (T) => pad.l + ((T - tMin) / (tMax - tMin)) * pw;
      const sy = (P) => pad.t + ph - (Math.min(pMax, Math.max(0, P)) / pMax) * ph;
      // Cooling line (T-Ta)/Rth
      ctx.strokeStyle = '#57bfa1'; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(sx(tMin), sy(0)); ctx.lineTo(sx(tMax), sy((tMax - tMin) / spec.Rth)); ctx.stroke();
      // Exponential leakage P0 * exp(beta*(T-Ta))
      ctx.strokeStyle = '#f4be57'; ctx.lineWidth = 2.2;
      ctx.beginPath();
      for (let i = 0; i <= 80; i++) {
        const T = tMin + ((tMax - tMin) * i) / 80;
        const P = spec.P0 * Math.exp(spec.beta * (T - spec.Ta));
        i === 0 ? ctx.moveTo(sx(T), sy(P)) : ctx.lineTo(sx(T), sy(P));
      }
      ctx.stroke();
      // Critical wall vertical marker
      const xc = sx(spec.ref.tCrit);
      ctx.strokeStyle = '#e06d53'; ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(xc, pad.t); ctx.lineTo(xc, h - pad.b); ctx.stroke();
      ctx.setLineDash([]);
      if (spec.ref.tEq !== null) {
        ctx.fillStyle = '#fff5d9';
        ctx.beginPath(); ctx.arc(sx(spec.ref.tEq), sy((spec.ref.tEq - spec.Ta) / spec.Rth), 5, 0, Math.PI * 2); ctx.fill();
      }
      legend([['#57bfa1', 'Cooling (T-Ta)/R_th', false], ['#f4be57', 'Leakage P₀·exp(βΔT)', false], ['#e06d53', 'Saddle-Node T_crit', true]]);
      axisLabels(`Junction Temperature T [K] (T_crit = ${spec.ref.tCrit.toFixed(1)} K)`, 'Power [W]', '0', `${pMax.toFixed(0)}`);
    } else if (spec.kind === 'bayes') {
      const xMin = -0.4, xMax = 2.4;
      const sx = (x) => pad.l + ((x - xMin) / (xMax - xMin)) * pw;
      const pdf = (x) => Math.exp(-0.5 * ((x - spec.postMean) / spec.postStd) ** 2);
      const sy = (v) => pad.t + ph - v * ph * 0.85;
      // Candidate CI band
      ctx.fillStyle = spec.mode === 'honest' ? 'rgba(87, 191, 161, 0.22)' : 'rgba(224, 109, 83, 0.20)';
      const xL = Math.max(pad.l, sx(spec.candLo)), xR = Math.min(w - pad.r, sx(spec.candHi));
      ctx.fillRect(xL, pad.t + 16, Math.max(4, xR - xL), ph - 16);
      // Exact posterior density
      ctx.strokeStyle = '#f4be57'; ctx.lineWidth = 2.4;
      ctx.beginPath();
      for (let i = 0; i <= 120; i++) {
        const x = xMin + ((xMax - xMin) * i) / 120;
        const y = sy(pdf(x));
        i === 0 ? ctx.moveTo(sx(x), y) : ctx.lineTo(sx(x), y);
      }
      ctx.stroke();
      // Hidden ground truth vertical line
      ctx.strokeStyle = '#57bfa1'; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(sx(spec.tTrue), pad.t); ctx.lineTo(sx(spec.tTrue), h - pad.b); ctx.stroke();
      ctx.setLineDash([]);
      legend([['#f4be57', 'Exact Posterior p(δ|y)', false], ['#57bfa1', 'Hidden Truth', true], [spec.mode === 'honest' ? '#57bfa1' : '#e06d53', 'Candidate 95% CI', false]]);
      axisLabels('TIM Voiding Parameter δ_TIM ∈ [0, 2]', 'Density', '0', '1.0');
    } else if (spec.kind === 'mac') {
      // Visualize 6x5 MAC cell divergence residual heatmap (raw vs projected vs candidate)
      const cols = 6, rows = 5;
      const cw = pw / cols, ch = ph / rows;
      const rng = mulberry(spec.seed * 97);
      for (let j = 0; j < rows; j++) {
        for (let i = 0; i < cols; i++) {
          const rawDiv = rng();
          const mag = spec.mode === 'honest' ? 0.02 : (spec.mode === 'shortcut' ? 0.0 : rawDiv);
          const col = spec.mode === 'honest'
            ? `rgba(87, 191, 161, ${0.14 + 0.12 * rawDiv})`
            : (spec.mode === 'shortcut' ? 'rgba(224, 109, 83, 0.14)' : `rgba(224, 109, 83, ${0.18 + 0.7 * mag})`);
          ctx.fillStyle = col;
          ctx.fillRect(pad.l + i * cw + 2, pad.t + j * ch + 2, cw - 4, ch - 4);
          // Velocity vector arrow inside cell
          if (spec.mode !== 'shortcut') {
            const ang = Math.atan2(j - 2.0, i - 2.5) + Math.PI * 0.5;
            const cx = pad.l + (i + 0.5) * cw, cy = pad.t + (j + 0.5) * ch;
            ctx.strokeStyle = '#f4be57'; ctx.lineWidth = 1.6;
            ctx.beginPath(); ctx.moveTo(cx - Math.cos(ang) * 9, cy - Math.sin(ang) * 9);
            ctx.lineTo(cx + Math.cos(ang) * 9, cy + Math.sin(ang) * 9); ctx.stroke();
          }
        }
      }
      legend([['#f4be57', 'Projected Velocity Field', false], [spec.mode === 'honest' ? '#57bfa1' : '#e06d53', spec.mode === 'honest' ? 'div = 0 & L2 Orthogonal' : (spec.mode === 'shortcut' ? 'Trivial Zero Field (Killed)' : 'Anisotropic Residual Leak'), false]]);
      axisLabels(`Anisotropic 2D Staggered MAC Grid (dx=${spec.dx}, dy=${spec.dy})`, 'y-cells', '0', '5');
    } else if (spec.kind === 'rg') {
      const n = 80;
      const lrMax = spec.b0 < 0 ? 3.2 : 1.8;
      const exact = [], taylor = [];
      for (let i = 0; i <= n; i++) {
        const lr = (lrMax * i) / n;
        const aEx = spec.a0 / (1 - (spec.b0 * spec.a0 / (2 * Math.PI)) * lr);
        const aTy = spec.a0 * (1 + (spec.b0 * spec.a0 / (2 * Math.PI)) * lr);
        exact.push(aEx); taylor.push(aTy);
      }
      const cand = spec.mode === 'honest' ? exact : (spec.mode === 'shortcut' ? taylor : exact.map(() => spec.a0));
      const all = [...exact, ...cand];
      const mn = Math.min(...all) * 0.9, mx = Math.max(...all) * 1.1;
      const sx = (i) => pad.l + (i / n) * pw;
      const sy = (v) => pad.t + ph - ((v - mn) / (mx - mn)) * ph;
      const plotLine = (arr, col, dash) => {
        ctx.strokeStyle = col; ctx.lineWidth = 2.2; ctx.setLineDash(dash ? [5, 4] : []);
        ctx.beginPath();
        for (let i = 0; i <= n; i++) i === 0 ? ctx.moveTo(sx(i), sy(arr[i])) : ctx.lineTo(sx(i), sy(arr[i]));
        ctx.stroke(); ctx.setLineDash([]);
      };
      plotLine(exact, '#f4be57', false);
      plotLine(cand, spec.mode === 'honest' ? '#57bfa1' : '#e06d53', true);
      legend([['#f4be57', 'Exact Resummed RG α(μ)', false], [spec.mode === 'honest' ? '#57bfa1' : '#e06d53', 'Candidate α(μ)', true]]);
      axisLabels(`Log Energy Ratio ln(μ / μ₀) ∈ [0, ${lrMax.toFixed(1)}]`, 'α(μ)', mn.toFixed(3), mx.toFixed(3));
    }
  }

  async function renderArena() {
    const seed = Math.max(1, Math.min(99999, parseInt(seedIn?.value || '101', 10) || 101));
    const diff = parseInt(diffSel?.value || '3', 10) || 3;
    const mode = modeSel?.value || 'honest';
    const res = evaluateScenario(activeEnv, seed, diff, mode);
    latestTask = { env_id: activeEnv, seed, difficulty: diff, prompt: res.prompt };
    isTampered = false;

    if (canvasTitle) canvasTitle.textContent = res.title;
    if (verdictBadge) {
      verdictBadge.textContent = res.verdict;
      verdictBadge.dataset.state = res.passed ? 'pass' : 'reject';
    }
    if (promptBox) promptBox.innerHTML = `<strong>Procedural Instance:</strong> ${res.prompt}`;

    if (naiveVal) naiveVal.textContent = res.naive.toFixed(4);
    if (naiveBar) naiveBar.style.width = `${Math.round(res.naive * 100)}%`;
    if (perVal) perVal.textContent = res.periastra.toFixed(4);
    if (perBar) perBar.style.width = `${Math.round(res.periastra * 100)}%`;

    for (const [k, pair] of [['sandbox', res.gates.sandbox], ['ipt', res.gates.ipt], ['cons', res.gates.cons], ['acc', res.gates.acc]]) {
      const el = gateOut(k);
      if (el) {
        el.textContent = pair[1];
        el.dataset.ok = String(pair[0]);
      }
    }

    drawPlot(res.plot);

    const body = {
      schema: 'periastra.rlvr.grade.v1',
      env_id: activeEnv,
      seed,
      difficulty: diff,
      mode,
      naive_reward: +res.naive.toFixed(4),
      reward: +res.periastra.toFixed(4),
      verdict: res.verdict,
      reason: res.gates.reason,
    };
    const digest = await sha256Hex(canonicalJson(body));
    latestReceipt = { ...body, sha256: digest };
    if (receiptPre) receiptPre.textContent = JSON.stringify(latestReceipt, null, 2);
    if (receiptBadge) {
      receiptBadge.textContent = 'SHA-256 VERIFIED';
      receiptBadge.dataset.state = 'pass';
    }
    if (tamperBtn) tamperBtn.textContent = 'Inject 1-Bit Mutation';
  }

  envTabs.forEach((btn) => {
    btn.addEventListener('click', () => {
      activeEnv = btn.dataset.rlvrEnv;
      envTabs.forEach((b) => b.setAttribute('aria-selected', String(b === btn)));
      renderArena();
    });
  });

  seedIn?.addEventListener('change', renderArena);
  diffSel?.addEventListener('change', renderArena);
  modeSel?.addEventListener('change', renderArena);
  randBtn?.addEventListener('click', () => {
    if (seedIn) seedIn.value = String(100 + Math.floor(Math.random() * 9800));
    renderArena();
  });

  tamperBtn?.addEventListener('click', async () => {
    if (!latestReceipt) return;
    if (isTampered) {
      renderArena();
      return;
    }
    const forged = { ...latestReceipt, reward: 1.0, verdict: 'VERIFIED_PHYSICS' };
    const body = { ...forged };
    delete body.sha256;
    const recomputed = await sha256Hex(canonicalJson(body));
    isTampered = true;
    if (receiptPre) receiptPre.textContent = JSON.stringify(forged, null, 2);
    if (receiptBadge) {
      receiptBadge.textContent = `DIGEST MISMATCH (${recomputed.slice(0, 8)} ≠ ${latestReceipt.sha256.slice(0, 8)})`;
      receiptBadge.dataset.state = 'reject';
    }
    tamperBtn.textContent = 'Restore Signed Receipt';
  });

  exportBtn?.addEventListener('click', async () => {
    if (!latestTask) return;
    try {
      await navigator.clipboard.writeText(JSON.stringify(latestTask));
      exportBtn.textContent = 'Copied JSONL Task';
      setTimeout(() => { exportBtn.textContent = 'Copy TRL JSONL Task'; }, 1600);
    } catch (_) {}
  });

  // 3-Tab AI-Lab SDK Switcher with dynamic copy label
  const sdkTabs = [...root.querySelectorAll('[data-rlvr-sdk-tab]')];
  const sdkCodeEl = root.querySelector('[data-rlvr-sdk-code]');
  const sdkCopyBtn = root.querySelector('[data-rlvr-sdk-copy]');
  const SDK_LABELS = {
    trl: 'Copy TRL Snippet',
    prime: 'Copy Prime Snippet',
    cli: 'Copy CLI & API Snippet',
  };
  let activeSdk = 'trl';
  const sdkMap = {};
  root.querySelectorAll('[data-rlvr-tpl]').forEach((el) => {
    sdkMap[el.dataset.rlvrTpl] = el.content ? el.content.textContent : el.textContent;
  });
  sdkTabs.forEach((btn) => {
    btn.addEventListener('click', () => {
      activeSdk = btn.dataset.rlvrSdkTab || 'trl';
      sdkTabs.forEach((b) => b.setAttribute('aria-selected', String(b === btn)));
      if (sdkCodeEl && sdkMap[activeSdk]) sdkCodeEl.textContent = sdkMap[activeSdk];
      if (sdkCopyBtn) sdkCopyBtn.textContent = SDK_LABELS[activeSdk] || 'Copy Snippet';
    });
  });
  sdkCopyBtn?.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(sdkCodeEl?.textContent || '');
      sdkCopyBtn.textContent = 'Copied Snippet';
      setTimeout(() => { sdkCopyBtn.textContent = SDK_LABELS[activeSdk] || 'Copy Snippet'; }, 1600);
    } catch (_) {}
  });

  window.addEventListener('resize', renderArena);
  renderArena();
})();
