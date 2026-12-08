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
        '.dual-card, .metrics > div, .bench-fig, .contact-card, .twin-shell, .fold'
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

      /* 2. Feather-light tactile pull (±3.5 px) on primary action buttons */
      document.querySelectorAll('.btn-primary, .nav-cta').forEach((btn) => {
        btn.addEventListener('pointermove', (ev) => {
          const r = btn.getBoundingClientRect();
          const dx = ((ev.clientX - r.left) / r.width - 0.5) * 7;
          const dy = ((ev.clientY - r.top) / r.height - 0.5) * 5;
          btn.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
        });
        btn.addEventListener('pointerleave', () => {
          btn.style.transform = '';
        });
      });
    }

    /* 3. Gentle observatory scroll-depth parallax on hero stage */
    const heroStage = document.getElementById('blackhole-entry');
    if (heroStage && !reduce) {
      let ticking = false;
      const syncHeroDepth = () => {
        ticking = false;
        const y = Math.min(window.scrollY, window.innerHeight * 1.1);
        heroStage.style.transform = `translate3d(0, ${(y * 0.12).toFixed(1)}px, 0)`;
      };
      window.addEventListener('scroll', () => {
        if (!ticking) {
          ticking = true;
          requestAnimationFrame(syncHeroDepth);
        }
      }, { passive: true });
    }
  });
})();
