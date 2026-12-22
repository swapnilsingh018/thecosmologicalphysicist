/* Interactive Simulation-Bottleneck & ROI Calculator for /services.html.
   Computes wall-clock compression, annual compute/engineer savings, recommended
   physics-constrained architecture, and builds a prefilled /contact.html brief link. */
(() => {
  'use strict';

  const root = document.querySelector('[data-roi-calc]');
  if (root) {
    const DOMAINS = {
    thermal: {
      name: 'GPU / Datacenter Thermal & Cold Plates',
      arch: 'Coupled C++17 / OpenFOAM CHT + Conserved FVM-POD Surrogate + OOD Trust Gate',
      note: 'Enforces exact global enthalpy balance (0.057% mean residual) with sub-millisecond evaluation and 94.7% ID trust-gate certification.',
      speedup: 2400,
      area: 'Scientific machine learning'
    },
    fusion: {
      name: 'Fusion Blanket MHD & High-Heat-Flux Hardware',
      arch: 'Multigrid NS + φ-Poisson Hartmann MHD + Curl-Exact GaugeCurl-FNO',
      note: 'Preserves exact ∇·u = 0 and ∇·J = 0 algebraically via Helmholtz streamfunctions alongside thermo-elastic stress checks.',
      speedup: 1800,
      area: 'Simulation study (CFD, thermal, structural)'
    },
    cryo: {
      name: 'Cryogenic / Quantum Hardware (18–77 K)',
      arch: 'Debye–Casimir–Kapitza Cut-Wall Multigrid FVM + PC-UFNO Surrogate',
      note: 'Captures sub-35 K phonon freeze-out and discontinuous Kapitza interface jumps missed by classical Fourier CFD.',
      speedup: 509,
      area: 'Scientific machine learning'
    },
    battery: {
      name: 'EV Battery Pack & Phase-Change Cooling',
      arch: '3D Conjugate Heat Transfer + Reduced-Order Thermal Twin + Bayesian UQ',
      note: 'Maps cell hotspot limits under aggressive drive/fast-charge duty cycles with calibrated sensor fault diagnostics.',
      speedup: 950,
      area: 'Simulation study (CFD, thermal, structural)'
    },
    aero: {
      name: 'Aerodynamics, Aeroacoustics & Turbomachinery',
      arch: 'Verified RANS/LES Mesh-Independence Pipeline + Spectral Surrogate',
      note: 'Ships with 3-grid Richardson GCI bounds and Ffowcs Williams–Hawkings acoustic trade-off envelopes.',
      speedup: 620,
      area: 'Simulation study (CFD, thermal, structural)'
    }
  };

  const domSel = root.querySelector('[data-roi-domain]');
  const slHrs = root.querySelector('[data-roi-hrs]');
  const slRuns = root.querySelector('[data-roi-runs]');
  const slRate = root.querySelector('[data-roi-rate]');
  const slLic = root.querySelector('[data-roi-lic]');

  const outHrs = root.querySelector('[data-roi-val="hrs"]');
  const outRuns = root.querySelector('[data-roi-val="runs"]');
  const outRate = root.querySelector('[data-roi-val="rate"]');
  const outLic = root.querySelector('[data-roi-val="lic"]');

  const kpiSave = root.querySelector('[data-roi-out="save"]');
  const kpiTime = root.querySelector('[data-roi-out="time"]');
  const kpiSpeed = root.querySelector('[data-roi-out="speed"]');
  const kpiTrain = root.querySelector('[data-roi-out="train"]');
  const archTitle = root.querySelector('[data-roi-arch-title]');
  const archNote = root.querySelector('[data-roi-arch-note]');
  const briefLink = root.querySelector('[data-roi-brief]');

  function recalc() {
    const d = DOMAINS[domSel?.value || 'thermal'] || DOMAINS.thermal;
    const hrs = parseFloat(slHrs?.value || '4');
    const runs = parseInt(slRuns?.value || '250', 10);
    const rate = parseFloat(slRate?.value || '110');
    const lic = parseFloat(slLic?.value || '45000');

    if (outHrs) outHrs.textContent = `${hrs.toFixed(1)} hrs / run`;
    if (outRuns) outRuns.textContent = `${runs.toLocaleString('en-GB')} runs / yr`;
    if (outRate) outRate.textContent = `€${rate.toFixed(0)} / hr`;
    if (outLic) outLic.textContent = `€${(lic / 1000).toFixed(0)}k / yr`;

    const legacyHrs = hrs * runs;
    // Physics-constrained surrogates need ~80–140 verified FVM training runs vs 1,500+ for black-box ML
    const trainRuns = Math.min(160, Math.max(85, Math.round(90 + runs * 0.08)));
    const engReclaimed = Math.round(legacyHrs * 0.72);
    const computeSaved = Math.round(legacyHrs * rate * 0.65 + lic * 0.8);
    const sweepWeeks = (legacyHrs / 40).toFixed(1);
    const surrogateSecs = Math.max(1, Math.round((runs * 0.015)));

    if (kpiSave) kpiSave.textContent = `€${computeSaved.toLocaleString('en-GB')} / yr`;
    if (kpiTime) kpiTime.textContent = `${sweepWeeks} wks → ${surrogateSecs} s`;
    if (kpiSpeed) kpiSpeed.textContent = `~${d.speedup.toLocaleString('en-GB')}× faster`;
    if (kpiTrain) kpiTrain.textContent = `${trainRuns} FVM runs`;
    if (archTitle) archTitle.textContent = d.arch;
    if (archNote) archNote.textContent = `${d.note} (~${engReclaimed.toLocaleString('en-GB')} engineering/HPC hours reclaimed annually vs. manual queues).`;

    if (briefLink) {
      const summary = [
        `Domain: ${d.name}`,
        `Current bottleneck: ${hrs.toFixed(1)} hrs/run across ~${runs} annual design evaluations (HPC/eng cost €${rate}/hr, license overhead €${lic.toLocaleString('en-GB')}/yr).`,
        `Estimated impact: ${sweepWeeks} wks -> ${surrogateSecs} s sweep compression, ~€${computeSaved.toLocaleString('en-GB')}/yr compute & license savings.`,
        `Target architecture: ${d.arch}.`
      ].join('\n');
      const qp = new URLSearchParams({
        area: d.area,
        timeline: '2–4 weeks',
        summary
      });
      const contactBase = window.location.protocol === 'file:' ? 'contact.html' : '/contact';
      briefLink.href = `${contactBase}?${qp.toString()}#inquire`;
    }
  }

  [domSel, slHrs, slRuns, slRate, slLic].forEach(el => {
    el?.addEventListener('input', recalc);
    el?.addEventListener('change', recalc);
  });
  recalc();
  }

  /* Interactive Buyer Architecture Decision Matrix filter on services.html */
  const archFilter = document.querySelector('[data-arch-filter]');
  const archMatrix = document.querySelector('[data-arch-matrix]');
  if (archFilter && archMatrix) {
    const statusEl = document.querySelector('[data-arch-status]');
    const rows = Array.from(archMatrix.querySelectorAll('tbody tr'));
    const btns = Array.from(archFilter.querySelectorAll('[data-arch-cat]'));
    const labels = {
      all: 'production tracks & sprint scopes',
      thermal: 'datacenter & thermal tracks',
      sciml: 'SciML & conservation tracks',
      rlvr: 'AI post-training RLVR track',
      audit: 'CFD / FEA & Bayesian audit track'
    };
    btns.forEach(btn => {
      btn.addEventListener('click', () => {
        const cat = btn.dataset.archCat || 'all';
        btns.forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
        let shown = 0;
        rows.forEach(row => {
          const cats = (row.dataset.cats || '').split(/\s+/);
          const match = cat === 'all' || cats.includes(cat);
          row.hidden = !match;
          if (match) shown += 1;
        });
        if (statusEl) {
          statusEl.textContent = `Showing ${shown} of ${rows.length} ${labels[cat] || 'tracks'}`;
        }
      });
    });
  }
})();
