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

      /* 2. Quiet hairline hover feedback — no 3D card tilt gimmicks */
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
