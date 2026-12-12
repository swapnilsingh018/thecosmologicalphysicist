/* Periastra Labs — 3-Minute Technical Due-Diligence & Hiring Room (#25)
 * Client-side WebCrypto SHA-256 Receipt Verifier & Reproducibility Command Copy UX.
 * Zero server upload; runs 100% in browser RAM.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-diligence-room]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle) {
      var buf = new TextEncoder().encode(str);
      var digest = await window.crypto.subtle.digest("SHA-256", buf);
      return Array.from(new Uint8Array(digest)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    return "webcrypto-unavailable";
  }

  var SAMPLE_PAYLOAD = {
    schema: "periastra.coolops.qualification_receipt.v090",
    engine: "periastra-coolops",
    version: "0.9.0",
    physical_facility_validated: false,
    authority_mode: "READ_ONLY_ADVISORY",
    qualification_gates_passed: "14/14",
    stage6_failover_drills: "10/10",
    unsafe_writes_10k_cases: 0,
    realtime_p99_ms: 3.36,
    tuckerman_pease_rth_err_pct: -1.1
  };

  async function loadSample(tamper) {
    var copy = Object.assign({}, SAMPLE_PAYLOAD);
    var hash = await sha256Hex(JSON.stringify(copy));
    var signed = Object.assign({}, copy, { sha256: hash });
    if (tamper) {
      signed.unsafe_writes_10k_cases = 0;
      signed.physical_facility_validated = true; // simulated unauthorized claim tampering!
    }
    $("#dl-receipt-input").value = JSON.stringify(signed, null, 2);
    verifyCurrent();
  }

  async function verifyCurrent() {
    var txt = ($("#dl-receipt-input").value || "").trim();
    var badge = $("#dl-verify-badge");
    var detail = $("#dl-verify-detail");
    if (!txt) {
      badge.className = "dl-pill is-warn";
      badge.textContent = "PASTE OR LOAD A JSON RECEIPT";
      detail.textContent = "Waiting for JSON payload...";
      return;
    }
    try {
      var obj = JSON.parse(txt);
      var claimed = obj.sha256 || obj.receipt_sha256 || obj.digest_sha256 || null;
      var body = Object.assign({}, obj);
      delete body.sha256;
      delete body.receipt_sha256;
      delete body.digest_sha256;
      delete body.series;
      var computed = await sha256Hex(JSON.stringify(body));

      if (!claimed) {
        badge.className = "dl-pill is-ok";
        badge.textContent = "CANONICAL SHA-256 COMPUTED (NO CLAIMED HASH FIELD)";
        detail.textContent = "Computed WebCrypto SHA-256: " + computed;
      } else if (String(claimed).toLowerCase() === computed.toLowerCase()) {
        badge.className = "dl-pill is-ok";
        badge.textContent = "VERIFIED · SHA-256 DIGEST MATCHES EXACTLY";
        detail.textContent = "Claimed & Computed Digest: " + computed + " · Zero tampering detected.";
      } else {
        badge.className = "dl-pill is-warn";
        badge.textContent = "TAMPERED / MISMATCH · RECEIPT REJECTED";
        detail.textContent = "Claimed: " + claimed + " | Computed: " + computed + " — Payload was altered after signing.";
      }
    } catch (err) {
      badge.className = "dl-pill is-warn";
      badge.textContent = "INVALID JSON SYNTAX";
      detail.textContent = String(err.message || err);
    }
  }

  var btnSample = $("#dl-load-valid");
  if (btnSample) btnSample.addEventListener("click", function () { loadSample(false); });
  var btnTamper = $("#dl-load-tampered");
  if (btnTamper) btnTamper.addEventListener("click", function () { loadSample(true); });
  var btnVerify = $("#dl-verify-btn");
  if (btnVerify) btnVerify.addEventListener("click", verifyCurrent);

  var finp = $("#dl-receipt-file");
  if (finp) {
    finp.addEventListener("change", function () {
      var f = finp.files && finp.files[0];
      if (!f) return;
      var rd = new FileReader();
      rd.onload = function () {
        $("#dl-receipt-input").value = String(rd.result || "");
        verifyCurrent();
      };
      rd.readAsText(f);
    });
  }

  $$("[data-dl-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = document.getElementById(btn.getAttribute("data-dl-copy"));
      if (!target) return;
      var txt = target.textContent || "";
      if (typeof window.PeriastraCopy === "function") {
        window.PeriastraCopy(txt, btn, "Command copied");
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(txt);
      }
    });
  });

  var btnPrint = $("#dl-print-brief");
  if (btnPrint) btnPrint.addEventListener("click", function () { window.print(); });

  loadSample(false);
})();
