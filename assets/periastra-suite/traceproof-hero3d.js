/* Interactive 3D Multi-Layer PCB Digital Twin Hero Stage for swapnilsingh.co.in/traceproof.html
 * Pure vanilla Canvas 2D isometric projection: drag to orbit, explode 4-layer stackup,
 * toggle Before vs. After Stitching-Via Auto-Fix (-41.9 dB -> +8.1 dB). */
(function () {
  "use strict";

  const cv = document.getElementById("tpHero3d");
  if (!cv) return;
  const ctx = cv.getContext("2d");

  const cam = { yaw: -0.58, pitch: 0.62, explode: 0.56, dragging: false, lx: 0, ly: 0 };
  let autofix = false;
  let phase = 0;

  const btnBefore = document.getElementById("tpBtnBefore");
  const btnAfter = document.getElementById("tpBtnAfter");
  const rngExp = document.getElementById("tpHeroExplode");
  const hudEmi = document.getElementById("tpHudEmi");
  const hudPdn = document.getElementById("tpHudPdn");
  const hudSplit = document.getElementById("tpHudSplit");
  const hudState = document.getElementById("tpHudState");

  function syncState(fixed) {
    autofix = fixed;
    if (btnBefore) btnBefore.classList.toggle("active", !fixed);
    if (btnAfter) btnAfter.classList.toggle("active", fixed);
    if (hudEmi) {
      hudEmi.textContent = fixed ? "+8.1 dB (Pass)" : "-41.9 dB (Fail)";
      hudEmi.style.color = fixed ? "#34d399" : "#e64973";
    }
    if (hudPdn) {
      hudPdn.textContent = fixed ? "97.1 mOhm" : "394.8 mOhm";
      hudPdn.style.color = fixed ? "#34d399" : "#f59e0b";
    }
    if (hudSplit) {
      hudSplit.textContent = fixed ? "0 splits (24.7 nH)" : "4 splits (45.2 nH)";
      hudSplit.style.color = fixed ? "#34d399" : "#e64973";
    }
    if (hudState) {
      hudState.textContent = fixed
        ? "Stitching vias applied: +50.0 dB EMI recovery, -46% IR-drop"
        : "6 mm GND split beneath switching traces excites slot radiation";
    }
  }

  if (btnBefore) btnBefore.addEventListener("click", () => syncState(false));
  if (btnAfter) btnAfter.addEventListener("click", () => syncState(true));
  if (rngExp) rngExp.addEventListener("input", () => { cam.explode = parseFloat(rngExp.value) / 100; });

  cv.addEventListener("mousedown", (e) => { cam.dragging = true; cam.lx = e.clientX; cam.ly = e.clientY; });
  window.addEventListener("mouseup", () => { cam.dragging = false; });
  window.addEventListener("mousemove", (e) => {
    if (!cam.dragging) return;
    cam.yaw += (e.clientX - cam.lx) * 0.008;
    cam.pitch = Math.max(0.26, Math.min(1.18, cam.pitch + (e.clientY - cam.ly) * 0.006));
    cam.lx = e.clientX;
    cam.ly = e.clientY;
  });

  const tracks = [
    [12, 16, 78, 16, 1], [12, 22, 78, 22, 1], [12, 28, 78, 28, 1], [12, 34, 78, 34, 1],
    [18, 44, 72, 44, 2], [22, 50, 68, 50, 2], [20, 12, 20, 52, 0], [68, 12, 68, 52, 0]
  ];
  const stitchVias = [[44, 15], [44, 25], [44, 35]];

  function draw() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = cv.getBoundingClientRect();
    const w = Math.max(320, Math.floor(rect.width));
    const h = Math.max(260, Math.floor(rect.height));
    if (cv.width !== Math.floor(w * dpr) || cv.height !== Math.floor(h * dpr)) {
      cv.width = Math.floor(w * dpr);
      cv.height = Math.floor(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const bg = ctx.createRadialGradient(w * 0.5, h * 0.44, 18, w * 0.5, h * 0.5, w * 0.65);
    bg.addColorStop(0, "#1c130d");
    bg.addColorStop(1, "#070504");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    const bw = 90, bh = 60;
    const sc = (Math.min(w, h) * 0.60) / bw;
    const cy = Math.cos(cam.yaw), sy = Math.sin(cam.yaw);
    const cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch);
    const proj = (xm, ym, z) => {
      const x0 = (xm - bw * 0.5) * sc;
      const y0 = (ym - bh * 0.5) * sc;
      return [w * 0.5 + (x0 * cy - y0 * sy), h * 0.58 + (x0 * sy + y0 * cy) * sp - z * cp];
    };

    const dz = 10 + cam.explode * 30;
    const zB = -dz * 1.05, zP = -dz * 0.35, zG = dz * 0.35, zF = dz * 1.05, zH = zF + 20 + cam.explode * 16;

    function slab(z, fill, stroke, lbl) {
      const p0 = proj(0, 0, z), p1 = proj(bw, 0, z), p2 = proj(bw, bh, z), p3 = proj(0, bh, z);
      ctx.beginPath();
      ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.lineTo(p2[0], p2[1]); ctx.lineTo(p3[0], p3[1]);
      ctx.closePath();
      ctx.fillStyle = fill; ctx.fill();
      ctx.strokeStyle = stroke; ctx.lineWidth = 1.1; ctx.stroke();
      ctx.fillStyle = "#c4b8a6"; ctx.font = "10px ui-monospace, monospace";
      ctx.textAlign = "right";
      ctx.fillText(lbl, p0[0] - 8, p0[1] + 3);
      ctx.textAlign = "left";
    }

    slab(zB, "rgba(22,36,28,0.48)", "rgba(245,190,91,0.22)", "B.Cu");
    slab(zP, "rgba(68,34,16,0.45)", "rgba(255,122,69,0.34)", "In2.PWR");
    slab(zG, "rgba(18,46,35,0.62)", "rgba(52,211,153,0.45)", "In1.GND");

    // Draw real 6 mm GND split void when autofix is false
    if (!autofix) {
      const s0 = proj(41, 6, zG), s1 = proj(47, 6, zG), s2 = proj(47, 46, zG), s3 = proj(41, 46, zG);
      ctx.beginPath();
      ctx.moveTo(s0[0], s0[1]); ctx.lineTo(s1[0], s1[1]); ctx.lineTo(s2[0], s2[1]); ctx.lineTo(s3[0], s3[1]);
      ctx.closePath();
      ctx.fillStyle = "rgba(230,73,115,0.58)"; ctx.fill();
    }

    // Via columns
    ctx.strokeStyle = "rgba(245,220,175,0.35)"; ctx.lineWidth = 1;
    [[14, 16], [76, 16], [14, 34], [76, 34], [20, 48], [68, 48]].forEach((v) => {
      const a = proj(v[0], v[1], zB), b = proj(v[0], v[1], zF);
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
    });

    slab(zF, "rgba(26,20,16,0.68)", "rgba(245,190,91,0.62)", "F.Cu");

    // Copper tracks + animated current packets
    tracks.forEach((tr, idx) => {
      const a = proj(tr[0], tr[1], zF + 0.5), b = proj(tr[2], tr[3], zF + 0.5);
      ctx.strokeStyle = tr[4] === 1 ? "rgba(255,204,112,0.92)" : (tr[4] === 2 ? "rgba(255,122,69,0.82)" : "rgba(185,170,152,0.28)");
      ctx.lineWidth = tr[4] === 1 ? 1.6 : 0.9;
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      if (tr[4] > 0) {
        const u = (phase + idx * 0.19) % 1.0;
        const pt = proj(tr[0] + (tr[2] - tr[0]) * u, tr[1] + (tr[3] - tr[1]) * u, zF + 1.5);
        ctx.fillStyle = tr[4] === 1 ? "#fff4cc" : "#ff9b6a";
        ctx.beginPath(); ctx.arc(pt[0], pt[1], 2.0, 0, Math.PI * 2); ctx.fill();
      }
    });

    // Stitching vias OR crimson hotspot ring
    if (autofix) {
      stitchVias.forEach((sv) => {
        const a = proj(sv[0], sv[1], zG), b = proj(sv[0], sv[1], zF + 4);
        ctx.strokeStyle = "#34d399"; ctx.lineWidth = 2.8;
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
        ctx.fillStyle = "#6ee7b7";
        ctx.beginPath(); ctx.arc(b[0], b[1], 3.4, 0, Math.PI * 2); ctx.fill();
      });
    } else {
      const hs = proj(44, 24, zG);
      const pr = 7 + 4 * Math.sin(phase * Math.PI * 2);
      ctx.strokeStyle = "#e64973"; ctx.lineWidth = 2.1;
      ctx.beginPath(); ctx.arc(hs[0], hs[1], pr, 0, Math.PI * 2); ctx.stroke();
    }

    // 3D Volumetric Metal GPU H-Field Mesh floating above F.Cu
    const nx = 18, ny = 12;
    const peakLift = autofix ? 14 : 48;
    const fieldVal = (u, v) => {
      const dx = (u - 0.49) / 0.16, dy = (v - 0.40) / 0.22;
      const lobe = Math.exp(-(dx * dx + dy * dy));
      const base = 0.22 * Math.exp(-(((u - 0.5) / 0.45) ** 2 + ((v - 0.5) / 0.45) ** 2));
      return autofix ? (0.35 * base + 0.18 * lobe) : (base + 0.85 * lobe);
    };
    for (let r = 0; r < ny - 1; r++) {
      for (let c = 0; c < nx - 1; c++) {
        const u0 = c / (nx - 1), u1 = (c + 1) / (nx - 1);
        const v0 = r / (ny - 1), v1 = (r + 1) / (ny - 1);
        const t00 = fieldVal(u0, v0), t10 = fieldVal(u1, v0), t11 = fieldVal(u1, v1), t01 = fieldVal(u0, v1);
        const tm = 0.25 * (t00 + t10 + t11 + t01);
        const p00 = proj(u0 * bw, v0 * bh, zH + t00 * peakLift);
        const p10 = proj(u1 * bw, v0 * bh, zH + t10 * peakLift);
        const p11 = proj(u1 * bw, v1 * bh, zH + t11 * peakLift);
        const p01 = proj(u0 * bw, v1 * bh, zH + t01 * peakLift);
        ctx.beginPath();
        ctx.moveTo(p00[0], p00[1]); ctx.lineTo(p10[0], p10[1]); ctx.lineTo(p11[0], p11[1]); ctx.lineTo(p01[0], p01[1]);
        ctx.closePath();
        const R = autofix ? Math.floor(40 + 95 * tm) : Math.floor(175 + 80 * tm);
        const G = autofix ? Math.floor(145 + 95 * tm) : Math.floor(55 + 150 * Math.pow(tm, 0.85));
        const B = autofix ? Math.floor(115 + 60 * tm) : Math.floor(42 + 65 * (1 - tm));
        ctx.fillStyle = `rgba(${R},${G},${B},${(0.14 + 0.44 * tm).toFixed(2)})`;
        ctx.strokeStyle = autofix ? "rgba(52,211,153,0.34)" : `rgba(245,190,91,${(0.18 + 0.36 * tm).toFixed(2)})`;
        ctx.lineWidth = 0.65;
        ctx.fill(); ctx.stroke();
      }
    }

    ctx.fillStyle = "#f5be5b"; ctx.font = "10.5px ui-monospace, monospace";
    ctx.fillText(autofix ? "3D H-FIELD PLUME · POST-AUTOFIX (+8.1 dB MARGIN)" : "3D H-FIELD PLUME · 6 MM GND SPLIT (-41.9 dB VIOLATION)", 14, 20);
    ctx.fillStyle = "#a6998a";
    ctx.fillText("Drag to orbit 3D PCB stackup", 14, h - 12);

    phase = (phase + 0.011) % 1.0;
    requestAnimationFrame(draw);
  }

  syncState(false);
  draw();
})();
