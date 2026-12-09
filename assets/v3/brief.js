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

  /* Optional URL query prefill (e.g. from sprints.html / ai-cooling-cfd.html) */
  try {
    const qp = new URLSearchParams(location.search);
    if (qp.get('area')) {
      const sel = form.querySelector('[name="type"]');
      if (sel) [...sel.options].forEach(o => { if (o.text === qp.get('area')) sel.value = o.text; });
    }
    if (qp.get('timeline')) {
      const tl = form.querySelector('[name="timeline"]');
      if (tl) [...tl.options].forEach(o => { if (o.text === qp.get('timeline')) tl.value = o.text; });
    }
    if (qp.get('summary')) {
      const sum = form.querySelector('[name="summary"]');
      if (sum && !sum.value.trim()) sum.value = qp.get('summary');
      status.textContent = 'Sprint profile prefilled below. Add your name, email, and send.';
    }
  } catch (e) {}

  document.querySelectorAll('[data-prefill-call]').forEach(btn => {
    btn.addEventListener('click', () => {
      const sum = form.querySelector('[name="summary"]');
      const tl = form.querySelector('[name="timeline"]');
      if (tl && !tl.value) tl.value = 'Within 2 weeks';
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
