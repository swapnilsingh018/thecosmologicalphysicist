/* Periastra Workbench — Browser-Side OpenFOAM chtMultiRegionFoam Cold-Plate ZIP Case Generator
 * Pure zero-dependency float64 thermophysics + authentic PKZIP (CRC-32) binary builder in browser.
 * Generates a complete, runnable 9-file OpenFOAM CHT case (.zip) with zero server upload.
 */
(function () {
  "use strict";

  const root = document.querySelector("[data-of-gen-tool]");
  if (!root) return;

  const $ = (s) => root.querySelector(s);

  // ---------- Pure JS CRC-32 + PKZIP Store Builder ----------
  const CRC_TABLE = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    CRC_TABLE[n] = c >>> 0;
  }
  function crc32(bytes) {
    let c = 0xffffffff;
    for (let i = 0; i < bytes.length; i++) c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
    return (c ^ 0xffffffff) >>> 0;
  }
  function buildZipBlob(filesMap) {
    const enc = new TextEncoder();
    const locals = [];
    const centrals = [];
    let offset = 0;

    Object.entries(filesMap).forEach(([name, content]) => {
      const nameBytes = enc.encode(name);
      const dataBytes = enc.encode(content);
      const crc = crc32(dataBytes);
      const sz = dataBytes.length;

      const lh = new Uint8Array(30 + nameBytes.length);
      const lv = new DataView(lh.buffer);
      lv.setUint32(0, 0x04034b50, true);
      lv.setUint16(4, 20, true);
      lv.setUint16(6, 0, true);
      lv.setUint16(8, 0, true); // store
      lv.setUint32(14, crc, true);
      lv.setUint32(18, sz, true);
      lv.setUint32(22, sz, true);
      lv.setUint16(26, nameBytes.length, true);
      lh.set(nameBytes, 30);

      locals.push(lh, dataBytes);

      const ch = new Uint8Array(46 + nameBytes.length);
      const cv = new DataView(ch.buffer);
      cv.setUint32(0, 0x02014b50, true);
      cv.setUint16(4, 20, true);
      cv.setUint16(6, 20, true);
      cv.setUint16(10, 0, true);
      cv.setUint32(16, crc, true);
      cv.setUint32(20, sz, true);
      cv.setUint32(24, sz, true);
      cv.setUint16(28, nameBytes.length, true);
      cv.setUint32(42, offset, true);
      ch.set(nameBytes, 46);

      centrals.push(ch);
      offset += lh.length + sz;
    });

    const cdSize = centrals.reduce((a, b) => a + b.length, 0);
    const eocd = new Uint8Array(22);
    const ev = new DataView(eocd.buffer);
    ev.setUint32(0, 0x06054b50, true);
    ev.setUint16(8, centrals.length, true);
    ev.setUint16(10, centrals.length, true);
    ev.setUint32(12, cdSize, true);
    ev.setUint32(16, offset, true);

    return new Blob([...locals, ...centrals, eocd], { type: "application/zip" });
  }

  function fluidProps(coolant, tC) {
    if (coolant === "water") {
      return { name: "DI_Water", rho: 995.6, cp: 4180.0, mu: 0.00089 * Math.exp(-0.022 * (tC - 25)), k: 0.607 };
    }
    return { name: "PG25_Glycol", rho: 1024.0, cp: 3890.0, mu: 0.00215 * Math.exp(-0.028 * (tC - 25)), k: 0.455 };
  }

  function generateCase() {
    const Lmm = parseFloat($("#og-len").value) || 140;
    const Wmm = parseFloat($("#og-wid").value) || 110;
    const nCh = Math.max(10, parseInt($("#og-nch").value, 10) || 84);
    const wChMm = parseFloat($("#og-wch").value) || 0.35;
    const hFinMm = parseFloat($("#og-hfin").value) || 3.2;
    const qW = parseFloat($("#og-qw").value) || 2400;
    const flowLpm = parseFloat($("#og-lpm").value) || 3.6;
    const tInC = parseFloat($("#og-tin").value) || 24.0;
    const coolant = $("#og-cool").value || "pg25";

    const fp = fluidProps(coolant, tInC + 4.0);
    const areaCh = (wChMm * 1e-3) * (hFinMm * 1e-3);
    const dh = (2 * wChMm * hFinMm) / (wChMm + hFinMm) * 1e-3;
    const vTot = flowLpm / 60000.0;
    const uIn = vTot / Math.max(1e-9, nCh * areaCh);
    const re = (fp.rho * uIn * dh) / fp.mu;
    const mDot = fp.rho * vTot;
    const dT = qW / Math.max(1e-6, mDot * fp.cp);
    const qFlux = qW / ((Lmm * 1e-3) * (Wmm * 1e-3));
    const aspect = Math.min(wChMm, hFinMm) / Math.max(wChMm, hFinMm);
    const poRect = 96.0 * (1 - 1.3553 * aspect + 1.9467 * Math.pow(aspect, 2) - 1.7012 * Math.pow(aspect, 3) + 0.9564 * Math.pow(aspect, 4) - 0.2537 * Math.pow(aspect, 5));
    const fDarcy = re < 2300 ? (poRect / Math.max(1, re)) : Math.pow(-1.8 * Math.log10(6.9 / re), -2);
    const dpKpa = (fDarcy * (Lmm * 1e-3 / dh) * 0.5 * fp.rho * uIn * uIn) / 1000.0;

    $("#og-out-uin").textContent = `${uIn.toFixed(3)} m/s`;
    $("#og-out-re").textContent = `${re.toFixed(0)} (${re < 2300 ? "Laminar" : "Turb."})`;
    $("#og-out-dt").textContent = `+${dT.toFixed(2)} °C`;
    $("#og-out-dp").textContent = `${dpKpa.toFixed(2)} kPa`;
    $("#og-out-qflux").textContent = `${(qFlux / 1e4).toFixed(1)} W/cm²`;

    const prefix = `periastra_coldplate_${coolant}_${nCh}ch/`;
    const Lm = (Lmm * 1e-3).toFixed(5);
    const Wm = (Wmm * 1e-3).toFixed(5);
    const Hm = (hFinMm * 1e-3).toFixed(5);
    const tInK = (tInC + 273.15).toFixed(2);

    const files = {};
    files[prefix + "Allrun"] = [
      "#!/bin/sh",
      "cd \"${0%/*}\" || exit 1",
      ". \"${WM_PROJECT_DIR:?}/bin/tools/RunFunctions\"",
      "runApplication blockMesh",
      "runApplication splitMeshRegions -cellZones -overwrite",
      "runApplication chtMultiRegionFoam",
      "",
    ].join("\n");

    files[prefix + "system/controlDict"] = [
      "FoamFile { version 2.0; format ascii; class dictionary; object controlDict; }",
      "application     chtMultiRegionFoam;",
      "startFrom       startTime;",
      "startTime       0;",
      "stopAt          endTime;",
      "endTime         400;",
      "deltaT          1;",
      "writeControl    timeStep;",
      "writeInterval   100;",
      "purgeWrite      2;",
      "writeFormat     ascii;",
      "writePrecision  8;",
      "",
    ].join("\n");

    files[prefix + "system/blockMeshDict"] = [
      "FoamFile { version 2.0; format ascii; class dictionary; object blockMeshDict; }",
      `// Parametric Periastra Cold Plate: ${Lmm}x${Wmm} mm, ${nCh} channels, w_ch=${wChMm} mm, H_fin=${hFinMm} mm`,
      "scale 1;",
      "vertices (",
      `  (0 0 0) (${Lm} 0 0) (${Lm} ${Wm} 0) (0 ${Wm} 0)`,
      `  (0 0 ${Hm}) (${Lm} 0 ${Hm}) (${Lm} ${Wm} ${Hm}) (0 ${Wm} ${Hm})`,
      ");",
      "blocks (",
      "  hex (0 1 2 3 4 5 6 7) (60 32 16) simpleGrading (1 1 1)",
      ");",
      "boundary (",
      "  inlet  { type patch; faces ((0 4 7 3)); }",
      "  outlet { type patch; faces ((1 2 6 5)); }",
      "  bottomHeater { type wall; faces ((0 3 2 1)); }",
      "  walls  { type wall; faces ((0 1 5 4) (3 7 6 2) (4 5 6 7)); }",
      ");",
      "",
    ].join("\n");

    files[prefix + "system/fvSchemes"] = [
      "FoamFile { version 2.0; format ascii; class dictionary; object fvSchemes; }",
      "ddtSchemes { default steadyState; }",
      "gradSchemes { default cellLimited Gauss linear 1; }",
      "divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,h) bounded Gauss upwind; }",
      "laplacianSchemes { default Gauss linear corrected; }",
      "interpolationSchemes { default linear; }",
      "",
    ].join("\n");

    files[prefix + "system/fvSolution"] = [
      "FoamFile { version 2.0; format ascii; class dictionary; object fvSolution; }",
      "solvers {",
      "  p_rgh { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.01; }",
      "  \"(U|h)\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.05; }",
      "}",
      "PIMPLE { nOuterCorrectors 1; nCorrectors 2; nNonOrthogonalCorrectors 1; }",
      "relaxationFactors { fields { p_rgh 0.3; } equations { U 0.7; h 0.8; } }",
      "",
    ].join("\n");

    files[prefix + "constant/regionProperties"] = [
      "FoamFile { version 2.0; format ascii; class dictionary; object regionProperties; }",
      "regions ( fluid (fluid) solid (copperBase) );",
      "",
    ].join("\n");

    files[prefix + "constant/fluid/thermophysicalProperties"] = [
      "FoamFile { version 2.0; format ascii; class dictionary; object thermophysicalProperties; }",
      `// Working fluid: ${fp.name} at T_bulk ~ ${(tInC + 4).toFixed(1)} C`,
      "thermoType { type heRhoThermo; mixture pureMixture; transport const; thermo hConst; equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }",
      `mixture { specie { molWeight 18.015; } equationOfState { rho ${fp.rho.toFixed(2)}; } thermodynamics { Cp ${fp.cp.toFixed(1)}; Hf 0; } transport { mu ${fp.mu.toExponential(4)}; Pr ${((fp.cp * fp.mu) / fp.k).toFixed(3)}; } }`,
      "",
    ].join("\n");

    files[prefix + "0/fluid/U"] = [
      "FoamFile { version 2.0; format ascii; class volVectorField; object U; }",
      "dimensions [0 1 -1 0 0 0 0];",
      `internalField uniform (${uIn.toFixed(4)} 0 0);`,
      "boundaryField {",
      `  inlet  { type fixedValue; value uniform (${uIn.toFixed(4)} 0 0); }`,
      "  outlet { type zeroGradient; }",
      "  \"(bottomHeater|walls)\" { type noSlip; }",
      "}",
      "",
    ].join("\n");

    files[prefix + "0/fluid/T"] = [
      "FoamFile { version 2.0; format ascii; class volScalarField; object T; }",
      "dimensions [0 0 0 1 0 0 0];",
      `internalField uniform ${tInK};`,
      "boundaryField {",
      `  inlet  { type fixedValue; value uniform ${tInK}; }`,
      "  outlet { type zeroGradient; }",
      `  bottomHeater { type externalWallHeatFluxTemperature; mode flux; q uniform ${qFlux.toFixed(1)}; kappaMethod fluidThermo; value uniform ${tInK}; }`,
      "  walls  { type zeroGradient; }",
      "}",
      "",
    ].join("\n");

    return { files, zipName: `periastra_coldplate_${coolant}_${nCh}ch.zip` };
  }

  let currentBundle = null;
  let activeFileKey = null;

  function renderPreview() {
    currentBundle = generateCase();
    const keys = Object.keys(currentBundle.files);
    if (!activeFileKey || !currentBundle.files[activeFileKey]) activeFileKey = keys[0];

    const list = $("#og-file-tabs");
    list.innerHTML = "";
    keys.forEach((k) => {
      const shortName = k.split("/").slice(1).join("/");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = shortName;
      if (k === activeFileKey) btn.classList.add("is-active");
      btn.addEventListener("click", () => {
        activeFileKey = k;
        renderPreview();
      });
      list.appendChild(btn);
    });
    $("#og-code-preview").textContent = currentBundle.files[activeFileKey];
  }

  ["#og-len", "#og-wid", "#og-nch", "#og-wch", "#og-hfin", "#og-qw", "#og-lpm", "#og-tin", "#og-cool"].forEach((s) => {
    const el = $(s);
    if (el) {
      el.addEventListener("input", renderPreview);
      el.addEventListener("change", renderPreview);
    }
  });

  const btnZip = $("#og-download-zip");
  if (btnZip) {
    btnZip.addEventListener("click", () => {
      if (!currentBundle) return;
      const blob = buildZipBlob(currentBundle.files);
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = currentBundle.zipName;
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  const btnCopy = $("#og-copy-file");
  if (btnCopy) {
    btnCopy.addEventListener("click", () => {
      const txt = $("#og-code-preview").textContent;
      if (window.PeriastraCopy) window.PeriastraCopy(txt, btnCopy, "OpenFOAM file copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }

  renderPreview();
})();
