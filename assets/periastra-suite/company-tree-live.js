(function () {
  "use strict";

  function initCompanyTree() {
    var root = document.getElementById("plCompanyTree");
    var dataEl = document.getElementById("pl-org-tree-data");
    if (!root || !dataEl) return;

    var cfg;
    try {
      cfg = JSON.parse(dataEl.textContent || "{}");
    } catch (e) {
      return;
    }
    var parent = cfg.parent || {};
    var divs = Array.isArray(cfg.divisions) ? cfg.divisions : [];
    if (!divs.length) return;

    var cv = root.querySelector("canvas");
    var tip = root.querySelector("[data-ctree-tip]");
    var insp = root.querySelector("[data-ctree-inspector]");
    var filterBtns = Array.from(root.querySelectorAll("[data-ctree-focus]"));
    var modeBtns = Array.from(root.querySelectorAll("[data-ctree-mode]"));
    var pauseBtn = root.querySelector("[data-ctree-pause]");
    if (!cv) return;
    var ctx = cv.getContext("2d");

    var isFile = window.location.protocol === "file:";
    function assetUrl(p) {
      if (!p || p.charAt(0) === "/" || /^https?:\/\//i.test(p)) return p;
      return (isFile ? "" : "/") + p.replace(/^\.\//, "");
    }
    function routeUrl(p) {
      if (!p || p.charAt(0) === "/" || /^https?:\/\//i.test(p)) return p;
      if (isFile) return p;
      var parts = p.split("#");
      var base = parts[0].replace(/^\.\//, "").replace(/\.html$/i, "");
      var hash = parts.length > 1 ? "#" + parts.slice(1).join("#") : "";
      return "/" + base + hash;
    }

    // Preload all 7 v3 3D emblems
    var imgs = {};
    function loadImg(key, src) {
      var im = new Image();
      im.decoding = "async";
      im.src = assetUrl(src);
      imgs[key] = im;
    }
    loadImg("parent", parent.logo || "assets/periastra-suite/periastra-emblem-3d.jpg");
    divs.forEach(function (d) { loadImg(d.id, d.logo); });

    // Build unified node + edge graph
    var nodes = [];
    var edges = [];
    var parentNode = {
      id: "parent",
      kind: "parent",
      label: parent.name || "Periastra Labs",
      sub: "Parent Architecture · 6 Industry Divisions",
      accent: "#38bdf8",
      gradient: parent.gradient || ["#3B82F6", "#06B6D4", "#F5B942"],
      data: parent,
      x: 600, y: 92, tx: 600, ty: 92, r: 44
    };
    nodes.push(parentNode);

    var softwareCount = 0;
    divs.forEach(function (d, di) {
      var dn = {
        id: d.id,
        kind: "division",
        divId: d.id,
        index: di,
        code: d.code,
        label: d.name,
        short: d.short,
        sub: d.industry,
        accent: d.accent || "#38bdf8",
        gradient: d.gradient || [d.accent || "#38bdf8", "#f5be5b"],
        data: d,
        x: 150 + di * 180, y: 278, tx: 150 + di * 180, ty: 278, r: 34
      };
      nodes.push(dn);
      edges.push({ from: parentNode, to: dn, divId: d.id, kind: "primary", gradient: dn.gradient, phase: di * 0.16 });

      (d.software || []).forEach(function (sw, si) {
        softwareCount++;
        var sn = {
          id: d.id + "::" + si,
          kind: "software",
          divId: d.id,
          divIndex: di,
          swIndex: si,
          swTotal: (d.software || []).length,
          label: sw.name,
          sub: sw.kind,
          href: sw.href,
          accent: dn.accent,
          gradient: dn.gradient,
          parentDiv: d,
          x: dn.x, y: 455, tx: dn.x, ty: 455, r: 10
        };
        nodes.push(sn);
        edges.push({ from: dn, to: sn, divId: d.id, kind: "leaf", gradient: dn.gradient, phase: (di * 0.19 + si * 0.23) % 1 });
      });
    });

    // State
    var mode = "tree"; // "tree" | "orbit"
    var focusDiv = "all"; // "all" | div.id
    var hoveredNode = null;
    var selectedNode = parentNode;
    var paused = false;
    var W = 1200, H = 560, dpr = Math.min(window.devicePixelRatio || 1, 2);
    var t0 = performance.now();

    function computeTargets() {
      var compact = W < 760;
      if (mode === "tree") {
        parentNode.tx = W * 0.5;
        parentNode.ty = compact ? 66 : 80;
        parentNode.r = compact ? 30 : 42;

        var padX = compact ? 52 : 98;
        var spanX = Math.max(200, W - padX * 2);
        var divY = compact ? 215 : 254;
        var divR = compact ? 22 : 33;

        divs.forEach(function (d, di) {
          var dn = nodes.find(function (n) { return n.id === d.id; });
          var frac = divs.length > 1 ? di / (divs.length - 1) : 0.5;
          dn.tx = padX + frac * spanX;
          dn.ty = divY + (compact ? (di % 2 === 0 ? -18 : 22) : (di % 2 === 0 ? -8 : 10));
          dn.r = divR;

          var sws = nodes.filter(function (n) { return n.kind === "software" && n.divId === d.id; });
          var colW = spanX / Math.max(divs.length, 1);
          sws.forEach(function (sn, si) {
            if (compact) {
              sn.tx = dn.tx + (si - (sws.length - 1) / 2) * 16;
              sn.ty = 385 + si * 30;
              sn.r = 6;
            } else {
              // Fan clean vertical/diagonal software leaves under each division column
              var spread = Math.min(colW * 0.84, 152);
              var sFrac = sws.length > 1 ? (si / (sws.length - 1) - 0.5) : 0;
              sn.tx = Math.max(66, Math.min(W - 66, dn.tx + sFrac * spread * 0.55));
              sn.ty = 372 + si * 38;
              sn.r = 7.5;
            }
          });
        });
      } else {
        // Orbital Constellation Mode: Periastra Labs star core at center, 6 divisions in periapsis orbit, software leaves on outer shell
        var cx = W * 0.5;
        var cy = H * 0.50;
        var rx = Math.min(W * 0.25, 290);
        var ry = Math.min(H * 0.28, 152);
        parentNode.tx = cx;
        parentNode.ty = cy;
        parentNode.r = compact ? 30 : 42;

        divs.forEach(function (d, di) {
          var dn = nodes.find(function (n) { return n.id === d.id; });
          var ang = -Math.PI / 2 + (di / divs.length) * Math.PI * 2;
          dn.tx = cx + Math.cos(ang) * rx;
          dn.ty = cy + Math.sin(ang) * ry;
          dn.r = compact ? 22 : 31;

          var sws = nodes.filter(function (n) { return n.kind === "software" && n.divId === d.id; });
          sws.forEach(function (sn, si) {
            var spreadA = (si - (sws.length - 1) / 2) * 0.19;
            var a2 = ang + spreadA;
            var orx = Math.min(W * 0.44, rx + 185);
            var ory = Math.min(H * 0.45, ry + 96);
            sn.tx = Math.max(76, Math.min(W - 76, cx + Math.cos(a2) * orx));
            sn.ty = Math.max(30, Math.min(H - 30, cy + Math.sin(a2) * ory));
            sn.r = compact ? 5.5 : 7;
          });
        });
      }
    }

    function resize() {
      var rect = cv.parentElement.getBoundingClientRect();
      W = Math.max(320, Math.round(rect.width || 1160));
      H = W < 640 ? 480 : 570;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
      cv.style.height = H + "px";
      computeTargets();
      // Snap on initial layout
      nodes.forEach(function (n) {
        if (!n._init) { n.x = n.tx; n.y = n.ty; n._init = true; }
      });
    }

    function isLight() {
      return document.documentElement.dataset.theme === "light";
    }

    function isNodeActive(n) {
      if (focusDiv === "all") return true;
      if (n.kind === "parent") return true;
      return n.divId === focusDiv;
    }

    function isEdgeActive(e) {
      if (focusDiv === "all") return true;
      return e.divId === focusDiv;
    }

    function cubicPoint(p0, p1, p2, p3, t) {
      var mt = 1 - t;
      return {
        x: mt * mt * mt * p0.x + 3 * mt * mt * t * p1.x + 3 * mt * t * t * p2.x + t * t * t * p3.x,
        y: mt * mt * mt * p0.y + 3 * mt * mt * t * p1.y + 3 * mt * t * t * p2.y + t * t * t * p3.y
      };
    }

    function edgeControls(e) {
      var p0 = { x: e.from.x, y: e.from.y };
      var p3 = { x: e.to.x, y: e.to.y };
      if (mode === "tree") {
        var dy = (p3.y - p0.y) * 0.54;
        return [p0, { x: p0.x, y: p0.y + dy }, { x: p3.x, y: p3.y - dy }, p3];
      } else {
        var mx = (p0.x + p3.x) * 0.5;
        var my = (p0.y + p3.y) * 0.5;
        var nx = -(p3.y - p0.y) * 0.14;
        var ny = (p3.x - p0.x) * 0.14;
        return [p0, { x: mx + nx, y: my + ny }, { x: mx - nx * 0.4, y: my - ny * 0.4 }, p3];
      }
    }

    function drawEmblemCircle(n, im, glowAlpha, active) {
      var r = n.r;
      ctx.save();
      ctx.globalAlpha = active ? 1 : 0.22;

      // Ambient spectral halo
      if (glowAlpha > 0.01) {
        var hg = ctx.createRadialGradient(n.x, n.y, r * 0.55, n.x, n.y, r * 2.15);
        hg.addColorStop(0, n.gradient[0] + "66");
        hg.addColorStop(0.55, (n.gradient[1] || n.accent) + "22");
        hg.addColorStop(1, "rgba(0,0,0,0)");
        ctx.fillStyle = hg;
        ctx.beginPath();
        ctx.arc(n.x, n.y, r * 2.15, 0, Math.PI * 2);
        ctx.fill();
      }

      // Dark obsidian plate
      ctx.beginPath();
      ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
      ctx.fillStyle = "#050609";
      ctx.fill();

      // Clipped 3D emblem
      if (im && im.complete && im.naturalWidth > 0) {
        ctx.save();
        ctx.beginPath();
        ctx.arc(n.x, n.y, r - 2, 0, Math.PI * 2);
        ctx.clip();
        var s = (r - 1) * 2.02;
        ctx.drawImage(im, n.x - s * 0.5, n.y - s * 0.5, s, s);
        ctx.restore();
      }

      // Spectral gradient outer ring
      var rg = ctx.createLinearGradient(n.x - r, n.y - r, n.x + r, n.y + r);
      rg.addColorStop(0, n.gradient[0]);
      rg.addColorStop(0.5, n.gradient[1] || n.accent);
      rg.addColorStop(1, n.gradient[2] || n.gradient[0]);
      ctx.beginPath();
      ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
      ctx.strokeStyle = rg;
      ctx.lineWidth = (hoveredNode === n || selectedNode === n) ? 3.2 : (n.kind === "parent" ? 2.5 : 1.9);
      ctx.stroke();

      ctx.restore();
    }

    function render(now) {
      var dt = (now - t0) * 0.001;
      var light = isLight();

      // Smooth spring interpolation toward layout targets
      nodes.forEach(function (n) {
        n.x += (n.tx - n.x) * 0.14;
        n.y += (n.ty - n.y) * 0.14;
      });

      ctx.save();
      ctx.scale(dpr, dpr);

      // Clean architectural studio stage background
      var bg = ctx.createRadialGradient(W * 0.5, mode === "tree" ? 80 : H * 0.5, 20, W * 0.5, H * 0.5, Math.max(W, H) * 0.72);
      if (light) {
        bg.addColorStop(0, "#fffdf9");
        bg.addColorStop(1, "#f4ede2");
      } else {
        bg.addColorStop(0, "#101422");
        bg.addColorStop(0.55, "#090b12");
        bg.addColorStop(1, "#05060a");
      }
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      // Subtle architectural coordinate grid
      ctx.strokeStyle = light ? "rgba(120,96,70,0.07)" : "rgba(148,163,184,0.055)";
      ctx.lineWidth = 1;
      var step = 48;
      ctx.beginPath();
      for (var gx = step; gx < W; gx += step) { ctx.moveTo(gx, 0); ctx.lineTo(gx, H); }
      for (var gy = step; gy < H; gy += step) { ctx.moveTo(0, gy); ctx.lineTo(W, gy); }
      ctx.stroke();

      // Orbital guide ellipses in orbit mode
      if (mode === "orbit") {
        ctx.save();
        ctx.setLineDash([4, 6]);
        ctx.strokeStyle = light ? "rgba(120,96,70,0.18)" : "rgba(148,163,184,0.14)";
        ctx.beginPath();
        ctx.ellipse(W * 0.5, H * 0.5, Math.min(W * 0.25, 290), Math.min(H * 0.28, 152), 0, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }

      // 1. Draw animated Bézier branches + flowing spectral energy packets
      edges.forEach(function (e) {
        var active = isEdgeActive(e);
        var highlighted = hoveredNode && (hoveredNode === e.to || hoveredNode === e.from || hoveredNode.divId === e.divId && hoveredNode.kind === "division");
        var pts = edgeControls(e);
        var lg = ctx.createLinearGradient(pts[0].x, pts[0].y, pts[3].x, pts[3].y);
        lg.addColorStop(0, e.gradient[0]);
        lg.addColorStop(0.55, e.gradient[1] || e.gradient[0]);
        lg.addColorStop(1, e.gradient[2] || e.gradient[0]);

        ctx.save();
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pts[0].y);
        ctx.bezierCurveTo(pts[1].x, pts[1].y, pts[2].x, pts[2].y, pts[3].x, pts[3].y);
        ctx.strokeStyle = lg;
        ctx.globalAlpha = active ? (highlighted ? 0.92 : (e.kind === "primary" ? 0.58 : 0.34)) : 0.08;
        ctx.lineWidth = e.kind === "primary" ? (highlighted ? 2.8 : 2.0) : (highlighted ? 1.8 : 1.15);
        ctx.stroke();

        // Live streaming physics pulse dot along active branches
        if (active && !paused) {
          var speed = e.kind === "primary" ? 0.28 : 0.22;
          var u = (dt * speed + e.phase) % 1;
          var pt = cubicPoint(pts[0], pts[1], pts[2], pts[3], u);
          ctx.globalAlpha = e.kind === "primary" ? 0.95 : 0.72;
          ctx.fillStyle = e.gradient[1] || "#ffffff";
          ctx.shadowColor = e.gradient[0];
          ctx.shadowBlur = e.kind === "primary" ? 10 : 6;
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, e.kind === "primary" ? 3.2 : 2.1, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();
      });

      // 2. Draw software leaf pills (Tier 2)
      var compact = W < 760;
      nodes.forEach(function (n) {
        if (n.kind !== "software") return;
        var active = isNodeActive(n);
        var isHov = hoveredNode === n || selectedNode === n;
        ctx.save();
        ctx.globalAlpha = active ? (isHov ? 1 : 0.9) : 0.16;

        // Glowing node core
        ctx.beginPath();
        ctx.arc(n.x, n.y, isHov ? n.r + 2 : n.r, 0, Math.PI * 2);
        ctx.fillStyle = isHov ? "#ffffff" : n.accent;
        if (isHov) { ctx.shadowColor = n.accent; ctx.shadowBlur = 12; }
        ctx.fill();
        ctx.strokeStyle = light ? "#1a1410" : "#05060a";
        ctx.lineWidth = 1.5;
        ctx.stroke();

        // Crisp pill label on desktop (or when division is focused on mobile)
        if (!compact || focusDiv === n.divId || isHov) {
          ctx.shadowBlur = 0;
          ctx.font = (isHov ? "600 11.2px" : "500 10.3px") + " 'Segoe UI', system-ui, sans-serif";
          var txt = n.label.replace(/^Periastra\s+/i, "");
          if (txt.length > 21) txt = txt.slice(0, 19) + "…";
          var tw = ctx.measureText(txt).width;
          var px = n.x + (mode === "orbit" && n.x < W * 0.5 ? -(tw + 14) : 12);
          if (mode === "tree") {
            px = n.x - tw * 0.5;
          }
          px = Math.max(10, Math.min(W - tw - 10, px));
          var py = mode === "tree" ? n.y + 19 : n.y + 4;
          // Subtle backing pill for legibility
          ctx.fillStyle = light ? "rgba(255,252,247,0.88)" : "rgba(8,10,16,0.82)";
          var rx0 = px - 5, ry0 = py - 10, rw = tw + 10, rh = 15;
          ctx.beginPath();
          if (ctx.roundRect) ctx.roundRect(rx0, ry0, rw, rh, 4); else ctx.rect(rx0, ry0, rw, rh);
          ctx.fill();
          if (isHov) {
            ctx.strokeStyle = n.accent;
            ctx.lineWidth = 1;
            ctx.stroke();
          }
          ctx.fillStyle = isHov ? (light ? "#11131a" : "#ffffff") : (light ? "#2a231c" : "#d8dde9");
          ctx.fillText(txt, px, py);
        }
        ctx.restore();
      });

      // 3. Draw 6 Sub-Company Nodes (Tier 1)
      nodes.forEach(function (n) {
        if (n.kind !== "division") return;
        var active = isNodeActive(n);
        var isHov = hoveredNode === n || selectedNode === n || focusDiv === n.id;
        drawEmblemCircle(n, imgs[n.id], isHov ? 0.9 : 0.45, active);

        ctx.save();
        ctx.globalAlpha = active ? 1 : 0.28;
        ctx.textAlign = "center";
        ctx.font = "700 " + (compact ? "10.5px" : "12.5px") + " Georgia, 'Times New Roman', serif";
        ctx.fillStyle = light ? "#1a1410" : "#f7f5f0";
        ctx.fillText(n.short, n.x, n.y + n.r + 16);
        if (!compact) {
          ctx.font = "600 9px 'Consolas', monospace";
          ctx.fillStyle = n.accent;
          ctx.fillText("DIV " + n.code, n.x, n.y - n.r - 8);
        }
        ctx.restore();
      });

      // 4. Draw Parent Node (Tier 0: Periastra Labs)
      var pulse = paused ? 0 : (Math.sin(dt * 2.2) * 0.5 + 0.5);
      ctx.save();
      ctx.beginPath();
      ctx.arc(parentNode.x, parentNode.y, parentNode.r + 8 + pulse * 10, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(56,189,248," + (0.28 - pulse * 0.2).toFixed(3) + ")";
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.restore();

      drawEmblemCircle(parentNode, imgs.parent, 0.85, true);
      ctx.save();
      ctx.textAlign = "center";
      ctx.font = "700 " + (compact ? "13px" : "15px") + " Georgia, 'Times New Roman', serif";
      ctx.fillStyle = light ? "#141210" : "#ffffff";
      ctx.fillText("PERIASTRA LABS", parentNode.x, parentNode.y + parentNode.r + 19);
      ctx.font = "600 9.5px 'Consolas', monospace";
      ctx.fillStyle = light ? "#8a4b12" : "#38bdf8";
      ctx.fillText("PARENT ARCHITECTURE · 6 DIVISIONS · " + softwareCount + " ENGINES", parentNode.x, parentNode.y - parentNode.r - 10);
      ctx.restore();

      ctx.restore();
      requestAnimationFrame(render);
    }

    function updateInspector(n) {
      if (!insp || !n) return;
      if (n.kind === "parent") {
        insp.innerHTML =
          '<div class="pl-ct-insp-head">' +
            '<img src="' + assetUrl(parent.logo) + '" alt="Periastra Labs 3D emblem" width="52" height="52">' +
            '<div><span class="pl-ct-kicker">Parent Architecture · Certified Multi-Physics OS</span>' +
            '<h3>Periastra Labs</h3>' +
            '<p>Unified mathematical conservation core governing six industry-specialized divisions — Aether, Vanguard, Atlas, Helios, Meridian, and Aurum — spanning ' + softwareCount + ' production solvers and research engines.</p></div>' +
          '</div>' +
          '<div class="pl-ct-insp-actions">' +
            '<a class="btn btn-primary" href="#products">Explore Flagship Platforms →</a>' +
            '<a class="btn" href="' + routeUrl("why-periastra.html") + '">Why Periastra?</a>' +
          '</div>';
      } else if (n.kind === "division") {
        var d = n.data;
        var pills = (d.software || []).map(function (s) {
          return '<a class="pl-ct-sw-pill" href="' + routeUrl(s.href) + '"><strong>' + s.name + '</strong><span>' + s.kind + '</span></a>';
        }).join("");
        var metrics = (d.metrics || []).map(function (m) {
          return '<div><dt>' + m[0] + '</dt><dd>' + m[1] + '</dd></div>';
        }).join("");
        insp.innerHTML =
          '<div class="pl-ct-insp-head">' +
            '<img src="' + assetUrl(d.logo) + '" alt="' + d.name + ' 3D emblem" width="52" height="52">' +
            '<div><span class="pl-ct-kicker" style="color:' + d.accent + '">Division ' + d.code + ' · ' + d.industry + '</span>' +
            '<h3>' + d.name + '</h3>' +
            '<p>' + d.summary + '</p></div>' +
          '</div>' +
          '<dl class="pl-ct-insp-metrics">' + metrics + '</dl>' +
          '<div class="pl-ct-insp-sw">' + pills + '</div>' +
          '<div class="pl-ct-insp-actions">' +
            '<a class="btn btn-primary" href="' + routeUrl(d.cta_href) + '">' + d.cta_label + '</a>' +
            '<a class="btn" href="#div-' + d.id + '">Jump to Division Card ↓</a>' +
          '</div>';
      } else if (n.kind === "software") {
        var pd = n.parentDiv;
        insp.innerHTML =
          '<div class="pl-ct-insp-head">' +
            '<img src="' + assetUrl(pd.logo) + '" alt="' + pd.name + ' 3D emblem" width="52" height="52">' +
            '<div><span class="pl-ct-kicker" style="color:' + pd.accent + '">' + pd.name + ' · ' + n.sub + '</span>' +
            '<h3>' + n.label + '</h3>' +
            '<p>Active engine inside <strong>' + pd.name + '</strong> (' + pd.industry + '). Click below to launch the interactive specification, benchmarks, and live solver interface.</p></div>' +
          '</div>' +
          '<div class="pl-ct-insp-actions">' +
            '<a class="btn btn-primary" href="' + routeUrl(n.href) + '">Open ' + n.label + ' →</a>' +
            '<a class="btn" href="#div-' + pd.id + '">Inspect ' + pd.name + '</a>' +
          '</div>';
      }
    }

    function hitTest(mx, my) {
      // Check parent & divisions first, then software leaves
      for (var i = nodes.length - 1; i >= 0; i--) {
        var n = nodes[i];
        var hitR = n.kind === "software" ? Math.max(16, n.r + 8) : (n.r + 8);
        var dx = mx - n.x, dy = my - n.y;
        if (dx * dx + dy * dy <= hitR * hitR) return n;
      }
      return null;
    }

    cv.addEventListener("mousemove", function (ev) {
      var rect = cv.getBoundingClientRect();
      var mx = ev.clientX - rect.left;
      var my = ev.clientY - rect.top;
      var h = hitTest(mx, my);
      hoveredNode = h;
      cv.style.cursor = h ? "pointer" : "default";
      if (tip) {
        if (h) {
          tip.hidden = false;
          tip.innerHTML = "<strong>" + h.label + "</strong><span>" + h.sub + "</span>";
          tip.style.left = Math.min(rect.width - 210, Math.max(12, mx + 14)) + "px";
          tip.style.top = Math.max(12, my - 46) + "px";
        } else {
          tip.hidden = true;
        }
      }
    });

    cv.addEventListener("mouseleave", function () {
      hoveredNode = null;
      if (tip) tip.hidden = true;
    });

    cv.addEventListener("click", function (ev) {
      var rect = cv.getBoundingClientRect();
      var h = hitTest(ev.clientX - rect.left, ev.clientY - rect.top);
      if (!h) return;
      selectedNode = h;
      if (h.kind === "division") {
        setFocus(h.id);
      } else if (h.kind === "parent") {
        setFocus("all");
      } else if (h.kind === "software") {
        setFocus(h.divId);
      }
      updateInspector(h);
    });

    function setFocus(id) {
      focusDiv = id;
      filterBtns.forEach(function (b) {
        var on = b.getAttribute("data-ctree-focus") === id;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }

    filterBtns.forEach(function (b) {
      b.addEventListener("click", function () {
        var id = b.getAttribute("data-ctree-focus") || "all";
        setFocus(id);
        selectedNode = id === "all" ? parentNode : (nodes.find(function (n) { return n.id === id; }) || parentNode);
        updateInspector(selectedNode);
      });
    });

    modeBtns.forEach(function (b) {
      b.addEventListener("click", function () {
        mode = b.getAttribute("data-ctree-mode") || "tree";
        modeBtns.forEach(function (x) {
          var on = x === b;
          x.classList.toggle("is-active", on);
          x.setAttribute("aria-pressed", on ? "true" : "false");
        });
        computeTargets();
      });
    });

    if (pauseBtn) {
      pauseBtn.addEventListener("click", function () {
        paused = !paused;
        pauseBtn.textContent = paused ? "Resume Motion" : "Pause Motion";
      });
    }

    resize();
    updateInspector(parentNode);
    window.addEventListener("resize", resize);
    requestAnimationFrame(render);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initCompanyTree);
  } else {
    initCompanyTree();
  }
})();
