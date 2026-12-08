/* ==========================================================================
   Swapnil Kumar Singh — Interactive Kinetics & Physics Visual Engine (v3)
   ========================================================================== */
(() => {
  'use strict';

  const REDUCED = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const IS_TOUCH = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;

  /* ------------------------------------------------------------------------
     1. BEFORE / AFTER HERO WIPE
     ------------------------------------------------------------------------ */
  function initHeroWipe() {
    const hero = document.querySelector('[data-k-hero-wipe]');
    if (!hero) return;
    const divider = hero.querySelector('.kh-divider');
    const canvas = hero.querySelector('.kh-after-canvas');
    let split = 0.76;
    let target = 0.76;
    let dragging = false;

    const setSplit = (p) => {
      split = Math.max(0.08, Math.min(0.92, p));
      hero.style.setProperty('--kh-split', (split * 100).toFixed(2) + '%');
      if (divider) divider.setAttribute('aria-valuenow', String(Math.round(split * 100)));
    };
    setSplit(split);

    if (divider) {
      const updateFromClientX = (cx) => {
        const r = hero.getBoundingClientRect();
        if (r.width > 0) target = (cx - r.left) / r.width;
        setSplit(target);
      };
      divider.addEventListener('pointerdown', (ev) => {
        dragging = true;
        divider.classList.add('is-dragging');
        divider.setPointerCapture(ev.pointerId);
        updateFromClientX(ev.clientX);
      });
      window.addEventListener('pointermove', (ev) => {
        if (!dragging) return;
        updateFromClientX(ev.clientX);
      });
      window.addEventListener('pointerup', () => {
        dragging = false;
        divider.classList.remove('is-dragging');
      });
      divider.addEventListener('keydown', (ev) => {
        if (ev.key === 'ArrowLeft') { ev.preventDefault(); setSplit(split - 0.05); }
        if (ev.key === 'ArrowRight') { ev.preventDefault(); setSplit(split + 0.05); }
      });
    }

    // Double-click hero handle toggles between full engineering & balanced view
    if (divider) {
      divider.addEventListener('dblclick', () => setSplit(split > 0.5 ? 0.16 : 0.78));
    }

    // Engineering thermal-MHD streamline field rendered smoothly inside ".kh-after"
    if (canvas && !REDUCED) {
      const ctx = canvas.getContext('2d');
      let t = 0;
      const pts = Array.from({ length: 64 }, (_, i) => ({
        x: Math.random(),
        y: (i + 0.5) / 64,
        speed: 0.0022 + Math.random() * 0.0026,
      }));
      const resize = () => {
        const dpr = Math.min(2, window.devicePixelRatio || 1);
        canvas.width = Math.max(320, Math.floor(hero.clientWidth * dpr));
        canvas.height = Math.max(320, Math.floor(hero.clientHeight * dpr));
      };
      resize();
      window.addEventListener('resize', resize, { passive: true });
      const draw = () => {
        if (hero.getBoundingClientRect().bottom > 0 && split < 0.915) {
          const w = canvas.width, h = canvas.height;
          ctx.fillStyle = 'rgba(7, 17, 31, 0.24)';
          ctx.fillRect(0, 0, w, h);
          t += 0.016;
          // Draw streamlines + grid iso-contours
          ctx.lineWidth = 1.6;
          for (let i = 0; i < pts.length; i++) {
            const p = pts[i];
            const ox = p.x * w, oy = p.y * h;
            p.x += p.speed;
            p.y += Math.sin(p.x * 9 + t * 1.4 + i * 0.2) * 0.0014;
            if (p.x > 1.03) { p.x = -0.03; p.y = (i + 0.5) / pts.length; }
            const nx = p.x * w, ny = p.y * h;
            const hot = Math.exp(-Math.pow((p.y - 0.52) * 3.8, 2));
            ctx.strokeStyle = hot > 0.55
              ? `rgba(245, 158, 11, ${0.28 + hot * 0.45})`
              : `rgba(56, 189, 248, ${0.24 + (1 - hot) * 0.4})`;
            ctx.beginPath();
            ctx.moveTo(ox, oy);
            ctx.lineTo(nx, ny);
            ctx.stroke();
          }
        }
        requestAnimationFrame(draw);
      };
      requestAnimationFrame(draw);
    }
  }

  /* ------------------------------------------------------------------------
     2. SPLIT-FLAP HEADLINE (AIRPORT DEPARTURE BOARD)
     ------------------------------------------------------------------------ */
  function initSplitFlaps() {
    const nodes = document.querySelectorAll('[data-k-flap]');
    if (!nodes.length) return;
    const CHARSET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&×-. ';
    nodes.forEach((el) => {
      let words;
      try { words = JSON.parse(el.dataset.kFlap || '[]'); } catch { words = []; }
      if (!words.length) return;
      const maxLen = Math.max(...words.map((w) => w.length));
      const cells = [];
      for (let i = 0; i < maxLen; i++) {
        const sp = document.createElement('span');
        sp.className = 'k-flap-cell';
        el.appendChild(sp);
        cells.push(sp);
      }
      let idx = 0;
      const renderWord = (word, animate) => {
        const padded = word.toUpperCase().padEnd(maxLen, ' ');
        cells.forEach((cell, i) => {
          const ch = padded[i];
          const updateCell = () => {
            cell.textContent = ch === ' ' ? '' : ch;
            cell.classList.toggle('is-space', ch === ' ');
            if (animate && !REDUCED) {
              cell.classList.remove('flipping');
              void cell.offsetWidth;
              cell.classList.add('flipping');
            }
          };
          if (animate && !REDUCED) {
            setTimeout(() => {
              cell.textContent = CHARSET[Math.floor(Math.random() * (CHARSET.length - 1))];
              cell.classList.remove('is-space');
            }, i * 32);
            setTimeout(updateCell, i * 32 + 95);
          } else {
            updateCell();
          }
        });
      };
      renderWord(words[0], false);
      const next = () => {
        idx = (idx + 1) % words.length;
        renderWord(words[idx], true);
      };
      el.addEventListener('click', next);
      if (!REDUCED) setInterval(next, 3800);
    });
  }

  /* ------------------------------------------------------------------------
     3. MAGNETIC TYPE
     ------------------------------------------------------------------------ */
  function initMagneticType() {
    if (REDUCED || IS_TOUCH) return;
    const targets = document.querySelectorAll('[data-k-magnetic]');
    if (!targets.length) return;
    const items = [];

    targets.forEach((el) => {
      const raw = el.textContent;
      if (!raw || !raw.trim()) return;
      el.setAttribute('aria-label', raw.trim());
      el.textContent = '';
      const words = raw.trim().split(/(\s+)/);
      words.forEach((tok) => {
        if (/^\s+$/.test(tok)) {
          el.appendChild(document.createTextNode(' '));
          return;
        }
        const wrap = document.createElement('span');
        wrap.className = 'k-mag-word';
        wrap.setAttribute('aria-hidden', 'true');
        for (const ch of tok) {
          const s = document.createElement('span');
          s.className = 'k-mag-ch';
          s.textContent = ch;
          wrap.appendChild(s);
          items.push({ el: s, x: 0, y: 0, vx: 0, vy: 0, cx: 0, cy: 0 });
        }
        el.appendChild(wrap);
      });
    });

    let mx = -9999, my = -9999;
    window.addEventListener('pointermove', (ev) => { mx = ev.clientX; my = ev.clientY; }, { passive: true });
    window.addEventListener('pointerleave', () => { mx = -9999; my = -9999; }, { passive: true });

    const R = 95;
    let rafActive = false;
    const tick = () => {
      let moving = false;
      for (const it of items) {
        const rect = it.el.getBoundingClientRect();
        if (rect.bottom < -40 || rect.top > window.innerHeight + 40) continue;
        it.cx = rect.left + rect.width * 0.5 - it.x;
        it.cy = rect.top + rect.height * 0.5 - it.y;
        const dx = it.cx - mx;
        const dy = it.cy - my;
        const d = Math.hypot(dx, dy);
        let tx = 0, ty = 0;
        if (d < R && d > 0.5) {
          const f = Math.pow(1 - d / R, 1.45) * 26;
          tx = (dx / d) * f;
          ty = (dy / d) * f;
        }
        it.vx += (tx - it.x) * 0.22;
        it.vy += (ty - it.y) * 0.22;
        it.vx *= 0.72;
        it.vy *= 0.72;
        it.x += it.vx;
        it.y += it.vy;
        if (Math.abs(it.x) > 0.08 || Math.abs(it.y) > 0.08 || Math.abs(it.vx) > 0.05) {
          it.el.style.transform = `translate3d(${it.x.toFixed(2)}px, ${it.y.toFixed(2)}px, 0)`;
          moving = true;
        } else if (it.x !== 0 || it.y !== 0) {
          it.x = it.y = 0;
          it.el.style.transform = 'translate3d(0,0,0)';
        }
      }
      if (moving || mx > 0) requestAnimationFrame(tick);
      else rafActive = false;
    };
    window.addEventListener('pointermove', () => {
      if (!rafActive) { rafActive = true; requestAnimationFrame(tick); }
    }, { passive: true });
  }

  /* ------------------------------------------------------------------------
     4. LIQUID DISTORTION ON SCROLL
     ------------------------------------------------------------------------ */
  function initLiquidDistortion() {
    if (REDUCED) return;
    const els = document.querySelectorAll('[data-k-liquid]');
    if (!els.length) return;
    const svgNS = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(svgNS, 'svg');
    svg.setAttribute('class', 'k-liquid-svg');
    svg.setAttribute('aria-hidden', 'true');
    svg.innerHTML = `<defs><filter id="k-liquid-filter" x="-8%" y="-25%" width="116%" height="150%">
      <feTurbulence type="fractalNoise" baseFrequency="0.012 0.055" numOctaves="2" seed="3" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="0" xChannelSelector="R" yChannelSelector="G"/>
    </filter></defs>`;
    document.body.appendChild(svg);
    const disp = svg.querySelector('feDisplacementMap');

    let lastY = window.scrollY;
    let vel = 0;
    let running = false;
    const update = () => {
      vel *= 0.84;
      const sc = Math.min(26, Math.abs(vel) * 0.42);
      const skew = Math.max(-2.2, Math.min(2.2, vel * 0.035));
      if (sc > 0.25) {
        disp.setAttribute('scale', sc.toFixed(2));
        els.forEach((el) => {
          const r = el.getBoundingClientRect();
          if (r.bottom > -40 && r.top < window.innerHeight + 40) {
            el.style.filter = 'url(#k-liquid-filter)';
            el.style.transform = `skewY(${skew.toFixed(2)}deg)`;
          }
        });
        requestAnimationFrame(update);
      } else {
        disp.setAttribute('scale', '0');
        els.forEach((el) => {
          el.style.filter = '';
          el.style.transform = '';
        });
        running = false;
      }
    };
    window.addEventListener('scroll', () => {
      const y = window.scrollY;
      vel = Math.max(-65, Math.min(65, y - lastY));
      lastY = y;
      if (!running) { running = true; requestAnimationFrame(update); }
    }, { passive: true });
  }

  /* ------------------------------------------------------------------------
     5. 3D PARTICLE PORTRAIT
     ------------------------------------------------------------------------ */
  function initParticlePortrait() {
    const wraps = document.querySelectorAll('[data-k-portrait]');
    wraps.forEach((wrap) => {
      const img = wrap.querySelector('img');
      const canvas = wrap.querySelector('.k-portrait-canvas');
      const btn = wrap.querySelector('[data-k-portrait-toggle]');
      if (!img || !canvas) return;

      let photoMode = false;
      if (btn) {
        btn.addEventListener('click', () => {
          photoMode = !photoMode;
          wrap.classList.toggle('photo-mode', photoMode);
          btn.setAttribute('aria-pressed', String(!photoMode));
          btn.textContent = photoMode ? '3D Particles' : 'Studio Photo';
        });
      }
      if (REDUCED) {
        wrap.classList.add('photo-mode');
        return;
      }

      const start = () => {
        const W = canvas.width = Math.max(360, wrap.clientWidth || 440);
        const H = canvas.height = Math.max(440, wrap.clientHeight || 550);
        const off = document.createElement('canvas');
        const cols = 74, rows = Math.round(cols * (H / W));
        off.width = cols; off.height = rows;
        const octx = off.getContext('2d');
        octx.drawImage(img, 0, 0, cols, rows);
        let pixels;
        try { pixels = octx.getImageData(0, 0, cols, rows).data; } catch { return; }

        const pts = [];
        for (let gy = 0; gy < rows; gy++) {
          for (let gx = 0; gx < cols; gx++) {
            const p = (gy * cols + gx) * 4;
            const r = pixels[p], g = pixels[p + 1], b = pixels[p + 2];
            const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
            if (lum < 0.08) continue;
            const x0 = ((gx + 0.5) / cols - 0.5) * W * 0.92;
            const y0 = ((gy + 0.5) / rows - 0.5) * H * 0.92;
            const z0 = (lum - 0.35) * 90;
            pts.push({ x0, y0, z0, x: x0, y: y0, vx: 0, vy: 0, r, g, b, lum });
          }
        }

        const ctx = canvas.getContext('2d');
        let px = 0, py = 0, mx = -9999, my = -9999;
        wrap.addEventListener('pointermove', (ev) => {
          const rect = canvas.getBoundingClientRect();
          mx = (ev.clientX - rect.left) - W * 0.5;
          my = (ev.clientY - rect.top) - H * 0.5;
          px = mx / W;
          py = my / H;
        });
        wrap.addEventListener('pointerleave', () => {
          mx = -9999; my = -9999; px = 0; py = 0;
        });

        let yaw = 0, pitch = 0;
        const frame = () => {
          const r = canvas.getBoundingClientRect();
          if (!photoMode && r.bottom > 0 && r.top < window.innerHeight) {
            yaw += (px * 0.38 - yaw) * 0.08;
            pitch += (-py * 0.30 - pitch) * 0.08;
            const cy = Math.cos(yaw), sy = Math.sin(yaw);
            const cp = Math.cos(pitch), sp = Math.sin(pitch);

            ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--stage-solid').trim() || '#0c1426';
            ctx.fillRect(0, 0, W, H);

            for (let i = 0; i < pts.length; i++) {
              const p = pts[i];
              // 3D rotation
              const rx = p.x0 * cy - p.z0 * sy;
              const rz1 = p.x0 * sy + p.z0 * cy;
              const ry = p.y0 * cp - rz1 * sp;
              const rz = p.y0 * sp + rz1 * cp;
              const persp = 460 / (460 - rz);
              const tx = rx * persp;
              const ty = ry * persp;

              // Local cursor repulsion
              const dx = p.x - mx, dy = p.y - my;
              const d = Math.hypot(dx, dy);
              if (d < 80 && d > 1) {
                const push = (1 - d / 80) * 14;
                p.vx += (dx / d) * push;
                p.vy += (dy / d) * push;
              }
              p.vx += (tx - p.x) * 0.14;
              p.vy += (ty - p.y) * 0.14;
              p.vx *= 0.78;
              p.vy *= 0.78;
              p.x += p.vx;
              p.y += p.vy;

              const sx = W * 0.5 + p.x;
              const sy2 = H * 0.5 + p.y;
              const rad = (0.95 + p.lum * 1.65) * persp;
              ctx.fillStyle = `rgb(${p.r},${p.g},${p.b})`;
              ctx.fillRect(sx - rad * 0.5, sy2 - rad * 0.5, rad, rad);
            }
          }
          requestAnimationFrame(frame);
        };
        requestAnimationFrame(frame);
      };

      if (img.complete) start();
      else img.addEventListener('load', start, { once: true });
    });
  }

  /* ------------------------------------------------------------------------
     6. DITHER EXPLOSION (BAYER HALFTONE -> LUMINOUS STREAKS ON SCROLL)
     ------------------------------------------------------------------------ */
  function initDitherExplosion() {
    const boxes = document.querySelectorAll('[data-k-dither]');
    if (!boxes.length) return;
    const BAYER4 = [
      [0, 8, 2, 10],
      [12, 4, 14, 6],
      [3, 11, 1, 9],
      [15, 7, 13, 5],
    ];

    boxes.forEach((box) => {
      const canvas = box.querySelector('canvas');
      if (!canvas) return;
      const ctx = canvas.getContext('2d');
      const W = canvas.width = box.clientWidth > 320 ? 720 : 540;
      const H = canvas.height = Math.round(W * 0.54);

      const cols = 64, rows = 36;
      const dots = [];
      for (let j = 0; j < rows; j++) {
        for (let i = 0; i < cols; i++) {
          const u = (i + 0.5) / cols, v = (j + 0.5) / rows;
          const dist = Math.hypot(u - 0.5, (v - 0.5) * 1.15);
          // Multi-lobe interference + radial CFD plume signature
          const field = 0.52 + 0.48 * Math.cos(dist * 15 - Math.atan2(v - 0.5, u - 0.5) * 2) * Math.exp(-dist * 1.45);
          const thr = (BAYER4[j & 3][i & 3] + 0.5) / 16;
          if (field > thr * 0.72) {
            const ang = Math.atan2(v - 0.5, u - 0.5);
            dots.push({
              x: u * W, y: v * H,
              ang, r: 1.4 + field * 2.2,
              hot: field > 0.65,
            });
          }
        }
      }

      let burst = 0;
      let lastY = window.scrollY;
      let hoverBurst = 0;
      window.addEventListener('scroll', () => {
        const dy = Math.abs(window.scrollY - lastY);
        lastY = window.scrollY;
        const r = box.getBoundingClientRect();
        if (r.bottom > 0 && r.top < window.innerHeight) {
          burst = Math.min(1, burst + Math.min(0.45, dy * 0.015));
        }
      }, { passive: true });
      box.addEventListener('pointerenter', () => { hoverBurst = 0.72; });
      box.addEventListener('pointerleave', () => { hoverBurst = 0; });

      const draw = () => {
        burst = REDUCED ? 0 : Math.max(hoverBurst, burst * 0.92);
        const r = box.getBoundingClientRect();
        if (r.bottom > -40 && r.top < window.innerHeight + 40) {
          ctx.fillStyle = '#091122';
          ctx.fillRect(0, 0, W, H);
          const streakLen = burst * 38;
          for (let i = 0; i < dots.length; i++) {
            const d = dots[i];
            const disp = burst * 18 * (0.6 + (i % 5) * 0.12);
            const sx = d.x + Math.cos(d.ang) * disp;
            const sy = d.y + Math.sin(d.ang) * disp;
            ctx.strokeStyle = d.hot
              ? `rgba(245, 178, 92, ${0.72 + burst * 0.28})`
              : `rgba(56, 189, 248, ${0.58 + burst * 0.38})`;
            if (streakLen > 1.5) {
              ctx.lineWidth = d.r * 1.1;
              ctx.beginPath();
              ctx.moveTo(sx, sy);
              ctx.lineTo(sx + Math.cos(d.ang) * streakLen, sy + Math.sin(d.ang) * streakLen);
              ctx.stroke();
            } else {
              ctx.fillStyle = ctx.strokeStyle;
              ctx.beginPath();
              ctx.arc(sx, sy, d.r, 0, Math.PI * 2);
              ctx.fill();
            }
          }
        }
        requestAnimationFrame(draw);
      };
      requestAnimationFrame(draw);
    });
  }

  /* ------------------------------------------------------------------------
     7. SPOTLIGHT REVEAL (CURSOR FLASHLIGHT)
     ------------------------------------------------------------------------ */
  function initSpotlights() {
    const boxes = document.querySelectorAll('[data-k-spotlight]');
    boxes.forEach((box) => {
      const under = box.querySelector('.k-spot-under');
      if (!under) return;
      let userMoved = false;
      box.addEventListener('pointermove', (ev) => {
        userMoved = true;
        const r = box.getBoundingClientRect();
        const x = ((ev.clientX - r.left) / Math.max(1, r.width)) * 100;
        const y = ((ev.clientY - r.top) / Math.max(1, r.height)) * 100;
        under.style.setProperty('--mx', x.toFixed(1) + '%');
        under.style.setProperty('--my', y.toFixed(1) + '%');
      }, { passive: true });
      if (!REDUCED) {
        let t = 0;
        const drift = () => {
          if (!userMoved && box.getBoundingClientRect().bottom > 0 && box.getBoundingClientRect().top < window.innerHeight) {
            t += 0.015;
            under.style.setProperty('--mx', (50 + Math.cos(t) * 24).toFixed(1) + '%');
            under.style.setProperty('--my', (48 + Math.sin(t * 1.3) * 18).toFixed(1) + '%');
          }
          requestAnimationFrame(drift);
        };
        requestAnimationFrame(drift);
      }
    });
  }

  /* ------------------------------------------------------------------------
     8. EXPLODED VIEW (SCROLL-DRIVEN LAYER DISASSEMBLY)
     ------------------------------------------------------------------------ */
  function initExplodedViews() {
    const wraps = document.querySelectorAll('[data-k-explode]');
    wraps.forEach((wrap) => {
      const slider = wrap.querySelector('[data-k-explode-range]');
      const btn = wrap.querySelector('[data-k-explode-btn]');
      let manual = null;

      const apply = (val) => {
        const v = Math.max(0, Math.min(1, val));
        wrap.style.setProperty('--exp', v.toFixed(3));
        if (slider) slider.value = String(Math.round(v * 100));
        if (btn) btn.setAttribute('aria-pressed', String(v > 0.5));
      };

      const onScroll = () => {
        if (manual !== null) return;
        const r = wrap.getBoundingClientRect();
        const vh = window.innerHeight || 800;
        // Peak explosion as center passes viewport middle, snap back neatly cleanly at extremes
        const raw = 1 - Math.abs((r.top + r.height * 0.5) - vh * 0.52) / (vh * 0.52);
        apply(Math.max(0, Math.min(1, raw * 1.25)));
      };

      window.addEventListener('scroll', onScroll, { passive: true });
      if (slider) {
        slider.addEventListener('input', () => {
          manual = Number(slider.value) / 100;
          apply(manual);
        });
      }
      if (btn) {
        btn.addEventListener('click', () => {
          const cur = parseFloat(getComputedStyle(wrap).getPropertyValue('--exp') || '0');
          manual = cur > 0.45 ? 0 : 1;
          apply(manual);
          setTimeout(() => { manual = null; }, 2200);
        });
      }
      apply(0.75);
      onScroll();
    });
  }

  /* ------------------------------------------------------------------------
     9. INFINITE ZOOM (NESTED MULTISCALE PORTALS)
     ------------------------------------------------------------------------ */
  function initInfiniteZoom() {
    const shells = document.querySelectorAll('[data-k-zoom]');
    shells.forEach((shell) => {
      const rings = [...shell.querySelectorAll('.k-zoom-ring')];
      const buttons = [...shell.querySelectorAll('[data-k-zoom-step]')];
      if (!rings.length) return;
      const n = rings.length;
      let pinnedStep = null;

      const renderDepth = (depth) => {
        const d = Math.max(0, Math.min(n - 1, depth));
        rings.forEach((ring, i) => {
          const rel = i - d; // 0 = active foreground, <0 = expanded past viewer, >0 = nested deep inside
          const scale = Math.pow(2.45, -rel);
          let alpha = 1;
          if (rel < 0) alpha = Math.max(0, 1 + rel * 1.25);
          else if (rel > 1.35) alpha = Math.max(0, 1 - (rel - 1.35) * 0.85);
          ring.style.transform = `scale(${scale.toFixed(3)})`;
          ring.style.opacity = alpha.toFixed(3);
          ring.style.zIndex = String(20 - i);
        });
        const nearest = Math.round(d);
        buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(i === nearest)));
      };

      const onScroll = () => {
        if (pinnedStep !== null) return;
        const r = shell.getBoundingClientRect();
        const total = Math.max(1, shell.offsetHeight - window.innerHeight * 0.75);
        const prog = Math.max(0, Math.min(1, -r.top / total));
        renderDepth(prog * (n - 1));
      };

      buttons.forEach((b, i) => {
        b.addEventListener('click', () => {
          pinnedStep = i;
          renderDepth(i);
          setTimeout(() => { pinnedStep = null; }, 2400);
        });
      });

      window.addEventListener('scroll', onScroll, { passive: true });
      renderDepth(0);
    });
  }

  /* ------------------------------------------------------------------------
     10. GRAVITY HEADLINE (DROP, BOUNCE & FLICK LETTERS)
     ------------------------------------------------------------------------ */
  function initGravityHeadlines() {
    const arenas = document.querySelectorAll('[data-k-gravity]');
    arenas.forEach((arena) => {
      const titleEl = arena.querySelector('.k-grav-title');
      const dropBtn = arena.querySelector('[data-k-grav-drop]');
      const resetBtn = arena.querySelector('[data-k-grav-reset]');
      if (!titleEl) return;

      const text = (titleEl.dataset.text || titleEl.textContent || '').trim();
      titleEl.setAttribute('aria-label', text);
      titleEl.textContent = '';

      const bodies = [];
      for (const ch of text) {
        const sp = document.createElement('span');
        sp.className = 'k-grav-ch';
        sp.setAttribute('aria-hidden', 'true');
        sp.textContent = ch === ' ' ? '\u00A0' : ch;
        titleEl.appendChild(sp);
        if (ch !== ' ') bodies.push({ el: sp, x: 0, y: 0, vx: 0, vy: 0, a: 0, va: 0, bx: 0, by: 0 });
      }

      let active = false;
      let dragged = null, dragOffX = 0, dragOffY = 0, prevX = 0, prevY = 0;

      const measureOrigin = () => {
        const tr = titleEl.getBoundingClientRect();
        bodies.forEach((b) => {
          b.el.style.transform = 'none';
          const r = b.el.getBoundingClientRect();
          b.bx = r.left - tr.left;
          b.by = r.top - tr.top;
          b.w = r.width || 16;
          b.h = r.height || 34;
        });
      };

      const triggerDrop = () => {
        measureOrigin();
        active = true;
        bodies.forEach((b, i) => {
          b.x = 0; b.y = 0; b.a = 0;
          b.vx = (Math.random() - 0.5) * 140;
          b.vy = -80 - (i % 5) * 35;
          b.va = (Math.random() - 0.5) * 4;
        });
      };

      const resetAll = () => {
        active = false;
        bodies.forEach((b) => {
          b.x = b.y = b.vx = b.vy = b.a = b.va = 0;
          b.el.style.transform = 'none';
        });
      };

      bodies.forEach((b) => {
        b.el.addEventListener('pointerdown', (ev) => {
          if (!active) triggerDrop();
          dragged = b;
          b.el.setPointerCapture(ev.pointerId);
          prevX = ev.clientX; prevY = ev.clientY;
          dragOffX = b.x - ev.clientX; dragOffY = b.y - ev.clientY;
          b.vx = b.vy = 0;
        });
      });
      window.addEventListener('pointermove', (ev) => {
        if (!dragged) return;
        dragged.vx = (ev.clientX - prevX) * 28;
        dragged.vy = (ev.clientY - prevY) * 28;
        prevX = ev.clientX; prevY = ev.clientY;
        dragged.x = ev.clientX + dragOffX;
        dragged.y = ev.clientY + dragOffY;
      });
      window.addEventListener('pointerup', () => { dragged = null; });

      if (dropBtn) dropBtn.addEventListener('click', triggerDrop);
      if (resetBtn) resetBtn.addEventListener('click', resetAll);

      const step = () => {
        if (active && !REDUCED) {
          const dt = 0.016;
          const arW = titleEl.clientWidth || 720;
          const arH = titleEl.clientHeight || 190;
          for (const b of bodies) {
            if (b === dragged) {
              b.el.style.transform = `translate3d(${b.x.toFixed(1)}px, ${b.y.toFixed(1)}px, 0) rotate(${b.a.toFixed(1)}deg)`;
              continue;
            }
            b.vy += 1150 * dt;
            b.x += b.vx * dt;
            b.y += b.vy * dt;
            b.a += b.va;
            const px = b.bx + b.x, py = b.by + b.y;
            if (py + b.h > arH) {
              b.y = arH - b.h - b.by;
              b.vy = -b.vy * 0.54;
              b.vx *= 0.88;
              b.va *= 0.82;
            }
            if (px < 0) { b.x = -b.bx; b.vx = -b.vx * 0.65; }
            if (px + b.w > arW) { b.x = arW - b.w - b.bx; b.vx = -b.vx * 0.65; }
            b.el.style.transform = `translate3d(${b.x.toFixed(1)}px, ${b.y.toFixed(1)}px, 0) rotate(${b.a.toFixed(1)}deg)`;
          }
        }
        requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    initHeroWipe();
    initSplitFlaps();
    initMagneticType();
    initLiquidDistortion();
    initParticlePortrait();
    initDitherExplosion();
    initSpotlights();
    initExplodedViews();
    initInfiniteZoom();
    initGravityHeadlines();
  });
})();
