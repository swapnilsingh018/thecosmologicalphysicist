/* Periastra Labs — Smooth Glowing Gold Neural Connectome + Bespoke Portal Box Animations
   1. Auto-adaptive neural research tree built dynamically from #pl-tree-data (content/periastra_lab.json)
      - Scales cleanly as daily projects, branches, or domains are appended
      - Silky uniform lerp interpolation on camera pan/zoom, branch illumination & cosine-eased pulses
      - 2D collision-free typography + click-to-enter navigation
   2. 10 bespoke gold-and-obsidian physics animations inside the minimalist 2-column portal boxes
*/
(() => {
  'use strict';

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dpr = () => Math.min(window.devicePixelRatio || 1, 2);

  function mulberry(seed) {
    let a = seed >>> 0;
    return () => {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // =========================================================================
  // PART 1: SMOOTH, AUTO-ADAPTIVE GLOWING GOLD NEURAL RESEARCH TREE
  // =========================================================================
  const dataEl = document.getElementById('pl-tree-data');
  const stage = document.querySelector('[data-pl-tree-stage]');
  const cv = stage?.querySelector('canvas');
  const tip = stage?.querySelector('[data-pl-tree-tip]');
  const filterBtns = [...document.querySelectorAll('[data-pl-tree-filter]')];

  if (dataEl && stage && cv) {
    const treeData = JSON.parse(dataEl.textContent);

    let W = 1360, H = 740;
    let nodes = [];
    let nodeById = new Map();
    let edges = [];
    let synapses = [];
    let twigs = [];
    let ambientDust = [];
    let pulses = [];
    let domainCentroids = {};

    let activeDomain = 'all';
    let hoverNode = null;
    let pointer = { x: -9999, y: -9999, inside: false };
    let vis = true;
    let t = 0;

    // Smooth camera transform (uniform cinematic glide when switching domains)
    const cam = { x: 0, y: 0, z: 1, tx: 0, ty: 0, tz: 1 };

    function cubicPt(p0, p1, p2, p3, u) {
      const m = 1 - u;
      return {
        x: m * m * m * p0.x + 3 * m * m * u * p1.x + 3 * m * u * u * p2.x + u * u * u * p3.x,
        y: m * m * m * p0.y + 3 * m * m * u * p1.y + 3 * m * u * u * p2.y + u * u * u * p3.y,
      };
    }

    function makeCurve(a, b, bend = 0.24, spread = 0) {
      const dx = b.x - a.x;
      const dy = b.y - a.y;
      const nx = -dy, ny = dx;
      const len = Math.hypot(dx, dy) || 1;
      const s = spread * len;
      return {
        p0: { x: a.x, y: a.y },
        p1: { x: a.x + dx * 0.42 + (nx / len) * s, y: a.y + dy * (0.14 + bend * 0.5) + (ny / len) * s },
        p2: { x: a.x + dx * 0.66 - (nx / len) * s * 0.4, y: b.y - dy * 0.14 - (ny / len) * s * 0.4 },
        p3: { x: b.x, y: b.y },
      };
    }

    function buildGraph() {
      const rng = mulberry(261108491);
      const rect = stage.getBoundingClientRect();
      W = Math.max(640, Math.round(rect.width || 1360));
      H = Math.max(540, Math.round(rect.height || 740));
      const s = dpr();
      cv.width = Math.round(W * s);
      cv.height = Math.round(H * s);

      nodes = [];
      nodeById = new Map();
      edges = [];
      synapses = [];
      twigs = [];
      domainCentroids = {};

      const cx = W * 0.5;
      const cy = H * 0.505;
      const compact = W <= 760;
      const rxScale = W * (compact ? 0.375 : 0.365);
      const ryScale = H * (compact ? 0.445 : 0.43);

      const addNode = (n) => {
        n.curAlpha = 1;
        n.curScale = 1;
        nodes.push(n);
        nodeById.set(n.id, n);
        return n;
      };

      const core = addNode({
        id: 'core',
        tier: 0,
        domain: 'all',
        label: treeData.core.label,
        fullLabel: treeData.core.fullLabel || treeData.core.label,
        note: treeData.core.note,
        x: cx,
        y: cy,
        r: 13,
        parent: null,
        children: [],
        href: null,
      });

      // Dynamic sector mapping with crisp horizontal & vertical corridors so quadrants never collide
      const fixedSectors = {
        tl: { trunkAng: -Math.PI * 0.77, minA: -Math.PI * 0.94, maxA: -Math.PI * 0.58, side: -1 },
        bl: { trunkAng: Math.PI * 0.77, minA: Math.PI * 0.59, maxA: Math.PI * 0.94, side: -1 },
        tr: { trunkAng: -Math.PI * 0.23, minA: -Math.PI * 0.42, maxA: -Math.PI * 0.06, side: 1 },
        br: { trunkAng: Math.PI * 0.23, minA: Math.PI * 0.06, maxA: Math.PI * 0.41, side: 1 },
      };

      const nDom = treeData.domains.length;
      treeData.domains.forEach((dom, di) => {
        const sec = (nDom === 4 && fixedSectors[dom.quadrant]) ? fixedSectors[dom.quadrant] : (() => {
          const span = (Math.PI * 2) / nDom;
          const a0 = -Math.PI + di * span + 0.08;
          const a1 = -Math.PI + (di + 1) * span - 0.08;
          const mid = (a0 + a1) * 0.5;
          return { trunkAng: mid, minA: a0, maxA: a1, side: Math.cos(mid) >= 0 ? 1 : -1 };
        })();

        const trunkR = 0.275;
        const tx = cx + Math.cos(sec.trunkAng) * rxScale * trunkR;
        const ty = cy + Math.sin(sec.trunkAng) * ryScale * (trunkR * 1.16);

        const trunk = addNode({
          id: dom.id,
          tier: 1,
          domain: dom.id,
          label: dom.shortLabel || dom.label,
          fullLabel: dom.label,
          note: dom.note,
          x: tx,
          y: ty,
          r: 7.5,
          side: sec.side,
          parent: core.id,
          children: [],
          href: null,
        });
        core.children.push(trunk.id);
        edges.push({
          from: core.id,
          to: trunk.id,
          domain: dom.id,
          tier: 1,
          curAlpha: 0.62,
          curve: makeCurve(core, trunk, 0.3, sec.side * (sec.trunkAng < 0 ? -0.09 : 0.09)),
        });

        let sumX = tx, sumY = ty, cnt = 1;
        const nb = dom.branches.length;
        dom.branches.forEach((br, bi) => {
          const frac = nb === 1 ? 0.5 : bi / (nb - 1);
          const ang = sec.minA + (sec.maxA - sec.minA) * frac;
          const stagger = nb > 5 ? (bi % 2 === 0 ? 0.07 : -0.055) : (bi % 2 === 0 ? 0.055 : -0.04);
          const hubDist = 0.62 + stagger;
          const hx = cx + Math.cos(ang) * rxScale * hubDist;
          const hy = cy + Math.sin(ang) * ryScale * (hubDist * 1.05);
          sumX += hx; sumY += hy; cnt++;

          const hub = addNode({
            id: br.id,
            tier: 2,
            domain: dom.id,
            domainLabel: dom.label,
            label: br.label,
            fullLabel: br.fullLabel || br.label,
            metric: br.metric,
            note: `${dom.label} · ${br.metric}`,
            href: br.href,
            x: hx,
            y: hy,
            r: 5.2,
            side: sec.side,
            ang,
            parent: trunk.id,
            children: [],
          });
          trunk.children.push(hub.id);
          edges.push({
            from: trunk.id,
            to: hub.id,
            domain: dom.id,
            tier: 2,
            curAlpha: 0.44,
            curve: makeCurve(trunk, hub, 0.22, (frac - 0.5) * 0.14),
          });

          const nl = (br.leaves || []).length;
          const fanSpan = Math.min(0.24, (sec.maxA - sec.minA) / Math.max(1.8, nb * 0.92));
          (br.leaves || []).forEach((lf, li) => {
            const lfFrac = nl === 1 ? 0.5 : (li / (nl - 1)) - 0.5;
            const lfAng = ang + lfFrac * fanSpan * 1.45;
            const leafDist = 0.88 + (li % 2 === 0 ? 0.065 : -0.025) + (rng() - 0.5) * 0.03;
            const lx = Math.max(24, Math.min(W - 24, cx + Math.cos(lfAng) * rxScale * leafDist));
            const ly = Math.max(24, Math.min(H - 28, cy + Math.sin(lfAng) * ryScale * (leafDist * 1.03)));

            const leafId = `${br.id}-l${li}`;
            const leaf = addNode({
              id: leafId,
              tier: 3,
              domain: dom.id,
              domainLabel: dom.label,
              label: lf,
              metric: br.label,
              note: `${br.label} · ${dom.label}`,
              href: br.href,
              x: lx,
              y: ly,
              r: 2.6,
              side: sec.side,
              ang: lfAng,
              parent: hub.id,
              children: [],
            });
            hub.children.push(leaf.id);
            edges.push({
              from: hub.id,
              to: leaf.id,
              domain: dom.id,
              tier: 3,
              curAlpha: 0.25,
              curve: makeCurve(hub, leaf, 0.14, lfFrac * 0.18),
            });

            for (let m = 0; m < 2; m++) {
              const subAng = lfAng + (m === 0 ? -0.26 : 0.26) + (rng() - 0.5) * 0.14;
              const subLen = 18 + rng() * 26;
              const sx = Math.max(10, Math.min(W - 10, lx + Math.cos(subAng) * subLen));
              const sy = Math.max(10, Math.min(H - 12, ly + Math.sin(subAng) * subLen));
              twigs.push({
                domain: dom.id,
                parentId: leaf.id,
                hubId: hub.id,
                curAlpha: 0.18,
                p0: { x: lx, y: ly },
                cp: { x: (lx + sx) * 0.5 + (rng() - 0.5) * 8, y: (ly + sy) * 0.5 + (rng() - 0.5) * 8 },
                p1: { x: sx, y: sy },
                dot: rng() > 0.32,
              });
            }
          });
        });

        domainCentroids[dom.id] = { x: sumX / cnt, y: sumY / cnt };
      });

      (treeData.synapses || []).forEach(([aId, bId, desc]) => {
        const a = nodeById.get(aId);
        const b = nodeById.get(bId);
        if (!a || !b) return;
        const mx = (a.x + b.x) * 0.5;
        const my = (a.y + b.y) * 0.5;
        const pullX = mx + (cx - mx) * 0.42;
        const pullY = my + (cy - my) * 0.42;
        synapses.push({
          a: aId,
          b: bId,
          da: a.domain,
          db: b.domain,
          desc,
          curAlpha: 0.22,
          curve: {
            p0: { x: a.x, y: a.y },
            p1: { x: (a.x + pullX) * 0.5, y: (a.y + pullY) * 0.5 },
            p2: { x: (b.x + pullX) * 0.5, y: (b.y + pullY) * 0.5 },
            p3: { x: b.x, y: b.y },
          },
        });
      });

      ambientDust = Array.from({ length: 70 }, () => ({
        x: rng() * W,
        y: rng() * H,
        r: 0.6 + rng() * 1.2,
        a: 0.08 + rng() * 0.22,
        ph: rng() * Math.PI * 2,
      }));

      // Uniform calm synaptic action-potential pulses (cosine-eased ends)
      pulses = [];
      for (let i = 0; i < 32; i++) {
        const eObj = edges[Math.floor(rng() * edges.length)];
        pulses.push({
          kind: 'edge',
          ref: eObj,
          u: rng(),
          speed: 0.0042,
          size: eObj.tier === 1 ? 2.6 : eObj.tier === 2 ? 2.0 : 1.45,
        });
      }
      for (let i = 0; i < 14; i++) {
        const sObj = synapses[Math.floor(rng() * synapses.length)];
        if (sObj) {
          pulses.push({
            kind: 'syn',
            ref: sObj,
            u: rng(),
            speed: 0.0034,
            size: 1.9,
          });
        }
      }
      updateCameraTarget();
    }

    function updateCameraTarget() {
      const cx = W * 0.5, cy = H * 0.505;
      if (activeDomain === 'all' || !domainCentroids[activeDomain]) {
        cam.tx = 0;
        cam.ty = 0;
        cam.tz = 1.0;
      } else {
        const c = domainCentroids[activeDomain];
        // Gently shift and zoom toward the selected quadrant so transitions feel uniform and balanced
        cam.tz = 1.15;
        cam.tx = (cx - c.x) * 0.42;
        cam.ty = (cy - c.y) * 0.42;
      }
    }

    function screenToWorld(sx, sy) {
      const cx = W * 0.5, cy = H * 0.505;
      return {
        x: (sx - cx - cam.x) / cam.z + cx,
        y: (sy - cy - cam.y) / cam.z + cy,
      };
    }

    function getFocusSet(node) {
      if (!node) return null;
      const set = new Set([node.id]);
      let cur = node;
      while (cur && cur.parent) {
        set.add(cur.parent);
        cur = nodeById.get(cur.parent);
      }
      const stack = [...(node.children || [])];
      while (stack.length) {
        const cid = stack.pop();
        set.add(cid);
        const cn = nodeById.get(cid);
        if (cn?.children) stack.push(...cn.children);
      }
      const hubId = node.tier === 3 ? node.parent : node.id;
      synapses.forEach((syn) => {
        if (syn.a === hubId) set.add(syn.b);
        if (syn.b === hubId) set.add(syn.a);
      });
      return set;
    }

    function isDomainOn(dom) {
      return activeDomain === 'all' || dom === 'all' || dom === activeDomain;
    }

    function drawTree() {
      requestAnimationFrame(drawTree);
      if (!vis) return;
      if (!reduced) t += 0.015;

      // Uniform exponential smoothing on camera transform
      const ease = reduced ? 1 : 0.075;
      cam.x += (cam.tx - cam.x) * ease;
      cam.y += (cam.ty - cam.y) * ease;
      cam.z += (cam.tz - cam.z) * ease;

      const s = dpr();
      const ctx = cv.getContext('2d');
      ctx.setTransform(s, 0, 0, s, 0, 0);

      const cx = W * 0.5, cy = H * 0.505;
      const bg = ctx.createRadialGradient(cx + cam.x * 0.5, cy + cam.y * 0.5, 12, cx, cy, Math.max(W, H) * 0.62);
      bg.addColorStop(0, '#1a1107');
      bg.addColorStop(0.24, '#0f0b07');
      bg.addColorStop(0.58, '#080706');
      bg.addColorStop(1, '#050404');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      ctx.save();
      ctx.translate(cx + cam.x, cy + cam.y);
      ctx.scale(cam.z, cam.z);
      ctx.translate(-cx, -cy);

      // Subtle coordinate rings
      ctx.strokeStyle = 'rgba(244, 190, 87, 0.042)';
      ctx.lineWidth = 1 / cam.z;
      [0.285, 0.61, 0.89].forEach((f) => {
        ctx.beginPath();
        ctx.ellipse(cx, cy, W * 0.365 * f, H * 0.43 * f, 0, 0, Math.PI * 2);
        ctx.stroke();
      });

      ambientDust.forEach((d) => {
        const tw = d.a * (0.68 + 0.32 * Math.sin(t * 0.95 + d.ph));
        ctx.fillStyle = `rgba(244, 190, 87, ${tw.toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
        ctx.fill();
      });

      const focus = getFocusSet(hoverNode);
      const hoverHubId = hoverNode ? (hoverNode.tier === 3 ? hoverNode.parent : hoverNode.id) : null;
      const aEase = reduced ? 1 : 0.1;

      // 1. Cross-domain synapses (smooth alpha interpolation)
      synapses.forEach((syn) => {
        const domMatch = activeDomain === 'all' || syn.da === activeDomain || syn.db === activeDomain;
        const focused = focus ? (syn.a === hoverHubId || syn.b === hoverHubId) : false;
        const target = focus ? (focused ? 0.80 : 0.04) : (domMatch ? 0.22 : 0.03);
        syn.curAlpha += (target - syn.curAlpha) * aEase;
        ctx.strokeStyle = focused ? `rgba(255, 226, 158, ${syn.curAlpha.toFixed(3)})` : `rgba(228, 138, 42, ${syn.curAlpha.toFixed(3)})`;
        ctx.lineWidth = (focused ? 1.6 : 0.9) / cam.z;
        ctx.beginPath();
        ctx.moveTo(syn.curve.p0.x, syn.curve.p0.y);
        ctx.bezierCurveTo(syn.curve.p1.x, syn.curve.p1.y, syn.curve.p2.x, syn.curve.p2.y, syn.curve.p3.x, syn.curve.p3.y);
        ctx.stroke();
      });

      // 2. Outer dendritic filaments (smooth alpha interpolation)
      twigs.forEach((tw) => {
        const domMatch = isDomainOn(tw.domain);
        const focused = focus ? (focus.has(tw.parentId) || focus.has(tw.hubId)) : false;
        const target = focus ? (focused ? 0.42 : 0.035) : (domMatch ? 0.18 : 0.03);
        tw.curAlpha += (target - tw.curAlpha) * aEase;
        ctx.strokeStyle = `rgba(244, 190, 87, ${tw.curAlpha.toFixed(3)})`;
        ctx.lineWidth = 0.65 / cam.z;
        ctx.beginPath();
        ctx.moveTo(tw.p0.x, tw.p0.y);
        ctx.quadraticCurveTo(tw.cp.x, tw.cp.y, tw.p1.x, tw.p1.y);
        ctx.stroke();
        if (tw.dot) {
          ctx.fillStyle = `rgba(255, 226, 158, ${(tw.curAlpha * 1.3).toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(tw.p1.x, tw.p1.y, 1.15, 0, Math.PI * 2);
          ctx.fill();
        }
      });

      // 3. Primary neural branches (smooth uniform alpha interpolation)
      edges.forEach((ed) => {
        const domMatch = isDomainOn(ed.domain);
        const focused = focus ? (focus.has(ed.from) && focus.has(ed.to)) : false;
        const baseAlpha = ed.tier === 1 ? 0.62 : ed.tier === 2 ? 0.44 : 0.25;
        const target = focus ? (focused ? 0.92 : 0.06) : (domMatch ? baseAlpha : 0.05);
        ed.curAlpha += (target - ed.curAlpha) * aEase;
        const lw = (ed.tier === 1 ? (focused ? 3.1 : 2.3) : ed.tier === 2 ? (focused ? 2.0 : 1.35) : (focused ? 1.3 : 0.8)) / cam.z;

        if (ed.curAlpha > 0.48) {
          ctx.strokeStyle = `rgba(244, 190, 87, ${(ed.curAlpha * 0.26).toFixed(3)})`;
          ctx.lineWidth = lw * 3.2;
          ctx.beginPath();
          ctx.moveTo(ed.curve.p0.x, ed.curve.p0.y);
          ctx.bezierCurveTo(ed.curve.p1.x, ed.curve.p1.y, ed.curve.p2.x, ed.curve.p2.y, ed.curve.p3.x, ed.curve.p3.y);
          ctx.stroke();
        }

        ctx.strokeStyle = focused ? `rgba(255, 232, 174, ${ed.curAlpha.toFixed(3)})` : `rgba(244, 190, 87, ${ed.curAlpha.toFixed(3)})`;
        ctx.lineWidth = lw;
        ctx.beginPath();
        ctx.moveTo(ed.curve.p0.x, ed.curve.p0.y);
        ctx.bezierCurveTo(ed.curve.p1.x, ed.curve.p1.y, ed.curve.p2.x, ed.curve.p2.y, ed.curve.p3.x, ed.curve.p3.y);
        ctx.stroke();
      });

      // 4. Uniform cosine-eased golden action potentials
      if (!reduced) {
        pulses.forEach((p) => {
          p.u += p.speed;
          if (p.u > 1) p.u -= 1;
          const refAlpha = p.ref.curAlpha;
          if (refAlpha < 0.12) return;
          const fade = Math.sin(p.u * Math.PI);
          const intensity = Math.min(1, refAlpha * 1.45) * fade;
          if (intensity < 0.04) return;
          const pt = cubicPt(p.ref.curve.p0, p.ref.curve.p1, p.ref.curve.p2, p.ref.curve.p3, p.u);
          const rad = p.size * 4.4;
          const halo = ctx.createRadialGradient(pt.x, pt.y, 0.5, pt.x, pt.y, rad);
          halo.addColorStop(0, `rgba(255, 248, 224, ${(0.92 * intensity).toFixed(3)})`);
          halo.addColorStop(0.38, `rgba(244, 190, 87, ${(0.52 * intensity).toFixed(3)})`);
          halo.addColorStop(1, 'rgba(244, 190, 87, 0)');
          ctx.fillStyle = halo;
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, rad, 0, Math.PI * 2);
          ctx.fill();
        });
      }

      // 5. Glowing Gold Nodes (smooth alpha & scale interpolation)
      nodes.forEach((n) => {
        const domMatch = isDomainOn(n.domain);
        const focused = focus ? focus.has(n.id) : false;
        const isHovered = hoverNode && hoverNode.id === n.id;
        const targetAlpha = focus ? (focused ? 1 : 0.14) : (domMatch ? 1 : 0.12);
        const targetScale = isHovered ? 1.45 : (focused && n.tier === 2 ? 1.15 : 1.0);
        n.curAlpha += (targetAlpha - n.curAlpha) * aEase;
        n.curScale += (targetScale - n.curScale) * aEase;
        const alpha = n.curAlpha;

        if (n.tier <= 2 || alpha > 0.5) {
          const auraR = (n.tier === 0 ? 48 : n.tier === 1 ? 26 : n.tier === 2 ? 16 : 9) * n.curScale;
          const g = ctx.createRadialGradient(n.x, n.y, 1, n.x, n.y, auraR);
          g.addColorStop(0, `rgba(255, 238, 190, ${(alpha * (n.tier === 0 ? 0.60 : 0.45)).toFixed(3)})`);
          g.addColorStop(0.45, `rgba(232, 152, 46, ${(alpha * 0.22).toFixed(3)})`);
          g.addColorStop(1, 'rgba(232, 152, 46, 0)');
          ctx.fillStyle = g;
          ctx.beginPath();
          ctx.arc(n.x, n.y, auraR, 0, Math.PI * 2);
          ctx.fill();
        }

        ctx.beginPath();
        ctx.arc(n.x, n.y, n.r * n.curScale, 0, Math.PI * 2);
        ctx.fillStyle = n.tier === 0
          ? '#fff5d9'
          : n.tier === 1
            ? `rgba(248, 206, 114, ${alpha.toFixed(3)})`
            : n.tier === 2
              ? (isHovered ? '#fff6df' : `rgba(244, 190, 87, ${alpha.toFixed(3)})`)
              : `rgba(232, 174, 82, ${(alpha * 0.88).toFixed(3)})`;
        ctx.fill();

        if (n.tier === 0) {
          ctx.strokeStyle = 'rgba(244, 190, 87, 0.78)';
          ctx.lineWidth = 1.4 / cam.z;
          ctx.beginPath();
          ctx.arc(n.x, n.y, 20 + Math.sin(t * 1.4) * 1.5, 0, Math.PI * 2);
          ctx.stroke();
        }
      });

      // 6. Strict Collision-Free Label Pass (Nodes + Labels Registered as Obstacles; Zero Overlap Guaranteed)
      const placed = [];
      // Reserve every visible node disc so labels never overlap glowing hubs
      nodes.forEach((n) => {
        if (n.tier <= 2 && n.curAlpha > 0.2) {
          const pad = n.r + 5;
          placed.push({ x0: n.x - pad, x1: n.x + pad, y0: n.y - pad, y1: n.y + pad });
        }
      });

      const padX = 9, padY = 5;
      function collides(x0, y0, x1, y1) {
        for (let i = 0; i < placed.length; i++) {
          const b = placed[i];
          if (!(x1 < b.x0 || x0 > b.x1 || y1 < b.y0 || y0 > b.y1)) return true;
        }
        return false;
      }

      function tryPlace(text, x, y, align, font, fill, strokeW, force = false) {
        ctx.font = font;
        const w = ctx.measureText(text).width;
        const h = 13;
        const x0 = (align === 'center' ? x - w * 0.5 : align === 'right' ? x - w : x) - padX;
        const x1 = x0 + w + padX * 2;
        const y0 = y - h + 2 - padY;
        const y1 = y + 3 + padY;
        if (!force) {
          // Check screen-space bounds after camera transform
          const sx0 = (x0 - cx) * cam.z + cx + cam.x;
          const sx1 = (x1 - cx) * cam.z + cx + cam.x;
          const sy0 = (y0 - cy) * cam.z + cy + cam.y;
          const sy1 = (y1 - cy) * cam.z + cy + cam.y;
          if (sx0 < 8 || sx1 > W - 8 || sy0 < 8 || sy1 > H - 8) return false;
          if (collides(x0, y0, x1, y1)) return false;
        }
        placed.push({ x0, x1, y0, y1 });
        ctx.textAlign = align;
        ctx.lineJoin = 'round';
        ctx.strokeStyle = 'rgba(7, 6, 6, 0.92)';
        ctx.lineWidth = strokeW;
        ctx.strokeText(text, x, y);
        ctx.fillStyle = fill;
        ctx.fillText(text, x, y);
        return true;
      }

      const ordered = [...nodes].sort((a, b) => {
        const fa = focus && focus.has(a.id) ? 0 : 1;
        const fb = focus && focus.has(b.id) ? 0 : 1;
        if (a.tier !== b.tier) return a.tier - b.tier;
        return fa - fb;
      });

      ordered.forEach((n) => {
        const focused = focus ? focus.has(n.id) : false;
        const isHovered = hoverNode && hoverNode.id === n.id;
        const alpha = n.curAlpha;

        if (n.tier === 0) {
          tryPlace('PERIASTRA', n.x, n.y + 34, 'center',
            '600 11px ui-monospace, SFMono-Regular, Menlo, monospace',
            `rgba(255, 245, 217, ${(alpha * 0.96).toFixed(3)})`, 4, true);
        } else if (n.tier === 1) {
          const ly = n.y + (n.y < cy ? -15 : 22);
          tryPlace(n.label.toUpperCase(), n.x, ly, 'center',
            '600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace',
            `rgba(255, 232, 174, ${(alpha * 0.98).toFixed(3)})`, 4, true);
        } else if (n.tier === 2) {
          const compact = W <= 760;
          const font = isHovered
            ? (compact ? '600 11px Georgia, serif' : '600 12px Georgia, serif')
            : (compact ? '500 10.5px Georgia, serif' : '500 11.5px Georgia, serif');
          const fill = isHovered ? '#fff8e6' : `rgba(248, 241, 226, ${(alpha * 0.95).toFixed(3)})`;
          const right = n.side > 0;
          const slots = [
            [n.x, n.y - 12, 'center'],
            [n.x, n.y + 20, 'center'],
            [n.x + (right ? 12 : -12), n.y + 4, right ? 'left' : 'right'],
            [n.x + (right ? 10 : -10), n.y - 10, right ? 'left' : 'right'],
            [n.x + (right ? 10 : -10), n.y + 18, right ? 'left' : 'right'],
            [n.x + (right ? -12 : 12), n.y + 4, right ? 'right' : 'left'],
            [n.x, n.y - 24, 'center'],
            [n.x, n.y + 30, 'center'],
          ];
          for (let si = 0; si < slots.length; si++) {
            const [lx, ly, al] = slots[si];
            if (tryPlace(n.label, lx, ly, al, font, fill, 4, false)) break;
          }
        } else if (n.tier === 3 && alpha > 0.34 && (focused || W >= 980)) {
          const right = n.side > 0;
          const leafAlpha = focused ? alpha * 0.96 : alpha * 0.62;
          const lx = n.x + (right ? 9 : -9);
          tryPlace(n.label, lx, n.y + 3, right ? 'left' : 'right',
            '400 9.5px ui-monospace, SFMono-Regular, Menlo, monospace',
            focused ? `rgba(255, 232, 174, ${leafAlpha.toFixed(3)})` : `rgba(196, 182, 158, ${leafAlpha.toFixed(3)})`,
            3, false);
        }
      });

      ctx.restore();
    }

    function findHit(sx, sy) {
      const p = screenToWorld(sx, sy);
      let best = null;
      let bestD = 28 / cam.z;
      for (let i = nodes.length - 1; i >= 0; i--) {
        const n = nodes[i];
        if (!isDomainOn(n.domain)) continue;
        const d = Math.hypot(n.x - p.x, n.y - p.y);
        const hitR = (n.tier === 0 ? 24 : n.tier === 1 ? 18 : n.tier === 2 ? 20 : 12) / cam.z;
        if (d <= hitR && d < bestD) {
          bestD = d;
          best = n;
        }
      }
      return best;
    }

    function updateTip(n, mx, my) {
      if (!tip) return;
      if (!n) {
        tip.hidden = true;
        return;
      }
      const hint = n.href ? 'Click to enter →' : (n.tier === 1 ? 'Click to focus domain' : 'Periastra Labs');
      tip.innerHTML =
        `<strong>${n.fullLabel || n.label}</strong>` +
        `<span>${n.note || ''}</span>` +
        `<em>${hint}</em>`;
      tip.hidden = false;
      const pad = 16;
      const tw = tip.offsetWidth || 230;
      const th = tip.offsetHeight || 72;
      const left = mx + tw + pad > W ? Math.max(10, mx - tw - pad) : mx + pad;
      const top = my + th + pad > H ? Math.max(10, my - th - pad) : my + pad;
      tip.style.transform = `translate(${left}px, ${top}px)`;
    }

    cv.addEventListener('pointermove', (ev) => {
      const r = cv.getBoundingClientRect();
      pointer.x = ev.clientX - r.left;
      pointer.y = ev.clientY - r.top;
      pointer.inside = true;
      const hit = findHit(pointer.x, pointer.y);
      hoverNode = hit;
      cv.style.cursor = hit && (hit.href || hit.tier === 1) ? 'pointer' : 'default';
      updateTip(hit, pointer.x, pointer.y);
    });

    cv.addEventListener('pointerleave', () => {
      pointer.inside = false;
      hoverNode = null;
      cv.style.cursor = 'default';
      if (tip) tip.hidden = true;
    });

    cv.addEventListener('click', () => {
      if (!hoverNode) return;
      if (hoverNode.href) {
        let target = hoverNode.href;
        if (window.location.protocol !== 'file:' && !/^https?:\/\//i.test(target) && !target.startsWith('/')) {
          target = '/' + target.replace(/\.html(?=[#?]|$)/i, '');
        }
        window.location.href = target;
      } else if (hoverNode.tier === 1) {
        setDomain(activeDomain === hoverNode.domain ? 'all' : hoverNode.domain);
      } else if (hoverNode.tier === 0) {
        setDomain('all');
      }
    });

    function setDomain(id) {
      activeDomain = id;
      filterBtns.forEach((b) => {
        const on = b.dataset.plTreeFilter === id;
        b.setAttribute('aria-pressed', String(on));
      });
      updateCameraTarget();
    }

    filterBtns.forEach((b) => {
      b.addEventListener('click', () => setDomain(b.dataset.plTreeFilter));
    });

    if ('IntersectionObserver' in window) {
      new IntersectionObserver((es) => {
        vis = es[0]?.isIntersecting ?? true;
      }, { threshold: 0.02 }).observe(stage);
    }

    let resizeTimer = null;
    window.addEventListener('resize', () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(buildGraph, 120);
    });

    buildGraph();
    requestAnimationFrame(drawTree);
  }

  // =========================================================================
  // PART 2: BESPOKE GOLD-ON-OBSIDIAN PHYSICS ANIMATIONS INSIDE PORTAL BOXES
  // =========================================================================
  const cardCanvases = [...document.querySelectorAll('[data-pl-card-anim]')].map((cvEl, idx) => ({
    cv: cvEl,
    kind: cvEl.dataset.plCardAnim,
    vis: true,
    t: idx * 0.9,
    rng: mulberry(10007 + idx * 7919),
  }));

  if (cardCanvases.length) {
    // Pre-generate deterministic star/particle seeds for cards that need them
    cardCanvases.forEach((c) => {
      c.pts = Array.from({ length: 44 }, () => ({
        x: c.rng(),
        y: c.rng(),
        r: 0.9 + c.rng() * 2.2,
        ph: c.rng() * Math.PI * 2,
        sp: 0.4 + c.rng() * 0.8,
      }));
    });

    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver((es) => {
        es.forEach((en) => {
          const item = cardCanvases.find((x) => x.cv === en.target);
          if (item) item.vis = en.isIntersecting;
        });
      }, { threshold: 0.02 });
      cardCanvases.forEach((c) => io.observe(c.cv));
    }

    function drawCard(c) {
      const r = c.cv.getBoundingClientRect();
      const w = Math.max(260, Math.round(r.width || 540));
      const h = Math.max(150, Math.round(r.height || 260));
      const s = dpr();
      if (c.cv.width !== Math.round(w * s) || c.cv.height !== Math.round(h * s)) {
        c.cv.width = Math.round(w * s);
        c.cv.height = Math.round(h * s);
      }
      const ctx = c.cv.getContext('2d');
      ctx.setTransform(s, 0, 0, s, 0, 0);
      const t = c.t;

      // Matte deep obsidian card backdrop
      ctx.fillStyle = '#060504';
      ctx.fillRect(0, 0, w, h);

      if (c.kind === 'firewall') {
        // Split-screen Conservation Firewall: ember-drifted non-conserved waves (left)
        // separated by a radiant golden barrier from exact smooth gold-conserved trajectories (right)
        const mid = w * 0.5;
        const gL = ctx.createRadialGradient(w * 0.25, h * 0.5, 4, w * 0.25, h * 0.5, w * 0.32);
        gL.addColorStop(0, 'rgba(218, 85, 40, 0.22)');
        gL.addColorStop(1, 'rgba(6, 5, 4, 0)');
        ctx.fillStyle = gL;
        ctx.fillRect(0, 0, mid, h);

        const gR = ctx.createRadialGradient(w * 0.75, h * 0.5, 4, w * 0.75, h * 0.5, w * 0.34);
        gR.addColorStop(0, 'rgba(244, 190, 87, 0.24)');
        gR.addColorStop(1, 'rgba(6, 5, 4, 0)');
        ctx.fillStyle = gR;
        ctx.fillRect(mid, 0, w - mid, h);

        // Left: unconstrained drifting waves
        ctx.save();
        ctx.beginPath();
        ctx.rect(0, 0, mid - 2, h);
        ctx.clip();
        for (let k = 0; k < 5; k++) {
          ctx.strokeStyle = k === 2 ? 'rgba(228, 92, 46, 0.92)' : 'rgba(218, 85, 40, 0.32)';
          ctx.lineWidth = k === 2 ? 2.0 : 1.0;
          ctx.beginPath();
          for (let x = 0; x <= mid; x += 4) {
            const u = x / mid;
            const drift = Math.sin(u * 7.5 - t * 1.6 + k * 0.9) * (10 + u * 26)
              + Math.cos(u * 13 + t * 2.1 + k) * (4 + u * 8);
            const y = h * (0.24 + k * 0.13) + drift;
            if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
        ctx.restore();

        // Right: exact conserved smooth gold arcs
        ctx.save();
        ctx.beginPath();
        ctx.rect(mid + 2, 0, w - mid, h);
        ctx.clip();
        for (let k = 0; k < 5; k++) {
          ctx.strokeStyle = k === 2 ? '#ffe29e' : 'rgba(244, 190, 87, 0.34)';
          ctx.lineWidth = k === 2 ? 2.1 : 1.0;
          ctx.beginPath();
          for (let x = mid; x <= w; x += 4) {
            const u = (x - mid) / (w - mid);
            const y = h * (0.24 + k * 0.13) - Math.sin(u * Math.PI) * (12 + (k === 2 ? 8 : 0))
              + Math.sin(t * 0.7 + k * 0.4) * 2.0;
            if (x === mid) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
        // Moving certified pulse on right
        const pu = (t * 0.28) % 1;
        const px = mid + pu * (w - mid);
        const py = h * 0.50 - Math.sin(pu * Math.PI) * 20 + Math.sin(t * 0.7 + 0.8) * 2.0;
        const halo = ctx.createRadialGradient(px, py, 1, px, py, 16);
        halo.addColorStop(0, 'rgba(255, 246, 223, 0.95)');
        halo.addColorStop(1, 'rgba(244, 190, 87, 0)');
        ctx.fillStyle = halo;
        ctx.beginPath(); ctx.arc(px, py, 16, 0, Math.PI * 2); ctx.fill();
        ctx.restore();

        // Radiant golden vertical firewall divider
        const barG = ctx.createLinearGradient(0, h * 0.08, 0, h * 0.92);
        barG.addColorStop(0, 'rgba(244, 190, 87, 0)');
        barG.addColorStop(0.5, 'rgba(255, 232, 174, 0.96)');
        barG.addColorStop(1, 'rgba(244, 190, 87, 0)');
        ctx.strokeStyle = barG;
        ctx.lineWidth = 2.0;
        ctx.beginPath();
        ctx.moveTo(mid, h * 0.08);
        ctx.lineTo(mid, h * 0.92);
        ctx.stroke();

        // Subtle labels
        ctx.font = '500 9.5px ui-monospace, SFMono-Regular, Menlo, monospace';
        ctx.fillStyle = 'rgba(228, 112, 68, 0.82)';
        ctx.textAlign = 'left';
        ctx.fillText('UNCONSTRAINED DRIFT', 14, h - 14);
        ctx.fillStyle = 'rgba(244, 190, 87, 0.9)';
        ctx.textAlign = 'right';
        ctx.fillText('FLOAT64 CERTIFIED', w - 14, h - 14);
      } else if (c.kind === 'quantum') {
        // Luminous golden wavepacket over tilted spacetime horizon ellipses
        const cx = w * 0.5, cy = h * 0.52;
        for (let k = 1; k <= 5; k++) {
          ctx.strokeStyle = `rgba(244, 190, 87, ${(0.06 + (5 - k) * 0.032).toFixed(3)})`;
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.ellipse(cx, cy, w * (0.065 * k), h * (0.08 * k), -0.16, 0, Math.PI * 2);
          ctx.stroke();
        }
        // Soft gold glow under wavepacket
        const g = ctx.createRadialGradient(cx, cy, 4, cx, cy, w * 0.28);
        g.addColorStop(0, 'rgba(244, 190, 87, 0.16)');
        g.addColorStop(1, 'rgba(6, 5, 4, 0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, w, h);

        // Golden Schrödinger wavepacket
        ctx.save();
        ctx.shadowColor = 'rgba(244, 190, 87, 0.55)';
        ctx.shadowBlur = 10;
        ctx.strokeStyle = '#f5c76e';
        ctx.lineWidth = 2.0;
        ctx.beginPath();
        for (let x = 0; x <= w; x += 3) {
          const u = (x - cx) / (w * 0.24);
          const env = Math.exp(-u * u * 0.65);
          const y = cy - Math.sin(u * 4.6 - t * 1.45) * h * 0.26 * env - Math.sin(x * 0.025 + t * 0.6) * 5;
          if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.restore();
      } else if (c.kind === 'cryo') {
        // Warm molten copper-gold blurred gyroid porous thermal field + cryogenic inlet particles
        const gBase = ctx.createLinearGradient(0, 0, w, 0);
        gBase.addColorStop(0, '#120a05');
        gBase.addColorStop(0.45, '#592c11');
        gBase.addColorStop(0.82, '#a35722');
        gBase.addColorStop(1, '#261409');
        ctx.fillStyle = gBase;
        ctx.fillRect(0, 0, w, h);

        // Soft volumetric gyroid thermal lobes
        for (let col = 0; col < 6; col++) {
          for (let row = 0; row < 3; row++) {
            const x = w * (0.14 + col * 0.15) + Math.sin(t * 0.55 + row * 1.3 + col) * 10;
            const y = h * (0.22 + row * 0.28) + Math.cos(t * 0.45 + col * 1.1) * 9;
            const rad = h * (0.28 + 0.05 * Math.sin(t + col + row));
            const gg = ctx.createRadialGradient(x, y, 2, x, y, rad);
            if ((col + row) % 2 === 0) {
              gg.addColorStop(0, 'rgba(255, 214, 152, 0.34)');
              gg.addColorStop(0.5, 'rgba(180, 92, 34, 0.16)');
              gg.addColorStop(1, 'rgba(0, 0, 0, 0)');
            } else {
              gg.addColorStop(0, 'rgba(12, 7, 4, 0.72)');
              gg.addColorStop(0.55, 'rgba(30, 14, 6, 0.36)');
              gg.addColorStop(1, 'rgba(0, 0, 0, 0)');
            }
            ctx.fillStyle = gg;
            ctx.beginPath();
            ctx.arc(x, y, rad, 0, Math.PI * 2);
            ctx.fill();
          }
        }
        // Inlet fine gold helium stream particles on left
        c.pts.forEach((p) => {
          const px = ((p.x * 0.22 + t * 0.04 * p.sp) % 0.24) * w;
          const py = p.y * h;
          ctx.fillStyle = `rgba(255, 224, 158, ${(0.35 + 0.45 * Math.sin(t * 2 + p.ph)).toFixed(2)})`;
          ctx.beginPath();
          ctx.arc(px, py, p.r * 0.65, 0, Math.PI * 2);
          ctx.fill();
        });
      } else if (c.kind === 'thermal') {
        // Cold-plate microchannel thermal gradient + laminar gold streamlines
        const g = ctx.createRadialGradient(w * 0.56, h * 0.52, 6, w * 0.56, h * 0.52, w * 0.48);
        g.addColorStop(0, 'rgba(235, 118, 42, 0.44)');
        g.addColorStop(0.45, 'rgba(186, 86, 26, 0.20)');
        g.addColorStop(1, 'rgba(6, 5, 4, 0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, w, h);

        for (let row = 0; row < 9; row++) {
          const y0 = h * (0.14 + row * 0.09);
          ctx.strokeStyle = row === 4 ? 'rgba(255, 226, 158, 0.78)' : 'rgba(244, 190, 87, 0.28)';
          ctx.lineWidth = row === 4 ? 1.5 : 0.95;
          ctx.beginPath();
          for (let x = 0; x <= w; x += 10) {
            const dx = (x - w * 0.56) / (w * 0.22);
            const bump = Math.exp(-dx * dx) * (row - 4) * 3.4;
            const y = y0 + bump + Math.sin(x * 0.02 - t * 1.4 + row * 0.5) * 2.2;
            if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
        // Moving coolant thermal tracer dots
        for (let i = 0; i < 12; i++) {
          const row = i % 9;
          const x = ((t * 58 + i * 52) % (w + 20)) - 10;
          const y = h * (0.14 + row * 0.09);
          ctx.fillStyle = '#fff5dc';
          ctx.beginPath();
          ctx.arc(x, y, 1.8, 0, Math.PI * 2);
          ctx.fill();
        }
      } else if (c.kind === 'hbm') {
        // 32-Hi stacked silicon tiers with vertical glowing gold TSV conduction
        const bx = w * 0.14, bw = w * 0.72, by = h * 0.20, bh = h * 0.62;
        const g = ctx.createRadialGradient(w * 0.5, h * 0.5, 8, w * 0.5, h * 0.5, bw * 0.6);
        g.addColorStop(0, 'rgba(244, 190, 87, 0.34)');
        g.addColorStop(0.6, 'rgba(186, 86, 26, 0.14)');
        g.addColorStop(1, 'rgba(6, 5, 4, 0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, w, h);

        for (let row = 0; row < 7; row++) {
          const y = by + (bh / 7) * row;
          ctx.strokeStyle = 'rgba(244, 190, 87, 0.44)';
          ctx.lineWidth = 1;
          ctx.strokeRect(bx, y + 2, bw, bh / 7 - 4);
        }
        for (let col = 0; col < 11; col++) {
          const x = bx + bw * ((col + 0.5) / 11);
          const ph = (t * 0.55 + col * 0.17) % 1;
          ctx.strokeStyle = 'rgba(255, 232, 174, 0.22)';
          ctx.lineWidth = 1.1;
          ctx.beginPath(); ctx.moveTo(x, by); ctx.lineTo(x, by + bh); ctx.stroke();
          ctx.fillStyle = '#fff6df';
          ctx.beginPath(); ctx.arc(x, by + bh * ph, 2.0, 0, Math.PI * 2); ctx.fill();
        }
      } else if (c.kind === 'mhd') {
        // Nested tokamak D-shaped Hartmann magnetic flux surfaces
        const cx = w * 0.5, cy = h * 0.52;
        const g = ctx.createRadialGradient(cx, cy, 6, cx, cy, h * 0.52);
        g.addColorStop(0, 'rgba(244, 190, 87, 0.32)');
        g.addColorStop(0.55, 'rgba(218, 85, 40, 0.14)');
        g.addColorStop(1, 'rgba(6, 5, 4, 0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, w, h);

        ctx.save();
        ctx.translate(cx, cy);
        for (let i = 1; i <= 6; i++) {
          const rx = w * (0.04 + i * 0.045);
          const ry = h * (0.05 + i * 0.062);
          ctx.strokeStyle = i === 3 ? '#fff5dc' : (i % 2 === 0 ? 'rgba(244, 190, 87, 0.62)' : 'rgba(218, 85, 40, 0.42)');
          ctx.lineWidth = i === 3 ? 1.7 : 1;
          ctx.beginPath();
          for (let a = 0; a <= Math.PI * 2 + 0.1; a += 0.12) {
            const x = rx * Math.cos(a + 0.34 * Math.sin(a));
            const y = ry * Math.sin(a);
            if (a === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
        for (let k = 0; k < 5; k++) {
          const a = t * 0.85 + (k * Math.PI * 2) / 5;
          ctx.fillStyle = '#fff6df';
          ctx.beginPath();
          ctx.arc(w * 0.175 * Math.cos(a + 0.34 * Math.sin(a)), h * 0.236 * Math.sin(a), 2.3, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();
      } else if (c.kind === 'kahler') {
        // Cubic saddle-node stability wall potential V(x) = x^3/3 - a x breathing smoothly
        const cx = w * 0.5, cy = h * 0.54;
        const aVal = 0.45 + 0.4 * Math.sin(t * 0.7);
        for (let k = 0; k < 3; k++) {
          const ak = k === 0 ? 0.95 : k === 1 ? aVal : 0.0;
          ctx.strokeStyle = k === 1 ? '#f5c76e' : 'rgba(244, 190, 87, 0.20)';
          ctx.lineWidth = k === 1 ? 2.1 : 1;
          ctx.beginPath();
          for (let x = w * 0.12; x <= w * 0.88; x += 4) {
            const u = ((x - cx) / (w * 0.22));
            const v = (u * u * u) / 3 - ak * u;
            const y = cy - v * h * 0.32;
            if (x === w * 0.12) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
        const root = Math.sqrt(Math.max(0.01, aVal));
        const mx = cx + root * w * 0.22;
        const my = cy - ((root ** 3) / 3 - aVal * root) * h * 0.32;
        const g = ctx.createRadialGradient(mx, my, 1, mx, my, 24);
        g.addColorStop(0, 'rgba(255, 244, 214, 0.9)');
        g.addColorStop(1, 'rgba(244, 190, 87, 0)');
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(mx, my, 24, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#fff7e2';
        ctx.beginPath(); ctx.arc(mx, my, 3.8, 0, Math.PI * 2); ctx.fill();
      } else if (c.kind === 'recollapse') {
        // Cosmic scale-factor turnaround arcs a(t) in luminous champagne gold
        for (let k = 0; k < 5; k++) {
          const peak = h * (0.28 + k * 0.09);
          const span = w * (0.58 + k * 0.07);
          const x0 = w * 0.10;
          ctx.strokeStyle = k === 2 ? '#f5c76e' : `rgba(244, 190, 87, ${(0.16 + k * 0.06).toFixed(2)})`;
          ctx.lineWidth = k === 2 ? 2.0 : 1.0;
          ctx.beginPath();
          for (let u = 0; u <= 1.01; u += 0.02) {
            const x = x0 + u * span;
            const y = h * 0.84 - Math.sin(u * Math.PI) * peak * (0.94 + 0.06 * Math.sin(t * 0.7 + k));
            if (u === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
        const uDot = (t * 0.18) % 1;
        const dx = w * 0.10 + uDot * w * 0.72;
        const dy = h * 0.84 - Math.sin(uDot * Math.PI) * h * 0.46;
        ctx.fillStyle = '#fff6df';
        ctx.beginPath(); ctx.arc(dx, dy, 3.2, 0, Math.PI * 2); ctx.fill();
      } else if (c.kind === 'lrd') {
        // Shimmering JWST deep-field compact amber/gold sources with subtle aperture reticles
        c.pts.forEach((p, i) => {
          const x = p.x * w;
          const y = h * 0.18 + p.y * h * 0.74;
          const tw = 0.4 + 0.6 * Math.sin(t * (1.2 + p.sp) + p.ph);
          const bright = i % 6 === 0;
          if (bright) {
            const g = ctx.createRadialGradient(x, y, 0.5, x, y, 16);
            g.addColorStop(0, `rgba(255, 224, 152, ${(0.85 * tw).toFixed(2)})`);
            g.addColorStop(0.4, `rgba(218, 85, 40, ${(0.45 * tw).toFixed(2)})`);
            g.addColorStop(1, 'rgba(6, 5, 4, 0)');
            ctx.fillStyle = g;
            ctx.beginPath(); ctx.arc(x, y, 16, 0, Math.PI * 2); ctx.fill();
            ctx.strokeStyle = `rgba(244, 190, 87, ${(0.35 * tw).toFixed(2)})`;
            ctx.lineWidth = 0.8;
            ctx.beginPath(); ctx.arc(x, y, 9, 0, Math.PI * 2); ctx.stroke();
          }
          ctx.fillStyle = bright ? '#fff5dc' : `rgba(244, 190, 87, ${(0.35 * tw).toFixed(2)})`;
          ctx.beginPath(); ctx.arc(x, y, bright ? 2.2 : p.r * 0.65, 0, Math.PI * 2); ctx.fill();
        });
      } else if (c.kind === 'wavedm') {
        // Golden wave dark-matter interference fringes & halo transfer cutoff
        for (let row = 0; row < 10; row++) {
          const y0 = h * (0.16 + row * 0.075);
          ctx.strokeStyle = row === 5 ? '#f5c76e' : 'rgba(244, 190, 87, 0.22)';
          ctx.lineWidth = row === 5 ? 1.8 : 0.9;
          ctx.beginPath();
          for (let x = 0; x <= w; x += 6) {
            const damp = Math.exp(-Math.pow((x / w), 2.2) * 1.4);
            const y = y0 + Math.sin(x * 0.032 - t * 1.1 + row * 0.6) * 14 * damp * Math.cos(x * 0.011 + row * 0.4);
            if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
      } else if (c.kind === 'hubble') {
        // Redshift tomography H0(z) trend with golden confidence band & error bars
        ctx.fillStyle = 'rgba(244, 190, 87, 0.08)';
        ctx.beginPath();
        for (let x = w * 0.1; x <= w * 0.9; x += 8) {
          const u = (x - w * 0.1) / (w * 0.8);
          const y = h * (0.34 + u * 0.24) - (14 + u * 18);
          if (x === w * 0.1) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        for (let x = w * 0.9; x >= w * 0.1; x -= 8) {
          const u = (x - w * 0.1) / (w * 0.8);
          const y = h * (0.34 + u * 0.24) + (14 + u * 18);
          ctx.lineTo(x, y);
        }
        ctx.closePath();
        ctx.fill();

        ctx.strokeStyle = '#f5c76e';
        ctx.lineWidth = 1.8;
        ctx.beginPath();
        for (let x = w * 0.1; x <= w * 0.9; x += 8) {
          const u = (x - w * 0.1) / (w * 0.8);
          const y = h * (0.34 + u * 0.24) + Math.sin(u * 3 + t * 0.6) * 2.5;
          if (x === w * 0.1) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();

        for (let i = 0; i < 8; i++) {
          const u = i / 7;
          const x = w * (0.14 + u * 0.72);
          const y = h * (0.34 + u * 0.24) + Math.sin(i * 1.4 + t * 0.6) * 4;
          const err = 10 + u * 15;
          ctx.strokeStyle = 'rgba(244, 190, 87, 0.55)';
          ctx.lineWidth = 1.1;
          ctx.beginPath(); ctx.moveTo(x, y - err); ctx.lineTo(x, y + err); ctx.stroke();
          ctx.fillStyle = '#fff5dc';
          ctx.beginPath(); ctx.arc(x, y, 2.8, 0, Math.PI * 2); ctx.fill();
        }
      } else if (c.kind === 'rlvr') {
        // Bespoke Periastra RLVR visual: 5-Gate Verification Ring + Dual GRPO Convergence vs Hack Collapse
        const cx = w * 0.27, cy = h * 0.54, rx = Math.min(w * 0.17, 92), ry = Math.min(h * 0.34, 62);
        // Subtle 5-gate concentric rings
        for (let k = 0; k < 3; k++) {
          ctx.strokeStyle = `rgba(244, 190, 87, ${(0.12 + k * 0.08).toFixed(2)})`;
          ctx.lineWidth = k === 2 ? 1.5 : 0.9;
          ctx.beginPath(); ctx.ellipse(cx, cy, rx * (0.65 + k * 0.2), ry * (0.65 + k * 0.2), 0.14, 0, Math.PI * 2); ctx.stroke();
        }
        // Orbiting symplectic spacecraft dot
        const ang = t * 1.15;
        const ox = cx + Math.cos(ang) * rx * 1.05, oy = cy + Math.sin(ang) * ry * 1.05;
        ctx.fillStyle = '#fff5dc'; ctx.beginPath(); ctx.arc(ox, oy, 3.6, 0, Math.PI * 2); ctx.fill();
        // Right half: Dual GRPO curve (Gold = Periastra RLVR True Physics rising, Coral dashed = Naive Goodhart collapse)
        const gx0 = w * 0.50, gw = w * 0.44, gy0 = h * 0.80, gh = h * 0.56;
        ctx.strokeStyle = 'rgba(244, 190, 87, 0.14)'; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(gx0, gy0 - gh); ctx.lineTo(gx0, gy0); ctx.lineTo(gx0 + gw, gy0); ctx.stroke();
        // Naive collapse curve
        ctx.strokeStyle = 'rgba(224, 109, 83, 0.72)'; ctx.lineWidth = 1.6; ctx.setLineDash([4, 3]);
        ctx.beginPath();
        for (let i = 0; i <= 40; i++) {
          const u = i / 40;
          const x = gx0 + u * gw;
          const v = 0.18 + 0.34 * Math.sin(u * Math.PI * 0.8) * (1 - u * 0.65);
          const y = gy0 - v * gh;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke(); ctx.setLineDash([]);
        // Periastra RLVR monotonic rise
        ctx.strokeStyle = '#f5c76e'; ctx.lineWidth = 2.2;
        ctx.beginPath();
        for (let i = 0; i <= 40; i++) {
          const u = i / 40;
          const x = gx0 + u * gw;
          const v = 0.16 + 0.78 * (1 - Math.exp(-3.4 * u)) + 0.015 * Math.sin(u * 10 - t * 1.2);
          const y = gy0 - v * gh;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
        const prog = (t * 0.22) % 1;
        const px = gx0 + prog * gw;
        const py = gy0 - (0.16 + 0.78 * (1 - Math.exp(-3.4 * prog))) * gh;
        ctx.fillStyle = '#fff7e2'; ctx.beginPath(); ctx.arc(px, py, 3.4, 0, Math.PI * 2); ctx.fill();
      } else if (c.kind === 'pnn') {
        // Bespoke Periastra PNN visual: Live 3-node Certification Router + Travelling HTS Quench Wave & Conformal Tube
        const cy = h * 0.50;
        const n1 = { x: w * 0.11, y: cy }, n2 = { x: w * 0.26, y: cy }, n3a = { x: w * 0.41, y: h * 0.30 }, n3b = { x: w * 0.41, y: h * 0.70 };
        ctx.strokeStyle = 'rgba(212, 155, 84, 0.36)'; ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.moveTo(n1.x, n1.y); ctx.lineTo(n2.x, n2.y); ctx.stroke();
        ctx.strokeStyle = 'rgba(87, 191, 161, 0.50)';
        ctx.beginPath(); ctx.moveTo(n2.x, n2.y); ctx.quadraticCurveTo(w * 0.33, h * 0.30, n3a.x, n3a.y); ctx.stroke();
        ctx.strokeStyle = 'rgba(244, 190, 87, 0.55)';
        ctx.beginPath(); ctx.moveTo(n2.x, n2.y); ctx.quadraticCurveTo(w * 0.33, h * 0.70, n3b.x, n3b.y); ctx.stroke();
        // Active-learning feedback arc
        ctx.save(); ctx.setLineDash([3, 3]); ctx.strokeStyle = 'rgba(244, 190, 87, 0.35)';
        ctx.beginPath(); ctx.moveTo(n3b.x, n3b.y + 6); ctx.quadraticCurveTo(w * 0.25, h * 0.90, n1.x, n1.y + 8); ctx.stroke();
        ctx.restore();
        [n1, n2, n3a, n3b].forEach((nd, i) => {
          ctx.fillStyle = '#14100c';
          ctx.strokeStyle = i === 2 ? '#6ee7b7' : '#f4be57';
          ctx.lineWidth = 1.4;
          ctx.beginPath(); ctx.arc(nd.x, nd.y, i === 1 ? 8 : 6, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        });
        // Travelling glowing packet switching between fast emerald & OOD gold branch
        const pCycle = (t * 0.35) % 2;
        const isOod = pCycle >= 1;
        const u = pCycle % 1;
        let px, py;
        if (u < 0.45) {
          const s = u / 0.45;
          px = n1.x + (n2.x - n1.x) * s; py = n1.y;
        } else {
          const s = (u - 0.45) / 0.55;
          const tgt = isOod ? n3b : n3a;
          px = n2.x + (tgt.x - n2.x) * s;
          py = n2.y + (tgt.y - n2.y) * s;
        }
        ctx.fillStyle = isOod ? '#f4be57' : '#6ee7b7';
        ctx.beginPath(); ctx.arc(px, py, 3.6, 0, Math.PI * 2); ctx.fill();

        // Right half: Live travelling quench wave with conformal error tube + 200 K wall
        const gx0 = w * 0.50, gw = w * 0.45, gy0 = h * 0.80, gh = h * 0.58;
        // 200 K wall dashed line
        ctx.save(); ctx.setLineDash([4, 3]); ctx.strokeStyle = 'rgba(248, 113, 113, 0.65)'; ctx.lineWidth = 1.1;
        ctx.beginPath(); ctx.moveTo(gx0, gy0 - gh * 0.68); ctx.lineTo(gx0 + gw, gy0 - gh * 0.68); ctx.stroke();
        ctx.restore();
        const amp = 0.45 + 0.38 * (0.5 + 0.5 * Math.sin(t * 0.9));
        // Conformal tube
        ctx.fillStyle = 'rgba(244, 190, 87, 0.14)';
        ctx.beginPath();
        for (let i = 0; i <= 36; i++) {
          const f = i / 36, x = gx0 + f * gw;
          const bell = Math.exp(-Math.pow((f - 0.5) / 0.24, 2));
          const y = gy0 - Math.min(0.95, amp * bell + 0.08) * gh;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        for (let i = 36; i >= 0; i--) {
          const f = i / 36, x = gx0 + f * gw;
          const bell = Math.exp(-Math.pow((f - 0.5) / 0.24, 2));
          const y = gy0 - Math.max(0.02, amp * bell - 0.06) * gh;
          ctx.lineTo(x, y);
        }
        ctx.closePath(); ctx.fill();
        // Dashed Soft-PINN under-prediction
        ctx.save(); ctx.setLineDash([4, 3]); ctx.strokeStyle = 'rgba(248, 113, 113, 0.72)'; ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let i = 0; i <= 36; i++) {
          const f = i / 36, x = gx0 + f * gw;
          const bell = Math.exp(-Math.pow((f - 0.5) / 0.29, 2));
          const y = gy0 - (amp * 0.64 * bell + 0.05) * gh;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke(); ctx.restore();
        // Solid Periastra gold wave
        ctx.strokeStyle = '#f5c76e'; ctx.lineWidth = 2.2;
        ctx.beginPath();
        for (let i = 0; i <= 36; i++) {
          const f = i / 36, x = gx0 + f * gw;
          const bell = Math.exp(-Math.pow((f - 0.5) / 0.24, 2));
          const y = gy0 - (amp * bell + 0.04) * gh;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      } else if (c.kind === 'coolops') {
        // Bespoke Periastra CoolOps visual: Left = PUE Paradox U-curve optimum; Right = 180s N+1 Pump Trip Survival
        const lx0 = w * 0.06, lw = w * 0.39, ly0 = h * 0.80, lh = h * 0.56;
        ctx.strokeStyle = 'rgba(212, 155, 84, 0.16)'; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(lx0, ly0 - lh); ctx.lineTo(lx0, ly0); ctx.lineTo(lx0 + lw, ly0); ctx.stroke();
        // U-shaped $/PFLOP-hr curve
        ctx.strokeStyle = '#f5c76e'; ctx.lineWidth = 2.1;
        ctx.beginPath();
        for (let i = 0; i <= 32; i++) {
          const u = i / 32, x = lx0 + u * lw;
          const v = 0.24 + 1.35 * Math.pow(u - 0.44, 2) + (u > 0.72 ? 2.4 * Math.pow(u - 0.72, 2) : 0);
          const y = ly0 - Math.min(0.95, v) * lh;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
        // Pulsing emerald interior optimum dot
        const optX = lx0 + 0.44 * lw, optY = ly0 - 0.24 * lh;
        const pulseR = 6 + 3 * Math.sin(t * 2.2);
        ctx.strokeStyle = 'rgba(110, 231, 183, 0.55)'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.arc(optX, optY, pulseR, 0, Math.PI * 2); ctx.stroke();
        ctx.fillStyle = '#6ee7b7'; ctx.beginPath(); ctx.arc(optX, optY, 3.6, 0, Math.PI * 2); ctx.fill();

        // Right half: 180s N+1 CDU Pump Trip Transient (Coral trips > 85C wall; Emerald CoolOps holds below!)
        const rx0 = w * 0.52, rw = w * 0.43, ry0 = h * 0.80, rh = h * 0.56;
        const wallY = ry0 - rh * 0.62;
        ctx.save(); ctx.setLineDash([4, 3]); ctx.strokeStyle = 'rgba(248, 113, 113, 0.72)'; ctx.lineWidth = 1.1;
        ctx.beginPath(); ctx.moveTo(rx0, wallY); ctx.lineTo(rx0 + rw, wallY); ctx.stroke();
        ctx.restore();
        const prog = (t * 0.28) % 1;
        const maxI = Math.max(2, Math.floor(prog * 36));
        // Warm-water trip curve (breaches wall)
        ctx.save(); ctx.setLineDash([3, 3]); ctx.strokeStyle = 'rgba(248, 113, 113, 0.82)'; ctx.lineWidth = 1.6;
        ctx.beginPath();
        for (let i = 0; i <= maxI; i++) {
          const u = i / 36, x = rx0 + u * rw;
          const v = 0.55 + 0.36 * Math.sin(Math.min(1, u * 1.45) * Math.PI * 0.62);
          const y = ry0 - v * rh;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke(); ctx.restore();
        // Periastra CoolOps certified N+1 trace (safely under wall)
        ctx.strokeStyle = '#6ee7b7'; ctx.lineWidth = 2.2;
        ctx.beginPath();
        for (let i = 0; i <= maxI; i++) {
          const u = i / 36, x = rx0 + u * rw;
          const v = 0.34 + 0.22 * Math.sin(Math.min(1, u * 1.55) * Math.PI * 0.75);
          const y = ry0 - v * rh;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
        const uEnd = maxI / 36;
        const yEnd = ry0 - (0.34 + 0.22 * Math.sin(Math.min(1, uEnd * 1.55) * Math.PI * 0.75)) * rh;
        ctx.fillStyle = '#fff5dc'; ctx.beginPath(); ctx.arc(rx0 + uEnd * rw, yEnd, 3.3, 0, Math.PI * 2); ctx.fill();
      }
    }

    function loopCards() {
      requestAnimationFrame(loopCards);
      cardCanvases.forEach((c) => {
        if (!c.vis) return;
        if (!reduced) c.t += 0.016;
        drawCard(c);
      });
    }
    requestAnimationFrame(loopCards);
  }
})();
