/* Periastra Labs — Deep Glowing Gold-on-Matte-Black Neural Research Tree
   Data-driven from #pl-tree-data (built from content/periastra_lab.json).
   Architecture:
   - Central radiant Periastra Core branching organically into 4 massive neural quadrants
   - 4 Domain Trunks -> 17 Project/Solver Hubs -> 64 Governing-Physics Leaves -> 128+ Fine Dendritic Filaments
   - 18 Cross-Domain Synaptic Bridges weaving conservation laws, FNOs, MCMC & symmetries across hemispheres
   - Live golden action-potential light pulses flowing smoothly across axons and synapses
   - Full hover ancestry/subtree illumination, glass-obsidian tooltip, domain spotlight filter & click-to-enter
*/
(() => {
  'use strict';

  const dataEl = document.getElementById('pl-tree-data');
  const stage = document.querySelector('[data-pl-tree-stage]');
  const cv = stage?.querySelector('canvas');
  const tip = stage?.querySelector('[data-pl-tree-tip]');
  const statusEl = document.querySelector('[data-pl-tree-status]');
  const filterBtns = [...document.querySelectorAll('[data-pl-tree-filter]')];
  if (!dataEl || !stage || !cv) return;

  const treeData = JSON.parse(dataEl.textContent);
  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dpr = () => Math.min(window.devicePixelRatio || 1, 2);

  // Deterministic pseudo-random generator for organic dendritic micro-twigs
  function mulberry(seed) {
    let a = seed >>> 0;
    return () => {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  let W = 1360, H = 740;
  let nodes = [];
  let nodeById = new Map();
  let edges = [];
  let synapses = [];
  let twigs = [];
  let ambientDust = [];
  let pulses = [];
  let activeDomain = 'all';
  let hoverNode = null;
  let pointer = { x: -9999, y: -9999, inside: false };
  let vis = true;
  let t = 0;

  // Quadratic / cubic bezier helpers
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

    const cx = W * 0.5;
    const cy = H * 0.505;
    const rxScale = W * 0.365;
    const ryScale = H * 0.43;

    const addNode = (n) => {
      nodes.push(n);
      nodeById.set(n.id, n);
      return n;
    };

    const core = addNode({
      id: 'core',
      tier: 0,
      domain: 'all',
      label: treeData.core.label,
      note: treeData.core.note,
      x: cx,
      y: cy,
      r: 13,
      parent: null,
      children: [],
      href: null,
    });

    // Quadrant angular sectors (radians) for balanced bi-hemisphere neural canopy
    const sectors = {
      tl: { trunkAng: -Math.PI * 0.78, minA: -Math.PI * 0.96, maxA: -Math.PI * 0.57, side: -1 },
      bl: { trunkAng: Math.PI * 0.78, minA: Math.PI * 0.58, maxA: Math.PI * 0.96, side: -1 },
      tr: { trunkAng: -Math.PI * 0.22, minA: -Math.PI * 0.43, maxA: -Math.PI * 0.04, side: 1 },
      br: { trunkAng: Math.PI * 0.22, minA: Math.PI * 0.04, maxA: Math.PI * 0.43, side: 1 },
    };

    treeData.domains.forEach((dom) => {
      const sec = sectors[dom.quadrant];
      const trunkR = 0.285;
      const tx = cx + Math.cos(sec.trunkAng) * rxScale * trunkR;
      const ty = cy + Math.sin(sec.trunkAng) * ryScale * (trunkR * 1.15);

      const trunk = addNode({
        id: dom.id,
        tier: 1,
        domain: dom.id,
        label: dom.label,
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
        curve: makeCurve(core, trunk, 0.3, sec.side * (sec.trunkAng < 0 ? -0.09 : 0.09)),
      });

      const nb = dom.branches.length;
      dom.branches.forEach((br, bi) => {
        const frac = nb === 1 ? 0.5 : bi / (nb - 1);
        const ang = sec.minA + (sec.maxA - sec.minA) * frac;
        const hubDist = 0.61 + (bi % 2 === 0 ? 0.04 : -0.035);
        const hx = cx + Math.cos(ang) * rxScale * hubDist;
        const hy = cy + Math.sin(ang) * ryScale * (hubDist * 1.04);

        const hub = addNode({
          id: br.id,
          tier: 2,
          domain: dom.id,
          domainLabel: dom.label,
          label: br.label,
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
          curve: makeCurve(trunk, hub, 0.22, (frac - 0.5) * 0.14),
        });

        const nl = br.leaves.length;
        const fanSpan = Math.min(0.24, (sec.maxA - sec.minA) / Math.max(1.8, nb * 0.92));
        br.leaves.forEach((lf, li) => {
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
            curve: makeCurve(hub, leaf, 0.14, lfFrac * 0.18),
          });

          // Fine dendritic neural micro-filaments extending from every leaf (high structural intricacy)
          const subCount = 2;
          for (let m = 0; m < subCount; m++) {
            const subAng = lfAng + (m === 0 ? -0.26 : 0.26) + (rng() - 0.5) * 0.14;
            const subLen = 18 + rng() * 26;
            const sx = Math.max(10, Math.min(W - 10, lx + Math.cos(subAng) * subLen));
            const sy = Math.max(10, Math.min(H - 12, ly + Math.sin(subAng) * subLen));
            twigs.push({
              domain: dom.id,
              parentId: leaf.id,
              hubId: hub.id,
              p0: { x: lx, y: ly },
              cp: { x: (lx + sx) * 0.5 + (rng() - 0.5) * 8, y: (ly + sy) * 0.5 + (rng() - 0.5) * 8 },
              p1: { x: sx, y: sy },
              dot: rng() > 0.32,
            });
          }
        });
      });
    });

    // Cross-domain neural synaptic bridges
    (treeData.synapses || []).forEach(([aId, bId, desc]) => {
      const a = nodeById.get(aId);
      const b = nodeById.get(bId);
      if (!a || !b) return;
      // Pull curve gently through the inner golden ring for elegant connectome arcs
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
        curve: {
          p0: { x: a.x, y: a.y },
          p1: { x: (a.x + pullX) * 0.5, y: (a.y + pullY) * 0.5 },
          p2: { x: (b.x + pullX) * 0.5, y: (b.y + pullY) * 0.5 },
          p3: { x: b.x, y: b.y },
        },
      });
    });

    // Ambient background synaptic shimmer particles
    ambientDust = Array.from({ length: 75 }, () => ({
      x: rng() * W,
      y: rng() * H,
      r: 0.6 + rng() * 1.25,
      a: 0.08 + rng() * 0.24,
      ph: rng() * Math.PI * 2,
    }));

    // Live traveling golden action-potential pulses across axons & cross-synapses
    pulses = [];
    for (let i = 0; i < 34; i++) {
      const eObj = edges[Math.floor(rng() * edges.length)];
      pulses.push({
        kind: 'edge',
        ref: eObj,
        u: rng(),
        speed: 0.0045 + rng() * 0.0065,
        size: eObj.tier === 1 ? 2.8 : eObj.tier === 2 ? 2.1 : 1.5,
      });
    }
    for (let i = 0; i < 14; i++) {
      const sObj = synapses[Math.floor(rng() * synapses.length)];
      if (sObj) {
        pulses.push({
          kind: 'syn',
          ref: sObj,
          u: rng(),
          speed: 0.0032 + rng() * 0.0045,
          size: 2.0,
        });
      }
    }

    if (statusEl) {
      statusEl.textContent = `${nodes.length} nodes · ${edges.length + twigs.length} neural branches · ${synapses.length} cross-domain synapses · Click any illuminated hub to enter`;
    }
  }

  // Compute highlighted set for hover (ancestors + descendants + cross-synaptic neighbors)
  function getFocusSet(node) {
    if (!node) return null;
    const set = new Set([node.id]);
    // Walk ancestors up to core
    let cur = node;
    while (cur && cur.parent) {
      set.add(cur.parent);
      cur = nodeById.get(cur.parent);
    }
    // Walk descendants downward
    const stack = [...(node.children || [])];
    while (stack.length) {
      const cid = stack.pop();
      set.add(cid);
      const cn = nodeById.get(cid);
      if (cn?.children) stack.push(...cn.children);
    }
    // Add direct cross-domain synaptic partners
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

  function draw() {
    requestAnimationFrame(draw);
    if (!vis) return;
    if (!reduced) t += 0.016;

    const s = dpr();
    const ctx = cv.getContext('2d');
    ctx.setTransform(s, 0, 0, s, 0, 0);

    // Rich matte obsidian canvas gradient with radiant molten-gold core warmth
    const cx = W * 0.5, cy = H * 0.505;
    const bg = ctx.createRadialGradient(cx, cy, 12, cx, cy, Math.max(W, H) * 0.62);
    bg.addColorStop(0, '#1a1107');
    bg.addColorStop(0.24, '#0f0b07');
    bg.addColorStop(0.58, '#080706');
    bg.addColorStop(1, '#050404');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Faint architectural coordinate rings
    ctx.save();
    ctx.strokeStyle = 'rgba(244, 190, 87, 0.045)';
    ctx.lineWidth = 1;
    [0.285, 0.61, 0.89].forEach((f) => {
      ctx.beginPath();
      ctx.ellipse(cx, cy, W * 0.365 * f, H * 0.43 * f, 0, 0, Math.PI * 2);
      ctx.stroke();
    });
    ctx.restore();

    // Subtle ambient neural gold dust
    ambientDust.forEach((d) => {
      const tw = d.a * (0.65 + 0.35 * Math.sin(t * 1.1 + d.ph));
      ctx.fillStyle = `rgba(244, 190, 87, ${tw.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
      ctx.fill();
    });

    const focus = getFocusSet(hoverNode);
    const hoverHubId = hoverNode ? (hoverNode.tier === 3 ? hoverNode.parent : hoverNode.id) : null;

    // 1. Cross-domain synaptic bridges (curved glowing gold web)
    synapses.forEach((syn) => {
      const domMatch = activeDomain === 'all' || syn.da === activeDomain || syn.db === activeDomain;
      const focused = focus ? (syn.a === hoverHubId || syn.b === hoverHubId) : false;
      const alpha = focus ? (focused ? 0.80 : 0.04) : (domMatch ? 0.22 : 0.03);
      ctx.strokeStyle = focused ? `rgba(255, 226, 158, ${alpha})` : `rgba(228, 138, 42, ${alpha})`;
      ctx.lineWidth = focused ? 1.65 : 0.9;
      ctx.beginPath();
      ctx.moveTo(syn.curve.p0.x, syn.curve.p0.y);
      ctx.bezierCurveTo(syn.curve.p1.x, syn.curve.p1.y, syn.curve.p2.x, syn.curve.p2.y, syn.curve.p3.x, syn.curve.p3.y);
      ctx.stroke();
    });

    // 2. Fine outer dendritic micro-filaments
    twigs.forEach((tw) => {
      const domMatch = isDomainOn(tw.domain);
      const focused = focus ? (focus.has(tw.parentId) || focus.has(tw.hubId)) : false;
      const alpha = focus ? (focused ? 0.42 : 0.04) : (domMatch ? 0.18 : 0.03);
      ctx.strokeStyle = `rgba(244, 190, 87, ${alpha})`;
      ctx.lineWidth = 0.65;
      ctx.beginPath();
      ctx.moveTo(tw.p0.x, tw.p0.y);
      ctx.quadraticCurveTo(tw.cp.x, tw.cp.y, tw.p1.x, tw.p1.y);
      ctx.stroke();
      if (tw.dot) {
        ctx.fillStyle = `rgba(255, 226, 158, ${alpha * 1.35})`;
        ctx.beginPath();
        ctx.arc(tw.p1.x, tw.p1.y, 1.15, 0, Math.PI * 2);
        ctx.fill();
      }
    });

    // 3. Primary hierarchical neural tree branches (tapered glowing gold)
    edges.forEach((ed) => {
      const domMatch = isDomainOn(ed.domain);
      const focused = focus ? (focus.has(ed.from) && focus.has(ed.to)) : false;
      const baseAlpha = ed.tier === 1 ? 0.62 : ed.tier === 2 ? 0.44 : 0.25;
      const alpha = focus ? (focused ? 0.92 : 0.06) : (domMatch ? baseAlpha : 0.05);
      const lw = ed.tier === 1 ? (focused ? 3.2 : 2.3) : ed.tier === 2 ? (focused ? 2.1 : 1.35) : (focused ? 1.35 : 0.8);

      // Soft molten-gold outer bloom on tier 1 & focused paths
      if (ed.tier === 1 || focused) {
        ctx.save();
        ctx.strokeStyle = `rgba(244, 190, 87, ${(alpha * 0.28).toFixed(3)})`;
        ctx.lineWidth = lw * 3.4;
        ctx.beginPath();
        ctx.moveTo(ed.curve.p0.x, ed.curve.p0.y);
        ctx.bezierCurveTo(ed.curve.p1.x, ed.curve.p1.y, ed.curve.p2.x, ed.curve.p2.y, ed.curve.p3.x, ed.curve.p3.y);
        ctx.stroke();
        ctx.restore();
      }

      ctx.strokeStyle = focused ? `rgba(255, 232, 174, ${alpha})` : `rgba(244, 190, 87, ${alpha})`;
      ctx.lineWidth = lw;
      ctx.beginPath();
      ctx.moveTo(ed.curve.p0.x, ed.curve.p0.y);
      ctx.bezierCurveTo(ed.curve.p1.x, ed.curve.p1.y, ed.curve.p2.x, ed.curve.p2.y, ed.curve.p3.x, ed.curve.p3.y);
      ctx.stroke();
    });

    // 4. Live traveling golden synaptic action potentials
    if (!reduced) {
      pulses.forEach((p) => {
        p.u += p.speed;
        if (p.u > 1) p.u -= 1;
        const domOk = p.kind === 'edge'
          ? isDomainOn(p.ref.domain)
          : (activeDomain === 'all' || p.ref.da === activeDomain || p.ref.db === activeDomain);
        if (!domOk) return;
        if (focus) {
          const hit = p.kind === 'edge'
            ? (focus.has(p.ref.from) && focus.has(p.ref.to))
            : (p.ref.a === hoverHubId || p.ref.b === hoverHubId);
          if (!hit) return;
        }
        const pt = cubicPt(p.ref.curve.p0, p.ref.curve.p1, p.ref.curve.p2, p.ref.curve.p3, p.u);
        const halo = ctx.createRadialGradient(pt.x, pt.y, 0.5, pt.x, pt.y, p.size * 4.5);
        halo.addColorStop(0, 'rgba(255, 248, 224, 0.95)');
        halo.addColorStop(0.35, 'rgba(244, 190, 87, 0.55)');
        halo.addColorStop(1, 'rgba(244, 190, 87, 0)');
        ctx.fillStyle = halo;
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, p.size * 4.5, 0, Math.PI * 2);
        ctx.fill();
      });
    }

    // 5. Glowing Gold Nodes (draw all glowing discs first, then collision-free labels on top)
    nodes.forEach((n) => {
      const domMatch = isDomainOn(n.domain);
      const focused = focus ? focus.has(n.id) : false;
      const isHovered = hoverNode && hoverNode.id === n.id;
      const alpha = focus ? (focused ? 1 : 0.14) : (domMatch ? 1 : 0.12);

      // Node aura
      if (n.tier <= 2 || focused || isHovered) {
        const auraR = n.tier === 0 ? 48 : n.tier === 1 ? 26 : n.tier === 2 ? (isHovered ? 24 : 14) : 10;
        const g = ctx.createRadialGradient(n.x, n.y, 1, n.x, n.y, auraR);
        g.addColorStop(0, `rgba(255, 238, 190, ${(alpha * (n.tier === 0 ? 0.60 : 0.46)).toFixed(3)})`);
        g.addColorStop(0.45, `rgba(232, 152, 46, ${(alpha * 0.24).toFixed(3)})`);
        g.addColorStop(1, 'rgba(232, 152, 46, 0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(n.x, n.y, auraR, 0, Math.PI * 2);
        ctx.fill();
      }

      // Core node disc
      ctx.beginPath();
      ctx.arc(n.x, n.y, isHovered ? n.r * 1.45 : n.r, 0, Math.PI * 2);
      ctx.fillStyle = n.tier === 0
        ? '#fff5d9'
        : n.tier === 1
          ? `rgba(248, 206, 114, ${alpha})`
          : n.tier === 2
            ? (isHovered ? '#fff6df' : `rgba(244, 190, 87, ${alpha})`)
            : `rgba(232, 174, 82, ${(alpha * 0.88).toFixed(3)})`;
      ctx.fill();

      if (n.tier === 0) {
        ctx.strokeStyle = 'rgba(244, 190, 87, 0.78)';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(n.x, n.y, 20 + Math.sin(t * 1.6) * 1.5, 0, Math.PI * 2);
        ctx.stroke();
      }
    });

    // 6. Crisp Collision-Free Label Pass (Core -> Trunks -> Hubs -> Focused Leaves -> Non-Overlapping Idle Leaves)
    const placed = [];
    const padX = 5, padY = 3;
    function tryPlace(text, x, y, align, font, fill, strokeW, force = false) {
      ctx.font = font;
      const w = ctx.measureText(text).width;
      const h = 12;
      const x0 = (align === 'center' ? x - w * 0.5 : align === 'right' ? x - w : x) - padX;
      const x1 = x0 + w + padX * 2;
      const y0 = y - h + 2 - padY;
      const y1 = y + 3 + padY;
      if (!force) {
        if (x0 < 6 || x1 > W - 6 || y0 < 6 || y1 > H - 6) return false;
        for (let i = 0; i < placed.length; i++) {
          const b = placed[i];
          if (!(x1 < b.x0 || x0 > b.x1 || y1 < b.y0 || y0 > b.y1)) return false;
        }
      }
      placed.push({ x0, x1, y0, y1 });
      ctx.textAlign = align;
      ctx.lineJoin = 'round';
      ctx.strokeStyle = 'rgba(7, 6, 6, 0.90)';
      ctx.lineWidth = strokeW;
      ctx.strokeText(text, x, y);
      ctx.fillStyle = fill;
      ctx.fillText(text, x, y);
      return true;
    }

    ctx.save();
    // Priority order: Tier 0 -> Tier 1 -> Tier 2 -> Focused Tier 3 -> Idle Tier 3
    const ordered = [...nodes].sort((a, b) => {
      const fa = focus && focus.has(a.id) ? 0 : 1;
      const fb = focus && focus.has(b.id) ? 0 : 1;
      if (a.tier !== b.tier) return a.tier - b.tier;
      return fa - fb;
    });

    ordered.forEach((n) => {
      const domMatch = isDomainOn(n.domain);
      const focused = focus ? focus.has(n.id) : false;
      const isHovered = hoverNode && hoverNode.id === n.id;
      const alpha = focus ? (focused ? 1 : 0.14) : (domMatch ? 1 : 0.12);

      if (n.tier === 0) {
        tryPlace('PERIASTRA', n.x, n.y + 34, 'center',
          '600 11px ui-monospace, SFMono-Regular, Menlo, monospace',
          'rgba(255, 245, 217, 0.96)', 4, true);
      } else if (n.tier === 1) {
        const ly = n.y + (n.y < cy ? -14 : 21);
        tryPlace(n.label.toUpperCase(), n.x, ly, 'center',
          '600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace',
          `rgba(255, 232, 174, ${(alpha * 0.98).toFixed(3)})`, 4, true);
      } else if (n.tier === 2) {
        const ly = n.y - 10;
        tryPlace(n.label, n.x, ly, 'center',
          isHovered ? '600 12px Georgia, serif' : '500 11.5px Georgia, serif',
          isHovered ? '#fff8e6' : `rgba(248, 241, 226, ${(alpha * 0.94).toFixed(3)})`, 4, true);
      } else if (n.tier === 3 && (focused || (domMatch && W >= 980))) {
        const right = n.side > 0;
        const leafAlpha = focused ? 0.96 : 0.62;
        const lx = n.x + (right ? 8 : -8);
        tryPlace(n.label, lx, n.y + 3, right ? 'left' : 'right',
          '400 9.5px ui-monospace, SFMono-Regular, Menlo, monospace',
          focused ? `rgba(255, 232, 174, ${leafAlpha})` : `rgba(196, 182, 158, ${leafAlpha})`,
          3, false);
      }
    });
    ctx.restore();
  }

  function findHit(x, y) {
    let best = null;
    let bestD = 26;
    for (let i = nodes.length - 1; i >= 0; i--) {
      const n = nodes[i];
      if (!isDomainOn(n.domain)) continue;
      const d = Math.hypot(n.x - x, n.y - y);
      const hitR = n.tier === 0 ? 24 : n.tier === 1 ? 18 : n.tier === 2 ? 20 : 12;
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
    const hint = n.href ? 'Click to enter →' : (n.tier === 1 ? 'Click to focus domain' : 'Periastra Labs Core');
    tip.innerHTML =
      `<strong>${n.label}</strong>` +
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
      window.location.href = hoverNode.href;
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
  requestAnimationFrame(draw);
})();
