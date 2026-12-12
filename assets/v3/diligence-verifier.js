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

  // Stage 3 Design-Partner Onboarding Pack Generator (#28)
  var packRoot = document.querySelector("[data-stage3-pack]");
  if (packRoot) {
    var outPre = document.getElementById("s3-pack-pre");
    var outSha = document.getElementById("s3-pack-sha");
    var lastSpec = null;

    async function renderPack() {
      var site = (document.getElementById("s3-site").value || "Partner-Site-Alpha").trim();
      var rack = document.getElementById("s3-rack").value;
      var count = Number(document.getElementById("s3-count").value) || 16;
      var fluid = document.getElementById("s3-fluid").value;
      var iface = document.getElementById("s3-iface").value;
      var track = document.getElementById("s3-track").value;

      var spec = {
        schema: "periastra.coolops.stage3_partner_protocol.v1",
        site_identifier: site,
        validation_track: track,
        rack_class: rack,
        rack_count_in_scope: count,
        coolant: fluid,
        telemetry_interface: iface,
        authority_mode: "READ_ONLY_ADVISORY",
        physical_facility_validated: false,
        structural_zero_write_guarantee: {
          writes_issued_max: 0,
          modbus_write_function_codes_blocked: ["FC05", "FC06", "FC15", "FC16", "FC22", "FC23"],
          daemon_module: "periastra_coolops.shadow_runtime.ShadowModeDaemon"
        },
        required_telemetry_channels: [
          "timestamp", "t_sup_c", "t_out_c", "flow_lpm", "dp_kpa",
          "t_j_c", "t_hbm_c", "p_it_kw", "t_amb_c", "rh_pct"
        ],
        stage3_exit_criteria: {
          shadow_duration_days_min: 30,
          chronological_mae_c_max: 1.0,
          chronological_p95_c_max: 2.0,
          conformal_95_coverage_pct_range: [93.0, 97.5],
          coldplate_rig_points_min: 20,
          gpu_leakage_units_min: 3
        }
      };
      spec.sha256 = await sha256Hex(canonicalStringify(spec));
      lastSpec = spec;
      if (outPre) outPre.textContent = JSON.stringify(spec, null, 2);
      if (outSha) outSha.textContent = "Protocol SHA-256: " + spec.sha256;
    }

    packRoot.querySelectorAll("input, select").forEach(function (el) {
      el.addEventListener("input", renderPack);
      el.addEventListener("change", renderPack);
    });

    var dlBtn = document.getElementById("s3-dl-json");
    if (dlBtn) {
      dlBtn.addEventListener("click", function () {
        if (!lastSpec) return;
        var blob = new Blob([JSON.stringify(lastSpec, null, 2)], { type: "application/json" });
        var a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "periastra-coolops-stage3-onboarding-protocol.json";
        a.click();
      });
    }

    var verifyPackBtn = document.getElementById("s3-send-verifier");
    if (verifyPackBtn) {
      verifyPackBtn.addEventListener("click", function () {
        if (!lastSpec) return;
        ta.value = JSON.stringify(lastSpec, null, 2);
        verifyNow();
        document.getElementById("receipt-verifier").scrollIntoView({ behavior: "smooth" });
      });
    }

    renderPack();
  }
})();
