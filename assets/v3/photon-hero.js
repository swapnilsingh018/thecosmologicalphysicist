/* Direct-Manipulation Schwarzschild Null-Geodesic Photon Launcher
   Renders RK4 null geodesics over the full-bleed black-hole hero canvas.
   Click anywhere in the hero to fire an incandescent photon past the photon sphere.
*/
(() => {
  'use strict';

  const hero = document.querySelector('.cinema-hero');
  const canvas = hero?.querySelector('[data-photon-canvas]');
  if (!hero || !canvas) return;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const hud = hero.querySelector('[data-photon-hud]');
  const bhStage = hero.querySelector('#blackhole-entry');
  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  let W = 0, H = 0, dpr = 1;
  let cx = 0, cy = 0, rs = 60;
  let photons = [];
  let pulses = [];
  let lastUserShot = 0;
  let visible = true;
  let rafId = 0;
  let lastTs = 0;

  function syncGeometry() {
    const rect = hero.getBoundingClientRect();
    W = Math.max(320, Math.round(rect.width));
    H = Math.max(320, Math.round(rect.height));
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) {
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
    }
    if (bhStage) {
      const sr = bhStage.getBoundingClientRect();
      cx = (sr.left - rect.left) + sr.width * 0.5;
      cy = (sr.top - rect.top) + sr.height * 0.5;
      rs = Math.max(36, Math.min(sr.width, sr.height) * 0.108);
    } else {
      cx = W > 900 ? W * 0.62 : W * 0.5;
      cy = W > 900 ? H * 0.5 : H * 0.41;
      rs = Math.max(38, Math.min(W, H) * 0.095);
    }
  }

  // Exact Cartesian Schwarzschild null-geodesic acceleration:
  // a = -1.5 * r_s * L^2 / r^5 * r_vec  (with |v| = 1, L = x*vy - y*vx)
  function geodesicAccel(x, y, L2, rS) {
    const r2 = x * x + y * y;
    const r = Math.sqrt(r2) + 1e-6;
    const f = -1.5 * rS * L2 / (r2 * r2 * r);
    return [f * x, f * y];
  }

  function integrateGeodesic(x0, y0, vx0, vy0) {
    const pts = [{ x: x0, y: y0 }];
    let x = x0 - cx;
    let y = y0 - cy;
    let vx = vx0;
    let vy = vy0;
    const vNorm = Math.hypot(vx, vy) || 1;
    vx /= vNorm;
    vy /= vNorm;

    const L = x * vy - y * vx;
    const L2 = L * L;
    const bRatio = Math.abs(L) / rs;
    const phi0 = Math.atan2(vy, vx);
    const maxSteps = 560;
    const horizon = rs * 1.05;
    const bound = Math.hypot(W, H) * 1.28;

    let captured = false;
    let minR = Math.hypot(x, y);

    for (let i = 0; i < maxSteps; i++) {
      const r = Math.hypot(x, y);
      if (r < minR) minR = r;
      if (r <= horizon) {
        captured = true;
        break;
      }
      if (r > bound && i > 24) break;

      // Adaptive step size: finer near the photon sphere (1.5 r_s)
      const h = Math.max(1.8, Math.min(9.5, (r / rs) * 2.4));

      const [ax1, ay1] = geodesicAccel(x, y, L2, rs);
      const x2 = x + 0.5 * h * vx, y2 = y + 0.5 * h * vy;
      const vx2 = vx + 0.5 * h * ax1, vy2 = vy + 0.5 * h * ay1;

      const [ax2, ay2] = geodesicAccel(x2, y2, L2, rs);
      const x3 = x + 0.5 * h * vx2, y3 = y + 0.5 * h * vy2;
      const vx3 = vx + 0.5 * h * ax2, vy3 = vy + 0.5 * h * ay2;

      const [ax3, ay3] = geodesicAccel(x3, y3, L2, rs);
      const x4 = x + h * vx3, y4 = y + h * vy3;
      const vx4 = vx + h * ax3, vy4 = vy + h * ay3;

      const [ax4, ay4] = geodesicAccel(x4, y4, L2, rs);

      x += (h / 6) * (vx + 2 * vx2 + 2 * vx3 + vx4);
      y += (h / 6) * (vy + 2 * vy2 + 2 * vy3 + vy4);
      vx += (h / 6) * (ax1 + 2 * ax2 + 2 * ax3 + ax4);
      vy += (h / 6) * (ay1 + 2 * ay2 + 2 * ay3 + ay4);

      pts.push({ x: x + cx, y: y + cy });
    }

    const phi1 = Math.atan2(vy, vx);
    let dPhi = Math.abs(phi1 - phi0);
    if (dPhi > Math.PI) dPhi = 2 * Math.PI - dPhi;
    const deg = (dPhi * 180) / Math.PI;

    return {
      pts,
      captured,
      bRatio,
      deg,
      grazing: !captured && minR < rs * 2.05,
    };
  }

  function updateHud(ray) {
    if (!hud) return;
    const bTxt = `b = ${ray.bRatio.toFixed(2)} r_s`;
    if (ray.captured) {
      hud.innerHTML = `<span><strong>CAPTURED</strong> · r &lt; r_ph</span><span>${bTxt}</span><span>CLICK TO FIRE PHOTON</span>`;
    } else if (ray.grazing) {
      hud.innerHTML = `<span><strong>PHOTON SPHERE</strong> · Δφ = ${ray.deg.toFixed(1)}°</span><span>${bTxt}</span><span>CLICK TO FIRE PHOTON</span>`;
    } else {
      hud.innerHTML = `<span><strong>LENSED</strong> · Δφ = ${ray.deg.toFixed(1)}°</span><span>${bTxt}</span><span>CLICK TO FIRE PHOTON</span>`;
    }
  }

  function firePhoton(x0, y0, isAuto = false) {
    syncGeometry();
    const dx = cx - x0;
    const dy = cy - y0;
    const dist = Math.hypot(dx, dy);

    // Choose an aiming direction that naturally produces rich lensing or capture
    // based on where the visitor clicked relative to the black hole
    let vx, vy;
    if (dist < rs * 1.45) {
      // Clicked right on the shadow: fire a dramatic grazing ray from the left edge
      x0 = Math.max(24, cx - rs * 5.2);
      y0 = cy - rs * (2.68 + (Math.random() - 0.5) * 0.35);
      vx = 1;
      vy = 0.04;
    } else {
      // Aim toward the black hole with a subtle tangential offset controlled by click geometry
      const ux = dx / dist;
      const uy = dy / dist;
      const px = -uy;
      const py = ux;
      const sign = (y0 < cy ? -1 : 1) * (x0 < cx ? 1 : -1);
      // Map distance to impact parameter smoothly across capture (<2.6) and strong lensing (2.6..4.4)
      const normDist = Math.min(1, Math.max(0, (dist - rs * 1.5) / (rs * 5.5)));
      const targetB = isAuto
        ? rs * (2.66 + (Math.random() * 0.55))
        : rs * (1.85 + normDist * 2.35);
      const aimX = cx + px * sign * targetB;
      const aimY = cy + py * sign * targetB;
      const ax = aimX - x0;
      const ay = aimY - y0;
      const aLen = Math.hypot(ax, ay) || 1;
      vx = ax / aLen;
      vy = ay / aLen;
    }

    const ray = integrateGeodesic(x0, y0, vx, vy);
    photons.push({
      ...ray,
      progress: 0,
      speed: reduced ? 999 : Math.max(125, ray.pts.length * 0.95),
      age: 0,
      maxAge: 5.4,
    });
    if (photons.length > 7) photons.shift();

    pulses.push({ x: x0, y: y0, r: 3, alpha: 0.85 });
    if (!isAuto) {
      lastUserShot = performance.now();
      updateHud(ray);
    }
  }

  function fireDemoPhoton() {
    if (!visible || document.hidden) return;
    syncGeometry();
    const fromTop = Math.random() > 0.5;
    const x0 = Math.max(20, cx - rs * (4.6 + Math.random() * 1.4));
    const y0 = cy + (fromTop ? -1 : 1) * rs * (2.68 + Math.random() * 0.45);
    firePhoton(x0, y0, true);
  }

  hero.addEventListener('pointerdown', (ev) => {
    if (ev.target.closest('a, button, input, select')) return;
    const rect = hero.getBoundingClientRect();
    firePhoton(ev.clientX - rect.left, ev.clientY - rect.top, false);
  });

  function draw(ts) {
    rafId = requestAnimationFrame(draw);
    if (!visible) return;
    const dt = lastTs ? Math.min(0.05, (ts - lastTs) / 1000) : 0.016;
    lastTs = ts;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);

    // Subtle engraved photon-sphere calibration ring (1.5 r_s) on hover/activity
    if (photons.length > 0) {
      ctx.save();
      ctx.strokeStyle = 'rgba(242, 185, 104, 0.14)';
      ctx.lineWidth = 1;
      ctx.setLineDash([3, 6]);
      ctx.beginPath();
      ctx.arc(cx, cy, rs * 1.5, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // Origin click pulses
    for (let i = pulses.length - 1; i >= 0; i--) {
      const p = pulses[i];
      p.r += dt * 42;
      p.alpha -= dt * 1.15;
      if (p.alpha <= 0) {
        pulses.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.strokeStyle = `rgba(242, 185, 104, ${p.alpha * 0.65})`;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // Active geodesic photon rays (pure Planck Blackbody glow: Ember -> Copper -> Tungsten -> Starlight)
    for (let i = photons.length - 1; i >= 0; i--) {
      const ray = photons[i];
      const total = ray.pts.length;
      if (ray.progress < total - 1) {
        ray.progress = Math.min(total - 1, ray.progress + ray.speed * dt);
      } else {
        ray.age += dt;
      }
      if (ray.age >= ray.maxAge) {
        photons.splice(i, 1);
        continue;
      }

      const fade = ray.age > 0 ? Math.max(0, 1 - ray.age / ray.maxAge) : 1;
      const headIdx = Math.floor(ray.progress);
      if (headIdx < 2) continue;

      ctx.save();
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';

      // Outer deep ember glow
      ctx.beginPath();
      ctx.moveTo(ray.pts[0].x, ray.pts[0].y);
      for (let k = 1; k <= headIdx; k++) ctx.lineTo(ray.pts[k].x, ray.pts[k].y);
      ctx.strokeStyle = ray.captured
        ? `rgba(212, 77, 39, ${0.28 * fade})`
        : `rgba(200, 100, 32, ${0.26 * fade})`;
      ctx.lineWidth = 6;
      ctx.stroke();

      // Core incandescent tungsten beam
      ctx.strokeStyle = ray.captured
        ? `rgba(235, 118, 66, ${0.88 * fade})`
        : `rgba(242, 185, 104, ${0.92 * fade})`;
      ctx.lineWidth = 1.6;
      ctx.stroke();

      // Starlight-hot leading segment + photon head while propagating
      const tailStart = Math.max(0, headIdx - 28);
      if (ray.progress < total - 1 || ray.age < 0.45) {
        ctx.beginPath();
        ctx.moveTo(ray.pts[tailStart].x, ray.pts[tailStart].y);
        for (let k = tailStart + 1; k <= headIdx; k++) ctx.lineTo(ray.pts[k].x, ray.pts[k].y);
        ctx.strokeStyle = `rgba(255, 246, 229, ${0.95 * fade})`;
        ctx.lineWidth = 2.1;
        ctx.stroke();

        const hp = ray.pts[headIdx];
        const g = ctx.createRadialGradient(hp.x, hp.y, 0, hp.x, hp.y, 14);
        g.addColorStop(0, `rgba(255, 246, 229, ${0.98 * fade})`);
        g.addColorStop(0.4, `rgba(242, 185, 104, ${0.55 * fade})`);
        g.addColorStop(1, 'rgba(212, 77, 39, 0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(hp.x, hp.y, 14, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }

  syncGeometry();
  window.addEventListener('resize', syncGeometry);

  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries) => {
      visible = entries[0]?.isIntersecting ?? true;
    }, { threshold: 0.05 }).observe(hero);
  }

  // Launch one gentle demonstration geodesic after settle, and occasionally if idle
  setTimeout(fireDemoPhoton, 1400);
  if (!reduced) {
    setInterval(() => {
      if (performance.now() - lastUserShot > 7500 && photons.length < 2) {
        fireDemoPhoton();
      }
    }, 6800);
  }

  rafId = requestAnimationFrame(draw);
})();
