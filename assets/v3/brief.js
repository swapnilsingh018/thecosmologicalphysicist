/* Project brief: assembles the form into an email draft (Gmail, Outlook, mailto),
   clipboard copy, or optional form endpoint if configured in data-endpoint. */
(() => {
  'use strict';
  const form = document.querySelector('[data-brief]');
  if (!form) return;
  const status = form.querySelector('[data-brief-status]');
  const to = form.dataset.to;
  const endpoint = (form.dataset.endpoint || '').trim();
  let via = 'gmail', clickedBtn = null;
  form.querySelectorAll('button[type="submit"]').forEach(b => b.addEventListener('click', () => { via = b.dataset.via; clickedBtn = b; }));

  const PRESETS = {
    'traceproof-pro': {
      label: 'TraceProof Pro License ($49/mo)',
      type: 'Solver, Mesh & Multiphysics Verification (1–2 wks)',
      stack: 'Periastra TraceProof v2.1 (Local C++20/Metal), KiCad 8/9/10 / Altium IPC-2581, ngspice-47',
      budget: 'TraceProof Pro ($49/mo)',
      timeline: 'Immediate (within 2 weeks)',
      nda: 'Not needed (100% local offline software)',
      summary:
        'Ordering Periastra TraceProof v2.1 Pro License ($49/month).\n\n' +
        '1. Target workstation OS (macOS Apple Silicon / Linux x86_64):\n' +
        '2. Primary EDA tool (KiCad 8/9/10, Altium IPC-2581, or OrCAD):\n' +
        '3. Typical board layer count & target EMC standard (FCC Class B / EN 55032 / EN 55025):\n' +
        '4. Billing email for Stripe checkout link / invoice:'
    },
    'traceproof-board': {
      label: 'TraceProof Single-Board Pre-Compliance Pass ($79)',
      type: 'Solver, Mesh & Multiphysics Verification (1–2 wks)',
      stack: 'Periastra TraceProof v2.1, KiCad / Altium IPC-2581, ngspice-47',
      budget: 'Single-Board Pass ($79)',
      timeline: 'Immediate (within 2 weeks)',
      nda: 'Yes — before sharing technical files',
      summary:
        'Ordering a Periastra TraceProof Single-Board Pre-Compliance Pass ($79 one-time).\n\n' +
        '1. Board format (.kicad_pcb or IPC-2581 XML) & layer count:\n' +
        '2. Target EMC standard (FCC Part 15 Class B / EN 55032 / EN 55025) & rail currents:\n' +
        '3. Target tape-out / EMC chamber date:\n' +
        '4. Billing email for Stripe link / invoice:'
    },
    'traceproof-team': {
      label: 'TraceProof Team Hardware CI/CD ($199/mo)',
      type: 'Solver, Mesh & Multiphysics Verification (1–2 wks)',
      stack: 'Periastra TraceProof v2.1 CLI, GitHub Actions / GitLab CI, KiCad / Altium IPC-2581',
      budget: 'Team CI/CD ($199/mo)',
      timeline: 'Immediate (within 2 weeks)',
      nda: 'Yes — before sharing technical files',
      summary:
        'Deploying Periastra TraceProof Team Hardware CI/CD ($199/month, up to 5 seats).\n\n' +
        '1. Engineering team size & CI platform (GitHub Actions / GitLab CI / local runner):\n' +
        '2. Primary EDA tools & typical board complexity (layers, SerDes/DDR/power rails):\n' +
        '3. Required EMC/PDN sign-off gates:\n' +
        '4. Billing contact for Stripe subscription / EU VAT invoice:'
    },
    'traceproof-sprint': {
      label: 'Pre-Compliance EMC & PDN Rescue Sprint (€1,800 Fixed Fee)',
      type: 'Solver, Mesh & Multiphysics Verification (1–2 wks)',
      stack: 'Periastra TraceProof v2.1, Berkeley ngspice-47, 2D/3D Field Solvers, KiCad / Altium',
      budget: '€1,800 Fixed-Fee Rescue Sprint (5 business days)',
      timeline: 'Immediate (within 2 weeks)',
      nda: 'Yes — before sharing technical files',
      summary:
        'Booking a 5-Day Pre-Compliance EMC, PDN & Signal-Integrity Rescue Sprint (€1,800 fixed fee).\n\n' +
        '1. Product category (robotics, UAV, EV BMS, industrial IoT, medical, aerospace):\n' +
        '2. Board format (.kicad_pcb or Altium IPC-2581) & layer count:\n' +
        '3. Known risk areas (EMC chamber deadline, switching regulators, split grounds, high-speed SerDes/DDR):\n' +
        '4. Desired NDA & kickoff date:'
    },
    coolops: {
      label: 'CoolOps Stage 3 Lab Rig / Read-Only Shadow Site',
      type: 'Physics-Constrained Surrogate & Digital Twin (3–6 wks)',
      stack: 'Periastra CoolOps (Read-Only Shadow), Modbus-TCP / Redfish, OpenFOAM CHT',
      budget: 'To scope on call',
      timeline: 'Immediate (within 2 weeks)',
      nda: 'Yes — before sharing technical files',
      summary:
        'Scoping a Periastra CoolOps Stage 3 Hardware Validation or Read-Only Shadow Telemetry Partnership.\n\n' +
        '1. Facility or lab rig type (e.g., cold-plate test loop, HPC cluster, colocation DLC hall):\n' +
        '2. Available read-only telemetry channels (supply/return temps, flow, ΔP, GPU power/Tj):\n' +
        '3. Target Stage 3/4 goal (GPU leakage curve, 20-point rig validation, or 30-day read-only shadow fault alerts):\n' +
        '4. Data-sharing / NDA requirements and timeline:'
    },
    pnn: {
      label: 'Custom PNN Surrogate Sprint',
      type: 'Physics-Constrained Surrogate & Digital Twin (3–6 wks)',
      stack: 'PyTorch / JAX, OpenFOAM or C++17 FVM, Periastra PNN / Guard',
      budget: 'Surrogate / Model Build (3–6 wks)',
      timeline: '1–2 months',
      nda: 'Yes — before sharing technical files',
      summary:
        'Scoping a Custom Periastra PNN / Guard Certified Surrogate Sprint.\n\n' +
        '1. Physical domain & geometry (e.g., AI cold plate, 3D-HBM4, EV battery, HTS magnet):\n' +
        '2. Operating envelope & critical safety wall (e.g., T_max <= 90 C):\n' +
        '3. Required conservation laws & conformal error tolerance:\n' +
        '4. Existing reference solver / dataset size available:'
    },
    guard: {
      label: 'Periastra Guard Conservation Runtime',
      type: 'Physics-Constrained Surrogate & Digital Twin (3–6 wks)',
      stack: 'Periastra Guard, PyTorch / JAX hook, CLI / OpenFOAM CI sidecar',
      budget: 'Surrogate / Model Build (3–6 wks)',
      timeline: '1–2 months',
      nda: 'Yes — before sharing technical files',
      summary:
        'Scoping a Periastra Guard Conservation Runtime Integration.\n\n' +
        '1. Existing neural operator / surrogate stack and PDE invariants (div u = 0, curl, enthalpy):\n' +
        '2. Hard safety bounds / positivity walls and Mahalanobis OOD escalation thresholds:\n' +
        '3. Cryptographic SHA-256 audit receipt & latency budget requirements:\n' +
        '4. Production solver fallback & CI/CD environment:'
    },
    rlvr: {
      label: 'Frontier AI RLVR Verifier Suite',
      type: 'Scientific ML & Frontier Physics Evals',
      stack: 'Periastra RLVR, TRL GRPOTrainer / Prime verifiers.v1, Python',
      budget: 'Multi-Month Advisory / Retainer',
      timeline: 'Immediate (within 2 weeks)',
      nda: 'Yes — before sharing technical files',
      summary:
        'Scoping a Frontier AI Periastra RLVR Verifier Suite / Private Holdout.\n\n' +
        '1. Target physics or industrial engineering domains:\n' +
        '2. Training / eval stack (TRL GRPO, Prime verifiers.v1, or HTTP worker):\n' +
        '3. Reward-hacking failure modes or Physical IPT invariants required:\n' +
        '4. Target rollout throughput & delivery timeline:'
    },
    audit: {
      label: 'CFD / Thermal / FEA Freelance Audit',
      type: 'Solver, Mesh & Multiphysics Verification (1–2 wks)',
      stack: 'OpenFOAM, ANSYS Fluent/Mechanical, COMSOL, C++17',
      budget: 'Diagnostic / Verification (1–2 wks)',
      timeline: 'Immediate (within 2 weeks)',
      nda: 'Yes — before sharing technical files',
      summary:
        'Scoping a 1–2 Week CFD / Thermal / FEA Verification Audit.\n\n' +
        '1. Current solver, mesh size, and failure/divergence symptom:\n' +
        '2. Coupled physics (CHT, turbulence, multiphase, structural/fatigue):\n' +
        '3. Target verification metrics (e.g., Richardson GCI < 0.5%, residual < 1e-8):\n' +
        '4. Available CAD / case files:'
    },
    research: {
      label: 'Research Collaboration',
      type: 'Academic Research Collaboration / Seminar',
      stack: 'Python, Cobaya / emcee, SymPy, C++, OpenFOAM',
      budget: 'Academic Joint Paper / Grant',
      timeline: 'Flexible',
      nda: 'No — public / academic discussion',
      summary:
        'Proposing an Academic Research Collaboration / Seminar.\n\n' +
        '1. Research topic (cosmology, string moduli, JWST ML, or multiphysics):\n' +
        '2. Institution / research group:\n' +
        '3. Target paper, dataset, or seminar dates:'
    }
  };

  function setSelectMatch(sel, val) {
    if (!sel || !val) return false;
    const norm = val.toLowerCase();
    for (const o of sel.options) {
      if (o.text === val || o.value === val) { sel.value = o.value || o.text; return true; }
    }
    const rules = [
      [/coolops|surrogate|digital twin|scientific ml runtime|scientific machine learning|conservation-law|pnn|guard/i, 'Physics-Constrained Surrogate & Digital Twin (3–6 wks)'],
      [/rlvr|eval|benchmark/i, 'Scientific ML & Frontier Physics Evals'],
      [/simulation|cfd|thermal|structural|verification|audit|mesh/i, 'Solver, Mesh & Multiphysics Verification (1–2 wks)'],
      [/bayesian|uq|uncertainty|inference/i, 'Bayesian Inference / Uncertainty Quantification'],
      [/academic|research|seminar|collaboration/i, 'Academic Research Collaboration / Seminar'],
      [/within 2 weeks|immediate/i, 'Immediate (within 2 weeks)'],
      [/1.?3 months|1.?2 months|2.?4 weeks/i, '1–2 months']
    ];
    for (const [re, target] of rules) {
      if (re.test(norm)) {
        for (const o of sel.options) {
          if (o.text === target) { sel.value = o.text; return true; }
        }
      }
    }
    return false;
  }

  function applyPreset(key, focusSummary = true) {
    const p = PRESETS[key];
    if (!p) return;
    setSelectMatch(form.querySelector('[name="type"]'), p.type);
    const stackEl = form.querySelector('[name="stack"]');
    if (stackEl) stackEl.value = p.stack;
    setSelectMatch(form.querySelector('[name="budget"]'), p.budget);
    setSelectMatch(form.querySelector('[name="timeline"]'), p.timeline);
    setSelectMatch(form.querySelector('[name="nda"]'), p.nda);
    const sum = form.querySelector('[name="summary"]');
    if (sum) sum.value = p.summary;
    form.querySelectorAll('[data-brief-preset]').forEach(b => {
      b.setAttribute('aria-pressed', String(b.dataset.briefPreset === key));
    });
    status.textContent = `Loaded "${p.label}" template. Add your name, email, and project details below.`;
    if (focusSummary) {
      const nameEl = form.querySelector('[name="name"]');
      if (nameEl && !nameEl.value.trim()) nameEl.focus();
      else if (sum) sum.focus();
    }
  }

  form.querySelectorAll('[data-brief-preset]').forEach(btn => {
    btn.addEventListener('click', () => applyPreset(btn.dataset.briefPreset, true));
  });

  /* Optional URL query prefill (e.g. from services.html / impact.html / rlvr.html) */
  try {
    const qp = new URLSearchParams(location.search);
    if (qp.get('preset') && PRESETS[qp.get('preset')]) {
      applyPreset(qp.get('preset'), false);
    }
    if (qp.get('area')) setSelectMatch(form.querySelector('[name="type"]'), qp.get('area'));
    if (qp.get('timeline')) setSelectMatch(form.querySelector('[name="timeline"]'), qp.get('timeline'));
    if (qp.get('summary')) {
      const sum = form.querySelector('[name="summary"]');
      if (sum) sum.value = qp.get('summary');
      status.textContent = 'Sprint profile prefilled below. Add your name, email, and send.';
    }
  } catch (e) {}

  document.querySelectorAll('[data-prefill-call]').forEach(btn => {
    btn.addEventListener('click', () => {
      const sum = form.querySelector('[name="summary"]');
      setSelectMatch(form.querySelector('[name="timeline"]'), 'Immediate (within 2 weeks)');
      if (sum && !sum.value.trim()) {
        sum.value = 'Requesting a 15-minute technical scoping call.\n\nProject context:\nPreferred days/times (CET): ';
      }
      form.scrollIntoView({ behavior: 'smooth', block: 'start' });
      if (sum) sum.focus();
      status.textContent = 'Brief prefilled for a 15-minute scoping call. Add your email and pick a send option below.';
    });
  });

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const f = new FormData(form);
    const name = (f.get('name') || '').trim(), type = (f.get('type') || '').trim(), timeline = (f.get('timeline') || '').trim();
    const email = (f.get('email') || '').trim(), summary = (f.get('summary') || '').trim(), nda = (f.get('nda') || '').trim();
    const stack = (f.get('stack') || '').trim(), budget = (f.get('budget') || '').trim();
    const missing = [!name && 'your name or company', !type && 'a project track', !email && 'your work email', !summary && 'a technical summary'].filter(Boolean);
    if (missing.length) { status.textContent = `Please add ${missing.join(', ')}.`; return; }
    if (!form.querySelector('[name="email"]').checkValidity()) { status.textContent = 'Please check your email address.'; return; }

    const subject = `Project brief: ${type} (${name})`;
    const body = `From: ${name}\nTrack / Domain: ${type}\nSolver Stack: ${stack || 'Not specified'}\nBudget / Tier: ${budget || 'To scope'}\nTimeline: ${timeline || 'Not stated'}\nNDA required: ${nda || 'Not stated'}\nReply to: ${email}\n\n${summary}\n`;

    // Render immediate structured confirmation summary card
    const confirmBox = form.querySelector('[data-brief-confirm]');
    if (confirmBox) {
      confirmBox.hidden = false;
      confirmBox.innerHTML = `<strong>Brief validated &amp; assembled</strong><span>${name} · ${type}${budget ? ' · ' + budget : ''}${timeline ? ' · ' + timeline : ''}${nda ? ' · NDA: ' + nda : ''}</span>`;
    }

    if (via === 'direct' && endpoint) {
      status.textContent = 'Sending…';
      try {
        const res = await fetch(endpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ name, email, type, stack, budget, timeline, nda, summary })
        });
        if (!res.ok) throw new Error(res.status);
        status.textContent = 'Brief sent. I will reply within one working day.';
        form.reset();
        return;
      } catch {
        status.textContent = `Direct submission failed; please use Gmail, Outlook, or Copy brief to ${to}.`;
        return;
      }
    }

    if (via === 'copy') {
      try {
        await navigator.clipboard.writeText(`To: ${to}\nSubject: ${subject}\n\n${body}`);
        status.textContent = `Structured brief copied to clipboard. Paste into an email to ${to}.`;
        if (clickedBtn) {
          const orig = clickedBtn.dataset.origLabel || clickedBtn.textContent;
          clickedBtn.dataset.origLabel = orig;
          clickedBtn.textContent = 'Copied ✓';
          setTimeout(() => { clickedBtn.textContent = orig; }, 2000);
        }
      } catch { status.textContent = `Copying is blocked in this browser. Please write to ${to}.`; }
      return;
    }

    let url;
    if (via === 'gmail') {
      url = `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(to)}&su=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      window.open(url, '_blank', 'noopener');
    } else if (via === 'outlook') {
      url = `https://outlook.office.com/mail/deeplink/compose?to=${encodeURIComponent(to)}&subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      window.open(url, '_blank', 'noopener');
    } else {
      url = `mailto:${to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      location.href = url;
    }
    status.textContent = 'Confirmation summary generated and draft opened. Send from your email client to complete.';
  });
})();
