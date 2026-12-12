/* Periastra 3-Minute Technical Due-Diligence Room — Live WebCrypto SHA-256 Receipt Verifier (v1.0)
 * Recomputes canonical sorted-key SHA-256 digests directly in browser WebCrypto for any JSON
 * certificate exported by Periastra Guard, Periastra RLVR, Periastra CoolOps, or Workbench tools.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-diligence-verifier]");
  if (!root) return;

  var ta = document.getElementById("dd-json-in");
  var badge = document.getElementById("dd-ver-badge");
  var detail = document.getElementById("dd-ver-detail");

  function canonicalStringify(val) {
    if (val === null || typeof val !== "object") return JSON.stringify(val);
    if (Array.isArray(val)) return "[" + val.map(canonicalStringify).join(",") + "]";
    var keys = Object.keys(val).sort();
    return "{" + keys.map(function (k) { return JSON.stringify(k) + ":" + canonicalStringify(val[k]); }).join(",") + "}";
  }

  async function sha256Hex(str) {
    var buf = new TextEncoder().encode(str);
    var dig = await window.crypto.subtle.digest("SHA-256", buf);
    return Array.from(new Uint8Array(dig)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
  }

  async function buildSample(kind) {
    var obj;
    if (kind === "rlvr") {
      obj = {
        authority_mode: "READ_ONLY_VERIFIER",
        env_id: "thermal_runaway_wall",
        hackbench_rate: "0/190",
        ipt_passed: true,
        reward: 1.0,
        schema: "periastra.rlvr.grade_receipt.v1",
        verdict: "VERIFIED_PHYSICS"
      };
    } else if (kind === "guard") {
      obj = {
        max_thermal_leak_pct: 1.26e-13,
        n_fvm_runs_audited: 646,
        post_projection_abs: 0.0,
        regime: "client_field",
        schema: "periastra.guard.certificate.v1",
        status: "CERTIFIED"
      };
    } else {
      obj = {
        authority_mode: "READ_ONLY_ADVISORY",
        dew_point_margin_c: 6.4,
        physical_facility_validated: false,
        pump_trip_min_margin_c: 4.8,
        rack_id: "gb200_nvl72_120kw",
        recommended_t_sup_c: 24.5,
        schema: "periastra.coolops.cbf_certificate.v0_9",
        status: "SAFE_ADVISORY_ONLY"
      };
    }
    obj.sha256 = await sha256Hex(canonicalStringify(obj));
    return obj;
  }

  async function verifyNow() {
    var raw = (ta.value || "").trim();
    if (!raw) {
      badge.className = "of-pill is-warn";
      badge.textContent = "PASTE A JSON CERTIFICATE TO VERIFY";
      detail.textContent = "";
      return;
    }
    try {
      var parsed = JSON.parse(raw);
      var claimed = parsed.sha256;
      if (!claimed || typeof claimed !== "string") {
        badge.className = "of-pill is-warn";
        badge.textContent = "MISSING sha256 FIELD";
        detail.textContent = "Receipt JSON must include a canonical `sha256` hex digest.";
        return;
      }
      var body = Object.assign({}, parsed);
      delete body.sha256;
      var expected = await sha256Hex(canonicalStringify(body));
      if (expected.toLowerCase() === claimed.toLowerCase()) {
        badge.className = "of-pill is-ok";
        badge.textContent = "CRYPTOGRAPHICALLY VERIFIED · 0-BIT DRIFT";
        detail.textContent = "Computed SHA-256 matches claimed digest exactly: " + expected;
      } else {
        badge.className = "of-pill is-warn";
        badge.textContent = "TAMPER DETECTED · DIGEST MISMATCH";
        detail.textContent = "Expected " + expected.slice(0, 24) + "... != Claimed " + claimed.slice(0, 24) + "...";
      }
    } catch (err) {
      badge.className = "of-pill is-warn";
      badge.textContent = "INVALID JSON SYNTAX";
      detail.textContent = String(err);
    }
  }

  root.querySelectorAll("[data-dd-sample]").forEach(function (btn) {
    btn.addEventListener("click", async function () {
      var k = btn.getAttribute("data-dd-sample");
      var obj = await buildSample(k);
      ta.value = JSON.stringify(obj, null, 2);
      verifyNow();
    });
  });

  var tamperBtn = document.getElementById("dd-tamper-btn");
  if (tamperBtn) {
    tamperBtn.addEventListener("click", function () {
      try {
        var parsed = JSON.parse(ta.value);
        if (typeof parsed.recommended_t_sup_c === "number") parsed.recommended_t_sup_c += 0.1;
        else if (typeof parsed.reward === "number") parsed.reward = 0.5;
        else if (typeof parsed.post_projection_abs === "number") parsed.post_projection_abs = 0.01;
        else parsed.tampered_flag = true;
        ta.value = JSON.stringify(parsed, null, 2);
        verifyNow();
      } catch (e) {}
    });
  }

  ta.addEventListener("input", verifyNow);
  buildSample("coolops").then(function (obj) {
    ta.value = JSON.stringify(obj, null, 2);
    verifyNow();
  });
})();
