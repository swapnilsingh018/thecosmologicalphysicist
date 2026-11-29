/* Project brief: assembles the form into an email draft or the clipboard. Nothing is sent from this page. */
(() => {
  'use strict';
  const form = document.querySelector('[data-brief]');
  if (!form) return;
  const status = form.querySelector('[data-brief-status]');
  const to = form.dataset.to;
  let via = 'gmail';
  form.querySelectorAll('button[type="submit"]').forEach(b => b.addEventListener('click', () => { via = b.dataset.via; }));

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const f = new FormData(form);
    const name = (f.get('name') || '').trim(), type = (f.get('type') || '').trim(), timeline = (f.get('timeline') || '').trim();
    const email = (f.get('email') || '').trim(), summary = (f.get('summary') || '').trim(), nda = (f.get('nda') || '').trim();
    const missing = [!name && 'your name or company', !type && 'a project area', !email && 'your email', !summary && 'a brief summary'].filter(Boolean);
    if (missing.length) { status.textContent = `Please add ${missing.join(', ')}.`; return; }
    if (!form.querySelector('[name="email"]').checkValidity()) { status.textContent = 'Please check your email address.'; return; }
    const subject = `Project brief: ${type} (${name})`;
    const body = `From: ${name}\nProject area: ${type}\nTimeline: ${timeline || 'Not stated'}\nNDA required: ${nda || 'Not stated'}\nReply to: ${email}\n\n${summary}\n`;
    if (via === 'copy') {
      try { await navigator.clipboard.writeText(`To: ${to}\nSubject: ${subject}\n\n${body}`); status.textContent = `Brief copied. Paste it into an email to ${to}.`; }
      catch { status.textContent = `Copying is blocked in this browser. Please write to ${to}.`; }
      return;
    }
    const q = `su=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    const url = via === 'gmail'
      ? `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(to)}&${q}`
      : `mailto:${to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    if (via === 'gmail') window.open(url, '_blank', 'noopener'); else location.href = url;
    status.textContent = 'Your draft is ready. Send it from your email account to complete the request.';
  });
})();
