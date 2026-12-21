/* Shared behaviour: motion, header state, mobile menu, copy buttons. */
(() => {
  'use strict';

  /* Motion: gentle reveal on scroll and count-up numbers. Off for reduced motion. */
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const SEL = '.service-grid > li, .work-card, .refs > .ref, .three-col > li, .theme, .metrics > div, .process > li, .service-block, .project-row, .motion, .results > div, .steps > li, .about-grid > *, .contact-grid > *, .orgs, .cta-band h2, .cta-band p, .cta-band .actions, .skill, .qw-cube-grid, .qw-sim, .qw-frontier, .qw-wf, .qw-problem, .qw-app-card, .hiw-card, .rlvr-pipe-shell, .pnn-pipe-shell, .wf-split, .pl-portal-card, .sol-matrix-card, .rlvr-case-card, .rlvr-tier, .essay-card, .lb-track, .co-card, .pnn-card, .archive-item';
  const revealItems = [];
  let revealIo = null;
  const markRevealed = n => {
    if (!n) return;
    n.classList.add('in');
    if (revealIo) revealIo.unobserve(n);
  };
  const revealNearViewport = (targetEl = null) => {
    if (targetEl) {
      if (targetEl.classList.contains('reveal')) markRevealed(targetEl);
      targetEl.querySelectorAll('.reveal:not(.in)').forEach(markRevealed);
    }
    const vh = window.innerHeight || 900;
    revealItems.forEach(n => {
      if (n.classList.contains('in')) return;
      const r = n.getBoundingClientRect();
      if (r.top < vh * 1.15 && r.bottom > -200) markRevealed(n);
    });
  };
  window.__revealNow = revealNearViewport;
  if (!reduce && 'IntersectionObserver' in window) {
    document.documentElement.classList.add('motion-ready');
    const items = [...document.querySelectorAll(SEL)].filter(n => !n.closest('.hero') && !n.closest('.qw-hero') && !n.closest('.page-head'));
    revealItems.push(...items);
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (!en.isIntersecting) return;
      const n = en.target, kids = n.parentElement ? [...n.parentElement.children].filter(c => c.matches(SEL)) : [n];
      n.style.setProperty('--d', Math.min(Math.max(0, kids.indexOf(n)), 4) * 45 + 'ms');
      markRevealed(n);
    }), { rootMargin: '80px 0px 80px 0px', threshold: 0.01 });
    revealIo = io;
    const vh = window.innerHeight || 900;
    items.forEach(n => {
      const r = n.getBoundingClientRect();
      if (r.top < vh * 1.05) {
        n.classList.add('reveal', 'in');
      } else {
        n.classList.add('reveal');
        io.observe(n);
      }
    });
    const revealHashTarget = () => {
      const id = location.hash ? decodeURIComponent(location.hash.slice(1)) : '';
      const target = id ? document.getElementById(id) : null;
      revealNearViewport(target);
      setTimeout(() => revealNearViewport(target), 260);
      setTimeout(() => revealNearViewport(target), 650);
    };
    window.addEventListener('hashchange', revealHashTarget, { passive: true });
    document.addEventListener('click', e => {
      const a = e.target.closest('a[href^="#"]');
      if (a) {
        const id = decodeURIComponent(a.getAttribute('href').slice(1));
        const target = id ? document.getElementById(id) : null;
        if (target) revealNearViewport(target);
      }
      if (e.target.closest('button, [role="tab"], summary')) {
        requestAnimationFrame(() => revealNearViewport());
      }
    }, { passive: true });
    if (location.hash) revealHashTarget();
    window.addEventListener('resize', () => revealNearViewport(), { passive: true });
    setTimeout(() => {
      // Fail-safe sweep: ensure any reveal element at or above the current scroll position is never stuck at opacity: 0
      const vhNow = window.innerHeight || 900;
      revealItems.forEach(n => {
        if (n.classList.contains('in')) return;
        const r = n.getBoundingClientRect();
        if (r.top <= vhNow * 1.15) markRevealed(n);
      });
    }, 900);

    const counters = document.querySelectorAll('.metrics dd:not([data-live]), .results dd, .card-metric');
    const cio = new IntersectionObserver(entries => entries.forEach(en => {
      if (!en.isIntersecting) return;
      const node = en.target.firstChild; cio.unobserve(en.target);
      if (!node || node.nodeType !== 3) return;
      if (/[–:]|⁶/.test(node.textContent)) return;
      const m = node.textContent.match(/^(\D*?)(\d[\d,]*\.?\d*)(.*)$/s);
      if (!m) return;
      const [, pre, num, post] = m, target = parseFloat(num.replace(/,/g, '')), dec = (num.split('.')[1] || '').length, comma = num.includes(',');
      const t0 = performance.now(), dur = 420;
      const tick = now => {
        const k = Math.min(1, (now - t0) / dur), v = target * (1 - Math.pow(1 - k, 3));
        let s = v.toFixed(dec); if (comma) s = Number(s).toLocaleString('en-GB', { minimumFractionDigits: dec, maximumFractionDigits: dec });
        node.textContent = pre + s + post;
        if (k < 1) requestAnimationFrame(tick); else node.textContent = pre + num + post;
      };
      requestAnimationFrame(tick);
    }), { threshold: 0.15 });
    counters.forEach(c => cio.observe(c));
  }

  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.menu-toggle');
  const reactOwnsHeader = Boolean(header && header.dataset.reactManaged === 'true');

  if (header && !reactOwnsHeader && header.hasAttribute('data-transparent')) {
    const solid = () => header.classList.toggle('is-solid', window.scrollY > 32);
    solid();
    window.addEventListener('scroll', solid, { passive: true });
  }

  if (header && toggle && !reactOwnsHeader) {
    const label = toggle.querySelector('span');
    const set = open => {
      header.classList.toggle('is-open', open);
      document.body.classList.toggle('nav-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      if (label) label.textContent = open ? 'Close' : 'Menu';
    };
    toggle.addEventListener('click', () => set(!header.classList.contains('is-open')));
    header.querySelectorAll('.site-nav a').forEach(a => a.addEventListener('click', () => set(false)));
    document.addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });
    window.matchMedia('(min-width: 1081px)').addEventListener('change', e => { if (e.matches) set(false); });
  }

  /* Scroll progress hairline + reveal fallback (rAF-throttled) */
  let scrollQueued = false;
  const updateScroll = () => {
    scrollQueued = false;
    const doc = document.documentElement;
    const max = Math.max(1, doc.scrollHeight - window.innerHeight);
    doc.style.setProperty('--scroll', Math.min(1, Math.max(0, window.scrollY / max)).toFixed(4));
    revealNearViewport();
  };
  updateScroll();
  window.addEventListener('scroll', () => {
    if (!scrollQueued) { scrollQueued = true; requestAnimationFrame(updateScroll); }
  }, { passive: true });

  /* Pointer-reactive radial spotlight on interactive cards */
  if (!reduce && window.matchMedia('(pointer: fine)').matches) {
    document.querySelectorAll('.work-card a, .service-grid a, .skill, .qc-portal-card, .qc-method-card, .qc-vault-card, .sol-pkg, .sol-bridge-card, .home-margin-grid li').forEach(el => {
      el.addEventListener('pointermove', e => {
        const r = el.getBoundingClientRect();
        el.style.setProperty('--mx', ((e.clientX - r.left) / r.width * 100).toFixed(1) + '%');
        el.style.setProperty('--my', ((e.clientY - r.top) / r.height * 100).toFixed(1) + '%');
      }, { passive: true });
    });
  }

  /* Interactive live filtering on Work and Publications */
  const workBar = document.querySelector('[data-filter-work]');
  if (workBar) {
    const chips = [...workBar.querySelectorAll('[data-filter-kind]')];
    const qIn = workBar.querySelector('[data-filter-q]');
    const countEl = workBar.querySelector('[data-filter-count]');
    const sections = [...document.querySelectorAll('[data-filter-section]')];
    let activeKind = 'all';
    const applyWork = () => {
      const q = (qIn.value || '').trim().toLowerCase();
      let shown = 0, total = 0;
      sections.forEach(sec => {
        const matchKind = activeKind === 'all' || sec.dataset.filterSection === activeKind;
        let secVisible = 0;
        sec.querySelectorAll('.work-card').forEach(card => {
          total++;
          const ok = matchKind && (!q || card.textContent.toLowerCase().includes(q));
          card.hidden = !ok;
          if (ok) { shown++; secVisible++; markRevealed(card); }
        });
        sec.hidden = (secVisible === 0);
      });
      countEl.textContent = shown === total ? `${total} case studies` : `${shown} of ${total} matching`;
    };
    chips.forEach(c => c.addEventListener('click', () => {
      activeKind = c.dataset.filterKind;
      chips.forEach(b => b.setAttribute('aria-pressed', String(b === c)));
      applyWork();
    }));
    qIn.addEventListener('input', applyWork);
    applyWork();
  }

  const pubBar = document.querySelector('[data-filter-pubs]');
  if (pubBar) {
    const chips = [...pubBar.querySelectorAll('[data-pub-filter]')];
    const qIn = pubBar.querySelector('[data-filter-q]');
    const countEl = pubBar.querySelector('[data-filter-count]');
    const sections = [...document.querySelectorAll('[data-pub-section]')];
    let activePub = 'all';
    const applyPubs = () => {
      const q = (qIn.value || '').trim().toLowerCase();
      let shown = 0, total = 0;
      sections.forEach(sec => {
        const key = sec.dataset.pubSection;
        const matchSec = activePub === 'all' || activePub === 'solo' || key === activePub;
        let secVisible = 0;
        sec.querySelectorAll('.ref').forEach(item => {
          total++;
          const matchSolo = activePub !== 'solo' || item.dataset.solo === '1';
          const ok = matchSec && matchSolo && (!q || item.textContent.toLowerCase().includes(q));
          item.hidden = !ok;
          if (ok) { shown++; secVisible++; markRevealed(item); }
        });
        sec.hidden = (secVisible === 0);
      });
      countEl.textContent = shown === total ? `${total} entries` : `${shown} of ${total} matching`;
    };
    chips.forEach(c => c.addEventListener('click', () => {
      activePub = c.dataset.pubFilter;
      chips.forEach(b => b.setAttribute('aria-pressed', String(b === c)));
      applyPubs();
    }));
    qIn.addEventListener('input', applyPubs);
    applyPubs();
  }

  /* Light and dark theme: the inline script in <head> applies the saved or system choice before paint. */
  const syncIframes = theme => {
    document.querySelectorAll('.lab-frame iframe, iframe[data-theme-sync]').forEach(frame => {
      try {
        const doc = frame.contentDocument;
        if (doc && doc.documentElement) doc.documentElement.dataset.theme = theme;
      } catch (e) {}
    });
  };
  const syncThemeMeta = theme => {
    const m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute('content', theme === 'light' ? '#f9f5ec' : '#000000');
  };
  document.querySelectorAll('.lab-frame iframe, iframe[data-theme-sync]').forEach(frame => {
    frame.addEventListener('load', () => {
      syncIframes(document.documentElement.dataset.theme || 'dark');
    });
  });
  const initTheme = document.documentElement.dataset.theme || 'dark';
  syncIframes(initTheme);
  syncThemeMeta(initTheme);
  document.querySelectorAll('[data-theme-toggle]').forEach(btn => {
    if (btn.closest('[data-react-managed="true"]')) return;
    btn.addEventListener('click', () => {
      const next = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light';
      document.documentElement.dataset.theme = next;
      syncIframes(next);
      syncThemeMeta(next);
      window.dispatchEvent(new CustomEvent('themechange', { detail: next }));
      try { localStorage.setItem('theme', next); } catch (e) {}
    });
  });

  /* Global accessible clipboard helper with aria-live="polite" announcements */
  const copyLive = (() => {
    const el = document.createElement('div');
    el.className = 'sr-only';
    el.setAttribute('aria-live', 'polite');
    el.setAttribute('aria-atomic', 'true');
    document.body.appendChild(el);
    return el;
  })();

  function announceCopy(msg) {
    if (!copyLive) return;
    copyLive.textContent = '';
    window.setTimeout(() => { copyLive.textContent = msg; }, 20);
  }

  async function copyText(text) {
    if (!text) return false;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (_) {}
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      ta.remove();
      return ok;
    } catch (_) {
      return false;
    }
  }

  async function copyWithButtonFeedback(btn, text, doneLabel = 'Copied ✓', liveMsg = 'Copied to clipboard') {
    const ok = await copyText(text);
    if (!btn) return ok;
    if (!btn.dataset.origLabel) btn.dataset.origLabel = btn.textContent;
    if (btn._copyTimer) window.clearTimeout(btn._copyTimer);
    btn.textContent = ok ? doneLabel : 'Copy failed — select manually';
    announceCopy(ok ? liveMsg : 'Clipboard access blocked; select text manually');
    btn._copyTimer = window.setTimeout(() => {
      btn.textContent = btn.dataset.origLabel || 'Copy';
    }, 1800);
    return ok;
  }

  window.PeriastraCopy = { copyText, announce: announceCopy, copyWithButtonFeedback };

  /* Passive live announcement for product-specific copy buttons untouched elsewhere */
  document.addEventListener('click', (ev) => {
    const t = ev.target && ev.target.closest && ev.target.closest('[data-co-copy]');
    if (t) announceCopy('Copied CoolOps SHA-256 receipt JSON to clipboard');
  });

  /* Copy-to-clipboard buttons, e.g. the email address. */
  document.querySelectorAll('[data-copy]').forEach(btn => {
    btn.addEventListener('click', () => {
      copyWithButtonFeedback(btn, btn.dataset.copy, 'Copied ✓', `Copied ${btn.dataset.copy} to clipboard`);
    });
  });
})();
