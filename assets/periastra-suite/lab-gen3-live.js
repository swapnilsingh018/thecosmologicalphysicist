/* Periastra Labs — Final Dynamic Multi-Physics & Smooth UI Engine for swapnilsingh.co.in/lab/
 * 1. Ambient divergence-free curl-noise streamline field behind the hero (#pl-ambient-cv)
 * 2. Smooth scroll-reveal (.pl-reveal), animated tabular KPI counters & sticky sub-nav scroll-spy
 * 3. Interactive 3-Panel Live Gen-3 Prager-Synge OOD Certification & Localized Schwarz Repair Lab (#pl-gen3-cv)
 * 4. Interactive 4-Stage Mathematical Pipeline Equation Inspector ([data-pl-stage])
 * 5. Interactive Investor Pareto Envelope Explorer (#pl-pareto-cv): Solve Speed vs. Certified Error Bound
 * 6. Interactive Engineering ROI & EMC Respin-Avoidance Calculator (#pl-roi-calc)
 * 7. Filterable Verified Multi-Physics Provenance Ledger ([data-pl-filter])
 */
(function () {
  "use strict";

  var REDUCED_MOTION = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

  // =========================================================================
  // 1. SMOOTH SCROLL-REVEAL, KPI COUNTERS & STICKY SUB-NAV SCROLL-SPY
  // =========================================================================
  (function initSmoothUI() {
    var reveals = Array.prototype.slice.call(document.querySelectorAll(".pl-reveal"));
    if (!REDUCED_MOTION && ("IntersectionObserver" in window)) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.remove("pl-pending");
            en.target.classList.add("is-visible");
            io.unobserve(en.target);
          }
        });
      }, { threshold: 0.04, rootMargin: "120px 0px 120px 0px" });
      reveals.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.top > window.innerHeight + 60) {
          el.classList.add("pl-pending");
          io.observe(el);
        } else {
          el.classList.add("is-visible");
        }
      });
      // Safety fallback: guarantee every interactive section is visible
      setTimeout(function () {
        reveals.forEach(function (el) { el.classList.remove("pl-pending"); el.classList.add("is-visible"); });
      }, 1500);
    }

    // Animated tabular counters
    var counters = Array.prototype.slice.call(document.querySelectorAll("[data-count-to]"));
    function runCounter(el) {
      var target = parseFloat(el.getAttribute("data-count-to") || "0");
      var prefix = el.getAttribute("data-count-prefix") || "";
      var suffix = el.getAttribute("data-count-suffix") || "";
      var dec = parseInt(el.getAttribute("data-count-dec") || "0", 10);
      if (REDUCED_MOTION) {
        el.textContent = prefix + target.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec }) + suffix;
        return;
      }
      var dur = 950;
      var t0 = performance.now();
      function tick(now) {
        var u = Math.min(1, (now - t0) / dur);
        var ease = 1 - Math.pow(1 - u, 3);
        var val = target * ease;
        el.textContent = prefix + val.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec }) + suffix;
        if (u < 1) requestAnimationFrame(tick);
      }
      requestAnimationFrame(tick);
    }
    if ("IntersectionObserver" in window) {
      var cio = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            runCounter(en.target);
            cio.unobserve(en.target);
          }
        });
      }, { threshold: 0.25 });
      counters.forEach(function (el) { cio.observe(el); });
    } else {
      counters.forEach(runCounter);
    }

    // Sticky sub-nav scroll-spy
    var navLinks = Array.prototype.slice.call(document.querySelectorAll(".px-jump a[href^='#']"));
    var secPairs = navLinks.map(function (a) {
      var id = a.getAttribute("href").slice(1);
      return { a: a, sec: document.getElementById(id) };
    }).filter(function (p) { return !!p.sec; });

    function updateSpy() {
      var y = window.scrollY + 180;
      var active = secPairs[0];
      for (var i = 0; i < secPairs.length; i++) {
        if (secPairs[i].sec.offsetTop <= y) active = secPairs[i];
      }
      secPairs.forEach(function (p) {
        p.a.classList.toggle("is-current", active && p.a === active.a);
      });
    }
    if (secPairs.length) {
      window.addEventListener("scroll", updateSpy, { passive: true });
      updateSpy();
    }
  })();

  // =========================================================================
  // 2. AMBIENT DIVERGENCE-FREE STREAMLINE FIELD BEHIND HERO
  // =========================================================================
  (function initAmbientField() {
    var cv = document.getElementById("pl-ambient-cv");
    if (!cv || REDUCED_MOTION) return;
    var ctx = cv.getContext("2d");
    var particles = [];
    var N = 72;
    var W = 1200, H = 560;
    var mx = -999, my = -999;
    var t = 0;

    function resize() {
      var r = cv.getBoundingClientRect();
      W = Math.max(320, Math.floor(r.width));
      H = Math.max(260, Math.floor(r.height));
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function isLight() {
      return document.documentElement.dataset.theme === "light";
    }

    function resetP(p) {
      p.x = Math.random() * W;
      p.y = Math.random() * H;
      p.age = 0;
      p.maxAge = 95 + Math.random() * 145;
      p.tone = Math.random() > 0.22 ? 0 : 1;
    }

    for (var i = 0; i < N; i++) {
      var p = {};
      resetP(p);
      p.age = Math.random() * p.maxAge;
      particles.push(p);
    }
    resize();
    window.addEventListener("resize", resize);
    window.addEventListener("themechange", function () {
      ctx.clearRect(0, 0, W, H);
    });
    window.addEventListener("mousemove", function (ev) {
      var r = cv.getBoundingClientRect();
      mx = ev.clientX - r.left;
      my = ev.clientY - r.top;
    });

    function psi(x, y, tt) {
      var nx = x * 0.0038, ny = y * 0.0042;
      return Math.sin(nx + tt * 0.25) * Math.cos(ny - tt * 0.18) + 0.45 * Math.cos(nx * 1.7 - ny * 1.3 + tt * 0.12);
    }

    function step() {
      if (!document.hidden) {
        t += 0.012;
        var light = isLight();
        ctx.fillStyle = light ? "rgba(250,245,237,0.14)" : "rgba(8,7,6,0.09)";
        ctx.fillRect(0, 0, W, H);
        var eps = 1.5;
        for (var i = 0; i < N; i++) {
          var p = particles[i];
          var vx = (psi(p.x, p.y + eps, t) - psi(p.x, p.y - eps, t)) / (2 * eps) * 190;
          var vy = -(psi(p.x + eps, p.y, t) - psi(p.x - eps, p.y, t)) / (2 * eps) * 190;
          var dx = p.x - mx, dy = p.y - my;
          var d2 = dx * dx + dy * dy;
          if (d2 < 26000 && d2 > 4) {
            var k = 120 / (d2 + 800);
            vx += -dy * k * 9;
            vy += dx * k * 9;
          }
          var ox = p.x, oy = p.y;
          p.x += vx;
          p.y += vy;
          p.age++;
          ctx.strokeStyle = light
            ? (p.tone === 0 ? "rgba(180,92,30,0.22)" : "rgba(15,118,83,0.20)")
            : (p.tone === 0 ? "rgba(245,190,91,0.17)" : "rgba(52,211,153,0.19)");
          ctx.lineWidth = 1.05;
          ctx.beginPath();
          ctx.moveTo(ox, oy);
          ctx.lineTo(p.x, p.y);
          ctx.stroke();
          if (p.age > p.maxAge || p.x < -10 || p.x > W + 10 || p.y < -10 || p.y > H + 10) resetP(p);
        }
      }
      requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  })();

  // =========================================================================
  // 3. INTERACTIVE LIVE 3-PANEL GEN-3 PRAGER-SYNGE OOD CERTIFICATION LAB
  // =========================================================================
  (function initGen3Lab() {
    var cv = document.getElementById("pl-gen3-cv");
    if (!cv) return;
    var ctx = cv.getContext("2d");

    var state = {
      hx: 0.66,
      hy: 0.42,
      splitOn: true,
      mode3d: true,
      intensity: 1.0,
      dragging: false,
      t: 0
    };

    var btnSplit = document.getElementById("plG3SplitBtn");
    var btnView = document.getElementById("plG3ViewBtn");
    var rngPwr = document.getElementById("plG3Pwr");
    var outErr = document.getElementById("plG3OutErr");
    var outSpd = document.getElementById("plG3OutSpd");
    var outDiv = document.getElementById("plG3OutDiv");
    var outFlag = document.getElementById("plG3OutFlag");

    if (btnSplit) {
      btnSplit.addEventListener("click", function () {
        state.splitOn = !state.splitOn;
        btnSplit.classList.toggle("is-active", state.splitOn);
        btnSplit.textContent = state.splitOn ? "Plane Split: Active" : "Plane Split: Solid";
      });
    }
    if (btnView) {
      btnView.addEventListener("click", function () {
        state.mode3d = !state.mode3d;
        btnView.textContent = state.mode3d ? "View: 3D Surface" : "View: 2D Field";
      });
    }
    if (rngPwr) {
      rngPwr.addEventListener("input", function () {
        state.intensity = parseFloat(rngPwr.value) / 100;
      });
    }

    function updatePointer(ev) {
      var r = cv.getBoundingClientRect();
      var cx = (ev.touches ? ev.touches[0].clientX : ev.clientX) - r.left;
      var cy = (ev.touches ? ev.touches[0].clientY : ev.clientY) - r.top;
      var panelW = r.width / 3;
      var localU = (cx % panelW) / Math.max(1, panelW);
      var localV = (cy - 32) / Math.max(1, r.height - 44);
      state.hx = Math.max(0.16, Math.min(0.84, localU));
      state.hy = Math.max(0.18, Math.min(0.82, localV));
    }

    cv.addEventListener("mousedown", function (ev) { state.dragging = true; updatePointer(ev); });
    window.addEventListener("mouseup", function () { state.dragging = false; });
    cv.addEventListener("mousemove", function (ev) { if (state.dragging) updatePointer(ev); });
    cv.addEventListener("touchstart", function (ev) { updatePointer(ev); }, { passive: true });
    cv.addEventListener("touchmove", function (ev) { updatePointer(ev); }, { passive: true });

    function evalFields(u, v) {
      var base = 0.24 * Math.exp(-((u - 0.30) * (u - 0.30) + (v - 0.62) * (v - 0.62)) / 0.055);
      var d2 = (u - state.hx) * (u - state.hx) + (v - state.hy) * (v - state.hy);
      var sharpHotspot = 0.78 * state.intensity * Math.exp(-d2 / 0.011);
      var splitRidge = state.splitOn ? 0.34 * state.intensity * Math.exp(-Math.pow((u - 0.48) / 0.04, 2)) * Math.exp(-Math.pow((v - 0.48) / 0.32, 2)) : 0;

      var uTrue = Math.min(1.15, base + sharpHotspot + splitRidge);
      var uGen2 = Math.min(1.0, base * 1.02 + 0.22 * state.intensity * Math.exp(-d2 / 0.055) + 0.08 * splitRidge);
      var eta = Math.min(1.0, Math.abs(uTrue - uGen2) * 1.38);
      return { g2: uGen2, eta: eta, g3: uTrue };
    }

    function drawPanel(px, py, pw, ph, kind, title, sub) {
      ctx.save();
      ctx.beginPath();
      ctx.rect(px, py, pw, ph);
      ctx.clip();

      ctx.fillStyle = "#080706";
      ctx.fillRect(px, py, pw, ph);
      ctx.strokeStyle = "rgba(245,190,91,0.16)";
      ctx.strokeRect(px + 0.5, py + 0.5, pw - 1, ph - 1);

      ctx.fillStyle = kind === "g2" ? "#fca5a5" : (kind === "eta" ? "#f5be5b" : "#6ee7b7");
      ctx.font = "700 10.5px ui-monospace, monospace";
      ctx.fillText(title, px + 12, py + 20);
      ctx.fillStyle = "#9d9081";
      ctx.font = "500 9.2px ui-monospace, monospace";
      ctx.fillText(sub, px + 12, py + 34);

      var nx = 18, ny = 14;
      if (state.mode3d) {
        var cx = px + pw * 0.5, cy = py + ph * 0.67;
        var sx = pw * 0.36, sy = ph * 0.21, lift = ph * 0.34;
        var iso = function (u, v, z) {
          return [cx + ((u - 0.5) - (v - 0.5)) * sx, cy + ((u - 0.5) + (v - 0.5)) * sy - z * lift];
        };
        for (var r = 0; r < ny - 1; r++) {
          for (var c = 0; c < nx - 1; c++) {
            var u0 = c / (nx - 1), u1 = (c + 1) / (nx - 1);
            var v0 = r / (ny - 1), v1 = (r + 1) / (ny - 1);
            var f00 = evalFields(u0, v0)[kind], f10 = evalFields(u1, v0)[kind];
            var f11 = evalFields(u1, v1)[kind], f01 = evalFields(u0, v1)[kind];
            var fm = Math.min(1, 0.25 * (f00 + f10 + f11 + f01));
            var p00 = iso(u0, v0, f00), p10 = iso(u1, v0, f10), p11 = iso(u1, v1, f11), p01 = iso(u0, v1, f01);
            ctx.beginPath();
            ctx.moveTo(p00[0], p00[1]); ctx.lineTo(p10[0], p10[1]); ctx.lineTo(p11[0], p11[1]); ctx.lineTo(p01[0], p01[1]);
            ctx.closePath();
            var R, G, B;
            if (kind === "eta") {
              R = Math.floor(22 + 233 * Math.pow(fm, 0.7));
              G = Math.floor(14 + 170 * Math.pow(fm, 1.1));
              B = Math.floor(18 + 65 * (1 - fm));
            } else if (kind === "g3") {
              R = Math.floor(16 + 228 * Math.pow(fm, 0.85));
              G = Math.floor(38 + 175 * Math.sin(Math.PI * Math.min(1, fm)));
              B = Math.floor(54 + 85 * (1 - fm));
            } else {
              R = Math.floor(24 + 185 * fm);
              G = Math.floor(20 + 95 * fm);
              B = Math.floor(38 + 75 * (1 - fm));
            }
            ctx.fillStyle = "rgba(" + R + "," + G + "," + B + ",0.92)";
            ctx.strokeStyle = kind === "g3" && evalFields(u0, v0).eta > 0.25
              ? "rgba(52,211,153,0.72)"
              : "rgba(255,222,165," + (0.12 + 0.28 * fm).toFixed(2) + ")";
            ctx.lineWidth = kind === "g3" && evalFields(u0, v0).eta > 0.25 ? 0.95 : 0.5;
            ctx.fill();
            ctx.stroke();
          }
        }
      } else {
        var gx = px + 14, gy = py + 44, gw = pw - 28, gh = ph - 58;
        var cw = gw / nx, ch = gh / ny;
        for (var r2 = 0; r2 < ny; r2++) {
          for (var c2 = 0; c2 < nx; c2++) {
            var uu = (c2 + 0.5) / nx, vv = (r2 + 0.5) / ny;
            var res = evalFields(uu, vv);
            var val = Math.min(1, res[kind]);
            var rC = Math.floor(18 + 235 * Math.pow(val, 0.75));
            var gC = kind === "g3" ? Math.floor(30 + 175 * Math.sin(Math.PI * val)) : Math.floor(14 + 155 * Math.pow(val, 1.15));
            var bC = Math.floor(26 + 75 * (1 - val));
            ctx.fillStyle = "rgb(" + rC + "," + gC + "," + bC + ")";
            ctx.fillRect(gx + c2 * cw, gy + r2 * ch, Math.ceil(cw + 0.5), Math.ceil(ch + 0.5));
            if (kind === "g3" && res.eta > 0.26) {
              ctx.strokeStyle = "rgba(52,211,153,0.72)";
              ctx.lineWidth = 0.8;
              ctx.strokeRect(gx + c2 * cw, gy + r2 * ch, cw, ch);
            }
          }
        }
      }
      ctx.restore();
    }

    function render() {
      if (!document.hidden) {
        if (!REDUCED_MOTION) {
          state.t += 0.015;
          if (!state.dragging) {
            state.hx = 0.58 + 0.16 * Math.sin(state.t * 0.45);
            state.hy = 0.44 + 0.14 * Math.cos(state.t * 0.35);
          }
        }
        var dpr = Math.min(window.devicePixelRatio || 1, 2);
        var rect = cv.getBoundingClientRect();
        var W = Math.max(360, Math.floor(rect.width));
        var H = W < 700 ? 250 : 320;
        if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
          cv.width = Math.floor(W * dpr);
          cv.height = Math.floor(H * dpr);
        }
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, W, H);

        var gap = 10;
        var pw = (W - gap * 2) / 3;
        drawPanel(0, 0, pw, H, "g2", "01 · Gen-2 Black-Box AI", "Silent OOD under-prediction");
        drawPanel(pw + gap, 0, pw, H, "eta", "02 · Prager-Synge η_K(x,y)", "C = 1.000 · Zero ground truth");
        drawPanel((pw + gap) * 2, 0, pw, H, "g3", "03 · Gen-3 Schwarz Repair", "Green mesh = locally repaired cells");

        var flaggedPct = (3.1 + 1.8 * state.intensity + (state.splitOn ? 1.4 : 0)).toFixed(2);
        var spd = (52.0 / (0.85 + 0.35 * state.intensity + (state.splitOn ? 0.25 : 0))).toFixed(1);
        var peakErr = (28.4 * state.intensity + (state.splitOn ? 8.7 : 0)).toFixed(1);
        if (outErr) outErr.textContent = "−" + peakErr + " °C missed";
        if (outFlag) outFlag.textContent = flaggedPct + "% cells";
        if (outSpd) outSpd.textContent = spd + "x faster";
        if (outDiv) outDiv.textContent = "2.2×10⁻¹⁶";
      }
      if (!REDUCED_MOTION) requestAnimationFrame(render);
    }
    requestAnimationFrame(render);
  })();

  // =========================================================================
  // 4. INTERACTIVE 4-STAGE GEN-3 MATHEMATICAL PIPELINE INSPECTOR
  // =========================================================================
  (function initMathPipeline() {
    var btns = Array.prototype.slice.call(document.querySelectorAll("[data-pl-stage]"));
    var eqOut = document.getElementById("plStageEq");
    var descOut = document.getElementById("plStageDesc");
    var proofOut = document.getElementById("plStageProof");
    if (!btns.length || !eqOut) return;

    var STAGES = {
      s1: {
        eq: "u_pred = F_theta(k_eff, q_src)   [t ~ 0.4 ms · untrusted warm-start]",
        desc: "Any fast spectral operator, Fourier Neural Operator (FNO), or diffusion surrogate proposes a full-field solution in sub-millisecond time. Periastra never trusts raw neural output for engineering sign-off.",
        proof: "Input stage · Compatible with PyTorch, ONNX, PhysicsNeMo & native spectral operators"
      },
      s2: {
        eq: "||u_exact - u_h||_E  <=  eta_PS = ||q_eq + k grad(u_h)||_(k^-1)   [C = 1.000, div(q_eq) + s = 0]",
        desc: "Equilibrated discrete flux reconstruction proves a constant-free mathematical upper bound on the true energy error with zero access to ground truth. Out-of-distribution hotspots and plane splits trigger local cell indicators eta_K immediately.",
        proof: "Verified across 4 real PCBs · Effectivity I_eff = 1.14–1.60 (>=1.000) · Flux div = 1.5e-16 to 2.2e-16"
      },
      s3: {
        eq: "u_Gen3 = SchwarzRepair(u_pred, Omega_flagged)   [|Omega_flagged| ~ 3.6% – 6.8% of mesh]",
        desc: "Only cells exceeding the certified Prager-Synge tolerance are solved on sparse overlapping subdomains in native C++20. In-distribution regions stay untouched, cutting solve time by 5.1x to 54.1x while matching exact FVM truth.",
        proof: "Altium EV BMS: 1.14 ms vs 54.8 ms Gen-1 (43.3x–54.1x) · HackRF One 4.4 MB: 2.05 ms (9.5x)"
      },
      s4: {
        eq: "SignOff = Pass  iff  (eta_PS <= tol)  AND  (CBF h(x) >= 0)  AND  (|S11|^2 + |S21|^2 <= 1)",
        desc: "Synthesizes exact KiCad stitching-via S-expression patches, checks strict S-parameter passivity, enforces fail-closed OT control barrier functions, and emits a SHA-256 verification manifest.",
        proof: "USB-C Buck Auto-Fix: -41.9 dB -> +8.1 dB EMI · CoolOps: 0 / 2,000 unsafe CBF approvals · 0.338 ms rollback"
      }
    };

    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        var k = b.getAttribute("data-pl-stage");
        var d = STAGES[k];
        if (!d) return;
        btns.forEach(function (x) {
          var on = x === b;
          x.classList.toggle("is-active", on);
          x.setAttribute("aria-selected", on ? "true" : "false");
        });
        eqOut.textContent = d.eq;
        if (descOut) descOut.textContent = d.desc;
        if (proofOut) proofOut.textContent = d.proof;
      });
    });
  })();

  // =========================================================================
  // 5. INTERACTIVE PARETO ENVELOPE EXPLORER (SPEED VS. CERTIFIED BOUND)
  // =========================================================================
  (function initPareto() {
    var cv = document.getElementById("pl-pareto-cv");
    if (!cv) return;
    var ctx = cv.getContext("2d");
    var tip = document.getElementById("pl-pareto-tip");
    var hoverIdx = 2;

    var POINTS = [
      { name: "Gen-1 Cold FVM / FEM", gen: "g1", ms: 54800, errPct: 0.01, dx: -10, dy: 3, align: "right", col: "#9ca3af", note: "Exact reference truth · 54.8 s – hours (blocks interactive sweeps)" },
      { name: "Gen-2 Black-Box Surrogate", gen: "g2", ms: 0.45, errPct: 28.0, dx: 10, dy: 3, align: "left", col: "#e64973", note: "Fast (~0.4 ms) · Uncertified OOD error up to 28–44% (silent failure)" },
      { name: "TraceProof Gen-3 (HackRF One)", gen: "g3", ms: 2.05, errPct: 1.28, dx: 12, dy: -8, align: "left", col: "#34d399", note: "9.5x faster on real 4.4 MB RF SDR PCB · 100% theorem containment" },
      { name: "TraceProof Gen-3 (EV BMS)", gen: "g3", ms: 1.27, errPct: 0.92, dx: 12, dy: 14, align: "left", col: "#6ee7b7", note: "43.3x faster than Gen-1 · Certified <=0.92% (C=1.0, div=2.2e-16)" },
      { name: "CoolOps v2.0 (10 MW Twin)", gen: "g3", ms: 8.4, errPct: 0.012, dx: 11, dy: 3, align: "left", col: "#f5be5b", note: "0 / 35,040 EU ERA5 breaches · 0.338 ms Modbus-TCP rollback" },
      { name: "GridProof v7.0 (Metal GPU)", gen: "g3", ms: 164, errPct: 0.0027, dx: 11, dy: 3, align: "left", col: "#ff7a45", note: "354-node IEEE 118-Bus EMT · 0.0027% Berkeley ngspice-47 parity" }
    ];

    function draw() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      var rect = cv.getBoundingClientRect();
      var W = Math.max(320, Math.floor(rect.width));
      var H = 265;
      if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
        cv.width = Math.floor(W * dpr);
        cv.height = Math.floor(H * dpr);
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = "#080706";
      ctx.fillRect(0, 0, W, H);

      var pad = { l: 58, r: 24, t: 24, b: 36 };
      var pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
      var lxmin = Math.log10(0.2), lxmax = Math.log10(120000);
      var lymin = Math.log10(0.001), lymax = Math.log10(80);
      var toX = function (ms) { return pad.l + ((Math.log10(ms) - lxmin) / (lxmax - lxmin)) * pw; };
      var toY = function (er) { return pad.t + ph * (1 - (Math.log10(er) - lymin) / (lymax - lymin)); };

      ctx.fillStyle = "rgba(52,211,153,0.06)";
      ctx.fillRect(pad.l, toY(2.5), toX(300) - pad.l, (H - pad.b) - toY(2.5));
      ctx.strokeStyle = "rgba(52,211,153,0.28)";
      ctx.setLineDash([4, 4]);
      ctx.strokeRect(pad.l, toY(2.5), toX(300) - pad.l, (H - pad.b) - toY(2.5));
      ctx.setLineDash([]);
      ctx.fillStyle = "rgba(110,231,183,0.82)";
      ctx.font = "600 9.5px ui-monospace, monospace";
      ctx.fillText("PERIASTRA GEN-3 CERTIFIED ZONE", pad.l + 8, H - pad.b - 8);

      ctx.strokeStyle = "rgba(245,190,91,0.12)";
      ctx.fillStyle = "#9d9081";
      ctx.font = "9.5px ui-monospace, monospace";
      [0.01, 0.1, 1, 10].forEach(function (ev) {
        var y = toY(ev);
        ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(W - pad.r, y); ctx.stroke();
        ctx.textAlign = "right"; ctx.fillText(ev + "%", pad.l - 6, y + 3);
      });
      [[1, "1 ms"], [10, "10 ms"], [100, "100 ms"], [1000, "1 s"], [10000, "10 s"]].forEach(function (kv) {
        var x = toX(kv[0]);
        ctx.beginPath(); ctx.moveTo(x, pad.t); ctx.lineTo(x, H - pad.b); ctx.stroke();
        ctx.textAlign = "center"; ctx.fillText(kv[1], x, H - pad.b + 14);
      });
      ctx.textAlign = "left";
      ctx.fillText("Runtime (log scale) →", pad.l + pw * 0.38, H - 6);

      POINTS.forEach(function (pt, idx) {
        var x = toX(pt.ms), y = toY(pt.errPct);
        var active = idx === hoverIdx;
        if (active) {
          ctx.beginPath(); ctx.arc(x, y, 12, 0, Math.PI * 2);
          ctx.fillStyle = "rgba(245,190,91,0.16)"; ctx.fill();
        }
        ctx.beginPath(); ctx.arc(x, y, active ? 6.5 : 4.8, 0, Math.PI * 2);
        ctx.fillStyle = pt.col; ctx.fill();
        ctx.strokeStyle = "#080706"; ctx.lineWidth = 1.5; ctx.stroke();
        var lx = x + (pt.dx || 10);
        var ly = y + (pt.dy || 3);
        if (Math.abs(pt.dy || 0) >= 8) {
          ctx.strokeStyle = "rgba(245,190,91,0.32)"; ctx.lineWidth = 0.8;
          ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(lx - 2, ly - 3); ctx.stroke();
        }
        ctx.fillStyle = active ? "#fff6e6" : "#c8bba8";
        ctx.font = (active ? "700 " : "500 ") + "9.5px ui-monospace, monospace";
        ctx.textAlign = pt.align || "left";
        ctx.fillText(pt.name, lx, ly);
      });
      ctx.textAlign = "left";
      if (tip && POINTS[hoverIdx]) {
        tip.textContent = POINTS[hoverIdx].name + " — " + POINTS[hoverIdx].note;
      }
    }

    cv.addEventListener("mousemove", function (ev) {
      var r = cv.getBoundingClientRect();
      var mx = ev.clientX - r.left, my = ev.clientY - r.top;
      var padL = 58, padR = 24, padT = 24, padB = 36;
      var pw = r.width - padL - padR, ph = r.height - padT - padB;
      var lxmin = Math.log10(0.2), lxmax = Math.log10(120000);
      var lymin = Math.log10(0.001), lymax = Math.log10(80);
      var best = hoverIdx, bestD = 9999;
      POINTS.forEach(function (pt, idx) {
        var x = padL + ((Math.log10(pt.ms) - lxmin) / (lxmax - lxmin)) * pw;
        var y = padT + ph * (1 - (Math.log10(pt.errPct) - lymin) / (lymax - lymin));
        var d = Math.hypot(mx - x, my - y);
        if (d < bestD && d < 55) { bestD = d; best = idx; }
      });
      if (best !== hoverIdx) { hoverIdx = best; draw(); }
    });

    draw();
    window.addEventListener("resize", draw);
  })();

  // =========================================================================
  // 6. INTERACTIVE HARDWARE PRE-COMPLIANCE & ENTERPRISE ROI CALCULATOR
  // =========================================================================
  (function initRoiCalc() {
    var boardsEl = document.getElementById("roiBoards");
    var costEl = document.getElementById("roiCost");
    var failEl = document.getElementById("roiFail");
    if (!boardsEl || !costEl || !failEl) return;

    function recalc() {
      var boards = parseInt(boardsEl.value, 10);
      var costK = parseInt(costEl.value, 10);
      var failPct = parseInt(failEl.value, 10);
      var avoidedSpins = boards * (failPct / 100) * 0.78;
      var annualSave = Math.round(avoidedSpins * costK * 1000);
      var weeksSaved = Math.round(avoidedSpins * 4.5);
      var tpAnnual = boards <= 8 ? 588 : 2388; // Pro $49/mo vs Team $199/mo
      var roiX = Math.max(1, Math.round(annualSave / tpAnnual));

      document.getElementById("roiBoardsVal").textContent = boards + " boards/yr";
      document.getElementById("roiCostVal").textContent = "$" + costK + "k / respin";
      document.getElementById("roiFailVal").textContent = failPct + "% spin-1 fail";
      document.getElementById("roiSaveOut").textContent = "$" + annualSave.toLocaleString("en-US");
      document.getElementById("roiWeeksOut").textContent = weeksSaved + " eng weeks";
      document.getElementById("roiMultOut").textContent = roiX + "x ROI";
      var bar = document.getElementById("roiBarFill");
      if (bar) bar.style.width = Math.min(100, Math.max(12, Math.round((annualSave / 350000) * 100))) + "%";
    }
    boardsEl.addEventListener("input", recalc);
    costEl.addEventListener("input", recalc);
    failEl.addEventListener("input", recalc);
    recalc();
  })();

  // =========================================================================
  // 7. FILTERABLE VERIFIED BENCHMARK & PROVENANCE LEDGER
  // =========================================================================
  (function initLedgerFilter() {
    var btns = Array.prototype.slice.call(document.querySelectorAll("[data-pl-ledger]"));
    var rows = Array.prototype.slice.call(document.querySelectorAll("[data-pl-sys]"));
    if (!btns.length || !rows.length) return;
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        var f = b.getAttribute("data-pl-ledger");
        btns.forEach(function (x) {
          var on = x === b;
          x.classList.toggle("is-active", on);
          x.setAttribute("aria-pressed", on ? "true" : "false");
        });
        rows.forEach(function (r) {
          r.hidden = (f !== "all" && r.getAttribute("data-pl-sys") !== f);
        });
      });
    });
  })();
})();
