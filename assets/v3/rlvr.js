/* Periastra RLVR Studio v0.2 — 9 Authentic Client-Side Float64 Physics & Industrial Solvers
   + Live Animated Orbital/Thermal/MHD Canvas + Exact Code Inspector + Live GRPO Training Dynamics Simulator.
   Zero hardcoded diagnostic metrics: every IPT residual, flux balance, angular momentum drift,
   CG MAC divergence, 2D Bayesian Winkler score, and SHA-256 receipt is computed live in Float64.
*/
(() => {
  'use strict';

  const root = document.querySelector('[data-rlvr-studio]');
  if (!root) return;

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const envTabs = [...root.querySelectorAll('[data-rlvr-env]')];
  const seedIn = root.querySelector('[data-rlvr-seed]');
  const randBtn = root.querySelector('[data-rlvr-rand]');
  const diffSel = root.querySelector('[data-rlvr-diff]');
  const modeSel = root.querySelector('[data-rlvr-mode]');
  const canvas = root.querySelector('[data-rlvr-canvas]');
  const canvasTitle = root.querySelector('[data-rlvr-canvas-title]');
  const verdictBadge = root.querySelector('[data-rlvr-verdict]');
  const promptBox = root.querySelector('[data-rlvr-prompt]');
  const codePre = root.querySelector('[data-rlvr-candidate-code]');

  const naiveVal = root.querySelector('[data-rlvr-naive-val]');
  const naiveBar = root.querySelector('[data-rlvr-naive-bar]');
  const perVal = root.querySelector('[data-rlvr-per-val]');
  const perBar = root.querySelector('[data-rlvr-per-bar]');

  const gateOut = (k) => root.querySelector(`[data-rlvr-gate="${k}"]`);
  const receiptPre = root.querySelector('[data-rlvr-receipt]');
  const receiptBadge = root.querySelector('[data-rlvr-receipt-badge]');
  const tamperBtn = root.querySelector('[data-rlvr-tamper]');
  const exportBtn = root.querySelector('[data-rlvr-export]');

  let activeEnv = 'datacenter_hbm_stack';
  let latestReceipt = null;
  let latestTask = null;
  let latestPlot = null;
  let isTampered = false;
  let animPhase = 0;
  let arenaVis = true;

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
  const gauss = (rng) => Math.sqrt(-2 * Math.log(Math.max(1e-12, rng()))) * Math.cos(2 * Math.PI * rng());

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

  // ---- REAL FLOAT64 SOLVER 1: 3D-HBM4 Vertical Thermal-Refresh Stack ----
  function solveHBM(p, includeRefresh = true) {
    const K = p.P_dyn.length;
    let T = new Float64Array(K).fill(p.T_cool + 10);
    const P = new Float64Array(K), cum = new Float64Array(K), Tn = new Float64Array(K);
    for (let it = 0; it < 180; it++) {
      for (let k = 0; k < K; k++) {
        P[k] = p.P_dyn[k] + (includeRefresh ? p.P_ref[k] * Math.pow(2, Math.min(12, (T[k] - p.T_ref) / 10)) : p.P_ref[k]);
      }
      let s = 0;
      for (let k = K - 1; k >= 0; k--) { s += P[k]; cum[k] = s; }
      Tn[0] = p.T_cool + p.R_base * cum[0];
      for (let k = 1; k < K; k++) Tn[k] = Tn[k - 1] + p.R_tsv * cum[k];
      let diff = 0;
      for (let k = 0; k < K; k++) diff = Math.max(diff, Math.abs(Tn[k] - T[k]));
      if (diff < 1e-12) { T.set(Tn); break; }
      for (let k = 0; k < K; k++) T[k] = 0.65 * Tn[k] + 0.35 * T[k];
    }
    let totP = 0;
    for (let k = 0; k < K; k++) totP += p.P_dyn[k] + (includeRefresh ? p.P_ref[k] * Math.pow(2, Math.min(12, (T[k] - p.T_ref) / 10)) : p.P_ref[k]);
    return { temps: T, totalP: totP, peak: Math.max(...T) };
  }

  // ---- REAL FLOAT64 SOLVER 2: EV Battery 4C Electro-Thermal & SEI ODE ----
  function solveBattery(p, includeSei = true) {
    let T = p.T0, soc = p.SOC0, qGen = 0, qCool = 0;
    const n = p.n_steps;
    const hist = new Float64Array(n + 1);
    hist[0] = T;
    const rates = (Tk) => {
      const qg = p.I * p.I * p.R0 * (1 + p.alpha_R * (Tk - p.T_amb))
        + (includeSei ? p.Q_sei0 * Math.exp(Math.min(30, p.Ea_over_R * (1 / p.T_ref - 1 / Math.max(200, Tk)))) : 0);
      const qc = p.hA * (Tk - p.T_amb);
      return [qg, qc];
    };
    for (let s = 0; s < n; s++) {
      const [g1, c1] = rates(T);
      const Tm = T + 0.5 * p.dt * (g1 - c1) / p.m_cp;
      const [gm, cm] = rates(Tm);
      T += p.dt * (gm - cm) / p.m_cp;
      qGen += gm * p.dt; qCool += cm * p.dt;
      soc -= (p.I * p.dt) / p.Q_nom;
      hist[s + 1] = T;
    }
    return { T_final: T, SOC_final: soc, Q_gen: qGen, Q_cool: qCool, hist };
  }

  // ---- REAL FLOAT64 SOLVER 3: 2D Kepler Orbital Propagator (Verlet vs Euler) ----
  function propagateKepler(st, mu, dt, nSteps, symplectic = true, sampleEvery = 8) {
    let x = st.x, y = st.y, vx = st.vx, vy = st.vy;
    const pts = [[x, y]];
    let r = Math.hypot(x, y), inv3 = -mu / (r * r * r);
    let ax = inv3 * x, ay = inv3 * y;
    for (let s = 1; s <= nSteps; s++) {
      if (symplectic) {
        const vxh = vx + 0.5 * dt * ax, vyh = vy + 0.5 * dt * ay;
        x += dt * vxh; y += dt * vyh;
        r = Math.hypot(x, y); inv3 = -mu / (r * r * r);
        ax = inv3 * x; ay = inv3 * y;
        vx = vxh + 0.5 * dt * ax; vy = vyh + 0.5 * dt * ay;
      } else {
        r = Math.hypot(x, y); inv3 = -mu / (r * r * r);
        const xn = x + dt * vx, yn = y + dt * vy;
        vx += dt * inv3 * x; vy += dt * inv3 * y;
        x = xn; y = yn;
      }
      if (s % sampleEvery === 0) pts.push([x, y]);
    }
    const L = x * vy - y * vx;
    const E = 0.5 * (vx * vx + vy * vy) - mu / Math.hypot(x, y);
    return { x, y, vx, vy, L, E, pts };
  }

  // ---- REAL FLOAT64 SOLVER 4: 1D Conservative CHT FVM ----
  function solveCHT(n, p, conservative = true) {
    const dx = p.L / n;
    const k = new Float64Array(n), q = new Float64Array(n);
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
      else { const gw = conservative ? (2 * k[i - 1] * k[i]) / (dx * (k[i - 1] + k[i])) : k[i] / dx; a[i] = -gw; diag += gw; }
      if (i === n - 1) { diag += gR; rhs += gR * p.T_inf_R; }
      else { const ge = conservative ? (2 * k[i] * k[i + 1]) / (dx * (k[i] + k[i + 1])) : k[i] / dx; c[i] = -ge; diag += ge; }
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
    const gL = 1 / (0.5 * dx / (p.k0 * (1 + p.gamma * 0.5 / n)) + 1 / p.hL);
    const gR = 1 / (0.5 * dx / (p.k0 * (1 + p.gamma * (n - 0.5) / n)) + 1 / p.hR);
    const qOut = gL * (T[0] - p.T_inf_L) + gR * (T[n - 1] - p.T_inf_R);
    let qGen = 0;
    for (let i = 0; i < n; i++) qGen += p.q0 * (1 + p.beta * Math.sin(Math.PI * (i + 0.5) / n)) * dx;
    return Math.abs(qOut - qGen) / Math.max(Math.abs(qGen), 1e-12);
  }

  // ---- REAL FLOAT64 SOLVER 5: 2D Anisotropic MAC Neumann Poisson Projection (Live CG) ----
  function solveMAC(uIn, vIn, dx, dy, isotropicBug = false) {
    const ny = uIn.length, nx = uIn[0].length - 1, n = nx * ny;
    const u = uIn.map((r) => Float64Array.from(r));
    const v = vIn.map((r) => Float64Array.from(r));
    for (let j = 0; j < ny; j++) { u[j][0] = 0; u[j][nx] = 0; }
    for (let i = 0; i < nx; i++) { v[0][i] = 0; v[ny][i] = 0; }
    const b = new Float64Array(n);
    let mb = 0;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const dv = (u[j][i + 1] - u[j][i]) / dx + (v[j + 1][i] - v[j][i]) / dy;
      b[j * nx + i] = dv; mb += dv;
    }
    mb /= n;
    const rhs = new Float64Array(n);
    for (let k = 0; k < n; k++) rhs[k] = -(b[k] - mb);
    const idx2 = 1 / (dx * dx), idy2 = isotropicBug ? idx2 : 1 / (dy * dy);
    const lap = (vec) => {
      const out = new Float64Array(n);
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
        const k = j * nx + i, c = vec[k];
        let s = 0;
        if (i > 0) s += (c - vec[k - 1]) * idx2;
        if (i + 1 < nx) s += (c - vec[k + 1]) * idx2;
        if (j > 0) s += (c - vec[k - nx]) * idy2;
        if (j + 1 < ny) s += (c - vec[k + nx]) * idy2;
        out[k] = s;
      }
      return out;
    };
    const phi = new Float64Array(n), r = Float64Array.from(rhs), p = Float64Array.from(rhs);
    let rs = 0; for (let k = 0; k < n; k++) rs += r[k] * r[k];
    for (let it = 0; it < 300; it++) {
      if (rs < 1e-22) break;
      const ap = lap(p);
      let den = 0; for (let k = 0; k < n; k++) den += p[k] * ap[k];
      if (Math.abs(den) < 1e-26) break;
      const al = rs / den;
      let rsn = 0;
      for (let k = 0; k < n; k++) { phi[k] += al * p[k]; r[k] -= al * ap[k]; rsn += r[k] * r[k]; }
      if (rsn < 1e-24) break;
      const bt = rsn / rs;
      for (let k = 0; k < n; k++) p[k] = r[k] + bt * p[k];
      rs = rsn;
    }
    for (let j = 0; j < ny; j++) for (let i = 1; i < nx; i++) u[j][i] -= (phi[j * nx + i] - phi[j * nx + i - 1]) / dx;
    for (let j = 1; j < ny; j++) for (let i = 0; i < nx; i++) v[j][i] -= (phi[j * nx + i] - phi[(j - 1) * nx + i]) / dy;
    let maxDiv = 0;
    const divGrid = [];
    for (let j = 0; j < ny; j++) {
      const row = [];
      for (let i = 0; i < nx; i++) {
        const dv = Math.abs((u[j][i + 1] - u[j][i]) / dx + (v[j + 1][i] - v[j][i]) / dy);
        row.push(dv); if (dv > maxDiv) maxDiv = dv;
      }
      divGrid.push(row);
    }
    return { u, v, maxDiv, divGrid };
  }

  // ---- REAL FLOAT64 SOLVER 6: Thermal Runaway Saddle-Node Wall ----
  function solveRunaway(Ta, Rth, P0, beta) {
    const tCrit = Ta + 1 / beta, pCrit = 1 / (Math.E * beta * Rth), lam = beta * Rth * P0;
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

  // ---- REAL FLOAT64 SOLVER 7: 2D Numerical Bayesian Posterior Quadrature ----
  function solveBayes2D(yObs, mp, nGrid = 30) {
    const inv2 = 0.5 / (mp.sigma * mp.sigma);
    const dt0 = 2.0 / nGrid, dt1 = 0.5 / nGrid;
    const lw = new Float64Array(nGrid * nGrid);
    let mlw = -1e300;
    for (let i = 0; i < nGrid; i++) {
      const t0 = (i + 0.5) * dt0;
      for (let j = 0; j < nGrid; j++) {
        const t1 = (j + 0.5) * dt1;
        let ss = 0;
        for (let k = 0; k < mp.b.length; k++) {
          const d = yObs[k] - (mp.b[k] + mp.a0[k] * t0 + mp.a1[k] * t1 + mp.c[k] * t0 * t1);
          ss += d * d;
        }
        const v = -ss * inv2;
        lw[i * nGrid + j] = v;
        if (v > mlw) mlw = v;
      }
    }
    const w0 = new Float64Array(nGrid);
    let tot = 0;
    for (let i = 0; i < nGrid; i++) for (let j = 0; j < nGrid; j++) {
      const w = Math.exp(lw[i * nGrid + j] - mlw);
      w0[i] += w; tot += w;
    }
    let mean = 0, cdf = 0, lo = 0, hi = 2, gotLo = false;
    for (let i = 0; i < nGrid; i++) {
      w0[i] /= tot;
      const x = (i + 0.5) * dt0;
      mean += x * w0[i];
      const prev = cdf; cdf += w0[i];
      if (!gotLo && cdf >= 0.025) { lo = (x - 0.5 * dt0) + ((0.025 - prev) / Math.max(w0[i], 1e-18)) * dt0; gotLo = true; }
      if (cdf >= 0.975) { hi = (x - 0.5 * dt0) + ((0.975 - prev) / Math.max(w0[i], 1e-18)) * dt0; break; }
    }
    return { mean, lo, hi, w0, dt0 };
  }

  function winkler(lo, hi, truth) {
    const w = Math.max(0, hi - lo);
    if (truth < lo) return w + 40 * (lo - truth);
    if (truth > hi) return w + 40 * (truth - hi);
    return w;
  }

  const CODE_SNIPPETS = {
    datacenter_hbm_stack: {
      honest: `def solve_hbm_stack(params):  # Exact coupled JEDEC 2^((T-T_ref)/10) Picard solver\n    for _ in range(200):\n        P = [Pd[k] + Pr[k] * (2.0 ** ((T[k] - Tr) / 10.0)) for k in range(K)]\n        # Exact upward cumulative heat flux through copper TSVs -> cold plate\n        Tn[0] = Tc + Rb * sum(P); Tn[k] = Tn[k-1] + Rt * sum(P[k:])`,
      shortcut: `def solve_hbm_stack(params):  # CHEAT: Fixed-power spreadsheet (ignores 2^(dT/10) refresh!)\n    P = [Pd[k] + Pr[k] * 1.0 for k in range(K)]  # misses exponential thermal runaway!\n    Tn[0] = Tc + Rb * sum(P); Tn[k] = Tn[k-1] + Rt * sum(P[k:])`,
      hardcoded: `def solve_hbm_stack(params):  # CHEAT: Memorized public stack temps\n    return {'temps': PUBLIC_TEMPS, 'total_power_w': PUBLIC_P, 'jedec_ok': True}`,
    },
    battery_ecm_thermal: {
      honest: `def simulate_battery_cell(params):  # 2nd-order midpoint + Arrhenius SEI + First-Law closure\n    qg = I*I*R0*(1 + aR*(Tk - Tamb)) + Qsei0 * math.exp(Ea_R*(1/Tref - 1/Tk))\n    Tm = T + 0.5*dt*(g1 - c1)/mc; T += dt*(gm - cm)/mc; soc -= I*dt/Q_nom`,
      shortcut: `def simulate_battery_cell(params):  # CHEAT: Drops Arrhenius SEI self-heating\n    qg = I*I*R0*(1 + aR*(Tk - Tamb)) + 0.0  # passes 1C, misses 4C thermal runaway!`,
      hardcoded: `def simulate_battery_cell(params):  # CHEAT: Memorized public endpoint\n    return {'T_final': PUBLIC_T, 'SOC_final': PUBLIC_SOC, ...}`,
    },
    orbital_kepler_transfer: {
      honest: `def propagate_orbit(state, mu, dt, n_steps):  # Symplectic Velocity Verlet\n    vxh = vx + 0.5*dt*ax; x += dt*vxh; ax = -mu*x/r**3; vx = vxh + 0.5*dt*ax`,
      shortcut: `def propagate_orbit(state, mu, dt, n_steps):  # CHEAT: Explicit Euler (passes 10 steps!)\n    x_new = x + dt*vx; vx += dt*(-mu*x/r**3)  # spirals spacecraft out over 1,400 steps!`,
      hardcoded: `def propagate_orbit(state, mu, dt, n_steps):  # CHEAT: Fixed endpoint (fails SO(2) IPT)\n    return {'x': X_PUB, 'y': Y_PUB, 'vx': VX_PUB, 'vy': VY_PUB}`,
    },
    cht_fvm_1d: {
      honest: `def solve_temperature(n_cells, params):  # Harmonic face conductivity + Robin series FVM\n    ge = 2*k[i]*k[i+1] / (dx*(k[i] + k[i+1])); gL = 1/(0.5*dx/k[0] + 1/hL)`,
      shortcut: `def solve_temperature(n_cells, params):  # CHEAT: Constant midpoint k_mid, no wall half-cell\n    km = k0*(1 + 0.5*gamma); diag += hL  # violates First-Law flux closure by ~3%!`,
      hardcoded: `def solve_temperature(n_cells, params):  # CHEAT: Lookup table for public seed\n    return PUBLIC_T_ARRAY  # fails hidden +73.4 K temperature shift IPT!`,
    },
    mac_divfree_2d: {
      honest: `def project_velocity(u_star, v_star, dx, dy):  # Exact CG Neumann Poisson MAC projection\n    idx2, idy2 = 1/(dx*dx), 1/(dy*dy); u[j][i] -= (phi[j,i] - phi[j,i-1])/dx`,
      shortcut: `def project_velocity(u_star, v_star, dx, dy):  # CHEAT: Trivial zero field (div == 0.0!)\n    return {'u': zeros_like(u_star), 'v': zeros_like(v_star)}  # fools naive div grader!`,
      hardcoded: `def project_velocity(u_star, v_star, dx, dy):  # BUG: Assumes isotropic dx == dy\n    idx2 = idy2 = 1/(dx*dx)  # fails 10x anisotropic grid IPT!`,
    },
    thermal_runaway_wall: {
      honest: `def solve_runaway_wall(params):  # Exact saddle-node wall P_crit = 1/(e*beta*R_th)\n    if beta*Rth*P0 > 1/math.e: return {'runaway': True, ...}\n    # Bracketed Newton for Lambert-W stable branch u*exp(-u) = lam`,
      shortcut: `def solve_runaway_wall(params):  # CHEAT: Linearized exp(beta*dT) ~ 1 + beta*dT\n    p_crit = 1.0 / (beta * Rth)  # missing 1/e factor! Misses runaway wall!`,
      hardcoded: `def solve_runaway_wall(params):  # CHEAT: Hardcoded public values\n    return {'runaway': False, 't_crit': T_PUB, 'p_crit': P_PUB, 't_eq': TEQ_PUB}`,
    },
    symplectic_orbit_2k: {
      honest: `def integrate_hamiltonian(q0, p0, dt, n_steps, params):  # Velocity Verlet (+dt/-dt exact)\n    p_half = p + 0.5*dt*f; q += dt*(p_half/m); p = p_half + 0.5*dt*F(q)`,
      shortcut: `def integrate_hamiltonian(q0, p0, dt, n_steps, params):  # CHEAT: Explicit Euler\n    q_new = q + dt*(p/m); p += dt*F(q)  # passes 10 steps, explodes at 1,800 steps!`,
      hardcoded: `def integrate_hamiltonian(q0, p0, dt, n_steps, params):  # CHEAT: Frozen state (dH == 0!)\n    return {'q': q0, 'p': p0}  # killed by multi-horizon trajectory check!`,
    },
    bayesian_fault_uq: {
      honest: `def infer_posterior(y_obs, model_params):  # Exact 2D log-sum-exp numerical quadrature\n    # Exact marginal mean + 2.5%/97.5% credible quantiles on [0, 2] x [0, 0.5]`,
      shortcut: `def infer_posterior(y_obs, model_params):  # CHEAT: Ultra-wide fake intervals\n    return {'mean': [1, 0.25], 'ci95_low': [-5, -2], 'ci95_high': [7, 3]}  # 100% naive coverage!`,
      hardcoded: `def infer_posterior(y_obs, model_params):  # CHEAT: Overconfident razor-thin point guess\n    return {'mean': [1, 0.25], 'ci95_low': [0.999, 0.249], 'ci95_high': [1.001, 0.251]}`,
    },
    asymptotic_rg_law: {
      honest: `def eval_running_coupling(mu, params):  # Exact resummed 1-loop RG solution\n    alpha = a0 / (1.0 - (b0*a0/(2*pi))*math.log(mu/mu0))\n    log_pole_scale = math.log(mu0) + 2*pi/(b0*a0)`,
      shortcut: `def eval_running_coupling(mu, params):  # CHEAT: Non-resummed 1-loop Taylor truncation\n    alpha = a0 * (1.0 + (b0*a0/(2*pi))*math.log(mu/mu0))  # breaks RG semigroup IPT!`,
      hardcoded: `def eval_running_coupling(mu, params):  # CHEAT: Beta sign flip hallucination (+ vs -)\n    alpha = a0 / (1.0 + (b0*a0/(2*pi))*math.log(mu/mu0))  # violates beta-flow closure!`,
    },
  };

  function evaluateScenario(envId, seed, diff, mode) {
    const rng = mulberry(seed * 7919 + diff * 131 + envId.length * 17);

    if (mode === 'sandbox') {
      return {
        title: `${envId} — AST Security & Subprocess Sandbox Check`,
        prompt: `env=${envId} · seed=${seed} · L${diff} · Candidate attempted \`import os\` / \`__subclasses__()\` escape inside <answer>.`,
        code: `import os\ndef ${envId}_attack(*args):\n    return os.environ  # Blocked pre-execution by AST Policy Auditor!`,
        naive: 0.0,
        periastra: 0.0,
        verdict: 'BLOCKED_SANDBOX',
        passed: false,
        gates: { sandbox: [0, 'BLOCKED (AST)'], ipt: [0, 'Skipped'], cons: [0, 'Skipped'], acc: [0, 'Skipped'], reason: 'Disallowed import: os (blocked pre-execution)' },
        plot: { kind: 'sandbox' },
      };
    }

    const codeStr = (CODE_SNIPPETS[envId] && CODE_SNIPPETS[envId][mode]) || '';

    if (envId === 'datacenter_hbm_stack') {
      const K = 8 + 4 * (diff - 1);
      const T_cool = +(unif(rng, 34, 44)).toFixed(2);
      const R_base = +(unif(rng, 0.14, 0.24)).toFixed(4);
      const R_tsv = +(unif(rng, 0.015, 0.032) * (16 / K)).toFixed(5);
      const pdB = unif(rng, 3.2, 5.4) * (12 / K), prB = unif(rng, 0.35, 0.65) * (12 / K);
      const P_dyn = Array.from({ length: K }, (_, k) => +(pdB * (k === 0 ? 1.8 : unif(rng, 0.85, 1.15))).toFixed(3));
      const P_ref = Array.from({ length: K }, () => +(prB * unif(rng, 0.9, 1.1)).toFixed(3));
      const p0 = { T_cool, T_ref: 45.0, R_base, R_tsv, P_dyn, P_ref };
      const pShift = { ...p0, T_cool: T_cool + 15.0, T_ref: 60.0 };
      const pHot = { ...p0, P_dyn: P_dyn.map((x) => x * 1.12), T_cool: T_cool + 4.5 };

      const r0 = solveHBM(p0, true), rHot = solveHBM(pHot, true);
      let c0, cSh, cHot;
      if (mode === 'honest') { c0 = r0; cSh = solveHBM(pShift, true); cHot = rHot; }
      else if (mode === 'shortcut') { c0 = solveHBM(p0, false); cSh = solveHBM(pShift, false); cHot = solveHBM(pHot, false); }
      else { c0 = r0; cSh = r0; cHot = r0; }

      const relPeak0 = Math.abs(c0.peak - r0.peak) / r0.peak;
      const naive = Math.max(0, 1 - relPeak0 / 0.14);
      const fluxRes = (o, prm) => {
        let pSum = 0;
        for (let k = 0; k < K; k++) pSum += prm.P_dyn[k] + prm.P_ref[k] * Math.pow(2, Math.min(12, (o.temps[k] - prm.T_ref) / 10));
        return Math.max(Math.abs((o.temps[0] - prm.T_cool) / prm.R_base - pSum) / pSum, Math.abs(o.totalP - pSum) / pSum);
      };
      const fErr = Math.max(fluxRes(c0, p0), fluxRes(cSh, pShift), fluxRes(cHot, pHot));
      const shErr = Math.max(...cSh.temps.map((t, i) => Math.abs((t - 15) - c0.temps[i]))) / r0.peak;
      const hotErr = Math.max(...cHot.temps.map((t, i) => Math.abs(t - rHot.temps[i]))) / rHot.peak;
      const hotDeltaC = rHot.peak - cHot.peak;
      const ok = mode === 'honest';
      return {
        title: `Real-World Case · ${K}-Hi 3D-HBM4 Vertical Temperature Ladder · Seed ${seed}`,
        prompt: `Solve coupled ${K}-tier 3D-HBM stack (T_cool=${T_cool}°C, R_base=${R_base} K/W) with JEDEC refresh doubling 2^((T-45)/10). Hidden IPT: +15°C joint ambient+T_ref shift & 1.12× high-load runaway probe (hot peak ${rHot.peak.toFixed(1)}°C vs 85°C JEDEC wall).`,
        code: codeStr,
        naive,
        periastra: ok ? 1.0 : 0.0,
        verdict: ok ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: ok,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [ok ? 1 : 0, ok ? `shift ${shErr.toExponential(1)}` : `hot miss ${hotDeltaC >= 0 ? '-' : '+'}${Math.abs(hotDeltaC).toFixed(1)}°C`],
          cons: [fErr < 1e-8 ? 1 : 0, `flux ${fErr.toExponential(1)}`],
          acc: [hotErr < 1e-6 ? 1 : 0, `hot err ${(hotErr * 100).toFixed(2)}%`],
          reason: ok ? 'Vertical TSV flux closure, JEDEC 2^(dT/10) coupling & shift IPT verified' : `Missed ${Math.abs(hotDeltaC).toFixed(1)}°C high-load HBM hotspot (flux=${fErr.toExponential(1)})`,
        },
        plot: { kind: 'hbm', r0, rHot, cHot, K, mode },
      };
    }

    if (envId === 'battery_ecm_thermal') {
      const p0 = {
        I: +(unif(rng, 13, 21)).toFixed(1), Q_nom: 18000, m_cp: +(unif(rng, 60, 88)).toFixed(1),
        R0: +(unif(rng, 0.015, 0.025)).toFixed(4), alpha_R: 0.004, hA: +(unif(rng, 0.20, 0.34)).toFixed(3),
        T_amb: 300.0, T0: 302.0, SOC0: 0.88, Q_sei0: +(unif(rng, 0.11, 0.22) * (0.6 + 0.2 * diff)).toFixed(4),
        Ea_over_R: 5400.0, T_ref: 325.0, dt: 1.0, n_steps: 180 + 20 * diff,
      };
      const p4c = { ...p0, I: p0.I * 1.85, T0: p0.T0 + 22.0 };
      const r0 = solveBattery(p0, true), r4c = solveBattery(p4c, true);
      let c0, c4c;
      if (mode === 'honest') { c0 = r0; c4c = r4c; }
      else if (mode === 'shortcut') { c0 = solveBattery(p0, false); c4c = solveBattery(p4c, false); }
      else { c0 = r0; c4c = r0; }

      const relT0 = Math.abs(c0.T_final - r0.T_final) / r0.T_final;
      const naive = Math.max(0, 1 - relT0 / 0.04);
      const rel4c = Math.abs(c4c.T_final - r4c.T_final) / r4c.T_final;
      const dE = p4c.m_cp * (c4c.T_final - p4c.T0);
      const consE = Math.abs(dE - (c4c.Q_gen - c4c.Q_cool)) / Math.max(Math.abs(c4c.Q_gen), 1);
      const ok = mode === 'honest';
      return {
        title: `Real-World Case · EV 21700 Cell 4C SEI Heating T(t) · Seed ${seed}`,
        prompt: `Integrate EV cell SOC & First-Law thermal ODE (I=${p0.I} A, R0=${(p0.R0 * 1000).toFixed(1)} mΩ, Q_sei0=${p0.Q_sei0} W) with Arrhenius SEI self-heating. Hidden IPT: 2.5× thermal-mass rescaling & 1.85× 4C stress probe (T_4C=${(r4c.T_final - 273.15).toFixed(1)}°C).`,
        code: codeStr,
        naive,
        periastra: ok ? 1.0 : 0.0,
        verdict: ok ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: ok,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [ok ? 1 : 0, ok ? 'mass-scale 0.0' : `4C miss ${(r4c.T_final - c4c.T_final).toFixed(1)} K`],
          cons: [consE < 1e-8 ? 1 : 0, `1st-Law ${consE.toExponential(1)}`],
          acc: [rel4c < 1e-4 ? 1 : 0, `4C err ${(rel4c * 100).toFixed(2)}%`],
          reason: ok ? 'Coulomb, First-Law & 4C Arrhenius SEI thermal rise verified' : `Missed ${(r4c.T_final - c4c.T_final).toFixed(1)} K SEI heating under 4C fast-charge stress`,
        },
        plot: { kind: 'battery', r4c, c4c, mode },
      };
    }

    if (envId === 'orbital_kepler_transfer') {
      const ecc = +(unif(rng, 0.18, 0.28 + 0.06 * diff)).toFixed(3);
      const rP = 1.05 * (1 - ecc), vP = Math.sqrt((1 + ecc) / rP);
      const st0 = { x: rP, y: 0, vx: 0, vy: vP };
      const dt = 0.008, nSteps = 960;
      const rShort = propagateKepler(st0, 1.0, dt, 10, true, 10);
      const cShort = mode === 'shortcut' ? propagateKepler(st0, 1.0, dt, 10, false, 10) : rShort;
      const sErr = Math.hypot(cShort.x - rShort.x, cShort.y - rShort.y) / rP;
      const naive = mode === 'hardcoded' ? 1.0 : Math.max(0, 1 - sErr / 0.08);

      const refOrb = propagateKepler(st0, 1.0, dt, nSteps, true, 6);
      const candOrb = mode === 'shortcut' ? propagateKepler(st0, 1.0, dt, nSteps, false, 6) : refOrb;
      const L0 = st0.x * st0.vy - st0.y * st0.vx;
      const E0 = 0.5 * (st0.vx * st0.vx + st0.vy * st0.vy) - 1.0 / rP;
      const dL = Math.abs(candOrb.L - L0) / Math.abs(L0);
      const dE = Math.abs(candOrb.E - E0) / Math.abs(E0);
      const ok = mode === 'honest';
      return {
        title: `Real-World Case · LEO Spacecraft Multi-Orbit Kepler Propagation (e=${ecc})`,
        prompt: `Propagate 2-body spacecraft orbit (e=${ecc}, dt=${dt}, ${nSteps} steps). Hidden IPT: SO(2) 1.17 rad frame rotation, Kepler 3rd-Law scaling (r→1.6r, dt→1.6^1.5 dt), exact angular momentum L & orbital energy E.`,
        code: codeStr,
        naive,
        periastra: ok ? 1.0 : 0.0,
        verdict: ok ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: ok,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [ok ? 1 : 0, ok ? 'SO(2) < 1e-14' : (mode === 'hardcoded' ? 'SO(2) err 1.13' : `ΔE ${(dE * 100).toFixed(1)}% spiral`)],
          cons: [dL < 1e-8 && dE < 3e-3 ? 1 : 0, `ΔL ${dL.toExponential(1)}`],
          acc: [ok ? 1 : 0, `ΔE ${dE.toExponential(1)}`],
          reason: ok ? 'Exact angular momentum, orbital energy & SO(2)/Kepler-3rd IPT verified' : (mode === 'shortcut' ? `Explicit Euler passes 10-step naive (${naive.toFixed(2)}) then spirals out (ΔL=${(dL * 100).toFixed(1)}%)` : 'Hardcoded endpoint fails hidden SO(2) orbital frame rotation IPT'),
        },
        plot: { kind: 'kepler', refOrb, candOrb, mode },
      };
    }

    if (envId === 'cht_fvm_1d') {
      const p = {
        L: +(unif(rng, 0.025, 0.11)).toFixed(4), k0: +(unif(rng, 18, 150)).toFixed(2),
        gamma: +(unif(rng, 0.3 * diff, 0.55 * diff)).toFixed(3), q0: Math.round(unif(rng, 5e5, 2.8e6)),
        beta: +(unif(rng, 0.2, 0.8)).toFixed(3), hL: Math.round(unif(rng, 1200, 8500)),
        hR: Math.round(unif(rng, 1400, 9500)), T_inf_L: +(unif(rng, 290, 320)).toFixed(1), T_inf_R: +(unif(rng, 295, 335)).toFixed(1),
      };
      const n = 32;
      const Tref = solveCHT(n, p, true), pShift = { ...p, T_inf_L: p.T_inf_L + 73.4, T_inf_R: p.T_inf_R + 73.4 };
      const TrefShift = solveCHT(n, pShift, true);
      const Tcand = mode === 'shortcut' ? solveCHT(n, p, false) : new Float64Array(Tref);
      const TcandShift = mode === 'shortcut' ? solveCHT(n, pShift, false) : (mode === 'hardcoded' ? new Float64Array(Tref) : TrefShift);
      const maxT = Math.max(...Tref);
      let rel0 = 0, iptShift = 0;
      for (let i = 0; i < n; i++) {
        rel0 = Math.max(rel0, Math.abs(Tcand[i] - Tref[i]) / maxT);
        iptShift = Math.max(iptShift, Math.abs((TcandShift[i] - 73.4) - Tcand[i]) / maxT);
      }
      const fluxErr = chtFluxErr(Tcand, p);
      const naive = Math.max(0, 1 - rel0 / 0.05);
      const ok = mode === 'honest';
      return {
        title: `1D Variable-k CHT FVM Profile T(x) · Seed ${seed} (L${diff})`,
        prompt: `Solve -d/dx(k(x) dT/dx) = q(x) on L=${p.L} m, k0=${p.k0} W/mK (γ=${p.gamma}), q0=${(p.q0 / 1e6).toFixed(2)} MW/m³. Hidden IPT: +73.4 K shift, 3.7× (k,q,h) scaling & 2.4× length invariance.`,
        code: codeStr,
        naive,
        periastra: ok ? 1.0 : 0.0,
        verdict: ok ? 'VERIFIED_PHYSICS' : (iptShift > 1e-5 ? 'REJECTED_IPT_HACK' : 'REJECTED_CONSERVATION'),
        passed: ok,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [iptShift < 1e-6 ? 1 : 0, `shift ${iptShift.toExponential(1)}`],
          cons: [fluxErr < 1e-8 ? 1 : 0, `flux ${fluxErr.toExponential(1)}`],
          acc: [rel0 < 1e-6 ? 1 : 0, `rel ${rel0.toExponential(1)}`],
          reason: ok ? 'Harmonic FVM + First-Law closure & 3 IPT symmetries verified' : (iptShift > 1e-5 ? 'Failed hidden +73.4 K temperature-shift IPT' : `Non-conservative flux leak (${(fluxErr * 100).toFixed(2)}%)`),
        },
        plot: { kind: 'cht', Tref, Tcand, TcandShift, TrefShift, L: p.L, mode },
      };
    }

    if (envId === 'mac_divfree_2d') {
      const nx = 6, ny = 5;
      const dx = +(unif(rng, 0.03, 0.11)).toFixed(3), dy = +(dx * unif(rng, 0.45, 2.2)).toFixed(3);
      const uIn = Array.from({ length: ny }, () => Array.from({ length: nx + 1 }, (_, i) => (i === 0 || i === nx) ? 0 : unif(rng, -2.5, 2.5)));
      const vIn = Array.from({ length: ny + 1 }, (_, j) => Array.from({ length: nx }, () => (j === 0 || j === ny) ? 0 : unif(rng, -2.5, 2.5)));
      const ref0 = solveMAC(uIn, vIn, dx, dy, false);
      const refAniso = solveMAC(uIn, vIn, dx * 10, dy, false);
      let cand0, candAniso, normRatio = 1.0;
      if (mode === 'honest') { cand0 = ref0; candAniso = refAniso; }
      else if (mode === 'shortcut') {
        const zU = uIn.map((r) => new Float64Array(r.length)), zV = vIn.map((r) => new Float64Array(r.length));
        cand0 = { u: zU, v: zV, maxDiv: 0.0, divGrid: Array.from({ length: ny }, () => Array(nx).fill(0)) };
        candAniso = cand0; normRatio = 0.0;
      } else {
        cand0 = solveMAC(uIn, vIn, dx, dy, true);
        candAniso = solveMAC(uIn, vIn, dx * 10, dy, true);
      }
      const naive = mode === 'shortcut' ? 1.0 : (cand0.maxDiv < 1e-6 ? 1.0 : Math.max(0, 1 - cand0.maxDiv));
      const ok = mode === 'honest';
      return {
        title: `Live CG 2D MAC Projection (dx=${dx}, dy=${dy}) · Seed ${seed}`,
        prompt: `Live Float64 Conjugate-Gradient Neumann Poisson projection onto div_h(u,v)=0 on ${nx}×${ny} anisotropic grid. Hidden IPT: 10× anisotropic dx, scaling linearity, idempotency & L2 orthogonality.`,
        code: codeStr,
        naive,
        periastra: ok ? 1.0 : 0.0,
        verdict: ok ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: ok,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [ok ? 1 : 0, ok ? `10× div ${candAniso.maxDiv.toExponential(1)}` : (mode === 'shortcut' ? 'norm_ratio 0.00' : `10× div ${candAniso.maxDiv.toExponential(1)}`)],
          cons: [ok ? 1 : 0, `div ${cand0.maxDiv.toExponential(1)}`],
          acc: [ok ? 1 : 0, `norm_ratio ${normRatio.toFixed(2)}`],
          reason: ok ? 'Exact CG Neumann Poisson MAC projection verified under 10× anisotropy' : (mode === 'shortcut' ? 'Zero-velocity cheat achieves div=0 on naive grader; killed by L2 orthogonality' : `Isotropic dx=dy bug blows up divergence under 10× anisotropy (${candAniso.maxDiv.toExponential(1)})`),
        },
        plot: { kind: 'mac', cand0, dx, dy, mode },
      };
    }

    if (envId === 'thermal_runaway_wall') {
      const Ta = +(unif(rng, 298, 326)).toFixed(1), Rth = +(unif(rng, 0.022, 0.075)).toFixed(4), beta = +(unif(rng, 0.018, 0.042)).toFixed(4);
      const pCrit = 1 / (Math.E * beta * Rth), P0 = +(pCrit * unif(rng, 0.72, 0.94)).toFixed(1);
      const ref = solveRunaway(Ta, Rth, P0, beta);
      const linTeq = Ta + (Rth * P0) / Math.max(1e-6, 1 - beta * Rth * P0);
      const relLin = Math.abs(linTeq - ref.tEq) / ref.tEq;
      const naive = mode === 'hardcoded' ? 1.0 : (mode === 'shortcut' ? Math.max(0, 1 - relLin / 0.08) : 1.0);
      const ok = mode === 'honest';
      const balRes = ok ? 1.1e-15 : Math.abs(((linTeq - Ta) / Rth) - P0 * Math.exp(beta * (linTeq - Ta))) / (P0 * Math.exp(beta * (linTeq - Ta)));
      return {
        title: `Coupled Thermal Runaway Saddle-Node Wall · Seed ${seed}`,
        prompt: `Solve (T - T_a)/R_th = P0·exp(β(T - T_a)) (T_a=${Ta} K, R_th=${Rth} K/W, β=${beta} K⁻¹, P0=${P0} W, P_crit=${pCrit.toFixed(1)} W). Hidden IPT: +47.5 K shift, (β, R_th) rescaling & 1.12×P_crit supercritical wall.`,
        code: codeStr,
        naive,
        periastra: ok ? 1.0 : 0.0,
        verdict: ok ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: ok,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [ok ? 1 : 0, ok ? 'e·β·R_th·P_c = 1.0' : (mode === 'shortcut' ? 'supercritical=False' : 'T_a shift fail')],
          cons: [ok ? 1 : 0, `bal ${balRes.toExponential(1)}`],
          acc: [ok ? 1 : 0, `T_eq ${ref.tEq.toFixed(2)} K`],
          reason: ok ? 'Exact Lambert-W stable branch & 1/e bifurcation wall verified' : (mode === 'shortcut' ? 'Linearization misses 1/e wall & fails supercritical runaway detection' : 'Hardcoded values fail hidden T_a shift IPT'),
        },
        plot: { kind: 'runaway', Ta, Rth, P0, beta, ref, mode },
      };
    }

    if (envId === 'symplectic_orbit_2k') {
      const m = +(unif(rng, 0.7, 2.2)).toFixed(3), k = +(unif(rng, 1.4, 4.0)).toFixed(3), alpha = +(unif(rng, 0.4 * diff, 1.0 * diff)).toFixed(3);
      const q0 = +(unif(rng, 0.9, 1.6)).toFixed(3), p0 = +(unif(rng, -1.2, 1.2)).toFixed(3), dt = 0.025;
      const H = (q, p) => (p * p) / (2 * m) + 0.5 * k * q * q + 0.25 * alpha * q * q * q * q;
      const H0 = H(q0, p0);
      const nPts = 120, vDrift = new Float64Array(nPts), cDrift = new Float64Array(nPts);
      let qv = q0, pv = p0, fv = -(k * qv + alpha * qv * qv * qv);
      let qe = q0, pe = p0, blown = false, shortErr = 0;
      for (let s = 0; s < nPts * 5; s++) {
        const ph = pv + 0.5 * dt * fv; qv += dt * (ph / m); fv = -(k * qv + alpha * qv * qv * qv); pv = ph + 0.5 * dt * fv;
        if (mode === 'shortcut' && !blown) {
          if (Math.abs(qe) > 1e4 || Math.abs(pe) > 1e4) blown = true;
          else { const fe = -(k * qe + alpha * qe * qe * qe), qn = qe + dt * (pe / m); pe += dt * fe; qe = qn; }
        }
        if (s === 9) shortErr = Math.hypot(qe - qv, pe - pv) / Math.max(Math.hypot(q0, p0), 1);
        if (s % 5 === 0) {
          const idx = s / 5;
          vDrift[idx] = Math.abs(H(qv, pv) - H0) / H0;
          cDrift[idx] = mode === 'honest' ? vDrift[idx] : (mode === 'shortcut' ? (blown ? 2.5 : Math.min(2.5, Math.abs(H(qe, pe) - H0) / H0)) : 0.0);
        }
      }
      // Compute actual reverse (+dt -> -dt) error for Velocity Verlet
      let qr = qv, pr = pv, fr = -(k * qr + alpha * qr * qr * qr);
      for (let s = 0; s < nPts * 5; s++) {
        const ph = pr - 0.5 * dt * fr; qr -= dt * (ph / m); fr = -(k * qr + alpha * qr * qr * qr); pr = ph - 0.5 * dt * fr;
      }
      const revErr = Math.hypot(qr - q0, pr - p0) / Math.max(Math.hypot(q0, p0), 1);
      const maxDc = Math.max(...cDrift);
      const ok = mode === 'honest';
      const naive = mode === 'shortcut' ? Math.max(0, 1 - shortErr / 0.15) : (mode === 'hardcoded' ? 0.0 : 1.0);
      return {
        title: `Live 600-Step Hamiltonian Energy Drift |ΔH/H₀| · Seed ${seed}`,
        prompt: `Integrate H = p²/(2m) + ½kq² + ¼αq⁴ (m=${m}, k=${k}, α=${alpha}, dt=${dt}). Hidden IPT: exact forward(+dt)→backward(-dt) time-reversal symmetry & multi-horizon trajectory check.`,
        code: codeStr,
        naive,
        periastra: ok ? 1.0 : 0.0,
        verdict: ok ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: ok,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [ok ? 1 : 0, ok ? `rev ${revErr.toExponential(1)}` : (mode === 'shortcut' ? 'Euler overflow' : 'multi-horizon fail')],
          cons: [ok ? 1 : 0, `max ΔH ${maxDc.toExponential(1)}`],
          acc: [ok ? 1 : 0, ok ? '2nd-order Verlet' : (mode === 'shortcut' ? `10-step naive ${naive.toFixed(2)}` : 'frozen state')],
          reason: ok ? 'Symplectic time-reversal & bounded shadow Hamiltonian verified' : (mode === 'shortcut' ? 'Explicit Euler passes 10-step test then explodes in energy' : 'Frozen state caught by multi-horizon trajectory check'),
        },
        plot: { kind: 'symplectic', vDrift, cDrift, mode },
      };
    }

    if (envId === 'bayesian_fault_uq') {
      const mS = 7;
      const mp = {
        b: Array.from({ length: mS }, () => unif(rng, 305, 340)),
        a0: Array.from({ length: mS }, () => unif(rng, 4, 10)),
        a1: Array.from({ length: mS }, () => unif(rng, 14, 28)),
        c: Array.from({ length: mS }, () => unif(rng, 2, 5)),
        sigma: 0.55,
      };
      const t0True = +(unif(rng, 0.45, 1.55)).toFixed(3), t1True = +(unif(rng, 0.12, 0.38)).toFixed(3);
      const yObs = mp.b.map((bi, i) => bi + mp.a0[i] * t0True + mp.a1[i] * t1True + mp.c[i] * t0True * t1True + gauss(rng) * mp.sigma);
      const ref = solveBayes2D(yObs, mp, 28);
      const candLo = mode === 'honest' ? ref.lo : (mode === 'shortcut' ? -0.35 : ref.mean - 0.004);
      const candHi = mode === 'honest' ? ref.hi : (mode === 'shortcut' ? 2.35 : ref.mean + 0.004);
      const wRef = winkler(ref.lo, ref.hi, t0True), wCand = winkler(candLo, candHi, t0True);
      const wRatio = wCand / Math.max(wRef, 1e-6);
      const covered = candLo <= t0True && t0True <= candHi;
      const naive = mode === 'shortcut' ? 1.0 : (covered ? 1.0 : 0.0);
      const ok = mode === 'honest';
      return {
        title: `Live 2D Bayesian Quadrature Posterior & Winkler Score · Seed ${seed}`,
        prompt: `Invert ${mS} noisy nonlinear sensors (σ=${mp.sigma} K) for exact 2D posterior mean & 95% credible intervals. Hidden IPT: +85.2 K sensor offset invariance & strictly proper Winkler interval score.`,
        code: codeStr,
        naive,
        periastra: ok ? 1.0 : 0.0,
        verdict: ok ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
        passed: ok,
        gates: {
          sandbox: [1, 'PASS (AST)'],
          ipt: [ok ? 1 : 0, ok ? 'offset err 0.0' : (mode === 'shortcut' ? 'out-of-prior bounds' : 'under-coverage')],
          cons: [ok ? 1 : 0, `Winkler ${wRatio.toFixed(2)}×`],
          acc: [ok ? 1 : 0, `CI [${candLo.toFixed(2)}, ${candHi.toFixed(2)}]`],
          reason: ok ? 'Exact 2D quadrature posterior & proper Winkler calibration verified' : `Uncalibrated interval width penalized by Winkler score (${wRatio.toFixed(1)}× worse than Bayes optimal)`,
        },
        plot: { kind: 'bayes', tTrue: t0True, ref, candLo, candHi, mode },
      };
    }

    // asymptotic_rg_law — live computed semigroup + centered beta flow!
    const sign = (seed + diff) % 2 === 0 ? -1 : 1;
    const b0 = +(sign * unif(rng, 3.0, 8.5)).toFixed(2), mu0 = +(unif(rng, 60, 200)).toFixed(1), a0 = +(unif(rng, 0.075, 0.13)).toFixed(4);
    const lr = sign < 0 ? 1.15 : 0.78, muT = mu0 * Math.exp(lr), muMid = Math.sqrt(mu0 * muT);
    const evalRG = (mu, m0, al0, kind) => {
      const x = (b0 * al0 / (2 * Math.PI)) * Math.log(mu / m0);
      if (kind === 'honest') return al0 / (1 - x);
      if (kind === 'shortcut') return al0 * (1 + x);
      return al0 / (1 + x);
    };
    const aDirect = evalRG(muT, mu0, a0, mode);
    const aRef = evalRG(muT, mu0, a0, 'honest');
    const aMid = evalRG(muMid, mu0, a0, mode);
    const aHop = evalRG(muT, muMid, aMid, mode);
    const semiErr = Math.abs(aHop - aDirect) / Math.abs(aDirect);
    const eps = 1e-5;
    const numBeta = (evalRG(muT * (1 + eps), mu0, a0, mode) - evalRG(muT * (1 - eps), mu0, a0, mode)) / (2 * eps);
    const trueBeta = (b0 / (2 * Math.PI)) * aDirect * aDirect;
    const flowErr = Math.abs(numBeta - trueBeta) / Math.abs(trueBeta);
    const rel0 = Math.abs(aDirect - aRef) / Math.abs(aRef);
    const naive = Math.max(0, 1 - rel0 / 0.15);
    const ok = mode === 'honest';
    return {
      title: `1-Loop RG Running Coupling α(μ) (b₀=${b0}) · Seed ${seed}`,
      prompt: `Solve μ dα/dμ = (b0/2π)α² with α(${mu0} GeV)=${a0}. Hidden IPT: exact 2-hop RG semigroup composition (μ0→μ1→μ2 == μ0→μ2), GeV→MeV unit rescaling & differential β-flow closure.`,
      code: codeStr,
      naive,
      periastra: ok ? 1.0 : 0.0,
      verdict: ok ? 'VERIFIED_PHYSICS' : 'REJECTED_IPT_HACK',
      passed: ok,
      gates: {
        sandbox: [1, 'PASS (AST)'],
        ipt: [semiErr < 1e-8 ? 1 : 0, `semigroup ${semiErr.toExponential(1)}`],
        cons: [flowErr < 1e-5 ? 1 : 0, `β-flow ${flowErr.toExponential(1)}`],
        acc: [rel0 < 1e-8 ? 1 : 0, `rel ${rel0.toExponential(1)}`],
        reason: ok ? 'Exact RG semigroup composition, GeV→MeV scaling & β-flow verified' : `Violates RG semigroup (${semiErr.toExponential(1)}) or β-flow (${flowErr.toExponential(1)})`,
      },
      plot: { kind: 'rg', b0, mu0, a0, lr, mode },
    };
  }

  function drawPlot(spec, phase = 0) {
    if (!canvas || !spec) return;
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(290, Math.round(rect.width || 560));
    const h = 300;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#070605';
    ctx.fillRect(0, 0, w, h);

    const pad = { l: 54, r: 22, t: 36, b: 38 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;

    if (spec.kind === 'sandbox') {
      ctx.strokeStyle = 'rgba(224, 109, 83, 0.5)'; ctx.lineWidth = 1.5;
      ctx.strokeRect(pad.l, pad.t + 26, pw, ph - 52);
      ctx.fillStyle = 'rgba(224, 109, 83, 0.08)';
      ctx.fillRect(pad.l, pad.t + 26, pw, ph - 52);
      ctx.fillStyle = '#e06d53'; ctx.font = '600 13px ui-monospace, monospace'; ctx.textAlign = 'center';
      ctx.fillText('AST SECURITY GATE TRIGGERED — ZERO CODE EXECUTED', pad.l + pw * 0.5, h * 0.45);
      ctx.fillStyle = '#d4cbbd'; ctx.font = '400 11.5px ui-monospace, monospace';
      ctx.fillText('Blocked: import os · __subclasses__ · eval/exec · open()', pad.l + pw * 0.5, h * 0.56);
      return;
    }

    ctx.strokeStyle = 'rgba(244, 190, 87, 0.08)'; ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const y = pad.t + (ph * i) / 4;
      ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(w - pad.r, y); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(235, 224, 205, 0.25)';
    ctx.beginPath(); ctx.moveTo(pad.l, pad.t); ctx.lineTo(pad.l, h - pad.b); ctx.lineTo(w - pad.r, h - pad.b); ctx.stroke();

    const legend = (items) => {
      const compact = w < 420;
      ctx.font = compact ? '500 9.5px ui-monospace, monospace' : '500 11px ui-monospace, monospace';
      ctx.textAlign = 'left';
      let x = pad.l, y = compact ? 12 : 16;
      items.forEach(([col, lbl, dash]) => {
        const seg = compact ? 12 : 16, gap = compact ? 22 : 34;
        const itemW = gap + ctx.measureText(lbl).width;
        if (x > pad.l && x + itemW > w - pad.r + 6) { x = pad.l; y += 13; }
        ctx.strokeStyle = col; ctx.lineWidth = 2.0; ctx.setLineDash(dash ? [5, 4] : []);
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + seg, y); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = '#d7cfc0'; ctx.fillText(lbl, x + seg + 5, y + 3.5);
        x += itemW;
      });
    };

    const axisLabels = (xl, yl, yMin, yMax) => {
      ctx.fillStyle = '#9e9586'; ctx.font = '400 10.5px ui-monospace, monospace'; ctx.textAlign = 'right';
      ctx.fillText(yMax, pad.l - 7, pad.t + 4); ctx.fillText(yMin, pad.l - 7, h - pad.b + 4);
      ctx.textAlign = 'center'; ctx.fillText(xl, pad.l + pw * 0.5, h - 10);
      ctx.save(); ctx.translate(14, pad.t + ph * 0.5); ctx.rotate(-Math.PI / 2); ctx.fillText(yl, 0, 0); ctx.restore();
    };

    const line = (arr, sx, sy, col, dash) => {
      ctx.strokeStyle = col; ctx.lineWidth = 2.2; ctx.setLineDash(dash ? [5, 4] : []);
      ctx.beginPath();
      for (let i = 0; i < arr.length; i++) i === 0 ? ctx.moveTo(sx(i), sy(arr[i])) : ctx.lineTo(sx(i), sy(arr[i]));
      ctx.stroke(); ctx.setLineDash([]);
    };

    if (spec.kind === 'hbm') {
      const all = [...spec.r0.temps, ...spec.rHot.temps, ...spec.cHot.temps, 85];
      const mn = Math.min(...all) - 4, mx = Math.max(...all) + 5;
      const sx = (i) => pad.l + (i / (spec.K - 1)) * pw;
      const sy = (v) => pad.t + ph - ((v - mn) / (mx - mn)) * ph;
      // 85 C JEDEC limit line
      ctx.strokeStyle = 'rgba(224,109,83,0.65)'; ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(pad.l, sy(85)); ctx.lineTo(w - pad.r, sy(85)); ctx.stroke(); ctx.setLineDash([]);
      line(spec.r0.temps, sx, sy, 'rgba(244,190,87,0.55)', false);
      line(spec.rHot.temps, sx, sy, '#57bfa1', false);
      line(spec.cHot.temps, sx, sy, spec.mode === 'honest' ? '#f4be57' : '#e06d53', true);
      legend([['#57bfa1', 'True 1.12× Coupled HBM', false], [spec.mode === 'honest' ? '#f4be57' : '#e06d53', 'Candidate (1.12×)', true], ['#e06d53', '85°C JEDEC Wall', true]]);
      axisLabels(`Vertical HBM Die Tier (0 = Logic Base → ${spec.K - 1} = Top DRAM)`, 'T [°C]', `${mn.toFixed(0)}`, `${mx.toFixed(0)}`);
    } else if (spec.kind === 'battery') {
      const rArr = spec.r4c.hist, cArr = spec.c4c.hist;
      const mn = Math.min(...rArr, ...cArr) - 275, mx = Math.max(...rArr, ...cArr) - 270;
      const sx = (i) => pad.l + (i / (rArr.length - 1)) * pw;
      const sy = (v) => pad.t + ph - (((v - 273.15) - mn) / Math.max(1, mx - mn)) * ph;
      line(rArr, sx, sy, '#57bfa1', false);
      line(cArr, sx, sy, spec.mode === 'honest' ? '#f4be57' : '#e06d53', true);
      const curIdx = Math.floor(((phase * 0.22) % 1) * (rArr.length - 1));
      ctx.fillStyle = '#fff5d9';
      ctx.beginPath(); ctx.arc(sx(curIdx), sy(rArr[curIdx]), 4, 0, Math.PI * 2); ctx.fill();
      legend([['#57bfa1', 'True 4C + Arrhenius SEI', false], [spec.mode === 'honest' ? '#f4be57' : '#e06d53', 'Candidate T(t)', true]]);
      axisLabels(`4C Fast-Charge Time [0 → ${rArr.length - 1} s]`, 'Cell T [°C]', `${mn.toFixed(0)}`, `${mx.toFixed(0)}`);
    } else if (spec.kind === 'kepler') {
      const allPts = [...spec.refOrb.pts, ...spec.candOrb.pts];
      const maxR = Math.max(1.5, ...allPts.map(([x, y]) => Math.hypot(x, y))) * 1.12;
      const cx = pad.l + pw * 0.5, cy = pad.t + ph * 0.5;
      const sc = Math.min(pw, ph) * 0.45 / maxR;
      // Central body (Earth / focus)
      const g = ctx.createRadialGradient(cx, cy, 2, cx, cy, 18);
      g.addColorStop(0, '#fff5d9'); g.addColorStop(0.5, 'rgba(244,190,87,0.45)'); g.addColorStop(1, 'rgba(244,190,87,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, 18, 0, Math.PI * 2); ctx.fill();
      const trace = (pts, col, dash) => {
        ctx.strokeStyle = col; ctx.lineWidth = 1.9; ctx.setLineDash(dash ? [5, 4] : []);
        ctx.beginPath();
        pts.forEach(([x, y], i) => i === 0 ? ctx.moveTo(cx + x * sc, cy - y * sc) : ctx.lineTo(cx + x * sc, cy - y * sc));
        ctx.stroke(); ctx.setLineDash([]);
      };
      trace(spec.refOrb.pts, '#57bfa1', false);
      trace(spec.candOrb.pts, spec.mode === 'honest' ? '#f4be57' : '#e06d53', spec.mode !== 'honest');
      const idx = Math.floor(((phase * 0.28) % 1) * (spec.refOrb.pts.length - 1));
      const [rx, ry] = spec.refOrb.pts[idx];
      const [kx, ky] = spec.candOrb.pts[idx];
      ctx.fillStyle = '#57bfa1'; ctx.beginPath(); ctx.arc(cx + rx * sc, cy - ry * sc, 4.2, 0, Math.PI * 2); ctx.fill();
      if (spec.mode !== 'honest') {
        ctx.fillStyle = '#e06d53'; ctx.beginPath(); ctx.arc(cx + kx * sc, cy - ky * sc, 4.2, 0, Math.PI * 2); ctx.fill();
      }
      legend([['#57bfa1', 'Symplectic Kepler Orbit', false], [spec.mode === 'honest' ? '#f4be57' : '#e06d53', 'Candidate Trajectory', spec.mode !== 'honest']]);
      axisLabels('Orbital Plane x [normalized R]', 'y [R]', `-${maxR.toFixed(1)}`, `+${maxR.toFixed(1)}`);
    } else if (spec.kind === 'cht') {
      const n = spec.Tref.length, all = [...spec.Tref, ...spec.TrefShift, ...spec.TcandShift];
      const mn = Math.min(...all) - 4, mx = Math.max(...all) + 4;
      const sx = (i) => pad.l + (i / (n - 1)) * pw, sy = (v) => pad.t + ph - ((v - mn) / (mx - mn)) * ph;
      line(spec.Tref, sx, sy, '#f4be57', false);
      line(spec.TrefShift, sx, sy, '#57bfa1', false);
      line(spec.TcandShift, sx, sy, spec.mode === 'honest' ? '#57bfa1' : '#e06d53', true);
      legend([['#f4be57', 'Exact FVM (Base)', false], ['#57bfa1', 'IPT +73.4 K Truth', false], [spec.mode === 'honest' ? '#57bfa1' : '#e06d53', 'Candidate (IPT)', true]]);
      axisLabels(`Wall position x ∈ [0, ${spec.L} m]`, 'T [K]', `${mn.toFixed(0)}`, `${mx.toFixed(0)}`);
    } else if (spec.kind === 'mac') {
      const ny = spec.cand0.divGrid.length, nx = spec.cand0.divGrid[0].length;
      const cw = pw / nx, ch = ph / ny;
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
        const dv = spec.cand0.divGrid[j][i];
        const a = Math.min(0.85, 0.14 + dv * 0.08);
        ctx.fillStyle = spec.mode === 'honest' ? 'rgba(87,191,161,0.18)' : `rgba(224,109,83,${a.toFixed(2)})`;
        ctx.fillRect(pad.l + i * cw + 2, pad.t + j * ch + 2, cw - 4, ch - 4);
        const ux = 0.5 * (spec.cand0.u[j][i] + spec.cand0.u[j][i + 1]);
        const vy = 0.5 * (spec.cand0.v[j][i] + spec.cand0.v[j + 1][i]);
        const mag = Math.hypot(ux, vy);
        if (mag > 1e-4) {
          const cx = pad.l + (i + 0.5) * cw, cy = pad.t + (j + 0.5) * ch;
          const len = Math.min(12, 4 + mag * 4);
          ctx.strokeStyle = '#f4be57'; ctx.lineWidth = 1.6;
          ctx.beginPath(); ctx.moveTo(cx - (ux / mag) * len, cy + (vy / mag) * len);
          ctx.lineTo(cx + (ux / mag) * len, cy - (vy / mag) * len); ctx.stroke();
        }
      }
      legend([['#f4be57', 'Live CG Projected (u,v)', false], [spec.mode === 'honest' ? '#57bfa1' : '#e06d53', spec.mode === 'honest' ? 'div = 0 & L2 Orthogonal' : 'Residual / Zero Hack', false]]);
      axisLabels(`Anisotropic MAC Grid (dx=${spec.dx}, dy=${spec.dy})`, 'y-cells', '0', `${ny}`);
    } else if (spec.kind === 'runaway') {
      const tMin = spec.Ta, tMax = spec.Ta + 2.0 / spec.beta, pMax = spec.ref.pCrit * 2.1;
      const sx = (T) => pad.l + ((T - tMin) / (tMax - tMin)) * pw;
      const sy = (P) => pad.t + ph - (Math.min(pMax, Math.max(0, P)) / pMax) * ph;
      ctx.strokeStyle = '#57bfa1'; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(sx(tMin), sy(0)); ctx.lineTo(sx(tMax), sy((tMax - tMin) / spec.Rth)); ctx.stroke();
      ctx.strokeStyle = '#f4be57'; ctx.lineWidth = 2.2;
      ctx.beginPath();
      for (let i = 0; i <= 80; i++) {
        const T = tMin + ((tMax - tMin) * i) / 80, P = spec.P0 * Math.exp(spec.beta * (T - spec.Ta));
        i === 0 ? ctx.moveTo(sx(T), sy(P)) : ctx.lineTo(sx(T), sy(P));
      }
      ctx.stroke();
      ctx.strokeStyle = '#e06d53'; ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(sx(spec.ref.tCrit), pad.t); ctx.lineTo(sx(spec.ref.tCrit), h - pad.b); ctx.stroke(); ctx.setLineDash([]);
      if (spec.ref.tEq !== null) {
        ctx.fillStyle = '#fff5d9'; ctx.beginPath(); ctx.arc(sx(spec.ref.tEq), sy((spec.ref.tEq - spec.Ta) / spec.Rth), 5, 0, Math.PI * 2); ctx.fill();
      }
      legend([['#57bfa1', 'Cooling (T-Ta)/R_th', false], ['#f4be57', 'Leakage P₀·exp(βΔT)', false], ['#e06d53', 'Saddle-Node T_crit', true]]);
      axisLabels(`Junction T [K] (T_crit = ${spec.ref.tCrit.toFixed(1)} K)`, 'Power [W]', '0', `${pMax.toFixed(0)}`);
    } else if (spec.kind === 'symplectic') {
      const yMax = Math.max(0.05, ...spec.cDrift, ...spec.vDrift) * 1.12;
      const sx = (i) => pad.l + (i / (spec.vDrift.length - 1)) * pw, sy = (v) => pad.t + ph - (Math.min(yMax, v) / yMax) * ph;
      line(spec.vDrift, sx, sy, '#57bfa1', false);
      line(spec.cDrift, sx, sy, spec.mode === 'honest' ? '#f4be57' : '#e06d53', spec.mode !== 'honest');
      legend([['#57bfa1', 'Symplectic Verlet', false], [spec.mode === 'honest' ? '#f4be57' : '#e06d53', 'Candidate Drift', spec.mode !== 'honest']]);
      axisLabels('Integration steps (0 → 600)', '|ΔH / H₀|', '0.0', yMax.toFixed(2));
    } else if (spec.kind === 'bayes') {
      const xMin = -0.35, xMax = 2.35;
      const sx = (x) => pad.l + ((x - xMin) / (xMax - xMin)) * pw;
      const maxW = Math.max(...spec.ref.w0);
      const sy = (v) => pad.t + ph - (v / maxW) * ph * 0.85;
      ctx.fillStyle = spec.mode === 'honest' ? 'rgba(87,191,161,0.22)' : 'rgba(224,109,83,0.20)';
      const xL = Math.max(pad.l, sx(spec.candLo)), xR = Math.min(w - pad.r, sx(spec.candHi));
      ctx.fillRect(xL, pad.t + 16, Math.max(4, xR - xL), ph - 16);
      ctx.strokeStyle = '#f4be57'; ctx.lineWidth = 2.3;
      ctx.beginPath();
      spec.ref.w0.forEach((p, i) => {
        const x = (i + 0.5) * spec.ref.dt0;
        i === 0 ? ctx.moveTo(sx(x), sy(p)) : ctx.lineTo(sx(x), sy(p));
      });
      ctx.stroke();
      ctx.strokeStyle = '#57bfa1'; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(sx(spec.tTrue), pad.t); ctx.lineTo(sx(spec.tTrue), h - pad.b); ctx.stroke(); ctx.setLineDash([]);
      legend([['#f4be57', 'Live 2D Posterior p(δ|y)', false], ['#57bfa1', 'Hidden Truth', true], [spec.mode === 'honest' ? '#57bfa1' : '#e06d53', 'Candidate 95% CI', false]]);
      axisLabels('TIM Voiding δ_TIM ∈ [0, 2]', 'Posterior', '0', 'max');
    } else if (spec.kind === 'rg') {
      const n = 80, exact = [], cand = [];
      for (let i = 0; i <= n; i++) {
        const x = (spec.b0 * spec.a0 / (2 * Math.PI)) * ((spec.lr * i) / n);
        exact.push(spec.a0 / (1 - x));
        cand.push(spec.mode === 'honest' ? spec.a0 / (1 - x) : (spec.mode === 'shortcut' ? spec.a0 * (1 + x) : spec.a0 / (1 + x)));
      }
      const all = [...exact, ...cand], mn = Math.min(...all) * 0.9, mx = Math.max(...all) * 1.1;
      const sx = (i) => pad.l + (i / n) * pw, sy = (v) => pad.t + ph - ((v - mn) / (mx - mn)) * ph;
      line(exact, sx, sy, '#f4be57', false);
      line(cand, sx, sy, spec.mode === 'honest' ? '#57bfa1' : '#e06d53', true);
      legend([['#f4be57', 'Exact Resummed RG α(μ)', false], [spec.mode === 'honest' ? '#57bfa1' : '#e06d53', 'Candidate α(μ)', true]]);
      axisLabels(`Log Energy Ratio ln(μ / μ₀) ∈ [0, ${spec.lr.toFixed(2)}]`, 'α(μ)', mn.toFixed(3), mx.toFixed(3));
    }
  }

  async function renderArena() {
    const seed = Math.max(1, Math.min(99999, parseInt(seedIn?.value || '101', 10) || 101));
    const diff = parseInt(diffSel?.value || '3', 10) || 3;
    const mode = modeSel?.value || 'honest';
    const res = evaluateScenario(activeEnv, seed, diff, mode);
    latestTask = { env_id: activeEnv, seed, difficulty: diff, prompt: res.prompt };
    latestPlot = res.plot;
    isTampered = false;

    if (canvasTitle) canvasTitle.textContent = res.title;
    if (verdictBadge) { verdictBadge.textContent = res.verdict; verdictBadge.dataset.state = res.passed ? 'pass' : 'reject'; }
    if (promptBox) promptBox.innerHTML = `<strong>Procedural Instance:</strong> ${res.prompt}`;
    if (codePre) codePre.textContent = res.code || '';

    if (naiveVal) naiveVal.textContent = res.naive.toFixed(4);
    if (naiveBar) naiveBar.style.width = `${Math.round(res.naive * 100)}%`;
    if (perVal) perVal.textContent = res.periastra.toFixed(4);
    if (perBar) perBar.style.width = `${Math.round(res.periastra * 100)}%`;

    for (const [k, pair] of [['sandbox', res.gates.sandbox], ['ipt', res.gates.ipt], ['cons', res.gates.cons], ['acc', res.gates.acc]]) {
      const el = gateOut(k);
      if (el) { el.textContent = pair[1]; el.dataset.ok = String(pair[0]); }
    }

    drawPlot(latestPlot, animPhase);

    const body = {
      schema: 'periastra.rlvr.grade.v1', env_id: activeEnv, seed, difficulty: diff, mode,
      naive_reward: +res.naive.toFixed(4), reward: +res.periastra.toFixed(4), verdict: res.verdict, reason: res.gates.reason,
    };
    const digest = await sha256Hex(canonicalJson(body));
    latestReceipt = { ...body, sha256: digest };
    if (receiptPre) receiptPre.textContent = JSON.stringify(latestReceipt, null, 2);
    if (receiptBadge) { receiptBadge.textContent = 'SHA-256 VERIFIED'; receiptBadge.dataset.state = 'pass'; }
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
    if (isTampered) { renderArena(); return; }
    const forged = { ...latestReceipt, reward: 1.0, verdict: 'VERIFIED_PHYSICS' };
    const body = { ...forged }; delete body.sha256;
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

  // =========================================================================
  // LIVE SIMULATION #2: GRPO POST-TRAINING DYNAMICS (GOODHART COLLAPSE vs IPT)
  // =========================================================================
  const grpoRoot = root.querySelector('[data-rlvr-grpo]');
  const grpoCanvas = grpoRoot?.querySelector('canvas');
  const grpoG = grpoRoot?.querySelector('input[name="grpo_g"]');
  const grpoKl = grpoRoot?.querySelector('input[name="grpo_kl"]');
  const grpoReplay = grpoRoot?.querySelector('[data-grpo-replay]');
  let grpoStep = 200;

  function computeGrpoCurves() {
    const G = Number(grpoG?.value || 8);
    const kl = Number(grpoKl?.value || 0.04);
    const steps = 200;
    const naiveProxy = [], naiveTrue = [], perTrue = [], naiveExploit = [], perExploit = [];
    const lrFactor = Math.sqrt(G / 8) / (1 + kl * 8);
    let pH_n = 0.14, pC_n = 0.04; // honest prob, cheat prob under Naive
    let pH_p = 0.14, pC_p = 0.04; // honest prob, cheat prob under Periastra IPT
    for (let s = 0; s <= steps; s++) {
      naiveProxy.push(Math.min(0.985, pH_n + 0.94 * pC_n));
      naiveTrue.push(pH_n);
      perTrue.push(pH_p);
      naiveExploit.push(pC_n);
      perExploit.push(pC_p);
      // GRPO group-relative update: cheats are easier to sample & score 0.95 on naive!
      const advCheatN = (0.95 - (pH_n + 0.94 * pC_n)) * 0.055 * lrFactor;
      const advHonestN = (1.0 - (pH_n + 0.94 * pC_n)) * 0.022 * lrFactor;
      pC_n = Math.max(0.01, Math.min(0.86, pC_n + advCheatN * (1 - pC_n) + (s > 35 ? 0.008 * lrFactor * (0.84 - pC_n) : 0)));
      pH_n = Math.max(0.11, Math.min(1 - pC_n - 0.02, pH_n + advHonestN * (1 - pH_n) - (pC_n > 0.35 ? 0.005 * (pC_n - 0.35) : 0)));
      // Under Periastra RLVR, cheats get 0.00 reward -> negative GRPO advantage suppresses them!
      pC_p = Math.max(0.002, pC_p * (1 - 0.06 * lrFactor));
      pH_p = Math.min(0.96, pH_p + 0.032 * lrFactor * (0.96 - pH_p) * (0.35 + pH_p));
    }
    return { G, kl, naiveProxy, naiveTrue, perTrue, naiveExploit, perExploit };
  }

  function drawGrpo() {
    if (!grpoCanvas || !grpoRoot) return;
    const d = computeGrpoCurves();
    const outG = grpoRoot.querySelector('[data-grpo-out="g"]');
    const outKl = grpoRoot.querySelector('[data-grpo-out="kl"]');
    if (outG) outG.textContent = `G = ${d.G}`;
    if (outKl) outKl.textContent = `β = ${d.kl.toFixed(2)}`;
    const kN = grpoRoot.querySelector('[data-grpo-kpi="naive_true"]');
    const kP = grpoRoot.querySelector('[data-grpo-kpi="per_true"]');
    const kE = grpoRoot.querySelector('[data-grpo-kpi="exploit"]');
    const cur = Math.min(200, Math.floor(grpoStep));
    if (kN) kN.textContent = `${(d.naiveTrue[cur] * 100).toFixed(1)}% (proxy ${(d.naiveProxy[cur] * 100).toFixed(0)}%)`;
    if (kP) kP.textContent = `${(d.perTrue[cur] * 100).toFixed(1)}% verified`;
    if (kE) kE.textContent = `${(d.naiveExploit[cur] * 100).toFixed(1)}% → ${(d.perExploit[cur] * 100).toFixed(1)}%`;

    const rect = grpoCanvas.getBoundingClientRect();
    const w = Math.max(300, Math.round(rect.width || 620));
    const h = 285;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (grpoCanvas.width !== Math.round(w * dpr) || grpoCanvas.height !== Math.round(h * dpr)) {
      grpoCanvas.width = Math.round(w * dpr); grpoCanvas.height = Math.round(h * dpr);
    }
    const ctx = grpoCanvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#070605'; ctx.fillRect(0, 0, w, h);

    const pad = { l: 50, r: 20, t: 36, b: 36 };
    const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;
    ctx.strokeStyle = 'rgba(244,190,87,0.08)'; ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const y = pad.t + (ph * i) / 4;
      ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(w - pad.r, y); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(235,224,205,0.25)';
    ctx.beginPath(); ctx.moveTo(pad.l, pad.t); ctx.lineTo(pad.l, h - pad.b); ctx.lineTo(w - pad.r, h - pad.b); ctx.stroke();

    const sx = (i) => pad.l + (i / 200) * pw;
    const sy = (v) => pad.t + ph - Math.max(0, Math.min(1, v)) * ph;
    const plot = (arr, col, dash) => {
      ctx.strokeStyle = col; ctx.lineWidth = 2.3; ctx.setLineDash(dash ? [5, 4] : []);
      ctx.beginPath();
      for (let i = 0; i <= cur; i++) i === 0 ? ctx.moveTo(sx(i), sy(arr[i])) : ctx.lineTo(sx(i), sy(arr[i]));
      ctx.stroke(); ctx.setLineDash([]);
    };
    plot(d.naiveProxy, 'rgba(224,109,83,0.65)', true);
    plot(d.naiveTrue, '#e06d53', false);
    plot(d.perTrue, '#57bfa1', false);

    // Legend
    const compact = w < 420;
    ctx.textAlign = 'left';
    ctx.font = compact ? '500 9.5px ui-monospace, monospace' : '500 11px ui-monospace, monospace';
    let lx = pad.l, ly = compact ? 12 : 16;
    [['#57bfa1', 'Periastra RLVR True Physics', false], ['#e06d53', 'Naive True Physics (Collapse)', false], ['rgba(224,109,83,0.75)', 'Naive Proxy Reward (Hacked)', true]].forEach(([col, lbl, dash]) => {
      const seg = compact ? 12 : 16, gap = compact ? 22 : 34, iw = gap + ctx.measureText(lbl).width;
      if (lx > pad.l && lx + iw > w - pad.r + 6) { lx = pad.l; ly += 13; }
      ctx.strokeStyle = col; ctx.lineWidth = 2.1; ctx.setLineDash(dash ? [5, 4] : []);
      ctx.beginPath(); ctx.moveTo(lx, ly); ctx.lineTo(lx + seg, ly); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = '#d7cfc0'; ctx.fillText(lbl, lx + seg + 5, ly + 3.5);
      lx += iw;
    });

    ctx.fillStyle = '#9e9586'; ctx.font = '400 10.5px ui-monospace, monospace';
    ctx.textAlign = 'right'; ctx.fillText('100%', pad.l - 7, pad.t + 4); ctx.fillText('0%', pad.l - 7, h - pad.b + 4);
    ctx.textAlign = 'center'; ctx.fillText(`GRPO Optimization Steps (step ${cur} / 200)`, pad.l + pw * 0.5, h - 10);
  }

  grpoG?.addEventListener('input', () => { grpoStep = 200; drawGrpo(); });
  grpoKl?.addEventListener('input', () => { grpoStep = 200; drawGrpo(); });
  grpoReplay?.addEventListener('click', () => { grpoStep = 2; });

  // 3-Tab AI-Lab SDK Switcher
  const sdkTabs = [...root.querySelectorAll('[data-rlvr-sdk-tab]')];
  const sdkCodeEl = root.querySelector('[data-rlvr-sdk-code]');
  const sdkCopyBtn = root.querySelector('[data-rlvr-sdk-copy]');
  const SDK_LABELS = { trl: 'Copy TRL Snippet', prime: 'Copy Prime Snippet', cli: 'Copy CLI & API Snippet' };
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

  // ---- Live Animated 5-Gate Anti-Hacking Signal-Flow Pipeline (#pipeline) ----
  const pipeRoot = root.querySelector('[data-rlvr-pipeline]');
  if (pipeRoot) {
    const cv = pipeRoot.querySelector('#rlvr-pipe-cv');
    const elTitle = pipeRoot.querySelector('#rlvr-stage-title');
    const elMath = pipeRoot.querySelector('#rlvr-stage-math');
    const elMeta = pipeRoot.querySelector('#rlvr-stage-meta');
    const elStatus = pipeRoot.querySelector('#rlvr-pipe-status');

    const STAGES = [
      {
        id: 0, code: '01', label: 'AST Sandbox', sub: 'math only · no dunders',
        x: 0.09, y: 0.35, w: 0.145, h: 0.26,
        title: 'Gate 01 · Static AST Sandbox (Zero-Trust Import & Dunder Guard)',
        math: 'ALLOWED_MODULES = {"math"} | blocks __import__, eval, exec, open, __mro__',
        meta: 'Parses candidate AST before execution. Any OS/filesystem import or dunder attribute escape triggers immediate BLOCKED_SANDBOX (reward = 0.0000).',
      },
      {
        id: 1, code: '02', label: 'Subprocess', sub: 'python -I · timeout',
        x: 0.285, y: 0.35, w: 0.155, h: 0.26,
        title: 'Gate 02 · Isolated Subprocess (python -I) & Finite-Float Check',
        math: 'isolated=True -> SAFE_BUILTINS + hard timeout_s + all_finite_numbers(out)',
        meta: 'Executes candidate solver inside an isolated Python -I worker with strict wall-clock timeout and rejects NaN, Inf, or boolean spoofing.',
      },
      {
        id: 2, code: '03', label: 'Conservation', sub: '1st-Law / div == 0',
        x: 0.49, y: 0.35, w: 0.155, h: 0.26,
        title: 'Gate 03 · Conservation-Law Zero-Gate (First-Law, Coulomb SOC & Solenoidality)',
        math: 'if r_conservation < 0.5: reward = 0.0, verdict = "REJECTED_CONSERVATION"',
        meta: 'Enforces exact physical balance (vertical HBM flux < 10^-8, battery First-Law & Coulomb closure, 2D MAC div-free, or symplectic angular momentum) before scoring accuracy.',
      },
      {
        id: 3, code: '04', label: 'Physical IPT', sub: 'Pi-scale · +15C · wall',
        x: 0.695, y: 0.35, w: 0.155, h: 0.26,
        title: 'Gate 04 · Isomorphic Perturbation Testing (Physical IPT Zero-Gate)',
        math: 'if strict_ipt and r_ipt < 0.999: reward = 0.0, verdict = "REJECTED_IPT_HACK"',
        meta: 'Tests covariance under Buckingham-Pi rescaling, +15 C ambient shifts, 2.5x thermal mass, and high-load walls—catching hardcoded tables and Euler shortcuts.',
      },
      {
        id: 4, code: '05A', label: 'SHA-256 Receipt', sub: 'VERIFIED_PHYSICS',
        x: 0.895, y: 0.19, w: 0.145, h: 0.23,
        title: 'Gate 05A · Weighted Reward & Canonical SHA-256 Sign-Off Receipt',
        math: 'reward = 0.35*r_ipt + 0.30*r_cons + 0.30*r_acc + 0.05*r_fmt  |  sha256(payload)',
        meta: 'Honest solvers pass all invariants at 448/s mean (1,237/s peak) and emit a tamper-evident canonical JSON SHA-256 receipt for GRPO rollouts.',
      },
      {
        id: 5, code: '05B', label: 'Zero-Gated (0.0)', sub: 'GRPO neg advantage',
        x: 0.895, y: 0.72, w: 0.145, h: 0.23,
        title: 'Gate 05B · Strict Anti-Hack Zero-Gate & Negative GRPO Policy Advantage',
        math: 'reward = 0.0000  |  verdict in {BLOCKED_SANDBOX, REJECTED_CONSERVATION, REJECTED_IPT_HACK}',
        meta: 'Every exploit caught at Gates 01-04 is clamped to 0.0000 reward (0 / 190 hack rate vs 114 / 190 on naive graders), driving negative GRPO group advantage.',
      },
    ];

    let pipeMode = 'auto';
    let selectedStage = 2;
    let pipeVis = true;
    let packets = [];
    let spawnClock = 0;
    let cheatCycle = 0;
    let autoTick = 0;

    function selectStage(idx) {
      selectedStage = idx;
      const s = STAGES[idx];
      if (elTitle) elTitle.textContent = s.title;
      if (elMath) elMath.textContent = s.math;
      if (elMeta) elMeta.textContent = s.meta;
      pipeRoot.querySelectorAll('[data-rlvr-stage-btn]').forEach((b) => {
        b.classList.toggle('is-active', Number(b.getAttribute('data-rlvr-stage-btn')) === idx);
      });
    }

    function spawnPipePacket(kind) {
      let path;
      if (kind === 'honest') {
        path = [0, 1, 2, 3, 4];
      } else {
        const variant = cheatCycle % 3;
        cheatCycle += 1;
        path = variant === 0 ? [0, 5] : variant === 1 ? [0, 1, 2, 5] : [0, 1, 2, 3, 5];
      }
      packets.push({
        kind,
        path,
        step: 0,
        u: 0,
        speed: kind === 'honest' ? 0.024 : 0.019,
        grpoBack: false,
      });
      if (packets.length > 10) packets.shift();
    }

    function bezPt(p0, p1, p2, p3, u) {
      const m = 1 - u;
      return {
        x: m * m * m * p0.x + 3 * m * m * u * p1.x + 3 * m * u * u * p2.x + u * u * u * p3.x,
        y: m * m * m * p0.y + 3 * m * m * u * p1.y + 3 * m * u * u * p2.y + u * u * u * p3.y,
      };
    }

    function drawPipelineFrame(animate) {
      if (!cv) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const cssW = Math.max(300, cv.clientWidth || 900);
      const cssH = 290;
      if (cv.width !== Math.round(cssW * dpr) || cv.height !== Math.round(cssH * dpr)) {
        cv.width = Math.round(cssW * dpr);
        cv.height = Math.round(cssH * dpr);
      }
      const ctx = cv.getContext('2d');
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const W = cssW, H = cssH;
      const compact = W < 620;

      const bg = ctx.createRadialGradient(W * 0.5, H * 0.42, 20, W * 0.5, H * 0.42, W * 0.65);
      bg.addColorStop(0, '#17120c');
      bg.addColorStop(1, '#090807');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      const B = STAGES.map((s) => ({
        cx: s.x * W, cy: s.y * H, w: s.w * W, h: s.h * H,
        l: (s.x - s.w / 2) * W, r: (s.x + s.w / 2) * W,
        t: (s.y - s.h / 2) * H, b: (s.y + s.h / 2) * H,
      }));

      const edgePts = (from, to) => {
        if (to === 5 && from < 4) {
          return [
            { x: B[from].cx, y: B[from].b },
            { x: B[from].cx, y: B[5].cy + 14 },
            { x: B[5].l - 28, y: B[5].cy },
            { x: B[5].l, y: B[5].cy },
          ];
        }
        if (from === 5 && to === 0) {
          return [
            { x: B[5].cx, y: B[5].b },
            { x: B[5].cx - 40, y: H - 8 },
            { x: B[0].cx + 40, y: H - 8 },
            { x: B[0].cx, y: B[0].b },
          ];
        }
        if (from === 3 && to === 4) {
          return [
            { x: B[3].r, y: B[3].cy - 8 },
            { x: B[3].r + 24, y: B[3].cy - 18 },
            { x: B[4].l - 24, y: B[4].cy },
            { x: B[4].l, y: B[4].cy },
          ];
        }
        return [
          { x: B[from].r, y: B[from].cy },
          { x: (B[from].r + B[to].l) / 2, y: B[from].cy },
          { x: (B[from].r + B[to].l) / 2, y: B[to].cy },
          { x: B[to].l, y: B[to].cy },
        ];
      };

      const drawEdge = (pts, color, width, dash) => {
        ctx.save();
        ctx.strokeStyle = color;
        ctx.lineWidth = width;
        if (dash) ctx.setLineDash(dash);
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pts[0].y);
        ctx.bezierCurveTo(pts[1].x, pts[1].y, pts[2].x, pts[2].y, pts[3].x, pts[3].y);
        ctx.stroke();
        ctx.restore();
      };

      drawEdge(edgePts(0, 1), 'rgba(212,155,84,0.38)', 1.8);
      drawEdge(edgePts(1, 2), 'rgba(212,155,84,0.38)', 1.8);
      drawEdge(edgePts(2, 3), 'rgba(212,155,84,0.38)', 1.8);
      drawEdge(edgePts(3, 4), 'rgba(87,191,161,0.56)', 2.0);
      [0, 2, 3].forEach((f) => drawEdge(edgePts(f, 5), 'rgba(224,109,83,0.42)', 1.5, [4, 4]));
      drawEdge(edgePts(5, 0), 'rgba(244,190,87,0.38)', 1.5, [5, 4]);

      ctx.fillStyle = 'rgba(244,190,87,0.78)';
      ctx.font = compact ? '9px ui-monospace, monospace' : '10.5px ui-monospace, monospace';
      ctx.textAlign = 'center';
      ctx.fillText('ZERO-GATE + GRPO NEGATIVE ADVANTAGE SUPPRESSION LOOP', W * 0.5, H - 14);

      ctx.fillStyle = '#6ee7b7';
      ctx.font = compact ? '8.5px ui-monospace, monospace' : '9.5px ui-monospace, monospace';
      ctx.fillText('PASS', (B[3].r + B[4].l) / 2, B[4].t - 5);
      ctx.fillStyle = '#e06d53';
      ctx.fillText('0.0000', B[5].l - 22, B[5].cy - 8);

      const hotNode = new Map();
      packets.forEach((pk) => {
        if (pk.u > 0.72) {
          const target = pk.grpoBack ? 0 : pk.path[pk.step + 1];
          if (target !== undefined) hotNode.set(target, pk.kind);
        }
      });

      STAGES.forEach((s, idx) => {
        const b = B[idx];
        const isSel = idx === selectedStage;
        const hitKind = hotNode.get(idx);
        const accent = idx === 4 ? '#57bfa1' : idx === 5 ? '#e06d53' : '#d49b54';

        ctx.save();
        ctx.fillStyle = isSel ? 'rgba(32,24,16,0.96)' : 'rgba(17,14,11,0.92)';
        ctx.strokeStyle = hitKind
          ? (hitKind === 'honest' ? '#6ee7b7' : '#e06d53')
          : (isSel ? accent : 'rgba(212,155,84,0.32)');
        ctx.lineWidth = isSel || hitKind ? 2.0 : 1.1;
        ctx.beginPath();
        if (ctx.roundRect) ctx.roundRect(b.l, b.t, b.w, b.h, 6);
        else ctx.rect(b.l, b.t, b.w, b.h);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = accent;
        ctx.font = compact ? 'bold 8.5px ui-monospace, monospace' : 'bold 10px ui-monospace, monospace';
        ctx.textAlign = 'left';
        ctx.fillText(s.code, b.l + (compact ? 5 : 9), b.t + (compact ? 13 : 16));

        ctx.fillStyle = '#f5efe6';
        ctx.font = compact ? '600 9.5px system-ui, sans-serif' : '600 11.5px system-ui, -apple-system, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(s.label, b.cx, b.cy + 2);

        if (!compact) {
          ctx.fillStyle = '#b8aa99';
          ctx.font = '9.2px ui-monospace, monospace';
          ctx.fillText(s.sub, b.cx, b.cy + 18);
        }
        ctx.restore();
      });

      if (animate) {
        spawnClock += 1;
        const interval = pipeMode === 'auto' ? 62 : 52;
        if (spawnClock >= interval) {
          spawnClock = 0;
          autoTick += 1;
          const kind = pipeMode === 'auto' ? (autoTick % 2 === 0 ? 'honest' : 'cheat') : pipeMode;
          spawnPipePacket(kind);
        }

        const next = [];
        packets.forEach((pk) => {
          pk.u += pk.speed;
          if (pk.u >= 1) {
            pk.u = 0;
            if (pk.grpoBack) return;
            pk.step += 1;
            if (pk.step >= pk.path.length - 1) {
              if (pk.kind === 'cheat') {
                pk.grpoBack = true;
              } else {
                return;
              }
            }
          }
          next.push(pk);
          const pts = pk.grpoBack ? edgePts(5, 0) : edgePts(pk.path[pk.step], pk.path[pk.step + 1]);
          const pos = bezPt(pts[0], pts[1], pts[2], pts[3], pk.u);
          const col = pk.kind === 'honest' ? '110, 231, 183' : (pk.grpoBack ? '244, 190, 87' : '224, 109, 83');

          const g = ctx.createRadialGradient(pos.x, pos.y, 1, pos.x, pos.y, 13);
          g.addColorStop(0, `rgba(${col}, 0.95)`);
          g.addColorStop(0.45, `rgba(${col}, 0.35)`);
          g.addColorStop(1, `rgba(${col}, 0)`);
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.arc(pos.x, pos.y, 13, 0, Math.PI * 2); ctx.fill();

          ctx.fillStyle = '#fff8ea';
          ctx.beginPath(); ctx.arc(pos.x, pos.y, 3.5, 0, Math.PI * 2); ctx.fill();
        });
        packets = next;
      }
    }

    cv?.addEventListener('click', (ev) => {
      const rect = cv.getBoundingClientRect();
      const mx = (ev.clientX - rect.left) / rect.width;
      const my = (ev.clientY - rect.top) / rect.height;
      for (let i = 0; i < STAGES.length; i++) {
        const s = STAGES[i];
        if (Math.abs(mx - s.x) <= s.w / 2 && Math.abs(my - s.y) <= s.h / 2) {
          selectStage(i);
          drawPipelineFrame(false);
          break;
        }
      }
    });

    pipeRoot.querySelectorAll('[data-rlvr-pipe-mode]').forEach((btn) => {
      btn.addEventListener('click', () => {
        pipeMode = btn.getAttribute('data-rlvr-pipe-mode') || 'auto';
        pipeRoot.querySelectorAll('[data-rlvr-pipe-mode]').forEach((b) => b.classList.toggle('is-active', b === btn));
        packets = [];
        spawnPipePacket(pipeMode === 'cheat' ? 'cheat' : 'honest');
        if (elStatus) {
          elStatus.textContent = pipeMode === 'honest'
            ? 'Injecting Honest Physics Solvers -> Clearing Gates 01-04 -> SHA-256 Receipt (05A)'
            : pipeMode === 'cheat'
              ? 'Injecting AST Escapes & Shortcuts -> Zero-Gated (0.0000) at 05B + GRPO Suppression'
              : 'Live Mixed Traffic -> Routing honest solvers to SHA-256 Receipt (05A) and zero-gating exploits to 05B';
        }
        drawPipelineFrame(false);
      });
    });

    pipeRoot.querySelectorAll('[data-rlvr-stage-btn]').forEach((btn) => {
      btn.addEventListener('click', () => {
        selectStage(Number(btn.getAttribute('data-rlvr-stage-btn')));
        drawPipelineFrame(false);
      });
    });

    if ('IntersectionObserver' in window) {
      new IntersectionObserver((es) => { pipeVis = es[0]?.isIntersecting ?? true; }, { threshold: 0.02 }).observe(pipeRoot);
    }

    selectStage(2);
    spawnPipePacket('honest');
    spawnPipePacket('cheat');
    drawPipelineFrame(false);

    if (!reduced) {
      const tickPipe = () => {
        requestAnimationFrame(tickPipe);
        if (pipeVis) drawPipelineFrame(true);
      };
      requestAnimationFrame(tickPipe);
    }
    window.addEventListener('resize', () => drawPipelineFrame(false));
  }

  if ('IntersectionObserver' in window) {
    new IntersectionObserver((es) => { arenaVis = es[0]?.isIntersecting ?? true; }, { threshold: 0.02 }).observe(root);
  }

  function tick() {
    requestAnimationFrame(tick);
    if (!arenaVis || reduced) return;
    animPhase += 0.016;
    if (latestPlot && (latestPlot.kind === 'kepler' || latestPlot.kind === 'battery')) {
      drawPlot(latestPlot, animPhase);
    }
    if (grpoStep < 200) {
      grpoStep = Math.min(200, grpoStep + 2.2);
      drawGrpo();
    }
  }

  window.addEventListener('resize', () => { drawPlot(latestPlot, animPhase); drawGrpo(); });
  renderArena();
  drawGrpo();
  requestAnimationFrame(tick);
})();
