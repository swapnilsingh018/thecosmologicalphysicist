/* 1D Hartmann MHD liquid-metal duct flow solver (FVM)
 * Solves coupled:
 * d^2u/dy^2 + Ha * db/dy = -1
 * d^2b/dy^2 + Ha * du/dy = 0
 * Boundary conditions: u(±1) = 0, b(±1) = ±c_w * db/dy|_{±1}
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-hartmann-tool]");
  if (!root) return;

  function solve(Ha, cw, N) {
    var dy = 2.0 / N;
    var A = new Float64Array(2 * N * 2 * N);
    var b = new Float64Array(2 * N);
    var idx = function (i, varType) { return i * 2 + varType; }; // 0: u, 1: b

    for (var i = 0; i < N; i++) {
      // u_i: d^2u/dy^2 + Ha * db/dy = -1
      // (u_{i-1} - 2u_i + u_{i+1})/dy^2 + Ha * (b_{i+1} - b_{i-1})/(2dy) = -1
      if (i === 0 || i === N - 1) {
        A[idx(i, 0) * 2 * N + idx(i, 0)] = 1.0;
      } else {
        A[idx(i, 0) * 2 * N + idx(i - 1, 0)] = 1.0 / (dy * dy);
        A[idx(i, 0) * 2 * N + idx(i, 0)] = -2.0 / (dy * dy);
        A[idx(i, 0) * 2 * N + idx(i + 1, 0)] = 1.0 / (dy * dy);
        A[idx(i, 0) * 2 * N + idx(i - 1, 1)] = -Ha / (2.0 * dy);
        A[idx(i, 0) * 2 * N + idx(i + 1, 1)] = Ha / (2.0 * dy);
        b[idx(i, 0)] = -1.0;
      }

      // b_i: d^2b/dy^2 + Ha * du/dy = 0
      if (i === 0) {
        // b(-1) = -cw * db/dy -> (b_1 - b_{-1})/(2dy) = -b_0/cw -> b_{-1} = b_1 + 2dy*b_0/cw
        // (b_1 - 2b_0 + b_{-1})/dy^2 + Ha * (u_1 - u_{-1})/(2dy) = 0
        // (b_1 - 2b_0 + b_1 + 2dy*b_0/cw)/dy^2 + Ha * (u_1 - u_{-1})/(2dy) = 0
        // u_{-1} = u_1 (symmetry)
        A[idx(i, 1) * 2 * N + idx(i, 1)] = -2.0 / (dy * dy) + 2.0 / (dy * cw);
        A[idx(i, 1) * 2 * N + idx(i + 1, 1)] = 2.0 / (dy * dy);
      } else if (i === N - 1) {
        A[idx(i, 1) * 2 * N + idx(i, 1)] = -2.0 / (dy * dy) + 2.0 / (dy * cw);
        A[idx(i, 1) * 2 * N + idx(i - 1, 1)] = 2.0 / (dy * dy);
      } else {
        A[idx(i, 1) * 2 * N + idx(i - 1, 1)] = 1.0 / (dy * dy);
        A[idx(i, 1) * 2 * N + idx(i, 1)] = -2.0 / (dy * dy);
        A[idx(i, 1) * 2 * N + idx(i + 1, 1)] = 1.0 / (dy * dy);
        A[idx(i, 1) * 2 * N + idx(i - 1, 0)] = -Ha / (2.0 * dy);
        A[idx(i, 1) * 2 * N + idx(i + 1, 0)] = Ha / (2.0 * dy);
      }
    }

    // Gaussian elimination
    for (var k = 0; k < 2 * N; k++) {
      var pivot = k;
      for (var j = k + 1; j < 2 * N; j++) if (Math.abs(A[j * 2 * N + k]) > Math.abs(A[pivot * 2 * N + k])) pivot = j;
      for (var j = k; j < 2 * N; j++) { var tmp = A[k * 2 * N + j]; A[k * 2 * N + j] = A[pivot * 2 * N + j]; A[pivot * 2 * N + j] = tmp; }
      var tmp = b[k]; b[k] = b[pivot]; b[pivot] = tmp;
      for (var j = k + 1; j < 2 * N; j++) {
        var factor = A[j * 2 * N + k] / A[k * 2 * N + k];
        for (var l = k; l < 2 * N; l++) A[j * 2 * N + l] -= factor * A[k * 2 * N + l];
        b[j] -= factor * b[k];
      }
    }
    var x = new Float64Array(2 * N);
    for (var k = 2 * N - 1; k >= 0; k--) {
      var sum = b[k];
      for (var j = k + 1; j < 2 * N; j++) sum -= A[k * 2 * N + j] * x[j];
      x[k] = sum / A[k * 2 * N + k];
    }
    return x;
  }

  function draw(x, N) {
    var cv = document.getElementById("hm-cv");
    var ctx = cv.getContext("2d");
    var W = cv.clientWidth, H = 200;
    cv.width = W * 2; cv.height = H * 2;
    ctx.scale(2, 2);
    ctx.fillStyle = "#080706"; ctx.fillRect(0, 0, W, H);
    var pad = 30;
    var plotW = W - 2 * pad, plotH = H - 2 * pad;
    ctx.strokeStyle = "#9c9284"; ctx.beginPath(); ctx.moveTo(pad, pad); ctx.lineTo(pad, H - pad); ctx.lineTo(W - pad, H - pad); ctx.stroke();
    
    ctx.strokeStyle = "#f4be57"; ctx.beginPath();
    for (var i = 0; i < N; i++) {
      var y = -1.0 + i * (2.0 / (N - 1));
      var u = x[i * 2];
      var px = pad + (y + 1.0) / 2.0 * plotW;
      var py = H - pad - (u / 0.2) * plotH;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke();
  }

  function update() {
    var Ha = parseFloat(document.getElementById("hm-ha").value);
    var cw = parseFloat(document.getElementById("hm-cw").value);
    var N = 100;
    var x = solve(Ha, cw, N);
    draw(x, N);
    document.getElementById("hm-out").textContent = "Max velocity: " + x[Math.floor(N/2)*2].toFixed(4);
  }

  ["hm-ha", "hm-cw"].forEach(function(id) {
    document.getElementById(id).addEventListener("input", update);
  });
  update();
})();
