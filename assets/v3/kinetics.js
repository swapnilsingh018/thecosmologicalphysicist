/* ==========================================================================
   Swapnil Kumar Singh — Executive Motion & Specular Polish (v3)
   Clean cursor rim-lighting, gentle hero black-hole depth parallax, and
   subtle tactile button magnetism. Respects prefers-reduced-motion.
   ========================================================================== */
(() => {
  'use strict';

  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = window.matchMedia && window.matchMedia('(pointer: fine)').matches;

  document.addEventListener('DOMContentLoaded', () => {
    /* 1. Cursor specular surface tracking across cards & metric panels */
    if (!reduce && fine) {
      const sheenTargets = document.querySelectorAll(
        '.dual-card, .metrics > div, .bench-fig, .contact-card, .twin-shell, .fold, .hiw-card, .sol-matrix-card, .rlvr-case-card, .rlvr-tier, .pl-portal-card'
      );
      sheenTargets.forEach((el) => {
        el.addEventListener('pointermove', (ev) => {
          const r = el.getBoundingClientRect();
          if (r.width > 0 && r.height > 0) {
            el.style.setProperty('--mx', (((ev.clientX - r.left) / r.width) * 100).toFixed(1) + '%');
            el.style.setProperty('--my', (((ev.clientY - r.top) / r.height) * 100).toFixed(1) + '%');
          }
        }, { passive: true });
      });
    }

    /* 2. Momentum drag-to-swipe on horizontal rails, subbars & scrollable tables */
    const railSelectors = '.qc-track-switch, .qc-anchor-links, .sol-subnav-links, .pf-subnav ol, .rlvr-table-wrap, .bench-wrap, .sol-table-wrap';
    document.querySelectorAll(railSelectors).forEach((rail) => {
      rail.classList.add('swipe-rail');
      let down = false;
      let startX = 0;
      let startScroll = 0;
      let lastX = 0;
      let vel = 0;
      let moved = false;
      let glideRaf = 0;

      const stopGlide = () => {
        if (glideRaf) { cancelAnimationFrame(glideRaf); glideRaf = 0; }
      };

      rail.addEventListener('pointerdown', (ev) => {
        if (ev.pointerType !== 'mouse' || ev.button !== 0) return;
        if (rail.scrollWidth <= rail.clientWidth + 4) return;
        stopGlide();
        down = true;
        moved = false;
        startX = lastX = ev.clientX;
        startScroll = rail.scrollLeft;
        vel = 0;
      });

      rail.addEventListener('pointermove', (ev) => {
        if (!down) return;
        const dx = ev.clientX - startX;
        if (Math.abs(dx) > 5) {
          moved = true;
          rail.classList.add('is-grabbing');
        }
        if (moved) {
          vel = lastX - ev.clientX;
          lastX = ev.clientX;
          rail.scrollLeft = startScroll - dx;
        }
      });

      const endDrag = () => {
        if (!down) return;
        down = false;
        rail.classList.remove('is-grabbing');
        if (moved && !reduce && Math.abs(vel) > 1.2) {
          let v = vel * 1.15;
          const step = () => {
            rail.scrollLeft += v;
            v *= 0.92;
            if (Math.abs(v) > 0.4) glideRaf = requestAnimationFrame(step);
            else glideRaf = 0;
          };
          glideRaf = requestAnimationFrame(step);
        }
      };

      rail.addEventListener('pointerup', endDrag);
      rail.addEventListener('pointercancel', endDrag);
      rail.addEventListener('pointerleave', endDrag);
      rail.addEventListener('click', (ev) => {
        if (moved) {
          ev.preventDefault();
          ev.stopPropagation();
          moved = false;
        }
      }, true);
    });

    /* 2B. Smooth scroll-spy active highlighting & auto-centering inside sticky subbars */
    const spyLinks = [...document.querySelectorAll('.qc-anchor-links a[href^="#"], .sol-subnav-links a[href^="#"], .pf-subnav a[href^="#"]')];
    if (spyLinks.length && 'IntersectionObserver' in window) {
      const pairs = spyLinks
        .map((a) => {
          const id = decodeURIComponent(a.getAttribute('href').slice(1));
          const sec = id ? document.getElementById(id) : null;
          return sec ? { a, sec } : null;
        })
        .filter(Boolean);
      if (pairs.length) {
        let activeLink = null;
        const setActive = (link) => {
          if (link === activeLink) return;
          if (activeLink) activeLink.classList.remove('is-section-active');
          activeLink = link;
          if (activeLink) {
            activeLink.classList.add('is-section-active');
            const scroller = activeLink.closest('.swipe-rail');
            if (scroller && scroller.scrollWidth > scroller.clientWidth + 4) {
              const targetLeft = activeLink.offsetLeft - scroller.clientWidth * 0.5 + activeLink.offsetWidth * 0.5;
              scroller.scrollTo({ left: Math.max(0, targetLeft), behavior: reduce ? 'auto' : 'smooth' });
            }
          }
        };
        const spyIo = new IntersectionObserver((entries) => {
          const vis = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
          if (vis.length) {
            const hit = pairs.find((p) => p.sec === vis[0].target);
            if (hit) setActive(hit.a);
          }
        }, { rootMargin: '-20% 0px -65% 0px', threshold: 0.01 });
        pairs.forEach((p) => spyIo.observe(p.sec));
      }
    }

    /* 3. Gentle observatory scroll-depth & pointer-lensing parallax on hero stage */
    const heroStage = document.getElementById('blackhole-entry');
    if (heroStage && !reduce) {
      let ticking = false;
      let targetX = 0, targetY = 0, curX = 0, curY = 0;
      const syncHeroDepth = () => {
        ticking = false;
        const y = Math.min(window.scrollY, window.innerHeight * 1.1);
        curX += (targetX - curX) * 0.12;
        curY += (targetY - curY) * 0.12;
        heroStage.style.transform = `translate3d(${curX.toFixed(1)}px, ${(y * 0.12 + curY).toFixed(1)}px, 0) scale(1.02)`;
        if (Math.abs(targetX - curX) > 0.15 || Math.abs(targetY - curY) > 0.15) {
          ticking = true;
          requestAnimationFrame(syncHeroDepth);
        }
      };
      const queueHero = () => {
        if (!ticking) {
          ticking = true;
          requestAnimationFrame(syncHeroDepth);
        }
      };
      window.addEventListener('scroll', queueHero, { passive: true });
      if (fine) {
        const hero = heroStage.closest('.hero');
        hero?.addEventListener('pointermove', (ev) => {
          const r = hero.getBoundingClientRect();
          if (r.width > 0 && r.height > 0) {
            targetX = (((ev.clientX - r.left) / r.width) - 0.5) * -18;
            targetY = (((ev.clientY - r.top) / r.height) - 0.5) * -12;
            queueHero();
          }
        }, { passive: true });
        hero?.addEventListener('pointerleave', () => { targetX = 0; targetY = 0; queueHero(); });
      }
    }
  });
})();
