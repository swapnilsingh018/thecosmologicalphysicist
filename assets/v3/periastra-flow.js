/* Periastra Labs — Shared Responsive Zero-Overlap Signal-Flow Pipeline & Workflow Switcher Engine */
(function () {
  "use strict";

  const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function roundRectPath(ctx, x, y, w, h, r) {
    const rad = Math.min(r, w * 0.5, h * 0.5);
    ctx.beginPath();
    if (typeof ctx.roundRect === "function") {
      ctx.roundRect(x, y, w, h, rad);
    } else {
      ctx.moveTo(x + rad, y);
      ctx.arcTo(x + w, y, x + w, y + h, rad);
      ctx.arcTo(x + w, y + h, x, y + h, rad);
      ctx.arcTo(x, y + h, x, y, rad);
      ctx.arcTo(x, y, x + w, y, rad);
      ctx.closePath();
    }
  }

  /**
   * Wrap and fit text strictly inside maxW with at most maxLines lines, shrinking font smoothly
   * down to minPx if needed, so text NEVER overflows or overlaps neighboring workflow boxes.
   */
  function layoutFittedText(ctx, text, maxW, maxLines, basePx, minPx, weight, family) {
    const safeW = Math.max(24, maxW);
    const words = String(text || "").trim().split(/\s+/).filter(Boolean);
    if (!words.length) return { lines: [], fontPx: basePx, font: `${weight} ${basePx}px ${family}` };

    for (let px = basePx; px >= minPx; px -= 0.5) {
      const font = `${weight} ${px}px ${family}`;
      ctx.font = font;
      if (ctx.measureText(text).width <= safeW) {
        return { lines: [text], fontPx: px, font };
      }
      if (maxLines <= 1) continue;

      const lines = [];
      let cur = words[0];
      let overflowed = ctx.measureText(cur).width > safeW;
      for (let i = 1; i < words.length && !overflowed; i++) {
        const next = cur + " " + words[i];
        if (ctx.measureText(next).width <= safeW) {
          cur = next;
        } else {
          lines.push(cur);
          cur = words[i];
          if (ctx.measureText(cur).width > safeW) overflowed = true;
        }
      }
      lines.push(cur);
      if (!overflowed && lines.length <= maxLines) {
        return { lines, fontPx: px, font };
      }
    }

    // Hard fallback at minPx: greedy wrap into maxLines, rely on fillText(..., maxW) as mathematical safety clamp
    const font = `${weight} ${minPx}px ${family}`;
    ctx.font = font;
    if (maxLines <= 1) return { lines: [text], fontPx: minPx, font };
    const lines = [];
    let cur = words[0];
    for (let i = 1; i < words.length; i++) {
      const next = cur + " " + words[i];
      if (ctx.measureText(next).width <= safeW || lines.length >= maxLines - 1) {
        cur = next;
      } else {
        lines.push(cur);
        cur = words[i];
      }
    }
    lines.push(cur);
    return { lines: lines.slice(0, maxLines), fontPx: minPx, font };
  }

  /**
   * Draw a crisp workflow stage card with strict inner clipping, zero title/subtitle vertical collision,
   * and zero horizontal spillover at any width.
   */
  function drawStageBox(ctx, b, opts) {
    const {
      code,
      label,
      sub,
      accent,
      isSel,
      hitColor,
      theme = "dark",
    } = opts;

    const padX = Math.max(8, Math.min(12, b.w * 0.08));
    const innerW = Math.max(24, b.w - padX * 2);

    ctx.save();
    // Subtle glow on selected/active node
    if (isSel || hitColor) {
      ctx.shadowColor = hitColor || accent;
      ctx.shadowBlur = hitColor ? 14 : 10;
    }
    ctx.fillStyle = isSel
      ? (theme === "light" ? "rgba(38, 29, 19, 0.96)" : "rgba(32, 24, 16, 0.98)")
      : (theme === "light" ? "rgba(22, 18, 14, 0.94)" : "rgba(17, 14, 11, 0.94)");
    ctx.strokeStyle = hitColor || (isSel ? accent : "rgba(212, 155, 84, 0.34)");
    ctx.lineWidth = isSel || hitColor ? 2.0 : 1.15;
    roundRectPath(ctx, b.l, b.t, b.w, b.h, 8);
    ctx.fill();
    ctx.stroke();
    ctx.shadowBlur = 0;

    // Hard clip inside box so NO character can ever bleed outside the border
    roundRectPath(ctx, b.l + 1, b.t + 1, b.w - 2, b.h - 2, 7);
    ctx.clip();

    // Top accent strip
    ctx.fillStyle = accent;
    ctx.globalAlpha = isSel ? 0.95 : 0.65;
    ctx.fillRect(b.l, b.t, b.w, 2.5);
    ctx.globalAlpha = 1;

    // Top-left stage code pill
    const codePx = b.h < 68 ? 8.5 : 9.5;
    ctx.fillStyle = accent;
    ctx.font = `700 ${codePx}px "JetBrains Mono", ui-monospace, monospace`;
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText(code, b.l + padX, b.t + 7, innerW);

    // Status indicator dot top-right
    ctx.fillStyle = hitColor || accent;
    ctx.globalAlpha = isSel || hitColor ? 1 : 0.45;
    ctx.beginPath();
    ctx.arc(b.r - padX - 2, b.t + 11.5, isSel || hitColor ? 3.2 : 2.3, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 1;

    // Content vertical band below code badge
    const topBand = b.t + codePx + 12;
    const availH = Math.max(20, b.b - topBand - 6);
    const showSub = Boolean(sub) && availH >= 32;

    const titleBase = b.w < 130 ? 10.5 : 11.5;
    const titleLayout = layoutFittedText(
      ctx,
      label,
      innerW,
      showSub && availH < 48 ? 1 : 2,
      titleBase,
      8.5,
      600,
      'system-ui, -apple-system, "Segoe UI", sans-serif'
    );
    const subLayout = showSub
      ? layoutFittedText(
          ctx,
          sub,
          innerW,
          1,
          b.w < 130 ? 8.5 : 9.2,
          7.5,
          400,
          '"JetBrains Mono", ui-monospace, monospace'
        )
      : { lines: [], fontPx: 8.5, font: "" };

    const titleLH = titleLayout.fontPx * 1.2;
    const titleH = titleLayout.lines.length * titleLH;
    const subGap = showSub ? 4 : 0;
    const subH = showSub ? subLayout.fontPx * 1.15 : 0;
    const blockH = titleH + subGap + subH;
    let yCur = topBand + Math.max(0, (availH - blockH) * 0.46);

    ctx.fillStyle = "#f7f1e7";
    ctx.font = titleLayout.font;
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    titleLayout.lines.forEach((ln) => {
      ctx.fillText(ln, b.cx, yCur, innerW);
      yCur += titleLH;
    });

    if (showSub && subLayout.lines.length) {
      yCur += subGap;
      ctx.fillStyle = "#bfb2a0";
      ctx.font = subLayout.font;
      ctx.fillText(subLayout.lines[0], b.cx, yCur, innerW);
    }

    ctx.restore();
  }

  function bezPt(p0, p1, p2, p3, u) {
    const m = 1 - u;
    return {
      x: m * m * m * p0.x + 3 * m * m * u * p1.x + 3 * m * u * u * p2.x + u * u * u * p3.x,
      y: m * m * m * p0.y + 3 * m * m * u * p1.y + 3 * m * u * u * p2.y + u * u * u * p3.y,
    };
  }

  function drawArrowHead(ctx, x, y, angle, color, size = 5.5) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(-size * 1.4, -size * 0.72);
    ctx.lineTo(-size * 1.4, size * 0.72);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function strokeEdge(ctx, pts, color, width, dash, arrow) {
    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    if (dash) ctx.setLineDash(dash);
    ctx.beginPath();
    ctx.moveTo(pts[0].x, pts[0].y);
    ctx.bezierCurveTo(pts[1].x, pts[1].y, pts[2].x, pts[2].y, pts[3].x, pts[3].y);
    ctx.stroke();
    ctx.restore();
    if (arrow) {
      const ang = Math.atan2(pts[3].y - pts[2].y, pts[3].x - pts[2].x);
      drawArrowHead(ctx, pts[3].x, pts[3].y, ang, color, 4.6);
    }
  }

  /**
   * Compute non-overlapping 6-node branching pipeline coordinates for ANY container width:
   *  - wide   (W >= 860): 5-column horizontal (0,1,2,3 -> [4 top, 5 bottom])
   *  - medium (540 <= W < 860): 2-row serpentine (Row 1: 0,1,2 | Row 2: 3 -> [4,5])
   *  - narrow (W < 540): 2-column vertical serpentine ([0,1], [2,3], [4,5])
   */
  function computeBranchLayout(W) {
    const mk = (l, t, w, h) => ({ l, t, w, h, r: l + w, b: t + h, cx: l + w * 0.5, cy: t + h * 0.5 });

    if (W >= 860) {
      const H = 312;
      const padX = 16;
      const gapX = Math.max(16, Math.min(24, W * 0.020));
      const branchGap = Math.max(66, Math.min(82, W * 0.068));
      const colW = (W - padX * 2 - gapX * 3 - branchGap) / 5;
      const mainH = 84;
      const mainY = 94;
      const outH = 76;
      const x0 = padX;
      const x1 = x0 + colW + gapX;
      const x2 = x1 + colW + gapX;
      const x3 = x2 + colW + gapX;
      const x4 = x3 + colW + branchGap;
      return {
        mode: "wide",
        H,
        boxes: [
          mk(x0, mainY, colW, mainH),
          mk(x1, mainY, colW, mainH),
          mk(x2, mainY, colW, mainH),
          mk(x3, mainY, colW, mainH),
          mk(x4, 24, colW, outH),
          mk(x4, 178, colW, outH),
        ],
      };
    }

    if (W >= 540) {
      const H = 408;
      const padX = 16;
      const gapX = 22;
      const colW = (W - padX * 2 - gapX * 2) / 3;
      const boxH = 84;
      const row1Y = 26;
      const row2Y = 164;
      const row3Y = 276;
      const x = (c) => padX + c * (colW + gapX);
      return {
        mode: "medium",
        H,
        boxes: [
          mk(x(0), row1Y, colW, boxH),
          mk(x(1), row1Y, colW, boxH),
          mk(x(2), row1Y, colW, boxH),
          mk(x(0), row2Y + 34, colW, boxH),
          mk(x(2), row2Y - 12, colW, 78),
          mk(x(2), row3Y, colW, 78),
        ],
      };
    }

    // Narrow mobile: crisp 2-column vertical layout (3 rows x 2 cols), EVERY box >= 135px wide!
    const H = 446;
    const padX = 12;
    const gapX = 14;
    const colW = (W - padX * 2 - gapX) / 2;
    const boxH = 82;
    const y0 = 22, y1 = 148, y2 = 278;
    return {
      mode: "narrow",
      H,
      boxes: [
        mk(padX, y0, colW, boxH),
        mk(padX + colW + gapX, y0, colW, boxH),
        mk(padX, y1, colW, boxH),
        mk(padX + colW + gapX, y1, colW, boxH),
        mk(padX, y2, colW, boxH),
        mk(padX + colW + gapX, y2, colW, boxH),
      ],
    };
  }

  function branchEdgePoints(layout, from, to) {
    const B = layout.boxes;
    const m = layout.mode;
    const H = layout.H;
    const a = B[from], b = B[to];

    // Feedback arc from 5 back to feedbackTarget (0 or 1)
    if (from === 5 && to <= 1) {
      const yArc = H - 14;
      return [
        { x: a.cx, y: a.b },
        { x: a.cx, y: yArc },
        { x: b.cx, y: yArc },
        { x: b.cx, y: b.b },
      ];
    }

    // Shortcut reject edges (e.g. RLVR gates 0, 2 -> 5)
    if (to === 5 && from < 3) {
      if (m === "wide") {
        return [
          { x: a.cx, y: a.b },
          { x: a.cx, y: b.cy + 14 },
          { x: b.l - 28, y: b.cy },
          { x: b.l, y: b.cy },
        ];
      }
      if (m === "medium") {
        return [
          { x: a.cx, y: a.b },
          { x: a.cx, y: b.t - 18 },
          { x: b.l - 20, y: b.cy },
          { x: b.l, y: b.cy },
        ];
      }
      return [
        { x: a.cx, y: a.b },
        { x: a.cx, y: b.t - 24 },
        { x: b.cx, y: b.t - 24 },
        { x: b.cx, y: b.t },
      ];
    }

    if (m === "wide") {
      if (from === 3 && to === 4) {
        return [{ x: a.r, y: a.cy - 12 }, { x: a.r + 22, y: a.cy - 22 }, { x: b.l - 22, y: b.cy }, { x: b.l, y: b.cy }];
      }
      if (from === 3 && to === 5) {
        return [{ x: a.r, y: a.cy + 12 }, { x: a.r + 22, y: a.cy + 26 }, { x: b.l - 22, y: b.cy }, { x: b.l, y: b.cy }];
      }
      return [{ x: a.r, y: a.cy }, { x: (a.r + b.l) * 0.5, y: a.cy }, { x: (a.r + b.l) * 0.5, y: b.cy }, { x: b.l, y: b.cy }];
    }

    if (m === "medium") {
      if (from === 2 && to === 3) {
        const midY = (a.b + b.t) * 0.5 - 10;
        return [
          { x: a.cx, y: a.b },
          { x: a.cx, y: midY },
          { x: b.cx, y: midY },
          { x: b.cx, y: b.t },
        ];
      }
      if (from === 3 && (to === 4 || to === 5)) {
        const midX = (a.r + b.l) * 0.5;
        return [
          { x: a.r, y: a.cy + (to === 4 ? -10 : 10) },
          { x: midX, y: a.cy + (to === 4 ? -10 : 10) },
          { x: midX, y: b.cy },
          { x: b.l, y: b.cy },
        ];
      }
      return [{ x: a.r, y: a.cy }, { x: (a.r + b.l) * 0.5, y: a.cy }, { x: (a.r + b.l) * 0.5, y: b.cy }, { x: b.l, y: b.cy }];
    }

    // Narrow 2-col layout: 0->1 (R), 1->2 (diag elbow), 2->3 (R), 3->4 (down-left), 3->5 (down)
    if ((from === 0 && to === 1) || (from === 2 && to === 3)) {
      return [{ x: a.r, y: a.cy }, { x: (a.r + b.l) * 0.5, y: a.cy }, { x: (a.r + b.l) * 0.5, y: b.cy }, { x: b.l, y: b.cy }];
    }
    const midY = (a.b + b.t) * 0.5;
    return [
      { x: a.cx, y: a.b },
      { x: a.cx, y: midY },
      { x: b.cx, y: midY },
      { x: b.cx, y: b.t },
    ];
  }

  /**
   * Mount an interactive, animated, 100% responsive 6-node branching workflow pipeline.
   */
  function mountBranchingPipeline(root, cfg) {
    if (!root) return null;
    const cv = root.querySelector(cfg.canvasSelector);
    if (!cv) return null;

    const elTitle = root.querySelector(cfg.titleSelector);
    const elMath = root.querySelector(cfg.mathSelector);
    const elMeta = root.querySelector(cfg.metaSelector);
    const elStatus = root.querySelector(cfg.statusSelector);
    const modeAttr = cfg.modeAttr || "data-pipe-mode";
    const stageAttr = cfg.stageAttr || "data-stage-btn";
    const stages = cfg.stages;
    const feedbackTarget = cfg.feedbackTarget ?? 1;
    const shortcutFrom = cfg.shortcutFrom || [];
    const primaryKind = cfg.primaryKind || "id";
    const secondaryKind = cfg.secondaryKind || "ood";
    const primaryColor = cfg.primaryColor || "#57bfa1";
    const primaryGlow = cfg.primaryGlow || "110, 231, 183";
    const secondaryColor = cfg.secondaryColor || "#f4be57";
    const secondaryGlow = cfg.secondaryGlow || "244, 190, 87";
    const altRejectGlow = cfg.altRejectGlow || "248, 133, 94";
    const feedbackLabel = cfg.feedbackLabel || "ONLINE ACTIVE-LEARNING & CALIBRATION FEEDBACK LOOP";
    const passTag = cfg.passTag || "PASS";
    const altTag = cfg.altTag || "ALT";

    let mode = "auto";
    let selectedStage = cfg.initialStage ?? 1;
    let packets = [];
    let spawnClock = 0;
    let tickCount = 0;
    let visible = true;
    let lastLayout = computeBranchLayout(cv.clientWidth || 920);

    function selectStage(idx) {
      selectedStage = idx;
      const s = stages[idx];
      if (!s) return;
      if (elTitle) elTitle.textContent = s.title;
      if (elMath) elMath.textContent = s.math;
      if (elMeta) elMeta.textContent = s.meta;
      root.querySelectorAll(`[${stageAttr}]`).forEach((b) => {
        b.classList.toggle("is-active", Number(b.getAttribute(stageAttr)) === idx);
      });
    }

    function spawnPacket(kind) {
      let path;
      if (kind === primaryKind) {
        path = [0, 1, 2, 3, 4];
      } else if (shortcutFrom.length) {
        const failAt = shortcutFrom[tickCount % shortcutFrom.length];
        path = [];
        for (let k = 0; k <= failAt; k++) path.push(k);
        path.push(5);
      } else {
        path = [0, 1, 2, 3, 5];
      }
      packets.push({
        kind,
        path,
        step: 0,
        u: 0,
        feedback: false,
        speed: kind === primaryKind ? 0.022 : 0.0175,
      });
      if (packets.length > 9) packets.shift();
    }

    function drawFrame(animate) {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const cssW = Math.max(280, Math.round(cv.clientWidth || 900));
      const layout = computeBranchLayout(cssW);
      lastLayout = layout;
      const cssH = layout.H;

      if (cv.style.height !== cssH + "px") cv.style.height = cssH + "px";
      const pw = Math.round(cssW * dpr), ph = Math.round(cssH * dpr);
      if (cv.width !== pw || cv.height !== ph) {
        cv.width = pw;
        cv.height = ph;
      }

      const ctx = cv.getContext("2d");
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const W = cssW, H = cssH;

      const bg = ctx.createRadialGradient(W * 0.5, H * 0.42, 20, W * 0.5, H * 0.42, W * 0.72);
      bg.addColorStop(0, "#17120c");
      bg.addColorStop(1, "#090807");
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      // Subtle technical grid
      ctx.strokeStyle = "rgba(212, 155, 84, 0.045)";
      ctx.lineWidth = 1;
      for (let gx = 32; gx < W; gx += 32) {
        ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke();
      }
      for (let gy = 32; gy < H; gy += 32) {
        ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
      }

      // Draw static edges
      strokeEdge(ctx, branchEdgePoints(layout, 0, 1), "rgba(212,155,84,0.44)", 1.8, null, true);
      strokeEdge(ctx, branchEdgePoints(layout, 1, 2), "rgba(212,155,84,0.44)", 1.8, null, true);
      strokeEdge(ctx, branchEdgePoints(layout, 2, 3), "rgba(212,155,84,0.44)", 1.8, null, true);
      strokeEdge(ctx, branchEdgePoints(layout, 3, 4), primaryColor + "99", 2.0, null, true);
      strokeEdge(ctx, branchEdgePoints(layout, 3, 5), secondaryColor + "99", 2.0, null, true);
      shortcutFrom.forEach((f) => {
        if (f < 3) strokeEdge(ctx, branchEdgePoints(layout, f, 5), secondaryColor + "66", 1.35, [4, 4], false);
      });
      if (feedbackTarget !== null && feedbackTarget !== undefined) {
        strokeEdge(ctx, branchEdgePoints(layout, 5, feedbackTarget), "rgba(244,190,87,0.46)", 1.5, [5, 4], true);
      }

      // Fitted bottom feedback caption
      if (feedbackLabel) {
        const capW = W - 28;
        const capFit = layoutFittedText(ctx, feedbackLabel, capW, 1, 10, 7.5, 500, '"JetBrains Mono", ui-monospace, monospace');
        ctx.fillStyle = "rgba(244, 190, 87, 0.78)";
        ctx.font = capFit.font;
        ctx.textAlign = "center";
        ctx.textBaseline = "bottom";
        ctx.fillText(capFit.lines[0], W * 0.5, H - 10, capW);
      }

      // Detect active packet hits on nodes
      const hotNode = new Map();
      packets.forEach((pk) => {
        if (pk.u > 0.74) {
          const target = pk.feedback ? feedbackTarget : pk.path[pk.step + 1];
          if (target !== undefined && target !== null) hotNode.set(target, pk.kind);
        }
      });

      // Draw all 6 boxes with guaranteed zero-overflow typography
      stages.forEach((s, idx) => {
        const accent = idx === 4 ? primaryColor : idx === 5 ? secondaryColor : (s.accent || "#d49b54");
        const hitKind = hotNode.get(idx);
        const hitColor = hitKind ? (hitKind === primaryKind ? primaryColor : secondaryColor) : null;
        drawStageBox(ctx, layout.boxes[idx], {
          code: s.code,
          label: s.label,
          sub: s.sub,
          accent,
          isSel: idx === selectedStage,
          hitColor,
        });
      });

      // Draw branch pill tags cleanly centered inside the widened 04 -> 05A/05B gap AFTER boxes
      if (layout.mode !== "narrow") {
        const gapCx = (layout.boxes[3].r + layout.boxes[4].l) * 0.5;
        const maxPillW = Math.max(42, (layout.boxes[4].l - layout.boxes[3].r) - 6);
        const pPass = bezPt(...branchEdgePoints(layout, 3, 4), 0.5);
        const pAlt = bezPt(...branchEdgePoints(layout, 3, 5), 0.5);
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        const drawTag = (txt, tx, ty, col) => {
          const fit = layoutFittedText(ctx, txt, maxPillW - 8, 1, 8.5, 6.8, 700, '"JetBrains Mono", ui-monospace, monospace');
          ctx.font = fit.font;
          const tw = Math.min(maxPillW, ctx.measureText(fit.lines[0]).width + 10);
          ctx.fillStyle = "rgba(10, 9, 8, 0.96)";
          ctx.strokeStyle = col;
          ctx.lineWidth = 1;
          roundRectPath(ctx, tx - tw * 0.5, ty - 8, tw, 16, 4);
          ctx.fill();
          ctx.stroke();
          ctx.fillStyle = col;
          ctx.fillText(fit.lines[0], tx, ty + 0.5, tw - 6);
        };
        drawTag(passTag, gapCx, pPass.y - 16, primaryColor);
        drawTag(altTag, gapCx, pAlt.y + 18, secondaryColor);
      }

      // Animate glowing packets
      if (animate) {
        spawnClock += 1;
        const interval = mode === "auto" ? 64 : 52;
        if (spawnClock >= interval) {
          spawnClock = 0;
          tickCount += 1;
          const kind = mode === "auto" ? (tickCount % 2 === 0 ? primaryKind : secondaryKind) : mode;
          spawnPacket(kind);
        }

        const next = [];
        packets.forEach((pk) => {
          pk.u += pk.speed;
          if (pk.u >= 1) {
            pk.u = 0;
            if (pk.feedback) return;
            pk.step += 1;
            if (pk.step >= pk.path.length - 1) {
              if (pk.kind === secondaryKind && feedbackTarget !== null && feedbackTarget !== undefined) {
                pk.feedback = true;
              } else {
                return;
              }
            }
          }
          next.push(pk);
          const pts = pk.feedback
            ? branchEdgePoints(layout, 5, feedbackTarget)
            : branchEdgePoints(layout, pk.path[pk.step], pk.path[pk.step + 1]);
          const pos = bezPt(pts[0], pts[1], pts[2], pts[3], pk.u);
          const col = pk.kind === primaryKind ? primaryGlow : (pk.feedback ? secondaryGlow : altRejectGlow);

          const g = ctx.createRadialGradient(pos.x, pos.y, 1, pos.x, pos.y, 13);
          g.addColorStop(0, `rgba(${col}, 0.95)`);
          g.addColorStop(0.45, `rgba(${col}, 0.35)`);
          g.addColorStop(1, `rgba(${col}, 0)`);
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.arc(pos.x, pos.y, 13, 0, Math.PI * 2); ctx.fill();

          ctx.fillStyle = "#fff8ea";
          ctx.beginPath(); ctx.arc(pos.x, pos.y, 3.4, 0, Math.PI * 2); ctx.fill();
        });
        packets = next;
      }
    }

    // Click hit-testing using live layout boxes
    cv.addEventListener("click", (ev) => {
      const rect = cv.getBoundingClientRect();
      const mx = ev.clientX - rect.left;
      const my = ev.clientY - rect.top;
      for (let i = 0; i < lastLayout.boxes.length; i++) {
        const b = lastLayout.boxes[i];
        if (mx >= b.l && mx <= b.r && my >= b.t && my <= b.b) {
          selectStage(i);
          drawFrame(false);
          break;
        }
      }
    });

    root.querySelectorAll(`[${modeAttr}]`).forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.getAttribute(modeAttr) || "auto";
        root.querySelectorAll(`[${modeAttr}]`).forEach((b) => b.classList.toggle("is-active", b === btn));
        packets = [];
        spawnPacket(mode === secondaryKind ? secondaryKind : primaryKind);
        if (elStatus && cfg.statusText) {
          elStatus.textContent = cfg.statusText[mode] || cfg.statusText.auto || "";
        }
        drawFrame(false);
      });
    });

    root.querySelectorAll(`[${stageAttr}]`).forEach((btn) => {
      btn.addEventListener("click", () => {
        selectStage(Number(btn.getAttribute(stageAttr)));
        drawFrame(false);
      });
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver((es) => { visible = es[0]?.isIntersecting ?? true; }, { threshold: 0.02 }).observe(root);
    }
    let resizeRaf = 0;
    const scheduleResize = () => {
      if (resizeRaf) return;
      resizeRaf = window.requestAnimationFrame(() => {
        resizeRaf = 0;
        drawFrame(false);
      });
    };
    if ("ResizeObserver" in window) {
      new ResizeObserver(scheduleResize).observe(cv.parentElement || cv);
    } else {
      window.addEventListener("resize", scheduleResize);
    }

    selectStage(selectedStage);
    spawnPacket(primaryKind);
    spawnPacket(secondaryKind);
    drawFrame(false);

    if (!reducedMotion) {
      const loop = () => {
        requestAnimationFrame(loop);
        if (visible) drawFrame(true);
      };
      requestAnimationFrame(loop);
    }
    return { selectStage, drawFrame };
  }

  /**
   * Compute non-overlapping 5-stage linear/serpentine layout for ANY width
   * (used by Cryo-TPMS, Fusion MHD, and Impact Value-Flow pipelines).
   */
  function computeLinear5Layout(W, opts = {}) {
    const mk = (l, t, w, h) => ({ l, t, w, h, r: l + w, b: t + h, cx: l + w * 0.5, cy: t + h * 0.5 });
    const topPad = opts.topPad ?? 26;
    const botPad = opts.botPad ?? 26;
    const boxH = opts.boxH ?? 76;

    if (W >= 820) {
      const padX = 16, gapX = Math.max(14, Math.min(26, W * 0.022));
      const bw = (W - padX * 2 - gapX * 4) / 5;
      const H = topPad + boxH + botPad;
      return {
        mode: "wide",
        H,
        boxes: Array.from({ length: 5 }, (_, i) => mk(padX + i * (bw + gapX), topPad, bw, boxH)),
      };
    }

    if (W >= 480) {
      // 2-row serpentine: Row 1 = [0, 1, 2], Row 2 = [3, 4] centered
      const padX = 14, gapX = 18, gapY = 34;
      const bw = (W - padX * 2 - gapX * 2) / 3;
      const y0 = topPad;
      const y1 = y0 + boxH + gapY;
      const row2W = bw * 2 + gapX;
      const r2Start = (W - row2W) * 0.5;
      const H = y1 + boxH + botPad;
      return {
        mode: "medium",
        H,
        boxes: [
          mk(padX, y0, bw, boxH),
          mk(padX + bw + gapX, y0, bw, boxH),
          mk(padX + (bw + gapX) * 2, y0, bw, boxH),
          mk(r2Start, y1, bw, boxH),
          mk(r2Start + bw + gapX, y1, bw, boxH),
        ],
      };
    }

    // Compact mobile (<480px): 2 cols x 2 rows + 1 centered bottom node
    const padX = 10, gapX = 12, gapY = 26;
    const bw = (W - padX * 2 - gapX) / 2;
    const bh = Math.max(68, boxH - 4);
    const y0 = topPad, y1 = y0 + bh + gapY, y2 = y1 + bh + gapY;
    const H = y2 + bh + botPad;
    return {
      mode: "narrow",
      H,
      boxes: [
        mk(padX, y0, bw, bh),
        mk(padX + bw + gapX, y0, bw, bh),
        mk(padX, y1, bw, bh),
        mk(padX + bw + gapX, y1, bw, bh),
        mk((W - bw * 1.15) * 0.5, y2, bw * 1.15, bh),
      ],
    };
  }

  function linearEdgePoints(layout, i) {
    const a = layout.boxes[i], b = layout.boxes[i + 1];
    if (!a || !b) return null;
    // Same row -> horizontal connector
    if (Math.abs(a.cy - b.cy) < 12) {
      return [
        { x: a.r, y: a.cy },
        { x: (a.r + b.l) * 0.5, y: a.cy },
        { x: (a.r + b.l) * 0.5, y: b.cy },
        { x: b.l, y: b.cy },
      ];
    }
    // Row transition -> smooth serpentine vertical elbow
    const midY = (a.b + b.t) * 0.5;
    return [
      { x: a.cx, y: a.b },
      { x: a.cx, y: midY },
      { x: b.cx, y: midY },
      { x: b.cx, y: b.t },
    ];
  }

  /**
   * Mount an interactive 4-tab Production Workflow Switcher (Step Rail + Code + Telemetry Output).
   */
  function mountWorkflowSwitcher(root, workflows, defaultKey) {
    if (!root || !workflows) return;
    const elSteps = root.querySelector("[data-wf-steps]");
    const elCode = root.querySelector("[data-wf-code]");
    const elOut = root.querySelector("[data-wf-out]");
    const btnCopy = root.querySelector("[data-wf-copy]");
    const keys = Object.keys(workflows);
    let activeKey = defaultKey || keys[0];

    function select(key) {
      const wf = workflows[key];
      if (!wf) return;
      activeKey = key;
      root.querySelectorAll("[data-wf-tab]").forEach((b) => {
        const on = b.getAttribute("data-wf-tab") === key;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-selected", on ? "true" : "false");
      });
      if (elSteps) {
        elSteps.innerHTML = wf.steps
          .map((st, idx) => `<div class="wf-step"><span>${st}</span>${idx < wf.steps.length - 1 ? "<i>&rarr;</i>" : ""}</div>`)
          .join("");
      }
      if (elCode) elCode.textContent = wf.code;
      if (elOut) elOut.textContent = wf.out;
    }

    root.querySelectorAll("[data-wf-tab]").forEach((btn) => {
      btn.addEventListener("click", () => select(btn.getAttribute("data-wf-tab")));
    });
    if (btnCopy) {
      btnCopy.addEventListener("click", () => {
        const text = elCode ? (elCode.textContent || "") : "";
        if (window.PeriastraCopy) {
          window.PeriastraCopy.copyWithButtonFeedback(btnCopy, text, "Copied ✓", "Copied runnable workflow snippet to clipboard");
        } else {
          if (navigator.clipboard && elCode) navigator.clipboard.writeText(text);
          if (!btnCopy.dataset.origLabel) btnCopy.dataset.origLabel = btnCopy.textContent;
          btnCopy.textContent = "Copied ✓";
          setTimeout(() => { btnCopy.textContent = btnCopy.dataset.origLabel || "Copy Snippet"; }, 1600);
        }
      });
    }
    select(activeKey);
  }

  window.PeriastraFlow = {
    roundRectPath,
    layoutFittedText,
    drawStageBox,
    bezPt,
    strokeEdge,
    computeBranchLayout,
    branchEdgePoints,
    mountBranchingPipeline,
    computeLinear5Layout,
    linearEdgePoints,
    mountWorkflowSwitcher,
  };
})();
