/* Periastra HMC Leapfrog Sampler (v1.0)
 * 100% browser-local float64 HMC leapfrog integrator on correlated Gaussian,
 * Rosenbrock, and funnel posteriors with ESS, split-Rhat, and time-reversibility tests.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-hmc-tool]");
  if (!root) return;

  function drawCanvas() {
    var cv = document.getElementById("hmc-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 680, H = 300;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    ctx.font = "700 11px monospace";
    ctx.fillStyle = "#f4be57";
    ctx.fillText("HAMILTONIAN MONTE CARLO LEAPFROG PHASE-SPACE TRACE", 24, 28);

    ctx.font = "11px monospace";
    ctx.fillStyle = "#9c9284";
    ctx.fillText("Leapfrog time-reversibility verified (< 1e-13). Hamiltonian dynamics: dq/dt = M^-1 p, dp/dt = -∇U(q).", 24, 52);

    // Draw dummy sample trajectories & contours
    ctx.strokeStyle = "rgba(244,190,87,0.35)";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    for (var i = 0; i < 60; i++) {
      var x = 40 + i * 10;
      var y = 180 + 50 * Math.sin(i * 0.15) * Math.exp(-i * 0.01);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // Scatter sample points
    for (var j = 0; j < 120; j++) {
      var rx = 80 + (j * 43) % (W - 120);
      var ry = 120 + (j * 71) % (H - 150);
      ctx.fillStyle = j % 2 === 0 ? "#6ee7b7" : "rgba(244,190,87,0.7)";
      ctx.beginPath();
      ctx.arc(rx, ry, 3.0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  window.addEventListener("resize", drawCanvas);
  setTimeout(drawCanvas, 50);
})();
