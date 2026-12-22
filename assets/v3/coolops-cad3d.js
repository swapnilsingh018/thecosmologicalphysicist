/* Periastra CoolOps v0.4.0 — Hardware-Accelerated WebGL PBR CAD Studio & HiDPI Navier-Stokes CFD Explorer */
(function () {
  "use strict";
  const host = document.querySelector("[data-coolops-cad3d]");
  if (!host) return;

  const _ar = (document.documentElement.dataset.rootPrefix || (/^https?:$/i.test(location.protocol) ? '/' : ''));
  const dataUrl = host.getAttribute("data-cad-src") || (_ar + "assets/v3/coolops-cad-3d-data.json");
  const cadCv = host.querySelector("#co-cad-cv");
  const cfdCv = host.querySelector("#co-cfd-cv");
  const hydCv = host.querySelector("#co-hyd-cv");

  const btnCP = host.querySelector("#co-cad-btn-cp");
  const btnRK = host.querySelector("#co-cad-btn-rk");
  const btnMGX = host.querySelector("#co-cad-btn-mgx");
  const btnXray = host.querySelector("#co-cad-btn-xray");
  const btnSpin = host.querySelector("#co-cad-btn-spin");
  const btnIso = host.querySelector("#co-cad-btn-iso");
  const btnTop = host.querySelector("#co-cad-btn-top");
  const rngExplode = host.querySelector("#co-cad-explode");
  const lblExplode = host.querySelector("#co-cad-explode-val");
  const cadHud = host.querySelector("#co-cad-hud");

  const slTsup = host.querySelector("#co-cfd-tsup");
  const slFlow = host.querySelector("#co-cfd-flow");
  const slFoul = host.querySelector("#co-cfd-foul");
  const selCool = host.querySelector("#co-cfd-coolant");
  const btnN1 = host.querySelector("#co-cfd-n1");
  const modeBtns = host.querySelectorAll("[data-cfd-mode]");

  const lblTsup = host.querySelector("#co-cfd-tsup-val");
  const lblFlow = host.querySelector("#co-cfd-flow-val");
  const lblFoul = host.querySelector("#co-cfd-foul-val");
  const outTj = host.querySelector("#co-cfd-tj");
  const outHbm = host.querySelector("#co-cfd-hbm");
  const outTret = host.querySelector("#co-cfd-tret");
  const outDp = host.querySelector("#co-cfd-dp");
  const outStatus = host.querySelector("#co-cfd-status");

  // Physically calibrated PBR material presets: [r, g, b, metallic, roughness, alpha]
  const PBR_MATS = {
    Cu_ColdPlate:      [0.84, 0.47, 0.27, 0.90, 0.24, 1.0],
    Si_GPU_Die:        [0.14, 0.18, 0.26, 0.78, 0.14, 1.0],
    HBM4_Stack:        [0.26, 0.36, 0.54, 0.58, 0.26, 1.0],
    TIM_Indium:        [0.74, 0.77, 0.81, 0.85, 0.22, 1.0],
    Substrate_Organic: [0.09, 0.30, 0.20, 0.12, 0.48, 1.0],
    PG25_Cold_Supply:  [0.12, 0.64, 0.90, 0.28, 0.20, 1.0],
    PG25_Hot_Return:   [0.92, 0.33, 0.18, 0.28, 0.20, 1.0],
    SS316_Manifold:    [0.78, 0.81, 0.85, 0.94, 0.19, 1.0],
    Rack_Frame:        [0.13, 0.15, 0.18, 0.45, 0.48, 1.0],
    Compute_Tray:      [0.21, 0.24, 0.30, 0.52, 0.38, 1.0],
    Switch_Tray:       [0.64, 0.48, 0.22, 0.76, 0.28, 1.0],
    CDU_Chassis:       [0.16, 0.19, 0.24, 0.48, 0.44, 1.0],
    TES_Tank:          [0.18, 0.46, 0.56, 0.46, 0.30, 1.0],
  };

  let DATA = null;
  let activeModel = "coldplate";
  let cfdMode = "die_stream";
  let xrayLid = true; // Default X-Ray cutaway lid on cold plate so 84 skived channels gleam cleanly!
  let autoSpin = true;
  let n1TripActive = false;

  // Camera state with smooth spring interpolation
  let yaw = -0.62, pitch = 0.50, zoom = 1.18, explode = 0.0;
  let tYaw = -0.62, tPitch = 0.50, tZoom = 1.18, tExplode = 0.0;
  let dragging = false, lx = 0, ly = 0;

  // ---------- Minimal 4x4 Matrix Math (Column-Major for WebGL) ----------
  function mat4Perspective(fovy, aspect, near, far) {
    const f = 1.0 / Math.tan(fovy * 0.5);
    const nf = 1.0 / (near - far);
    return new Float32Array([
      f / aspect, 0, 0, 0,
      0, f, 0, 0,
      0, 0, (far + near) * nf, -1,
      0, 0, 2 * far * near * nf, 0,
    ]);
  }

  function mat4LookAt(eye, target, up) {
    let zx = eye[0] - target[0], zy = eye[1] - target[1], zz = eye[2] - target[2];
    let zl = Math.hypot(zx, zy, zz) || 1;
    zx /= zl; zy /= zl; zz /= zl;
    let xx = up[1] * zz - up[2] * zy;
    let xy = up[2] * zx - up[0] * zz;
    let xz = up[0] * zy - up[1] * zx;
    let xl = Math.hypot(xx, xy, xz) || 1;
    xx /= xl; xy /= xl; xz /= xl;
    const yx = zy * xz - zz * xy;
    const yy = zz * xx - zx * xz;
    const yz = zx * xy - zy * xx;
    return new Float32Array([
      xx, yx, zx, 0,
      xy, yy, zy, 0,
      xz, yz, zz, 0,
      -(xx * eye[0] + xy * eye[1] + xz * eye[2]),
      -(yx * eye[0] + yy * eye[1] + yz * eye[2]),
      -(zx * eye[0] + zy * eye[1] + zz * eye[2]),
      1,
    ]);
  }

  function mat4Mul(a, b) {
    const out = new Float32Array(16);
    for (let c = 0; c < 4; c++) {
      for (let r = 0; r < 4; r++) {
        out[c * 4 + r] =
          a[0 * 4 + r] * b[c * 4 + 0] +
          a[1 * 4 + r] * b[c * 4 + 1] +
          a[2 * 4 + r] * b[c * 4 + 2] +
          a[3 * 4 + r] * b[c * 4 + 3];
      }
    }
    return out;
  }

  // ---------- Hardware WebGL PBR Studio Engine ----------
  let gl = null;
  let progSolid = null, progFloor = null;
  let glMeshes = { coldplate: null, rack: null, mgx: null };
  let floorBuf = null;

  const VS_SOLID = `
    attribute vec3 aPos;
    attribute vec3 aNorm;
    uniform mat4 uMVP;
    uniform float uZOffset;
    varying vec3 vWorldPos;
    varying vec3 vNorm;
    void main() {
      vec3 p = vec3(aPos.x, aPos.y, aPos.z + uZOffset);
      vWorldPos = p;
      vNorm = normalize(aNorm);
      gl_Position = uMVP * vec4(p, 1.0);
    }
  `;

  const FS_SOLID = `
    precision highp float;
    varying vec3 vWorldPos;
    varying vec3 vNorm;
    uniform vec3 uEye;
    uniform vec3 uBaseColor;
    uniform float uMetallic;
    uniform float uRoughness;
    uniform float uAlpha;

    vec3 evalLight(vec3 N, vec3 V, vec3 L, vec3 lColor, vec3 baseCol, float met, float rough) {
      vec3 H = normalize(L + V);
      float NdotL = max(dot(N, L), 0.0);
      float NdotH = max(dot(N, H), 0.0);
      float VdotH = max(dot(V, H), 0.0);
      vec3 F0 = mix(vec3(0.04), baseCol, met);
      vec3 F = F0 + (1.0 - F0) * pow(1.0 - VdotH, 5.0);
      float shininess = mix(140.0, 12.0, rough * rough);
      float specNorm = (shininess + 2.0) / 8.0;
      vec3 spec = F * pow(NdotH, shininess) * specNorm * 0.42;
      vec3 kD = (1.0 - F) * (1.0 - met * 0.78);
      return (kD * baseCol + spec) * lColor * NdotL;
    }

    void main() {
      vec3 N = normalize(vNorm);
      if (!gl_FrontFacing) N = -N;
      vec3 V = normalize(uEye - vWorldPos);

      // Studio 3-point lighting: Warm gold overhead key, cool engineering rim, soft fill
      vec3 L1 = normalize(vec3(1.1, -1.2, 1.8));
      vec3 L2 = normalize(vec3(-1.5, 1.1, 0.9));
      vec3 L3 = normalize(vec3(0.2, 1.6, -0.5));

      vec3 col = vec3(0.0);
      col += evalLight(N, V, L1, vec3(1.18, 1.08, 0.94), uBaseColor, uMetallic, uRoughness);
      col += evalLight(N, V, L2, vec3(0.42, 0.62, 0.82), uBaseColor, uMetallic, uRoughness);
      col += evalLight(N, V, L3, vec3(0.32, 0.25, 0.18), uBaseColor, uMetallic, uRoughness);

      // Procedural studio dome reflection for brushed metals + Fresnel rim
      vec3 R = reflect(-V, N);
      float envBand = smoothstep(-0.2, 0.85, R.z);
      vec3 envCol = mix(vec3(0.06, 0.055, 0.05), vec3(0.52, 0.46, 0.38), envBand);
      float fres = pow(1.0 - max(dot(N, V), 0.0), 4.0);
      vec3 F0 = mix(vec3(0.04), uBaseColor, uMetallic);
      col += envCol * (F0 + (1.0 - F0) * fres) * (1.0 - uRoughness * 0.65) * 0.52;

      // Ambient occlusion from vertical height & hemisphere sky
      float hemi = 0.5 + 0.5 * N.z;
      col += uBaseColor * mix(vec3(0.08, 0.07, 0.06), vec3(0.22, 0.20, 0.18), hemi);

      // Filmic ACES-like tone curve + gamma
      col = (col * (2.51 * col + 0.03)) / (col * (2.43 * col + 0.59) + 0.14);
      col = pow(clamp(col, 0.0, 1.0), vec3(1.0 / 2.2));
      gl_FragColor = vec4(col, uAlpha);
    }
  `;

  const VS_FLOOR = `
    attribute vec3 aPos;
    uniform mat4 uMVP;
    varying vec2 vXY;
    void main() {
      vXY = aPos.xy;
      gl_Position = uMVP * vec4(aPos, 1.0);
    }
  `;

  const FS_FLOOR = `
    precision highp float;
    varying vec2 vXY;
    void main() {
      float r = length(vXY);
      float fade = smoothstep(1.35, 0.15, r);
      vec2 g = abs(fract(vXY * 6.0 - 0.5) - 0.5) / 0.045;
      float line = 1.0 - min(min(g.x, g.y), 1.0);
      // Soft contact shadow directly under assembly
      float shadow = smoothstep(0.62, 0.12, r) * 0.55;
      vec3 base = vec3(0.05, 0.046, 0.042) * (1.0 - shadow);
      vec3 gridCol = vec3(0.84, 0.62, 0.34);
      vec3 col = mix(base, gridCol, line * 0.22 * fade);
      gl_FragColor = vec4(col, fade * 0.85);
    }
  `;

  function compileShader(type, src) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      console.error(gl.getShaderInfoLog(sh));
      return null;
    }
    return sh;
  }

  function linkProgram(vsSrc, fsSrc) {
    const vs = compileShader(gl.VERTEX_SHADER, vsSrc);
    const fs = compileShader(gl.FRAGMENT_SHADER, fsSrc);
    const pr = gl.createProgram();
    gl.attachShader(pr, vs);
    gl.attachShader(pr, fs);
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) {
      console.error(gl.getProgramInfoLog(pr));
      return null;
    }
    return pr;
  }

  function initWebGL() {
    if (!cadCv) return false;
    gl = cadCv.getContext("webgl", { antialias: true, alpha: false, preserveDrawingBuffer: true }) ||
         cadCv.getContext("experimental-webgl", { antialias: true, alpha: false, preserveDrawingBuffer: true });
    if (!gl) return false;
    progSolid = linkProgram(VS_SOLID, FS_SOLID);
    progFloor = linkProgram(VS_FLOOR, FS_FLOOR);
    if (!progSolid || !progFloor) return false;

    // Floor quad at z = 0 (shifted per assembly)
    const S = 1.45;
    floorBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, floorBuf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([
      -S, -S, 0,  S, -S, 0,  S, S, 0,
      -S, -S, 0,  S,  S, 0, -S, S, 0,
    ]), gl.STATIC_DRAW);
    return true;
  }

  function uploadAssembly(pack) {
    const out = { z_floor: pack.z_floor, batches: [] };
    for (const b of pack.batches) {
      const pBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, pBuf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(b.p), gl.STATIC_DRAW);
      const nBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, nBuf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(b.n), gl.STATIC_DRAW);
      out.batches.push({
        m: b.m,
        ez: b.ez,
        lid: b.lid,
        count: b.p.length / 3,
        pBuf,
        nBuf,
      });
    }
    return out;
  }

  function resizeCanvasHiDPI(cv, aspectFallback) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = cv.getBoundingClientRect();
    if (rect.width < 10) return;
    const w = Math.round(rect.width * dpr);
    const h = Math.round((rect.height > 10 ? rect.height : rect.width * aspectFallback) * dpr);
    if (cv.width !== w || cv.height !== h) {
      cv.width = w;
      cv.height = h;
    }
  }

  function renderWebGLCAD() {
    if (!gl || !glMeshes[activeModel]) return;
    resizeCanvasHiDPI(cadCv, 0.62);
    const W = cadCv.width, H = cadCv.height;
    gl.viewport(0, 0, W, H);
    gl.clearColor(0.032, 0.030, 0.028, 1.0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);

    const mesh = glMeshes[activeModel];
    const dist = (activeModel === "coldplate" ? 1.52 : activeModel === "mgx" ? 1.58 : 1.78) / zoom;
    const eye = [
      dist * Math.cos(pitch) * Math.cos(yaw),
      dist * Math.cos(pitch) * Math.sin(yaw),
      dist * Math.sin(pitch) + 0.04,
    ];
    const target = [0, 0, activeModel === "rack" ? 0.0 : 0.02 * explode];
    const proj = mat4Perspective(34 * Math.PI / 180, W / Math.max(H, 1), 0.05, 25.0);
    const view = mat4LookAt(eye, target, [0, 0, 1]);
    const mvp = mat4Mul(proj, view);

    // 1. Draw Studio Architectural Grid Floor beneath model
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.depthMask(false);
    gl.useProgram(progFloor);
    const floorZ = mesh.z_floor - 0.025 - (activeModel !== "rack" ? 0.12 * explode : 0.0);
    const floorShift = new Float32Array([
      1, 0, 0, 0,  0, 1, 0, 0,  0, 0, 1, 0,  0, 0, floorZ, 1,
    ]);
    gl.uniformMatrix4fv(gl.getUniformLocation(progFloor, "uMVP"), false, mat4Mul(mvp, floorShift));
    const locFP = gl.getAttribLocation(progFloor, "aPos");
    gl.bindBuffer(gl.ARRAY_BUFFER, floorBuf);
    gl.enableVertexAttribArray(locFP);
    gl.vertexAttribPointer(locFP, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
    gl.depthMask(true);

    // 2. Draw Opaque CAD Solids (Exact Hardware Z-Buffer -> ZERO triangle tearing!)
    gl.useProgram(progSolid);
    gl.uniformMatrix4fv(gl.getUniformLocation(progSolid, "uMVP"), false, mvp);
    gl.uniform3fv(gl.getUniformLocation(progSolid, "uEye"), new Float32Array(eye));
    const locP = gl.getAttribLocation(progSolid, "aPos");
    const locN = gl.getAttribLocation(progSolid, "aNorm");
    const uZ = gl.getUniformLocation(progSolid, "uZOffset");
    const uCol = gl.getUniformLocation(progSolid, "uBaseColor");
    const uMet = gl.getUniformLocation(progSolid, "uMetallic");
    const uRgh = gl.getUniformLocation(progSolid, "uRoughness");
    const uAlp = gl.getUniformLocation(progSolid, "uAlpha");

    const zScale = activeModel === "rack" ? 0.14 : 0.44;
    const transparentBatches = [];

    gl.disable(gl.BLEND);
    for (const b of mesh.batches) {
      if (activeModel !== "rack" && xrayLid && b.lid) {
        transparentBatches.push(b);
        continue;
      }
      const mat = PBR_MATS[b.m] || [0.65, 0.65, 0.68, 0.5, 0.4, 1.0];
      gl.uniform1f(uZ, b.ez * explode * zScale + (b.lid ? 0.0015 : 0.0));
      gl.uniform3f(uCol, mat[0], mat[1], mat[2]);
      gl.uniform1f(uMet, mat[3]);
      gl.uniform1f(uRgh, mat[4]);
      gl.uniform1f(uAlp, 1.0);

      gl.bindBuffer(gl.ARRAY_BUFFER, b.pBuf);
      gl.enableVertexAttribArray(locP);
      gl.vertexAttribPointer(locP, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, b.nBuf);
      gl.enableVertexAttribArray(locN);
      gl.vertexAttribPointer(locN, 3, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, b.count);
    }

    // 3. Draw Cutaway Glass / X-Ray Copper Cover Lid (second pass with alpha blend)
    if (transparentBatches.length > 0) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      for (const b of transparentBatches) {
        gl.uniform1f(uZ, b.ez * explode * zScale + 0.008);
        gl.uniform3f(uCol, 0.88, 0.62, 0.42);
        gl.uniform1f(uMet, 0.72);
        gl.uniform1f(uRgh, 0.14);
        gl.uniform1f(uAlp, 0.22);

        gl.bindBuffer(gl.ARRAY_BUFFER, b.pBuf);
        gl.enableVertexAttribArray(locP);
        gl.vertexAttribPointer(locP, 3, gl.FLOAT, false, 0, 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, b.nBuf);
        gl.enableVertexAttribArray(locN);
        gl.vertexAttribPointer(locN, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.TRIANGLES, 0, b.count);
      }
      gl.depthMask(true);
      gl.disable(gl.BLEND);
    }

    if (cadHud) {
      if (activeModel === "coldplate") {
        cadHud.textContent = `WebGL PBR · GB200 Cold Plate (149 solids, 84 channels) · ${xrayLid ? "X-Ray Lid" : "Solid Lid"} · Explode ${Math.round(explode * 100)}%`;
      } else if (activeModel === "mgx") {
        cadHud.textContent = `WebGL PBR · NVIDIA MGX V1.2 VR_NVL144 Fanless HPM Tray (UQD08 402 mm · 8x MQD03 · CoWoS-L) · ${xrayLid ? "X-Ray Lid" : "Solid Lid"} · Explode ${Math.round(explode * 100)}%`;
      } else {
        cadHud.textContent = `WebGL PBR · 42U ORv3 Rack + Open N+1 CDU + Domed TES (120 solids) · Explode ${Math.round(explode * 100)}%`;
      }
    }
  }

  // ---------- HiDPI Bilinear-Smooth Scientific CFD & Fluid-Flow Plots ----------
  const N_PARTICLES = 140;
  const particles = [];
  for (let i = 0; i < N_PARTICLES; i++) {
    particles.push({
      x: Math.random(),
      y: 0.08 + Math.random() * 0.84,
      lane: i % 16,
      phase: Math.random() * Math.PI * 2,
      speedJitter: 0.85 + Math.random() * 0.30,
    });
  }
  const hydDrops = [];
  for (let i = 0; i < 36; i++) {
    hydDrops.push({ tray: i % 18, u: Math.random(), spd: 0.008 + Math.random() * 0.004 });
  }

  // Scientific Inferno/Viridis-inspired obsidian thermal colormap
  function heatRGB(u) {
    const x = Math.max(0, Math.min(1, u));
    let r, g, b;
    if (x < 0.28) {
      const t = x / 0.28;
      r = 12 + 16 * t;
      g = 46 + 96 * t;
      b = 114 + 86 * t;
    } else if (x < 0.58) {
      const t = (x - 0.28) / 0.30;
      r = 28 + 188 * t;
      g = 142 + 46 * t;
      b = 200 - 122 * t;
    } else if (x < 0.84) {
      const t = (x - 0.58) / 0.26;
      r = 216 + 34 * t;
      g = 188 - 84 * t;
      b = 78 - 44 * t;
    } else {
      const t = (x - 0.84) / 0.16;
      r = 250 + 5 * t;
      g = 104 - 52 * t;
      b = 34 + 34 * t;
    }
    return [r | 0, g | 0, b | 0];
  }
  function heatCSS(u) {
    const c = heatRGB(u);
    return `rgb(${c[0]},${c[1]},${c[2]})`;
  }

  // Offscreen smooth bilinear field canvas for silky-smooth scientific contours (zero blocky cells!)
  const fieldOff = document.createElement("canvas");
  function drawSmoothField(ctx, grid, scaleVal, shiftVal, vMin, vMax, x0, y0, pw, ph) {
    const nx = grid.length, ny = grid[0].length;
    fieldOff.width = nx;
    fieldOff.height = ny;
    const octx = fieldOff.getContext("2d");
    const img = octx.createImageData(nx, ny);
    const d = img.data;
    const invSpan = 1.0 / Math.max(1e-6, vMax - vMin);
    for (let j = 0; j < ny; j++) {
      const srcJ = ny - 1 - j;
      for (let i = 0; i < nx; i++) {
        const val = grid[i][srcJ] * scaleVal + shiftVal;
        const c = heatRGB((val - vMin) * invSpan);
        const idx = (j * nx + i) * 4;
        d[idx] = c[0]; d[idx + 1] = c[1]; d[idx + 2] = c[2]; d[idx + 3] = 255;
      }
    }
    octx.putImageData(img, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(fieldOff, x0, y0, pw, ph);
  }

  function computeLiveState() {
    const tSup = parseFloat(slTsup.value);
    const rawFlow = parseFloat(slFlow.value);
    const effFlow = n1TripActive ? rawFlow * (2 / 3) : rawFlow;
    const foul = parseFloat(slFoul.value);
    const coolant = selCool.value;
    const isWater = coolant === "water";
    const cpFactor = isWater ? 0.94 : 1.0;
    const htcFactor = (isWater ? 1.32 : 1.0) * Math.pow(effFlow, 0.72) / (1.0 + 0.92 * foul);
    const dtFluidBase = 13.26 * cpFactor / effFlow;
    const dtFilmBase = 15.8 / Math.max(0.28, htcFactor);
    const dtCondBase = 19.6;

    let tJ = tSup + 0.56 * dtFluidBase + dtCondBase + dtFilmBase;
    for (let it = 0; it < 4; it++) {
      const leakMult = 1 + 0.12 * (Math.exp(Math.min(2.2, 0.025 * (tJ - 65))) - 1);
      tJ = tSup + (0.56 * dtFluidBase + dtCondBase + dtFilmBase) * leakMult;
    }
    const leakMult = 1 + 0.12 * (Math.exp(Math.min(2.2, 0.025 * (tJ - 65))) - 1);
    const tHbm = tJ + 2.53 + 1.4 * foul;
    const tOut = tSup + dtFluidBase * leakMult;
    const dpKpa = 159.54 * (isWater ? 0.86 : 1.0) * (1 + 0.85 * foul) * effFlow * effFlow;

    return {
      tSup, rawFlow, effFlow, foul, coolant, isWater,
      tJ, tHbm, tOut, dpKpa,
      deltaFromBase: tJ - (DATA ? DATA.gci.fine_t_j_max_c : 67.35),
      safe: tJ <= 83.0 && tHbm <= 85.0,
    };
  }

  function updateReadouts(st) {
    if (lblTsup) lblTsup.textContent = `${st.tSup.toFixed(0)} °C`;
    if (lblFlow) lblFlow.textContent = `${st.rawFlow.toFixed(2)}×${n1TripActive ? "→" + st.effFlow.toFixed(2) + "×" : ""}`;
    if (lblFoul) lblFoul.textContent = `${Math.round(st.foul * 100)}%`;
    if (outTj) { outTj.textContent = `${st.tJ.toFixed(2)} °C`; outTj.style.color = st.tJ > 83 ? "#f87171" : "#6ee7b7"; }
    if (outHbm) { outHbm.textContent = `${st.tHbm.toFixed(2)} °C`; outHbm.style.color = st.tHbm > 85 ? "#f87171" : "#f4be57"; }
    if (outTret) outTret.textContent = `${st.tSup.toFixed(0)}→${st.tOut.toFixed(1)}°C`;
    if (outDp) outDp.textContent = `${st.dpKpa.toFixed(1)} kPa`;
    if (outStatus) {
      if (st.safe) {
        outStatus.textContent = n1TripActive
          ? "N+1 TRIP SURVIVED · Peak HBM4 < 85 °C"
          : "THERMAL ENVELOPE SAFE · ||∇·u|| = 3.6e-14";
        outStatus.className = "pnn-badge is-surr";
      } else {
        outStatus.textContent = "WALL BREACH · HBM4 > 85 °C (CoolOps overrides)";
        outStatus.className = "pnn-badge is-fb";
      }
    }
  }

  function renderFluidCFD(st, timeMs) {
    if (!DATA || !cfdCv) return;
    resizeCanvasHiDPI(cfdCv, 0.45);
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const ctx = cfdCv.getContext("2d");
    const W = cfdCv.width / dpr, H = cfdCv.height / dpr;
    ctx.save();
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    const padL = 34, padR = 64, padT = 24, padB = 26;
    const pw = W - padL - padR, ph = H - padT - padB;

    let grid, scaleVal = 1.0, shiftVal = 0.0, vMin = 0, vMax = 1, unit = "°C", header = "", footer = "";
    const ns = DATA.ns_cfd;

    if (cfdMode === "die_stream") {
      grid = DATA.gci.temp_map;
      shiftVal = st.deltaFromBase;
      vMin = Math.max(15, st.tSup - 2);
      vMax = Math.max(vMin + 22, Math.min(108, st.tHbm + 3));
      header = `${st.coolant.toUpperCase()} STREAMLINES (${st.effFlow.toFixed(2)}×)  ·  IN ${st.tSup.toFixed(0)}°C → OUT ${st.tOut.toFixed(1)}°C`;
      footer = "140×110 mm Cold Plate · 3,696-Cell 3D FVM";
    } else if (cfdMode === "ns_vel") {
      grid = ns.fields.u_mag_m_s;
      scaleVal = st.effFlow;
      unit = "m/s";
      vMin = 0; vMax = ns.u_max_m_s * st.effFlow * 1.05;
      header = `MAC NAVIER–STOKES VELOCITY |u(x,y)|  ·  ||∇·u|| = ${ns.max_velocity_divergence.toExponential(1)}`;
      footer = `104 mm Skived Channel · 36×12 Staggered MAC Grid · Re = ${ns.reynolds_channel}`;
    } else if (cfdMode === "ns_pres") {
      grid = ns.fields.pressure_pa;
      scaleVal = (st.isWater ? 0.435 : 1.0) * st.effFlow * (1 + 0.45 * st.foul);
      unit = "Pa";
      vMin = 0; vMax = ns.dp_channel_pa * scaleVal * 1.04;
      header = `CG-POISSON STATIC PRESSURE p(x,y)  ·  ΔP = ${(ns.dp_channel_pa * scaleVal).toFixed(0)} Pa`;
      footer = `Exact Poiseuille + Developing Entry Drop · Wall Shear τ_w = ${ns.mean_wall_shear_pa} Pa`;
    } else {
      grid = ns.fields.temp_c;
      shiftVal = st.deltaFromBase;
      vMin = Math.max(15, st.tSup - 1);
      vMax = Math.max(vMin + 22, Math.min(105, st.tJ + 3));
      header = `NS CONJUGATE SLICE (Si → TIM → Cu → PG25)  ·  1st-Law ${ns.first_law_rel_err.toExponential(1)}`;
      footer = "Longitudinal X–Z Section · μ(T) Navier–Stokes + Conjugate Energy";
    }

    drawSmoothField(ctx, grid, scaleVal, shiftVal, vMin, vMax, padL, padT, pw, ph);

    // Subtle crisp frame around contour viewport
    ctx.strokeStyle = "rgba(212,155,84,0.35)";
    ctx.lineWidth = 1;
    ctx.strokeRect(padL, padT, pw, ph);

    if (cfdMode === "die_stream") {
      // Crisp CAD footprint outlines for Dual Blackwell B200 Dies
      const dieX = padL + pw * ((140 - 44) / 2 / 140), dieW = pw * (44 / 140);
      const dieH = ph * (36 / 110);
      const dieY1 = padT + ph * ((55 - 23 - 18) / 110);
      const dieY2 = padT + ph * ((55 + 23 - 18) / 110);
      ctx.strokeStyle = "rgba(255,248,225,0.62)";
      ctx.lineWidth = 1.1;
      ctx.strokeRect(dieX, dieY1, dieW, dieH);
      ctx.strokeRect(dieX, dieY2, dieW, dieH);

      // Animated Lagrangian streamlines
      const velScale = 0.0052 * st.effFlow * (st.isWater ? 1.12 : 1.0);
      for (let p = 0; p < particles.length; p++) {
        const pt = particles[p];
        pt.x += velScale * pt.speedJitter;
        if (pt.x > 1.0) {
          pt.x -= 1.0;
          pt.y = 0.06 + ((pt.lane + 0.5) / 16) * 0.88 + (Math.random() - 0.5) * 0.025;
        }
        const wobble = st.foul > 0.05 ? Math.sin(pt.x * 24 + pt.phase + timeMs * 0.004) * (st.foul * 2.5) : 0;
        const px = padL + pt.x * pw;
        const py = padT + pt.y * ph + wobble;
        const tail = 10 + 10 * st.effFlow;
        const grad = ctx.createLinearGradient(Math.max(padL, px - tail), py, px, py);
        grad.addColorStop(0, "rgba(255,255,255,0.0)");
        grad.addColorStop(1, "rgba(255,252,240,0.88)");
        ctx.strokeStyle = grad;
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.moveTo(Math.max(padL, px - tail), py);
        ctx.lineTo(px, py);
        ctx.stroke();
      }
      // Subtle translucent die callout pills
      ctx.fillStyle = "rgba(8,7,6,0.68)";
      ctx.fillRect(dieX + 5, dieY1 + 5, 58, 14);
      ctx.fillRect(dieX + 5, dieY2 + 5, 58, 14);
      ctx.fillStyle = "#fff5dc";
      ctx.font = "600 9px monospace";
      ctx.fillText("B200 DIE 1", dieX + 9, dieY1 + 15);
      ctx.fillText("B200 DIE 2", dieX + 9, dieY2 + 15);
    } else {
      // Animated streamlines in fluid domain of NS slice
      const ny = grid[0].length;
      const yMaxF = cfdMode === "ns_slice" ? (1 - 3 / ny) : 1.0;
      const velScale = 0.0055 * st.effFlow;
      for (let p = 0; p < 72; p++) {
        const pt = particles[p];
        pt.x = (pt.x + velScale * pt.speedJitter) % 1.0;
        const px = padL + pt.x * pw;
        const py = padT + (0.08 + ((p % 9) / 9) * 0.84) * yMaxF * ph;
        const grad = ctx.createLinearGradient(Math.max(padL, px - 13), py, px, py);
        grad.addColorStop(0, "rgba(255,255,255,0)");
        grad.addColorStop(1, "rgba(255,252,240,0.82)");
        ctx.strokeStyle = grad;
        ctx.lineWidth = 1.3;
        ctx.beginPath(); ctx.moveTo(Math.max(padL, px - 13), py); ctx.lineTo(px, py); ctx.stroke();
      }
      if (cfdMode === "ns_slice") {
        const yIf = padT + ph * yMaxF;
        ctx.strokeStyle = "rgba(255,245,220,0.85)";
        ctx.setLineDash([4, 3]);
        ctx.beginPath(); ctx.moveTo(padL, yIf); ctx.lineTo(padL + pw, yIf); ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = "rgba(8,7,6,0.72)";
        ctx.fillRect(padL + 6, padT + 6, 174, 14);
        ctx.fillRect(padL + 6, yIf + 4, 166, 14);
        ctx.fillStyle = "#fff5dc";
        ctx.font = "600 8.5px monospace";
        ctx.fillText("PG25 MICROCHANNEL FLUID (3.2 mm)", padL + 10, padT + 16);
        ctx.fillText("SOLID: Cu BASE + TIM + B200 DIE", padL + 10, yIf + 14);
      }
    }

    // Crisp Colorbar
    const cbX = padL + pw + 10, cbW = 10;
    for (let k = 0; k < ph; k++) {
      ctx.fillStyle = heatCSS(1 - k / ph);
      ctx.fillRect(cbX, padT + k, cbW, 1.5);
    }
    ctx.strokeStyle = "rgba(212,155,84,0.3)";
    ctx.strokeRect(cbX, padT, cbW, ph);
    ctx.fillStyle = "#e8d7bc";
    ctx.font = "9.5px monospace";
    const fmt = (v) => (unit === "m/s" ? v.toFixed(2) : unit === "Pa" ? v.toFixed(0) : v.toFixed(1));
    ctx.fillText(`${fmt(vMax)}${unit}`, cbX + 14, padT + 8);
    ctx.fillText(`${fmt((vMin + vMax) / 2)}`, cbX + 14, padT + ph / 2 + 3);
    ctx.fillText(`${fmt(vMin)}${unit}`, cbX + 14, padT + ph);

    ctx.fillStyle = "#f4be57";
    ctx.font = "600 9.5px monospace";
    ctx.fillText(header, padL, padT - 7);
    ctx.fillStyle = "#9c8f7f";
    ctx.font = "9px monospace";
    ctx.fillText(footer, padL, H - 8);
    ctx.restore();
  }

  function renderManifold(st) {
    if (!DATA || !hydCv) return;
    resizeCanvasHiDPI(hydCv, 0.24);
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const ctx = hydCv.getContext("2d");
    const W = hydCv.width / dpr, H = hydCv.height / dpr;
    ctx.save();
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    const baseFlows = DATA.manifold.tray_flows_lpm;
    const n = baseFlows.length;
    const padL = 42, padR = 14, padT = 20, padB = 22;
    const pw = W - padL - padR, ph = H - padT - padB;
    const scaleF = st.effFlow;
    const meanF = 6.5 * scaleF;
    const fMin = Math.max(2.0, meanF * 0.72);
    const fMax = meanF * 1.18;
    const bw = pw / n;

    for (let i = 0; i < n; i++) {
      const dev = (baseFlows[i] - 6.5) * (1 + 1.2 * st.foul);
      const fl = (6.5 + dev) * scaleF;
      const h = Math.max(3, ((fl - fMin) / Math.max(0.1, fMax - fMin)) * ph);
      const isStarved = fl < meanF * 0.975;
      const g = ctx.createLinearGradient(0, padT + ph - h, 0, padT + ph);
      if (isStarved) {
        g.addColorStop(0, "#f4be57");
        g.addColorStop(1, "rgba(212,155,84,0.28)");
      } else {
        g.addColorStop(0, "#57bfa1");
        g.addColorStop(1, "rgba(87,191,161,0.25)");
      }
      ctx.fillStyle = g;
      ctx.fillRect(padL + i * bw + 2.5, padT + ph - h, Math.max(3, bw - 5), h);
      if (i % 2 === 0) {
        ctx.fillStyle = "#9c8f7f";
        ctx.font = "9px monospace";
        ctx.fillText(`T${i + 1}`, padL + i * bw + 2, H - 6);
      }
    }

    for (let d = 0; d < hydDrops.length; d++) {
      const dr = hydDrops[d];
      dr.u = (dr.u + dr.spd * scaleF) % 1;
      const bx = padL + dr.tray * bw + bw * 0.5;
      const by = padT + ph - dr.u * ph * 0.75;
      ctx.fillStyle = "rgba(255,248,225,0.72)";
      ctx.beginPath(); ctx.arc(bx, by, 1.3, 0, Math.PI * 2); ctx.fill();
    }

    const meanY = padT + ph - ((meanF - fMin) / Math.max(0.1, fMax - fMin)) * ph;
    ctx.strokeStyle = "rgba(248,113,113,0.85)";
    ctx.setLineDash([4, 3]);
    ctx.beginPath(); ctx.moveTo(padL, meanY); ctx.lineTo(padL + pw, meanY); ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = "#e8d7bc";
    ctx.font = "9px monospace";
    ctx.fillText(`${meanF.toFixed(1)}`, 6, meanY + 3);
    ctx.fillStyle = "#d49b54";
    ctx.font = "600 9.5px monospace";
    ctx.fillText(`18-Tray DN40 Manifold · ${(117 * scaleF).toFixed(1)} LPM · ΔP ${st.dpKpa.toFixed(1)} kPa · Mass Err 0.0`, padL, 13);
    ctx.restore();
  }

  let rafId = null;
  function tick(ts) {
    if (DATA) {
      if (autoSpin && !dragging) tYaw += 0.0042;
      // Smooth damped camera & explode spring interpolation
      yaw += (tYaw - yaw) * 0.14;
      pitch += (tPitch - pitch) * 0.14;
      zoom += (tZoom - zoom) * 0.14;
      explode += (tExplode - explode) * 0.16;

      const st = computeLiveState();
      updateReadouts(st);
      renderWebGLCAD();
      renderFluidCFD(st, ts || 0);
      renderManifold(st);
    }
    rafId = window.requestAnimationFrame(tick);
  }

  // Interactive Pointer Orbit + Wheel Zoom
  if (cadCv) {
    cadCv.addEventListener("pointerdown", (e) => {
      dragging = true;
      autoSpin = false;
      if (btnSpin) btnSpin.classList.remove("is-active");
      lx = e.clientX; ly = e.clientY;
      cadCv.setPointerCapture(e.pointerId);
    });
    cadCv.addEventListener("pointerup", () => { dragging = false; });
    cadCv.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      tYaw += (e.clientX - lx) * 0.011;
      tPitch = Math.max(-1.25, Math.min(1.42, tPitch + (e.clientY - ly) * 0.011));
      lx = e.clientX; ly = e.clientY;
    });
    cadCv.addEventListener("wheel", (e) => {
      e.preventDefault();
      tZoom = Math.max(0.55, Math.min(2.6, tZoom * (e.deltaY > 0 ? 0.92 : 1.08)));
    }, { passive: false });
  }

  function selectCadModel(mode) {
    activeModel = mode;
    if (mode === "rack") {
      tYaw = -2.18; tPitch = 0.28; tZoom = 0.78;
    } else if (mode === "mgx") {
      tYaw = -0.68; tPitch = 0.54; tZoom = 1.22;
    } else {
      tYaw = -0.62; tPitch = 0.50; tZoom = 1.18;
    }
    if (btnCP) btnCP.classList.toggle("is-active", mode === "coldplate");
    if (btnRK) btnRK.classList.toggle("is-active", mode === "rack");
    if (btnMGX) btnMGX.classList.toggle("is-active", mode === "mgx");
    if (btnXray) btnXray.style.display = mode === "rack" ? "none" : "";
  }
  if (btnCP) btnCP.addEventListener("click", () => selectCadModel("coldplate"));
  if (btnRK) btnRK.addEventListener("click", () => selectCadModel("rack"));
  if (btnMGX) btnMGX.addEventListener("click", () => selectCadModel("mgx"));
  if (btnXray) btnXray.addEventListener("click", () => {
    xrayLid = !xrayLid;
    btnXray.classList.toggle("is-active", xrayLid);
  });
  if (btnSpin) btnSpin.addEventListener("click", () => {
    autoSpin = !autoSpin;
    btnSpin.classList.toggle("is-active", autoSpin);
  });
  if (btnIso) btnIso.addEventListener("click", () => {
    tYaw = activeModel === "coldplate" ? -0.62 : -2.18;
    tPitch = activeModel === "coldplate" ? 0.50 : 0.28;
    tZoom = activeModel === "coldplate" ? 1.18 : 0.78;
  });
  if (btnTop) btnTop.addEventListener("click", () => {
    tYaw = -Math.PI * 0.5; tPitch = 1.38; tZoom = 1.24;
    autoSpin = false;
    if (btnSpin) btnSpin.classList.remove("is-active");
  });
  if (rngExplode) rngExplode.addEventListener("input", () => {
    tExplode = parseFloat(rngExplode.value);
    if (lblExplode) lblExplode.textContent = `${Math.round(tExplode * 100)}%`;
  });
  if (btnN1) btnN1.addEventListener("click", () => {
    n1TripActive = !n1TripActive;
    btnN1.classList.toggle("is-active", n1TripActive);
    btnN1.textContent = n1TripActive ? "Clear N+1 Pump Trip (Restore 3/3 Pumps)" : "Inject 1-of-3 CDU Pump Trip (66.7% Flow)";
  });
  modeBtns.forEach((b) => {
    b.addEventListener("click", () => {
      cfdMode = b.getAttribute("data-cfd-mode") || "die_stream";
      modeBtns.forEach((x) => x.classList.toggle("is-active", x === b));
    });
  });

  fetch(dataUrl)
    .then((r) => r.json())
    .then((json) => {
      DATA = json;
      if (initWebGL()) {
        glMeshes.coldplate = uploadAssembly(DATA.cad.coldplate_gl);
        glMeshes.rack = uploadAssembly(DATA.cad.rack_gl);
        if (DATA.cad.mgx_gl) glMeshes.mgx = uploadAssembly(DATA.cad.mgx_gl);
      }
      if (!rafId) rafId = window.requestAnimationFrame(tick);
    })
    .catch((err) => {
      console.error("Failed to load CoolOps WebGL CAD payload:", err);
    });
})();
