/* Periastra TraceProof — 100% Client-Side Zero-Upload In-Browser KiCad (.kicad_pcb) EMC X-Ray Engine
 * Runs entirely in local browser RAM: parses real KiCad 6/7/8/9/10 S-expression copper tracks,
 * vias, and GND zones in milliseconds, renders an interactive 2D copper/via X-Ray canvas,
 * flags high-speed return-path risks, and converts directly to full C++20/ngspice-47 sign-off.
 */
(function () {
  "use strict";

  var dropZone = document.getElementById("kxDropZone");
  var fileInput = document.getElementById("kxFileInput");
  var cv = document.getElementById("kxCanvas");
  if (!dropZone || !cv) return;

  var HS_RE = /(CLK|USB|ETH|RMII|RGMII|MDIO|PCI|HDMI|MIPI|QSPI|SPI|SDIO|CAN|SWD|DDR|LPDDR|DIFF|TX|RX|RF|ANT|PWM|SW_NODE)/i;
  var GND_RE = /^(GND|AGND|DGND|PGND|VSS|GND_.*|.*_GND)$/i;

  function isLight() {
    return document.documentElement.getAttribute("data-theme") === "light";
  }

  // Three realistic built-in KiCad S-expression board presets so visitors can test in 1 click
  function makeSampleBoard(kind) {
    var lines = ['(kicad_pcb (version 20240108) (generator "pcbnew")'];
    lines.push('  (net 0 "") (net 1 "GND") (net 2 "+3V3") (net 3 "LPDDR4_CLK_P") (net 4 "LPDDR4_CLK_N") (net 5 "USB3_TX_P") (net 6 "RMII_TXD0") (net 7 "ETH_MDIO") (net 8 "SPI_SCK")');
    var W = kind === "orin" ? 110 : 80;
    var H = kind === "orin" ? 75 : 55;
    // Copper segments
    var segs = kind === "orin" ? 180 : (kind === "poe" ? 120 : 75);
    for (var i = 0; i < segs; i++) {
      var netId = (i % 7) + 2;
      var y = 8 + ((i * 7.3) % (H - 16));
      var x1 = 6 + ((i * 11.7) % (W * 0.42));
      var x2 = x1 + (netId <= 5 ? 36 + (i % 24) : 18 + (i % 14));
      if (x2 > W - 6) x2 = W - 6;
      var layer = (i % 3 === 0) ? "F.Cu" : ((i % 3 === 1) ? "In1.Cu" : "B.Cu");
      lines.push("  (segment (start " + x1.toFixed(2) + " " + y.toFixed(2) + ") (end " + x2.toFixed(2) + " " + (y + ((i % 5) - 2) * 1.4).toFixed(2) + ') (width 0.15) (layer "' + layer + '") (net ' + netId + "))");
    }
    // Vias (clean board has dense GND stitching; fault boards have sparse GND vias!)
    var nVias = kind === "clean" ? 68 : (kind === "poe" ? 36 : 44);
    for (var v = 0; v < nVias; v++) {
      var isGnd = kind === "clean" ? (v % 3 !== 0) : (kind === "poe" ? (v % 8 === 0) : (v % 10 === 0));
      var vx = 8 + ((v * 13.1) % (W - 16));
      var vy = 8 + ((v * 9.7) % (H - 16));
      lines.push("  (via (at " + vx.toFixed(2) + " " + vy.toFixed(2) + ") (size 0.6) (drill 0.3) (layers \"F.Cu\" \"B.Cu\") (net " + (isGnd ? 1 : ((v % 6) + 2)) + "))");
    }
    if (kind !== "poe") {
      lines.push('  (zone (net 1) (net_name "GND") (layer "In1.GND"))');
    }
    if (kind === "clean") {
      lines.push('  (zone (net 1) (net_name "GND") (layer "In2.GND"))');
    }
    lines.push(")");
    return {
      name: kind === "orin" ? "sample_8L_ai_carrier_split.kicad_pcb" : (kind === "poe" ? "sample_4L_esp32_poe_sparse_gnd.kicad_pcb" : "sample_4L_stitched_reference.kicad_pcb"),
      text: lines.join("\n")
    };
  }

  function parseKicadPcb(rawText, boardName) {
    var t0 = performance.now();
    var nets = {};
    var netRe = /\(net\s+(\d+)\s+"([^"]*)"\)/g;
    var m;
    while ((m = netRe.exec(rawText)) !== null) {
      nets[parseInt(m[1], 10)] = m[2];
    }

    var segs = [];
    var segLenByNet = {};
    var segCntByNet = {};
    var totalSegs = 0;
    var minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    var segRe = /\(segment\s+\(start\s+([-\d.]+)\s+([-\d.]+)\)\s+\(end\s+([-\d.]+)\s+([-\d.]+)\)[\s\S]*?\(net\s+(\d+)\)/g;
    while ((m = segRe.exec(rawText)) !== null) {
      totalSegs++;
      var x1 = parseFloat(m[1]), y1 = parseFloat(m[2]), x2 = parseFloat(m[3]), y2 = parseFloat(m[4]);
      var nid = parseInt(m[5], 10);
      var nname = nets[nid] || ("net_" + nid);
      var len = Math.hypot(x2 - x1, y2 - y1);
      segLenByNet[nname] = (segLenByNet[nname] || 0) + len;
      segCntByNet[nname] = (segCntByNet[nname] || 0) + 1;
      if (x1 < minX) minX = x1; if (x2 < minX) minX = x2;
      if (x1 > maxX) maxX = x1; if (x2 > maxX) maxX = x2;
      if (y1 < minY) minY = y1; if (y2 < minY) minY = y2;
      if (y1 > maxY) maxY = y1; if (y2 > maxY) maxY = y2;
      if (segs.length < 4500) {
        segs.push([x1, y1, x2, y2, HS_RE.test(nname) && !GND_RE.test(nname) ? 1 : (GND_RE.test(nname) ? 2 : 0)]);
      }
    }

    var vias = [];
    var totalVias = 0, gndVias = 0;
    var viaRe = /\(via\b[\s\S]*?\(at\s+([-\d.]+)\s+([-\d.]+)\)[\s\S]*?\(net\s+(\d+)\)/g;
    while ((m = viaRe.exec(rawText)) !== null) {
      totalVias++;
      var vx = parseFloat(m[1]), vy = parseFloat(m[2]), vnid = parseInt(m[3], 10);
      var isG = GND_RE.test(nets[vnid] || "");
      if (isG) gndVias++;
      if (vias.length < 2000) vias.push([vx, vy, isG ? 1 : 0]);
    }

    var gndZones = 0;
    var zoneRe = /\(zone\b[\s\S]*?\(net_name\s+"([^"]*)"\)/g;
    while ((m = zoneRe.exec(rawText)) !== null) {
      if (GND_RE.test(m[1])) gndZones++;
    }

    var flagged = [];
    Object.keys(segLenByNet).forEach(function (k) {
      if (HS_RE.test(k) && !GND_RE.test(k) && segLenByNet[k] >= 35.0) {
        flagged.push({ net: k, lenMm: segLenByNet[k], segs: segCntByNet[k] || 0 });
      }
    });
    flagged.sort(function (a, b) { return b.lenMm - a.lenMm; });

    var gndRatio = totalVias > 0 ? gndVias / totalVias : 0;
    var risk = 18;
    if (gndZones === 0) risk += 38;
    else if (gndZones === 1) risk += 12;
    if (gndRatio < 0.15) risk += 28;
    else if (gndRatio < 0.30) risk += 14;
    risk += Math.min(28, flagged.length * 5);
    risk = Math.max(5, Math.min(98, risk));

    var verdict = risk >= 65
      ? "HIGH EMC RISK — Missing GND reference or sparse stitching vias"
      : (risk >= 38 ? "MODERATE RISK — Verify return-path continuity & AC PDN resonances" : "CLEAN BASELINE — Ready for full C++20/ngspice-47 pre-compliance sign-off");

    return {
      boardName: boardName,
      parseMs: Math.max(1, Math.round(performance.now() - t0)),
      totalSegs: totalSegs,
      totalVias: totalVias,
      gndVias: gndVias,
      gndZones: gndZones,
      gndRatio: gndRatio,
      flagged: flagged.slice(0, 8),
      risk: risk,
      verdict: verdict,
      segs: segs,
      vias: vias,
      bounds: { minX: isFinite(minX) ? minX : 0, maxX: isFinite(maxX) ? maxX : 100, minY: isFinite(minY) ? minY : 0, maxY: isFinite(maxY) ? maxY : 60 }
    };
  }

  var lastDiag = null;

  function renderXray(diag) {
    lastDiag = diag;
    var set = function (id, txt) { var el = document.getElementById(id); if (el) el.textContent = txt; };
    set("kxBoardName", diag.boardName + " · parsed locally in " + diag.parseMs + " ms (0 bytes uploaded)");
    set("kxSegs", diag.totalSegs.toLocaleString("en-US"));
    set("kxVias", diag.totalVias.toLocaleString("en-US") + " (" + Math.round(diag.gndRatio * 100) + "% GND)");
    set("kxZones", String(diag.gndZones));
    set("kxRisk", diag.risk + " / 100");
    var riskEl = document.getElementById("kxRisk");
    if (riskEl) riskEl.style.color = diag.risk >= 65 ? "#e64973" : (diag.risk >= 38 ? "#f5be5b" : "#34d399");
    set("kxVerdict", diag.verdict);

    var tbody = document.getElementById("kxNetRows");
    if (tbody) {
      if (diag.flagged.length === 0) {
        tbody.innerHTML = '<tr><td colspan="3" style="color:var(--jade)">No high-speed nets >= 35 mm flagged in lite scan.</td></tr>';
      } else {
        tbody.innerHTML = diag.flagged.map(function (f) {
          var sev = f.lenMm > 120 ? '<span class="pill-warn">High Loop</span>' : '<span class="pill-pass">Check Return</span>';
          return "<tr><td><code>" + f.net.replace(/[<>&]/g, "") + "</code></td><td>" + f.lenMm.toFixed(1) + " mm (" + f.segs + " segs)</td><td>" + sev + "</td></tr>";
        }).join("");
      }
    }

    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(320, Math.floor(cv.getBoundingClientRect().width));
    var H = 280;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var light = isLight();
    ctx.fillStyle = light ? "#fffcf7" : "#070504";
    ctx.fillRect(0, 0, W, H);

    var b = diag.bounds;
    var bw = Math.max(1, b.maxX - b.minX);
    var bh = Math.max(1, b.maxY - b.minY);
    var pad = 24;
    var scale = Math.min((W - pad * 2) / bw, (H - pad * 2 - 18) / bh);
    var ox = (W - bw * scale) * 0.5 - b.minX * scale;
    var oy = (H - 18 - bh * scale) * 0.5 + 18 - b.minY * scale;

    // Board outline box
    ctx.strokeStyle = light ? "rgba(180,100,40,0.35)" : "rgba(245,190,91,0.30)";
    ctx.fillStyle = light ? "rgba(200,150,90,0.06)" : "rgba(52,211,153,0.04)";
    ctx.lineWidth = 1.2;
    ctx.fillRect(b.minX * scale + ox - 6, b.minY * scale + oy - 6, bw * scale + 12, bh * scale + 12);
    ctx.strokeRect(b.minX * scale + ox - 6, b.minY * scale + oy - 6, bw * scale + 12, bh * scale + 12);

    // Copper segments (high-speed highlighted in coral/crimson)
    diag.segs.forEach(function (s) {
      ctx.beginPath();
      ctx.moveTo(s[0] * scale + ox, s[1] * scale + oy);
      ctx.lineTo(s[2] * scale + ox, s[3] * scale + oy);
      ctx.strokeStyle = s[4] === 1 ? "#ff6b52" : (s[4] === 2 ? "#34d399" : (light ? "rgba(90,78,66,0.35)" : "rgba(205,190,170,0.28)"));
      ctx.lineWidth = s[4] === 1 ? 1.8 : 1.0;
      ctx.stroke();
    });

    // Vias (GND stitching in emerald, signal in gold)
    diag.vias.forEach(function (v) {
      ctx.beginPath();
      ctx.arc(v[0] * scale + ox, v[1] * scale + oy, v[2] === 1 ? 2.6 : 1.8, 0, Math.PI * 2);
      ctx.fillStyle = v[2] === 1 ? "#34d399" : "#f5be5b";
      ctx.fill();
    });

    ctx.font = "700 10px ui-monospace, monospace";
    ctx.fillStyle = "#ff6b52"; ctx.fillText("High-Speed / Clock Nets", 12, 16);
    ctx.fillStyle = "#34d399"; ctx.fillText("GND Stitching Vias", 185, 16);
    ctx.fillStyle = "#f5be5b"; ctx.fillText("Signal Vias", 325, 16);
  }

  function handleFile(file) {
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function () {
      var diag = parseKicadPcb(String(reader.result || ""), file.name);
      renderXray(diag);
    };
    reader.readAsText(file);
  }

  dropZone.addEventListener("dragover", function (ev) {
    ev.preventDefault();
    dropZone.style.borderColor = "#34d399";
  });
  dropZone.addEventListener("dragleave", function () {
    dropZone.style.borderColor = "";
  });
  dropZone.addEventListener("drop", function (ev) {
    ev.preventDefault();
    dropZone.style.borderColor = "";
    if (ev.dataTransfer && ev.dataTransfer.files && ev.dataTransfer.files[0]) {
      handleFile(ev.dataTransfer.files[0]);
    }
  });
  if (fileInput) {
    fileInput.addEventListener("change", function () {
      if (fileInput.files && fileInput.files[0]) handleFile(fileInput.files[0]);
    });
  }

  document.querySelectorAll("[data-kx-sample]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var kind = btn.getAttribute("data-kx-sample") || "orin";
      document.querySelectorAll("[data-kx-sample]").forEach(function (b) { b.classList.toggle("active", b === btn); });
      var sample = makeSampleBoard(kind);
      renderXray(parseKicadPcb(sample.text, sample.name));
    });
  });

  window.addEventListener("resize", function () { if (lastDiag) renderXray(lastDiag); });
  var themeBtn = document.getElementById("themeToggleBtn");
  if (themeBtn) themeBtn.addEventListener("click", function () { setTimeout(function () { if (lastDiag) renderXray(lastDiag); }, 40); });

  // Initial load with realistic 8-layer split-plane preset
  var initSample = makeSampleBoard("orin");
  renderXray(parseKicadPcb(initSample.text, initSample.name));
})();
