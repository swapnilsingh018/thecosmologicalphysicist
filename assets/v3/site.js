/* Shared behaviour: header state, mobile menu, live unique-visitor count. */
(() => {
  'use strict';

  /* Motion: gentle reveal on scroll and count-up numbers. Off for reduced motion. */
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const SEL = '.section-head, .page-head .wrap > *, .service-grid > li, .work-card, .refs > .ref, .honours > li, .three-col > li, .theme, .metrics > div, .process > li, .where > li, .service-block, .project-row, .motion, .fig-panel, .results > div, .steps > li, .about-grid > *, .contact-grid > *, .orgs, .cta-band h2, .cta-band p, .cta-band .actions, .vault-list > li';
  if (!reduce && 'IntersectionObserver' in window) {
    document.documentElement.classList.add('motion-ready');
    const items = [...document.querySelectorAll(SEL)].filter(n => !n.closest('.hero'));
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (!en.isIntersecting) return;
      const n = en.target, sib = [...n.parentElement.children].filter(c => c.matches(SEL));
      n.style.setProperty('--d', Math.min(sib.indexOf(n), 6) * 70 + 'ms');
      n.classList.add('in'); io.unobserve(n);
    }), { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(n => { n.classList.add('reveal'); io.observe(n); });

    const counters = document.querySelectorAll('.metrics dd:not([data-live]), .results dd, .card-metric');
    const cio = new IntersectionObserver(entries => entries.forEach(en => {
      if (!en.isIntersecting) return;
      const node = en.target.firstChild; cio.unobserve(en.target);
      if (!node || node.nodeType !== 3) return;
      const m = node.textContent.match(/^(\D*?)(\d[\d,]*\.?\d*)(.*)$/s);
      if (!m) return;
      const [, pre, num, post] = m, target = parseFloat(num.replace(/,/g, '')), dec = (num.split('.')[1] || '').length, comma = num.includes(',');
      const t0 = performance.now(), dur = 900;
      const tick = now => {
        const k = Math.min(1, (now - t0) / dur), v = target * (1 - Math.pow(1 - k, 3));
        let s = v.toFixed(dec); if (comma) s = Number(s).toLocaleString('en-GB', { minimumFractionDigits: dec, maximumFractionDigits: dec });
        node.textContent = pre + s + post;
        if (k < 1) requestAnimationFrame(tick); else node.textContent = pre + num + post;
      };
      requestAnimationFrame(tick);
    }), { threshold: 0.6 });
    counters.forEach(c => cio.observe(c));
  }

  /* GoatCounter site code, the "xxx" in https://xxx.goatcounter.com.
     While empty, nothing is loaded and the visitor line stays hidden. */
  const GOATCOUNTER = '';

  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.menu-toggle');

  if (header && header.hasAttribute('data-transparent')) {
    const solid = () => header.classList.toggle('is-solid', window.scrollY > 32);
    solid();
    window.addEventListener('scroll', solid, { passive: true });
  }

  if (header && toggle) {
    const label = toggle.querySelector('span');
    const set = open => {
      header.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      if (label) label.textContent = open ? 'Close' : 'Menu';
    };
    toggle.addEventListener('click', () => set(!header.classList.contains('is-open')));
    header.querySelectorAll('.site-nav a').forEach(a => a.addEventListener('click', () => set(false)));
    document.addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });
    window.matchMedia('(min-width: 761px)').addEventListener('change', e => { if (e.matches) set(false); });
  }

  /* Live unique-visitor count: GoatCounter is cookie-free and ad-free.
     count.js records the visit; the public counter returns the site-wide
     unique-visitor total, refreshed every minute. Never a made-up number. */
  const code = GOATCOUNTER.trim();
  if (!/^[a-z0-9-]+$/i.test(code)) return;
  const origin = `https://${code}.goatcounter.com`;
  const s = document.createElement('script');
  s.async = true;
  s.src = 'https://gc.zgo.at/count.js';
  s.dataset.goatcounter = `${origin}/count`;
  document.head.appendChild(s);

  const box = document.querySelector('[data-visitor-count]');
  const num = document.querySelector('[data-visitor-number]');
  if (!box || !num) return;
  const refresh = () => fetch(`${origin}/counter/TOTAL.json`, { credentials: 'omit', cache: 'no-store' })
    .then(r => (r.ok ? r.json() : Promise.reject(r.status)))
    .then(d => { const v = String(d.count ?? '').trim(); if (v) { num.textContent = v; box.hidden = false; } })
    .catch(() => {});
  refresh();
  setInterval(() => { if (!document.hidden) refresh(); }, 60000);
})();
