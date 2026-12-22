/* Zero-Knowledge AES-256-GCM + 600,000-round PBKDF2 Decryptor & Dynamical Simulators for coolops-vault.html */
(() => {
  'use strict';
  const form = document.querySelector('[data-cv-form]');
  if (!form) return;

  const $ = s => document.querySelector(s);
  const input = $('#cv-pw');
  const statusEl = $('[data-cv-status]');
  const gateEl = $('[data-cv-gate]');
  const stageEl = $('[data-cv-stage]');
  const tocEl = $('[data-cv-toc]');
  const bookEl = $('[data-cv-book]');
  const metaEl = $('[data-cv-meta]');
  const timerEl = $('[data-cv-timer]');
  const progEl = $('[data-cv-progress]');
  const lockBtn = $('[data-cv-lock]');

  const ASSET_ROOT = (document.documentElement.dataset.rootPrefix || (/^https?:$/i.test(location.protocol) ? '/' : ''));
  const VAULT_SRC = ASSET_ROOT + 'assets/private/coolops_vault.bin';
  let blobUrls = [];
  let idleHandle = null;
  let lastActivity = Date.now();
  let failCount = 0;
  let lockedUntil = 0;

  /* ---------- Crypto & Binary Stream Unpack ---------- */
  async function gunzip(u8) {
    const ds = new DecompressionStream('gzip');
    const writer = ds.writable.getWriter();
    writer.write(u8);
    writer.close();
    const chunks = [];
    const reader = ds.readable.getReader();
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      chunks.push(value);
    }
    const out = new Uint8Array(chunks.reduce((a, c) => a + c.length, 0));
    let off = 0;
    for (const c of chunks) { out.set(c, off); off += c.length; }
    return out;
  }

  async function decryptVault(password, buf) {
    const salt = buf.slice(0, 16);
    const iv = buf.slice(16, 28);
    const ct = buf.slice(28);
    const keyMat = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey(
      { name: 'PBKDF2', salt, iterations: 600000, hash: 'SHA-256' },
      keyMat,
      { name: 'AES-GCM', length: 256 },
      false,
      ['decrypt']
    );
    const compressed = new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, ct));
    const jsonBytes = await gunzip(compressed);
    return JSON.parse(new TextDecoder().decode(jsonBytes));
  }

  function b64ToBlobUrl(b64, mime = 'application/pdf') {
    const bin = atob(b64);
    const arr = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
    const url = URL.createObjectURL(new Blob([arr], { type: mime }));
    blobUrls.push(url);
    return url;
  }

  function lockAndWipe(msg = 'Session locked. All decrypted RAM objects and Blob handles revoked.') {
    blobUrls.forEach(u => { try { URL.revokeObjectURL(u); } catch {} });
    blobUrls = [];
    if (idleHandle) { clearInterval(idleHandle); idleHandle = null; }
    bookEl.innerHTML = '';
    tocEl.innerHTML = '';
    stageEl.hidden = true;
    gateEl.hidden = false;
    input.value = '';
    statusEl.textContent = msg;
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  /* ---------- Interactive Document Vault Bay ---------- */
  function mountDocBay(container, docs) {
    if (!container || !docs || !docs.length) return;
    const records = docs.map(d => ({
      ...d,
      url: b64ToBlobUrl(d.b64, 'application/pdf'),
    }));
    let activeIdx = 0;

    container.innerHTML = `
      <div class="cv-doc-grid">
        ${records.map((d, i) => `
          <div class="cv-doc-card${i === 0 ? ' active' : ''}" data-doc-card="${i}">
            <div class="cv-doc-badge">${d.badge} · ${(d.bytes_len / 1024).toFixed(0)} KB</div>
            <div class="cv-doc-title">${d.title}</div>
            <div class="cv-doc-sub">${d.subtitle}</div>
            <div class="cv-doc-hash">SHA-256: ${d.sha256.slice(0, 24)}…</div>
            <div class="cv-doc-actions">
              <button class="btn btn-primary" type="button" data-preview-idx="${i}">View Inline</button>
              <a class="btn" href="${d.url}" download="${d.filename}">Download PDF</a>
            </div>
          </div>
        `).join('')}
      </div>
      <div class="cv-pdf-frame-wrap">
        <div class="cv-pdf-frame-bar">
          <span data-frame-title>${records[0].title} (${records[0].filename})</span>
          <a class="btn" href="${records[0].url}" target="_blank" rel="noopener" data-frame-open>Open Full Tab ↗</a>
        </div>
        <iframe class="cv-pdf-frame" src="${records[0].url}" title="${records[0].title}" data-pdf-frame></iframe>
      </div>
    `;

    container.querySelectorAll('[data-preview-idx]').forEach(btn => {
      btn.addEventListener('click', () => {
        activeIdx = Number(btn.dataset.previewIdx);
        const r = records[activeIdx];
        const frame = container.querySelector('[data-pdf-frame]');
        frame.src = r.url;
        frame.title = r.title;
        container.querySelector('[data-frame-title]').textContent = `${r.title} (${r.filename})`;
        container.querySelector('[data-frame-open]').href = r.url;
        container.querySelectorAll('[data-doc-card]').forEach((c, idx) => c.classList.toggle('active', idx === activeIdx));
      });
    });
  }

  /* ---------- Dynamical Simulator 1: 3D Conduction + Skived Fin Decay ---------- */
  function mountSim1(root) {
    root.innerHTML = `
      <div class="cv-sim-card">
        <div class="cv-sim-head">
          <h4>SIMULATOR 01 · Live 3D Conduction Spreading &amp; Hyperbolic Skived-Fin Decay</h4>
          <span style="font-size:.78rem;color:var(--ink-2)">VR_NVL144 Conjugate Copper/Silicon Kernel</span>
        </div>
        <div class="cv-sim-controls">
          <div class="cv-ctrl"><label>Compute Power Q <strong data-v="q">1750 W</strong></label><input type="range" min="850" max="2600" step="50" value="1750" data-in="q"></div>
          <div class="cv-ctrl"><label>Coolant Flow <strong data-v="flow">3.20 L/m</strong></label><input type="range" min="1.4" max="5.0" step="0.1" value="3.2" data-in="flow"></div>
          <div class="cv-ctrl"><label>Cu Spreader t<sub>Cu</sub> <strong data-v="tcu">2.0 mm</strong></label><input type="range" min="1.2" max="3.2" step="0.2" value="2.0" data-in="tcu"></div>
          <div class="cv-ctrl"><label>Fin Thickness t<sub>f</sub> <strong data-v="tf">0.35 mm</strong></label><input type="range" min="0.20" max="0.50" step="0.05" value="0.35" data-in="tf"></div>
          <div class="cv-ctrl"><label>Coolant Fluid</label><select data-in="fluid"><option value="PG25" selected>PG25 (25% Propylene Glycol)</option><option value="WATER">DI WATER</option></select></div>
        </div>
        <canvas class="cv-sim-canvas" width="900" height="270"></canvas>
        <div class="cv-kpi-row">
          <div class="cv-kpi"><span>Fin Efficiency &eta;<sub>f</sub></span><strong data-k="eta">—</strong></div>
          <div class="cv-kpi"><span>Peak Junction T<sub>j</sub></span><strong data-k="tj">—</strong></div>
          <div class="cv-kpi"><span>Hydraulic &Delta;P</span><strong data-k="dp">—</strong></div>
          <div class="cv-kpi"><span>Spreading R<sub>sp</sub></span><strong data-k="rsp">—</strong></div>
        </div>
      </div>`;
    const cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
    const get = k => root.querySelector(`[data-in="${k}"]`);
    function update() {
      const q = +get('q').value, flow = +get('flow').value, tcu = +get('tcu').value, tf = +get('tf').value, fl = get('fluid').value;
      root.querySelector('[data-v="q"]').textContent = `${q} W`;
      root.querySelector('[data-v="flow"]').textContent = `${flow.toFixed(2)} L/m`;
      root.querySelector('[data-v="tcu"]').textContent = `${tcu.toFixed(1)} mm`;
      root.querySelector('[data-v="tf"]').textContent = `${tf.toFixed(2)} mm`;

      const kf = fl === 'WATER' ? 0.615 : 0.471;
      const muRatio = fl === 'WATER' ? 1.0 : 2.18;
      const hConv = 22000 * Math.pow(flow / 3.2, 0.55) * Math.pow(kf / 0.471, 0.53);
      const Hf = 0.006, kCu = 391.0;
      const m = Math.sqrt((2 * hConv) / (kCu * (tf / 1000)));
      const eta = Math.tanh(m * Hf) / (m * Hf);
      const rSp = (22.79 + 0.683 * (2.2 - tcu));
      const rConv = 22.24 * Math.pow(0.4835 / kf, 0.5294) * Math.pow(Math.max(0.25, flow / 3.2), -0.42);
      const tBulk = 26 + (q / 1000) * (1000 / ((fl === 'WATER' ? 4180 : 3935) * (flow / 60)));
      const tj = tBulk + (q / 1000) * (rSp * 0.42 + rConv * (0.349 / Math.max(0.22, eta)) * 0.55);
      const dp = (fl === 'WATER' ? 2.13 : 5.01) * Math.pow(flow / 3.2, 1.45) * (muRatio > 1.5 ? 1.0 : 1.0);

      root.querySelector('[data-k="eta"]').textContent = eta.toFixed(3);
      root.querySelector('[data-k="tj"]').textContent = `${tj.toFixed(2)} °C`;
      root.querySelector('[data-k="tj"]').style.color = tj > 85 ? '#fca5a5' : '#6ee7b7';
      root.querySelector('[data-k="dp"]').textContent = `${dp.toFixed(2)} kPa`;
      root.querySelector('[data-k="rsp"]').textContent = `${rSp.toFixed(2)} K/kW`;

      ctx.clearRect(0, 0, cv.width, cv.height);
      // Left: 2D Thermal Spreading Cross-Section
      ctx.fillStyle = '#14110e'; ctx.fillRect(28, 36, 380, 195);
      const grd = ctx.createRadialGradient(218, 52, 10, 218, 120, 190);
      const hot = Math.min(1, Math.max(0, (tj - 45) / 50));
      grd.addColorStop(0, `rgba(255, ${Math.round(180 - 130 * hot)}, 50, 0.95)`);
      grd.addColorStop(0.55, 'rgba(207, 109, 34, 0.45)');
      grd.addColorStop(1, 'rgba(14, 107, 116, 0.25)');
      ctx.fillStyle = grd; ctx.fillRect(38, 60, 360, 40 + tcu * 14);
      ctx.fillStyle = '#f4be57'; ctx.fillRect(148, 42, 140, 18);
      ctx.fillStyle = '#070606'; ctx.font = 'bold 11px monospace'; ctx.fillText(`DIE ${q} W (${tj.toFixed(1)}°C)`, 158, 55);
      ctx.fillStyle = '#b5aca0'; ctx.fillText(`Cu-11000 Spreader (${tcu.toFixed(1)} mm) -> Microchannels`, 44, 218);
      // Right: Hyperbolic Fin Decay Plot
      const px = 470, py = 36, pw = 390, ph = 185;
      ctx.strokeStyle = 'rgba(247,232,200,.25)'; ctx.strokeRect(px, py, pw, ph);
      ctx.beginPath(); ctx.strokeStyle = '#f4be57'; ctx.lineWidth = 2.5;
      for (let i = 0; i <= 50; i++) {
        const zFrac = i / 50;
        const val = Math.cosh(m * Hf * (1 - zFrac)) / Math.cosh(m * Hf);
        const x = px + zFrac * pw, y = py + ph - val * ph;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.fillStyle = '#f4be57'; ctx.font = '12px monospace';
      ctx.fillText(`Hyperbolic Fin Profile theta(z)/theta_b (eta_f = ${eta.toFixed(3)})`, px, 24);
      ctx.fillStyle = '#b5aca0'; ctx.font = '11px monospace';
      ctx.fillText('Root z = 0 mm', px, py + ph + 16);
      ctx.fillText('Adiabatic Tip z = 6.0 mm', px + pw - 165, py + ph + 16);
    }
    root.querySelectorAll('input,select').forEach(el => el.addEventListener('input', update));
    update();
  }

  /* ---------- Dynamical Simulator 2: Electro-Thermal Fold Bifurcation & Jacobian ---------- */
  function mountSim2(root) {
    root.innerHTML = `
      <div class="cv-sim-card">
        <div class="cv-sim-head">
          <h4>SIMULATOR 02 · Interactive Saddle-Node Fold Cliff &amp; 2&times;2 Jacobian Barrier</h4>
          <span style="font-size:.78rem;color:var(--ink-2)">Watch det(J) collapse dynamically before static 85 °C trips</span>
        </div>
        <div class="cv-sim-controls">
          <div class="cv-ctrl"><label>Supply Temp T<sub>sup</sub> <strong data-v="ts">26.0 °C</strong></label><input type="range" min="18" max="38" step="0.5" value="26" data-in="ts"></div>
          <div class="cv-ctrl"><label>Workload Multiplier <strong data-v="ld">1.00&times;</strong></label><input type="range" min="0.70" max="1.35" step="0.02" value="1.00" data-in="ld"></div>
          <div class="cv-ctrl"><label>TIM Void Degradation <strong data-v="vd">0%</strong></label><input type="range" min="0" max="35" step="1" value="0" data-in="vd"></div>
        </div>
        <canvas class="cv-sim-canvas" width="900" height="270"></canvas>
        <div class="cv-kpi-row">
          <div class="cv-kpi"><span>Equilibrium T<sub>j</sub></span><strong data-k="tj">—</strong></div>
          <div class="cv-kpi"><span>Fold Determinant det(J)</span><strong data-k="det">—</strong></div>
          <div class="cv-kpi"><span>Disturbance Gain ||J<sup>&minus;1</sup>||<sub>&infin;</sub></span><strong data-k="gain">—</strong></div>
          <div class="cv-kpi"><span>CBF Barrier Status</span><strong data-k="cbf">—</strong></div>
        </div>
      </div>`;
    const cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
    const get = k => root.querySelector(`[data-in="${k}"]`);
    function update() {
      const ts = +get('ts').value, ld = +get('ld').value, vd = +get('vd').value / 100;
      root.querySelector('[data-v="ts"]').textContent = `${ts.toFixed(1)} °C`;
      root.querySelector('[data-v="ld"]').textContent = `${ld.toFixed(2)}x`;
      root.querySelector('[data-v="vd"]').textContent = `${Math.round(vd * 100)}%`;

      const reff = 0.0245 * (1 + 1.45 * vd); // K/W
      const qDyn = 1480 * ld;
      const qGen = t => qDyn + 245 * ld * Math.exp(0.022 * (t - 65)) + (t > 85 ? 110 * (Math.pow(2, (t - 85) / 10) - 1) : 0);
      const qCool = t => (t - ts) / reff;

      let tjEq = null, minGap = 1e9, tangentGap = 1e9;
      for (let t = ts; t <= 125; t += 0.1) {
        const g = qCool(t) - qGen(t);
        tangentGap = Math.min(tangentGap, qGen(t) - qCool(t));
        if (tjEq === null && g >= 0) tjEq = t;
      }
      const detJ = tjEq === null ? 0.0 : Math.max(0.005, 1 - reff * (0.022 * 245 * ld * Math.exp(0.022 * (tjEq - 65)) + (tjEq > 85 ? 110 * Math.LN2 / 10 * Math.pow(2, (tjEq - 85) / 10) : 0)));
      const gain = detJ > 0.01 ? 1 / detJ : 99.9;

      root.querySelector('[data-k="tj"]').textContent = tjEq ? `${tjEq.toFixed(1)} °C` : 'COLLAPSED (NO ROOT)';
      root.querySelector('[data-k="tj"]').style.color = (!tjEq || tjEq > 85) ? '#fca5a5' : '#6ee7b7';
      root.querySelector('[data-k="det"]').textContent = detJ.toFixed(3);
      root.querySelector('[data-k="gain"]').textContent = `${gain.toFixed(2)}x`;
      const safe = tjEq && tjEq <= 85 && detJ > 0.15;
      root.querySelector('[data-k="cbf"]').textContent = safe ? 'ADMISSIBLE SAFE' : (!tjEq ? 'FOLD COLLAPSE CLIFF' : 'CBF CLAMP REQUIRED');
      root.querySelector('[data-k="cbf"]').style.color = safe ? '#6ee7b7' : '#fca5a5';

      ctx.clearRect(0, 0, cv.width, cv.height);
      const px = 65, py = 28, pw = 790, ph = 205;
      ctx.strokeStyle = 'rgba(247,232,200,.24)'; ctx.strokeRect(px, py, pw, ph);
      const mapX = t => px + ((t - 35) / 90) * pw;
      const mapY = w => py + ph - ((w - 500) / 3500) * ph;

      // Cooling line
      ctx.beginPath(); ctx.strokeStyle = '#6ee7b7'; ctx.lineWidth = 2.5;
      for (let t = 35; t <= 125; t += 2) { const x = mapX(t), y = mapY(qCool(t)); if (t === 35) ctx.moveTo(x, y); else ctx.lineTo(x, y); }
      ctx.stroke();

      // Convex Heat Curve
      ctx.beginPath(); ctx.strokeStyle = '#da5528'; ctx.lineWidth = 3;
      for (let t = 35; t <= 125; t += 1) { const x = mapX(t), y = mapY(qGen(t)); if (t === 35) ctx.moveTo(x, y); else ctx.lineTo(x, y); }
      ctx.stroke();

      if (tjEq) {
        ctx.fillStyle = '#f4be57'; ctx.beginPath(); ctx.arc(mapX(tjEq), mapY(qGen(tjEq)), 6, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#ffe29e'; ctx.font = 'bold 12px monospace';
        ctx.fillText(`Equilibrium Root Tj* = ${tjEq.toFixed(1)} °C`, mapX(tjEq) + 10, mapY(qGen(tjEq)) - 6);
      } else {
        ctx.fillStyle = '#fca5a5'; ctx.font = 'bold 15px monospace';
        ctx.fillText('FOLD BIFURCATION CROSSED: COOLING LINE MISSES EXPONENTIAL HEAT CURVE!', 130, 120);
      }
      ctx.fillStyle = '#b5aca0'; ctx.font = '11px monospace';
      ctx.fillText('Tj = 35 °C', px, py + ph + 16);
      ctx.fillText('85 °C JEDEC Threshold', mapX(85) - 60, py + ph + 16);
      ctx.fillText('125 °C', px + pw - 38, py + ph + 16);
    }
    root.querySelectorAll('input').forEach(el => el.addEventListener('input', update));
    update();
  }

  /* ---------- Dynamical Simulator 3: 18-Rack Kirchhoff Manifold + MGX Drop 3 ---------- */
  function mountSim3(root) {
    root.innerHTML = `
      <div class="cv-sim-card">
        <div class="cv-sim-head">
          <h4>SIMULATOR 03 · 18-Rack Kirchhoff U/Z Manifold &amp; MGX Drop-3 Dilution Blindspot</h4>
          <span style="font-size:.78rem;color:var(--ink-2)">Toggle U vs Z header topology &amp; clog Drop 3 live</span>
        </div>
        <div class="cv-sim-controls">
          <div class="cv-ctrl"><label>Manifold Spine Topology</label><select data-in="topo"><option value="U">U-Type Reverse Return</option><option value="Z">Z-Type Direct Return</option></select></div>
          <div class="cv-ctrl"><label>MQD-03 Drop 3 Occlusion <strong data-v="d3">0%</strong></label><input type="range" min="0" max="85" step="5" value="0" data-in="d3"></div>
        </div>
        <canvas class="cv-sim-canvas" width="900" height="255"></canvas>
        <div class="cv-kpi-row">
          <div class="cv-kpi"><span>Worst Starved Tray Flow</span><strong data-k="mal">—</strong></div>
          <div class="cv-kpi"><span>Rack Header &Delta;P</span><strong data-k="dp">—</strong></div>
          <div class="cv-kpi"><span>Drop 3 Local Wall Temp</span><strong data-k="tw">—</strong></div>
          <div class="cv-kpi"><span>Rack Top Slot T<sub>j</sub></span><strong data-k="tj">—</strong></div>
        </div>
      </div>`;
    const cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
    const get = k => root.querySelector(`[data-in="${k}"]`);
    function update() {
      const topo = get('topo').value, d3 = +get('d3').value;
      root.querySelector('[data-v="d3"]').textContent = `${d3}%`;
      const ratios = [];
      for (let i = 0; i < 18; i++) {
        const z = i / 17;
        ratios.push(topo === 'U' ? (1.43 - 0.60 * Math.pow(z, 0.88)) : (0.90 + 0.27 * Math.pow(2 * z - 1, 2)));
      }
      const mean = ratios.reduce((a, b) => a + b, 0) / 18;
      const norm = ratios.map(r => r / mean);
      const minR = Math.min(...norm);
      const d3Flow = 0.929 * (1 - 0.34 * (d3 / 85));
      const d3Wall = 57.97 + 7.85 * Math.pow(d3 / 85, 0.72);
      const rackDp = 23.14 + 1.19 * Math.pow(d3 / 85, 0.65);
      const peakTj = 63.8 + (1 - minR) * 69.0;

      root.querySelector('[data-k="mal"]').textContent = `${minR.toFixed(3)}x`;
      root.querySelector('[data-k="dp"]').textContent = `${rackDp.toFixed(2)} kPa (+${(rackDp - 23.14).toFixed(2)})`;
      root.querySelector('[data-k="tw"]').textContent = `${d3Wall.toFixed(2)} °C`;
      root.querySelector('[data-k="tw"]').style.color = d3Wall > 64 ? '#fca5a5' : '#6ee7b7';
      root.querySelector('[data-k="tj"]').textContent = `${peakTj.toFixed(2)} °C`;

      ctx.clearRect(0, 0, cv.width, cv.height);
      const px = 45, py = 32, pw = 820, ph = 185, bw = pw / 18 - 6;
      ctx.strokeStyle = 'rgba(247,232,200,.25)'; ctx.strokeRect(px, py, pw, ph);
      norm.forEach((r, idx) => {
        const x = px + 6 + idx * (bw + 6);
        const hBar = Math.min(ph - 8, (r / 1.55) * ph);
        ctx.fillStyle = r < 0.90 ? '#da5528' : (r > 1.08 ? '#6ee7b7' : '#f4be57');
        ctx.fillRect(x, py + ph - hBar, bw, hBar);
        ctx.fillStyle = '#b5aca0'; ctx.font = '10px monospace';
        ctx.fillText(`S${idx + 1}`, x + 3, py + ph + 14);
      });
      // Uniform 1.0x reference line
      const y1 = py + ph - (1.0 / 1.55) * ph;
      ctx.strokeStyle = '#ffe29e'; ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(px, y1); ctx.lineTo(px + pw, y1); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = '#ffe29e'; ctx.font = '11px monospace';
      ctx.fillText(`1.00x Rack Average Line (${topo}-Type Manifold Spine · Drop 3 @ ${d3}% Clog)`, px + 8, 22);
    }
    root.querySelectorAll('input,select').forEach(el => el.addEventListener('input', update));
    update();
  }

  /* ---------- Dynamical Simulator 4: Transient RK2 Collective Burst & 180s Pump Trip ---------- */
  function mountSim4(root) {
    root.innerHTML = `
      <div class="cv-sim-card">
        <div class="cv-sim-head">
          <h4>SIMULATOR 04 · Dynamic Sub-Second AI Burst &amp; 180s N+1 Pump-Trip ODE Integrator</h4>
          <span style="font-size:.78rem;color:var(--ink-2)">Midpoint RK2 transient solver tracking silicon vs plate capacitance</span>
        </div>
        <div class="cv-sim-controls">
          <div class="cv-ctrl"><label>Workload / Emergency Preset</label>
            <select data-in="mode">
              <option value="allreduce">AllReduce Sync Spike (1.35x burst)</option>
              <option value="checkpoint">Checkpoint Save Wave</option>
              <option value="overclock" selected>Sustained Overclock (Thermal Ramp)</option>
              <option value="trip">1-of-3 CDU Pump Trip (180 s Coastdown)</option>
            </select>
          </div>
          <div class="cv-ctrl"><label>Pre-Burst Coolant Supply T<sub>sup</sub> <strong data-v="ts">24.0 °C</strong></label><input type="range" min="18" max="34" step="1" value="24" data-in="ts"></div>
        </div>
        <canvas class="cv-sim-canvas" width="900" height="255"></canvas>
        <div class="cv-kpi-row">
          <div class="cv-kpi"><span>Peak Junction T<sub>j</sub></span><strong data-k="pk">—</strong></div>
          <div class="cv-kpi"><span>Certified UCB<sub>95</sub> Peak</span><strong data-k="ucb">—</strong></div>
          <div class="cv-kpi"><span>Throttle Lead Time</span><strong data-k="tt">—</strong></div>
          <div class="cv-kpi"><span>Safety Verdict</span><strong data-k="vd">—</strong></div>
        </div>
      </div>`;
    const cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
    const get = k => root.querySelector(`[data-in="${k}"]`);
    function update() {
      const mode = get('mode').value, ts = +get('ts').value;
      root.querySelector('[data-v="ts"]').textContent = `${ts.toFixed(1)} °C`;
      const pts = [];
      let tJ = ts + 28, tP = ts + 14;
      const dt = 0.5, horizon = mode === 'trip' ? 180 : 100;
      let throttleAt = null;
      for (let t = 0; t <= horizon; t += dt) {
        let q = 1750, flow = 3.2;
        if (mode === 'allreduce') q = (t >= 10 && t <= 16) ? 2450 : 1750;
        else if (mode === 'checkpoint') q = (t >= 10 && t <= 35) ? 2350 : 1750;
        else if (mode === 'overclock') q = t >= 5 ? 2580 : 1750;
        else if (mode === 'trip') flow = 3.2 * (0.58 + 0.42 * Math.exp(-t / 1.8));
        const rJ = 0.0115, cJ = 85, cP = 920;
        const rConv = 0.0105 * Math.pow(3.2 / flow, 0.58);
        const step = (tj, tp) => [
          (q - (tj - tp) / rJ) / cJ,
          ((tj - tp) / rJ - (tp - ts) / rConv) / cP,
        ];
        const [k1j, k1p] = step(tJ, tP);
        const [k2j, k2p] = step(tJ + 0.5 * dt * k1j, tP + 0.5 * dt * k1p);
        tJ += dt * k2j; tP += dt * k2p;
        if (throttleAt === null && tJ + 2.4 >= 85) throttleAt = t;
        pts.push([t, tJ, tJ + 2.4]);
      }
      const pk = Math.max(...pts.map(p => p[1])), pkUcb = pk + 2.4;
      root.querySelector('[data-k="pk"]').textContent = `${pk.toFixed(2)} °C`;
      root.querySelector('[data-k="ucb"]').textContent = `${pkUcb.toFixed(2)} °C`;
      root.querySelector('[data-k="ucb"]').style.color = pkUcb > 85 ? '#fca5a5' : '#6ee7b7';
      root.querySelector('[data-k="tt"]').textContent = throttleAt !== null ? `${throttleAt.toFixed(1)} s` : 'No Trip (Safe)';
      root.querySelector('[data-k="vd"]').textContent = pkUcb <= 85 ? 'SURVIVES 100%' : 'THROTTLE REQUIRED';
      root.querySelector('[data-k="vd"]').style.color = pkUcb <= 85 ? '#6ee7b7' : '#fca5a5';

      ctx.clearRect(0, 0, cv.width, cv.height);
      const px = 58, py = 28, pw = 805, ph = 185;
      ctx.strokeStyle = 'rgba(247,232,200,.25)'; ctx.strokeRect(px, py, pw, ph);
      const mapX = t => px + (t / horizon) * pw;
      const mapY = temp => py + ph - ((temp - 40) / 65) * ph;

      // 85 C Limit
      ctx.strokeStyle = '#da5528'; ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(px, mapY(85)); ctx.lineTo(px + pw, mapY(85)); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = '#da5528'; ctx.font = '11px monospace'; ctx.fillText('85.0 °C JEDEC / Hard Limit', px + 8, mapY(85) - 5);

      // UCB95 curve
      ctx.beginPath(); ctx.strokeStyle = '#f4be57'; ctx.lineWidth = 2.5;
      pts.forEach(([t, _tj, ucb], i) => { const x = mapX(t), y = mapY(ucb); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); });
      ctx.stroke();

      // Nominal Tj curve
      ctx.beginPath(); ctx.strokeStyle = '#6ee7b7'; ctx.lineWidth = 2;
      pts.forEach(([t, tj], i) => { const x = mapX(t), y = mapY(tj); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); });
      ctx.stroke();

      ctx.fillStyle = '#b5aca0'; ctx.font = '11px monospace';
      ctx.fillText('t = 0 s', px, py + ph + 16);
      ctx.fillText(`Green: Nominal Tj | Gold: Certified UCB95 (Horizon = ${horizon} s)`, px + 180, py + ph + 16);
    }
    root.querySelectorAll('input,select').forEach(el => el.addEventListener('input', update));
    update();
  }

  /* ---------- Render Complete Decrypted Infinite-Scrolling Monograph ---------- */
  function renderMonograph(vault) {
    gateEl.hidden = true;
    stageEl.hidden = false;
    metaEl.textContent = `${vault.meta.classification} · v${vault.meta.version} · ${vault.chapters.length} Chapters`;

    tocEl.innerHTML = `<ol>${vault.chapters.map(c => `<li><a href="#${c.id}"><span class="num">${c.num}</span>${c.label}</a></li>`).join('')}</ol>`;
    bookEl.innerHTML = vault.chapters.map(c => `
      <article class="cv-chapter" id="${c.id}">
        <div class="cv-ch-kicker">Chapter ${c.num} · ${c.label}</div>
        <h2>${c.title}</h2>
        <p class="cv-ch-sub">${c.subtitle}</p>
        ${c.html}
      </article>
    `).join('');

    mountDocBay(bookEl.querySelector('[data-doc-bay]'), vault.documents);
    const s1 = bookEl.querySelector('[data-sim-mount="sim1"]'); if (s1) mountSim1(s1);
    const s2 = bookEl.querySelector('[data-sim-mount="sim2"]'); if (s2) mountSim2(s2);
    const s3 = bookEl.querySelector('[data-sim-mount="sim3"]'); if (s3) mountSim3(s3);
    const s4 = bookEl.querySelector('[data-sim-mount="sim4"]'); if (s4) mountSim4(s4);

    // Scroll Progress + Active Chapter Spy
    const links = Array.from(tocEl.querySelectorAll('a'));
    const secs = Array.from(bookEl.querySelectorAll('.cv-chapter'));
    function onScroll() {
      const top = window.scrollY;
      const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      progEl.style.width = `${Math.min(100, Math.max(0, (top / max) * 100)).toFixed(1)}%`;
      let cur = secs[0]?.id;
      for (const s of secs) if (s.getBoundingClientRect().top <= 175) cur = s.id;
      links.forEach(a => a.classList.toggle('active', a.getAttribute('href') === `#${cur}`));
      lastActivity = Date.now();
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    // 15-Minute Inactivity Security Auto-Lock
    lastActivity = Date.now();
    ['mousemove', 'keydown', 'click'].forEach(ev => document.addEventListener(ev, () => { lastActivity = Date.now(); }, { passive: true }));
    idleHandle = setInterval(() => {
      const remSec = Math.max(0, Math.round(900 - (Date.now() - lastActivity) / 1000));
      const m = Math.floor(remSec / 60), s = remSec % 60;
      timerEl.textContent = `Auto-lock ${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
      if (remSec <= 0) lockAndWipe('Session auto-locked after 15 minutes of inactivity.');
    }, 1000);
  }

  /* ---------- Unlock Handler with Progressive Brute-Force Backoff ---------- */
  lockBtn.addEventListener('click', () => lockAndWipe());
  window.addEventListener('pagehide', () => lockAndWipe());

  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    const now = Date.now();
    if (now < lockedUntil) {
      statusEl.textContent = `Cooldown active — retry in ${Math.ceil((lockedUntil - now) / 1000)} s.`;
      return;
    }
    const pw = input.value;
    if (pw.length < 12) { statusEl.textContent = 'Passphrase must be at least 12 characters.'; return; }
    statusEl.textContent = 'Deriving 600,000-round PBKDF2-HMAC-SHA256 key & verifying AES-256-GCM tag…';
    try {
      const resp = await fetch(VAULT_SRC, { cache: 'no-store' });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const buf = await resp.arrayBuffer();
      const vault = await decryptVault(pw, buf);
      failCount = 0;
      statusEl.textContent = '';
      renderMonograph(vault);
    } catch {
      failCount += 1;
      const delaySec = Math.min(30, Math.pow(2, failCount));
      lockedUntil = Date.now() + delaySec * 1000;
      statusEl.textContent = `Authentication failed (invalid passphrase or corrupted tag). Backoff ${delaySec} s.`;
      input.select();
    }
  });
})();
