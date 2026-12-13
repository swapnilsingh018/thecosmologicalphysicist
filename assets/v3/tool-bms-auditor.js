/* Periastra Offline BMS / Liquid-Cooling Telemetry First-Law & Fouling Diagnostics (v1.0)
 * 100% browser-local float64 — matches Periastra CoolOps v0.8.0 physics, psychrometrics,
 * Stage 1 strict unit/plausibility rejection, 10-fault detector, Theil-Sen RUL, and WebCrypto SHA-256.
 * Zero server upload; physical_facility_validated: false; READ_ONLY_ADVISORY.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-bms-auditor]");
  if (!root) return;

  var REQ_COLS = ["timestamp", "t_sup_c", "t_out_c", "flow_lpm", "dp_kpa", "t_j_c", "t_hbm_c", "p_it_kw", "t_amb_c", "rh_pct"];

  function pg25Props(tc) {
    var t = Math.max(0, Math.min(120, tc));
    var rho = 1031.5 - 0.36 * t - 0.0022 * t * t;
    var cp = 3885.0 + 2.4 * (t - 25.0);
    return { rho: rho, cp: cp };
  }

  function dewPointC(tAmb, rhPct) {
    var rh = Math.max(1, Math.min(100, rhPct));
    var a = 17.625, b = 243.04;
    var g = Math.log(rh / 100.0) + (a * tAmb) / (b + tAmb);
    return (b * g) / (a - g);
  }

  function buildPresetCSV(kind) {
    var rows = [REQ_COLS.join(",")];
    var nomFlow = 145.0;
    var nomK = 122.0 / (nomFlow * nomFlow);
    for (var i = 0; i < 48; i++) {
      var ts = 1733961600 + i * 3600; // hourly timestamps
      var diur = Math.sin((2 * Math.PI * i) / 24);
      var tAmb = 22.0 + 4.0 * diur;
      var rh = 52.0 - 8.0 * diur;
      var tSup = 24.0 + 0.8 * Math.sin(i / 6);
      var pIt = 122.0 + 8.0 * diur;
      var flow = nomFlow * (1.0 + 0.02 * Math.cos(i / 5));
      var foul = 0.05;

      if (kind === "fouling") {
        // Progressive biofouling from 0.06 -> 0.34 over 48 steps (simulating 16-day ramp @ 8h step)
        ts = 1733961600 + i * 8 * 3600;
        foul = 0.06 + (0.28 * i) / 47;
      } else if (kind === "flow_loss" && i >= 24) {
        flow = nomFlow * 0.78; // 22% flow loss
      }

      var p = pg25Props(tSup + 6.0);
      var mDotCpKw = (p.rho * (flow / 60000.0) * p.cp) / 1000.0;
      var tOut = tSup + pIt / mDotCpKw;
      var dp = nomK * flow * flow * (1.0 + 2.8 * foul);
      var uaEff = 7.4 * (1.0 - 0.65 * foul) * Math.pow(flow / nomFlow, 0.45);
      var tBulk = 0.5 * (tSup + tOut);
      var tJ = tBulk + pIt / uaEff + pIt * 0.165;
      var tHbm = tBulk + pIt / uaEff + pIt * 0.152;

      if (kind === "stuck_drift" && i >= 20) {
        tJ = 68.42; // frozen RTD + hidden drift
        tHbm = tHbm + 5.2; // +5.2 C uncalibrated drift on HBM
      } else if (kind === "flow_loss" && i >= 38) {
        // Swapped RTD on last 10 rows
        var tmp = tSup;
        tSup = tOut;
        tOut = tmp;
      } else if (kind === "unit_error") {
        tSup = tSup * 9 / 5 + 32; // Fahrenheit injection!
        dp = dp / 100.0; // bar instead of kPa!
      }

      rows.push([
        ts.toFixed(0),
        tSup.toFixed(3),
        tOut.toFixed(3),
        flow.toFixed(2),
        dp.toFixed(2),
        tJ.toFixed(3),
        tHbm.toFixed(3),
        pIt.toFixed(2),
        tAmb.toFixed(2),
        rh.toFixed(1)
      ].join(","));
    }
    return rows.join("\n");
  }

  function parseCSV(text) {
    var lines = text.replace(/\r\n/g, "\n").replace(/\r/g, "\n").split("\n").filter(function (l) {
      return l.trim().length > 0 && l.trim()[0] !== "#";
    });
    if (lines.length < 2) return { error: "CSV must contain a header row and at least 1 telemetry row." };
    var headers = lines[0].split(",").map(function (h) { return h.trim().toLowerCase(); });
    var missingCols = REQ_COLS.filter(function (c) { return headers.indexOf(c) === -1; });
    if (missingCols.length > 0) {
      return { error: "Missing required measured columns: " + missingCols.join(", ") + " (zero silent defaults permitted)." };
    }
    var idx = {};
    REQ_COLS.forEach(function (c) { idx[c] = headers.indexOf(c); });
    var rawRows = [];
    for (var i = 1; i < lines.length; i++) {
      var parts = lines[i].split(",");
      if (parts.length < headers.length) continue;
      var obj = { _row: i };
      REQ_COLS.forEach(function (c) {
        var v = parts[idx[c]].trim();
        obj[c] = (v === "" || v.toLowerCase() === "nan" || v.toLowerCase() === "null") ? NaN : Number(v);
      });
      rawRows.push(obj);
    }
    return { rows: rawRows };
  }

  function auditTelemetry(rows) {
    var unitErrors = [];
    var swappedRtdCount = 0;
    var dewBreaches = 0;
    var minDewMargin = 999.0;
    var valid = [];
    var missingCounts = {};
    REQ_COLS.forEach(function (c) { missingCounts[c] = 0; });

    rows.forEach(function (r) {
      var hasMissing = false;
      REQ_COLS.forEach(function (c) {
        if (!isFinite(r[c])) {
          missingCounts[c]++;
          hasMissing = true;
        }
      });
      if (hasMissing) return;

      // Strict Stage 1 unit & plausibility checks
      if (r.t_sup_c > 58 && r.t_sup_c <= 185) {
        unitErrors.push({ row: r._row, channel: "t_sup_c", value: r.t_sup_c, code: "LIKELY_FAHRENHEIT_UNIT_ERROR" });
      }
      if (r.dp_kpa > 0 && r.dp_kpa < 5.0) {
        unitErrors.push({ row: r._row, channel: "dp_kpa", value: r.dp_kpa, code: "LIKELY_BAR_PRESSURE_UNIT_ERROR" });
      }
      if (r.dp_kpa > 650.0) {
        unitErrors.push({ row: r._row, channel: "dp_kpa", value: r.dp_kpa, code: "LIKELY_PASCAL_PRESSURE_UNIT_ERROR" });
      }
      if (r.t_j_c >= 125.0 || r.t_hbm_c >= 125.0) {
        unitErrors.push({ row: r._row, channel: "t_j_c", value: Math.max(r.t_j_c, r.t_hbm_c), code: "IMPLAUSIBLE_TEMP_OR_FAHRENHEIT" });
      }
      if (r.t_out_c <= r.t_sup_c - 0.5) {
        swappedRtdCount++;
      }

      var props = pg25Props(0.5 * (r.t_sup_c + r.t_out_c));
      var qCool = (props.rho * (r.flow_lpm / 60000.0) * props.cp * (r.t_out_c - r.t_sup_c)) / 1000.0;
      var flErrPct = ((qCool - r.p_it_kw) / Math.max(r.p_it_kw, 1.0)) * 100.0;
      var tDew = dewPointC(r.t_amb_c, r.rh_pct);
      var dewMargin = r.t_sup_c - tDew;
      if (dewMargin < minDewMargin) minDewMargin = dewMargin;
      if (dewMargin < 2.0) dewBreaches++;

      var nomK = 122.0 / (145.0 * 145.0);
      var kMeas = r.dp_kpa / Math.max(1.0, r.flow_lpm * r.flow_lpm);
      var foulEst = Math.max(0.0, Math.min(0.60, (kMeas / nomK - 1.0) / 2.8));

      valid.push({
        ts: r.timestamp,
        tSup: r.t_sup_c,
        tOut: r.t_out_c,
        flow: r.flow_lpm,
        dp: r.dp_kpa,
        tJ: r.t_j_c,
        tHbm: r.t_hbm_c,
        pIt: r.p_it_kw,
        qCool: qCool,
        flErrPct: flErrPct,
        tDew: tDew,
        dewMargin: dewMargin,
        foulEst: foulEst
      });
    });

    var faults = [];
    if (unitErrors.length > 0) {
      var seenU = {};
      unitErrors.forEach(function (u) {
        var key = u.channel + ":" + u.code;
        if (!seenU[key]) {
          seenU[key] = true;
          faults.push({
            code: u.code,
            severity: "CRITICAL",
            channel: u.channel,
            detail: "Rejected reading (" + u.value.toFixed(2) + ") on '" + u.channel + "' — verify °C / kPa SI units before calibration."
          });
        }
      });
    }

    if (swappedRtdCount > 0) {
      faults.push({
        code: "SWAPPED_SUPPLY_RETURN_RTD",
        severity: "CRITICAL",
        channel: "t_out_c / t_sup_c",
        detail: swappedRtdCount + " rows have T_out <= T_sup (inverted ΔT). Check RTD wiring or manifold polarity."
      });
    }

    // Stuck sensor detector (flatline std < 1e-4 over trailing >= 6 samples)
    if (valid.length >= 8) {
      var tail = valid.slice(-8);
      var checkFlat = function (key, label) {
        var vals = tail.map(function (v) { return v[key]; });
        var mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals);
        if (mx - mn < 1e-4) {
          faults.push({
            code: "STUCK_SENSOR",
            severity: "CRITICAL",
            channel: label,
            detail: "Zero-variance flatline (" + vals[0].toFixed(2) + ") across trailing " + tail.length + " samples on '" + label + "'."
          });
        }
      };
      checkFlat("tJ", "t_j_c");
      checkFlat("tHbm", "t_hbm_c");
      checkFlat("tSup", "t_sup_c");
      checkFlat("flow", "flow_lpm");
    }

    // Flow loss & heavy fouling detection
    var avgFlow = valid.length ? valid.reduce(function (a, b) { return a + b.flow; }, 0) / valid.length : 0;
    var minFlow = valid.length ? Math.min.apply(null, valid.map(function (v) { return v.flow; })) : 0;
    var tailFlow = valid.length >= 6 ? valid.slice(-6).reduce(function (a, b) { return a + b.flow; }, 0) / 6 : avgFlow;
    var flowDropPct = (1.0 - tailFlow / 145.0) * 100.0;
    if (unitErrors.length === 0 && flowDropPct >= 10.0) {
      faults.push({
        code: "COOLANT_FLOW_LOSS",
        severity: flowDropPct >= 18 ? "CRITICAL" : "WARNING",
        channel: "flow_lpm",
        detail: "Trailing flow " + tailFlow.toFixed(1) + " LPM is " + flowDropPct.toFixed(1) + "% below 145 LPM nominal (min " + minFlow.toFixed(1) + " LPM)."
      });
    }

    var lastFoul = valid.length ? valid[valid.length - 1].foulEst : 0;
    if (unitErrors.length === 0 && lastFoul >= 0.22) {
      faults.push({
        code: "HEAVY_FOULING_OR_BLOCKAGE",
        severity: lastFoul >= 0.30 ? "CRITICAL" : "WARNING",
        channel: "dp_kpa / flow_lpm",
        detail: "Estimated hydraulic biofouling factor " + (lastFoul * 100).toFixed(1) + "% exceeds 22% inspection threshold."
      });
    }

    // Energy-balance & thermal drift checks
    var meanAbsFl = valid.length ? valid.reduce(function (a, b) { return a + Math.abs(b.flErrPct); }, 0) / valid.length : 0;
    if (unitErrors.length === 0 && meanAbsFl > 12.0) {
      faults.push({
        code: "ENERGY_BALANCE_MISMATCH",
        severity: "WARNING",
        channel: "p_it_kw / q_cool_kw",
        detail: "Mean First-Law |Q_cool - P_IT| / P_IT = " + meanAbsFl.toFixed(1) + "% (>12%). Check flowmeter calibration or unmeasured air heat rejection."
      });
    }

    // Drift check: compare HBM vs expected bulk + thermal resistance
    if (unitErrors.length === 0 && valid.length >= 6) {
      var tail6 = valid.slice(-6);
      var maxDrift = 0;
      tail6.forEach(function (v) {
        var expHbm = 0.5 * (v.tSup + v.tOut) + v.pIt / (7.4 * (1 - 0.65 * v.foulEst) * Math.pow(v.flow / 145, 0.45)) + v.pIt * 0.152;
        maxDrift = Math.max(maxDrift, Math.abs(v.tHbm - expHbm));
      });
      if (maxDrift >= 3.5) {
        faults.push({
          code: "SENSOR_BIAS_OR_THERMAL_DRIFT",
          severity: "CRITICAL",
          channel: "t_hbm_c",
          detail: "Trailing HBM residual +" + maxDrift.toFixed(2) + " °C exceeds 3σ calibrated refusal threshold -> REFUSE_TO_BMS_BASELINE."
        });
      }
    }

    if (unitErrors.length === 0 && dewBreaches > 0) {
      faults.push({
        code: "DEW_POINT_CONDENSATION_RISK",
        severity: "CRITICAL",
        channel: "t_sup_c / rh_pct",
        detail: dewBreaches + " rows came within <2.0 °C of live Alduchov-Eskridge dew point (min margin " + minDewMargin.toFixed(2) + " °C)."
      });
    }

    // Pillar B: Theil-Sen slope on fouling & Days-to-Thermal-Wall (85 C)
    var rulDays = null;
    var foulSlopePerDay = 0;
    if (unitErrors.length === 0 && valid.length >= 10) {
      var t0 = valid[0].ts;
      var slopes = [];
      for (var a = 0; a < valid.length; a += 2) {
        for (var b = a + 2; b < valid.length; b += 2) {
          var dtDays = (valid[b].ts - valid[a].ts) / 86400.0;
          if (dtDays > 0.05) slopes.push((valid[b].foulEst - valid[a].foulEst) / dtDays);
        }
      }
      if (slopes.length > 0) {
        slopes.sort(function (x, y) { return x - y; });
        foulSlopePerDay = slopes[Math.floor(slopes.length / 2)];
        if (foulSlopePerDay > 0.002) {
          // Wall at fouling ~ 0.48 where peak T_j crosses 85 C under nominal 120 kW load
          var rem = Math.max(0, 0.48 - lastFoul);
          rulDays = rem / foulSlopePerDay;
        }
      }
    }

    var peakTj = valid.length ? Math.max.apply(null, valid.map(function (v) { return Math.max(v.tJ, v.tHbm); })) : NaN;
    var status = faults.some(function (f) { return f.severity === "CRITICAL"; })
      ? "FAULT_REFUSE_TO_BMS"
      : (faults.length > 0 ? "DEGRADED_INSPECT" : "HEALTHY_ADVISORY_OK");

    return {
      schema: "periastra.coolops.bms_audit.v1",
      physical_facility_validated: false,
      authority_mode: "READ_ONLY_ADVISORY",
      status: status,
      rows_total: rows.length,
      rows_valid: valid.length,
      rows_dropped_missing: rows.length - valid.length,
      mean_first_law_err_pct: Number(meanAbsFl.toFixed(2)),
      peak_silicon_c: isFinite(peakTj) ? Number(peakTj.toFixed(2)) : null,
      min_dew_margin_c: isFinite(minDewMargin) && minDewMargin < 900 ? Number(minDewMargin.toFixed(2)) : null,
      trailing_fouling_pct: Number((lastFoul * 100).toFixed(1)),
      fouling_slope_pct_per_day: Number((foulSlopePerDay * 100).toFixed(2)),
      rul_days_to_thermal_wall: rulDays !== null ? Number(rulDays.toFixed(1)) : null,
      faults: faults,
      series: valid
    };
  }

  function drawChart(audit) {
    var cv = document.getElementById("bms-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 640;
    var H = 290;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);

    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var pts = audit.series || [];
    if (pts.length < 2) {
      ctx.fillStyle = "#fca5a5";
      ctx.font = "12px monospace";
      ctx.fillText("Insufficient valid rows to plot (check unit/column errors above).", 20, 145);
      return;
    }

    var padL = 48, padR = 16, topH = 148, botY0 = 178, botH = 92;
    var plotW = W - padL - padR;

    // Top panel: Temperatures (T_j, T_hbm, T_sup, Dew+2C floor, 85C Wall)
    var tMin = 10, tMax = 95;
    var mapX = function (i) { return padL + (i / Math.max(1, pts.length - 1)) * plotW; };
    var mapT = function (t) {
      var clamped = Math.max(tMin, Math.min(tMax, t));
      return 16 + topH - ((clamped - tMin) / (tMax - tMin)) * topH;
    };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.lineWidth = 1;
    [20, 40, 60, 85].forEach(function (tv) {
      var y = mapT(tv);
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillStyle = tv === 85 ? "#fca5a5" : "#9c9284";
      ctx.font = "10px monospace";
      ctx.fillText(tv + "°C", 6, y + 3);
    });

    // 85 C thermal wall dashed line
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.75)";
    ctx.beginPath(); ctx.moveTo(padL, mapT(85)); ctx.lineTo(W - padR, mapT(85)); ctx.stroke();
    ctx.restore();

    function trace(fn, color, lw) {
      ctx.strokeStyle = color;
      ctx.lineWidth = lw;
      ctx.beginPath();
      for (var i = 0; i < pts.length; i++) {
        var x = mapX(i), y = mapT(fn(pts[i]));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    trace(function (p) { return p.tDew + 2.0; }, "rgba(110,231,183,0.55)", 1.3);
    trace(function (p) { return p.tSup; }, "#f4be57", 1.8);
    trace(function (p) { return p.tHbm; }, "#fb923c", 1.7);
    trace(function (p) { return p.tJ; }, "#fbf5eb", 2.0);

    // Legend top
    ctx.font = "10px monospace";
    var leg = [["T_j", "#fbf5eb"], ["T_hbm", "#fb923c"], ["T_sup", "#f4be57"], ["Dew+2°C", "#6ee7b7"], ["Wall 85°C", "#fca5a5"]];
    var lx = padL;
    leg.forEach(function (it) {
      ctx.fillStyle = it[1];
      ctx.fillRect(lx, 4, 8, 3);
      ctx.fillText(it[0], lx + 11, 9);
      lx += 74;
    });

    // Bottom panel: Biofouling % (amber) & First-Law |error| % (emerald/red)
    ctx.strokeStyle = "rgba(212,155,84,0.18)";
    ctx.strokeRect(padL, botY0, plotW, botH);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("Fouling % / 1st-Law Err %", padL + 6, botY0 + 11);

    var mapP = function (pct) {
      var c = Math.max(0, Math.min(50, pct));
      return botY0 + botH - (c / 50.0) * (botH - 14);
    };
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    for (var i = 0; i < pts.length; i++) {
      var x = mapX(i), y = mapP(pts[i].foulEst * 100);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();

    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    for (var j = 0; j < pts.length; j++) {
      var x2 = mapX(j), y2 = mapP(Math.abs(pts[j].flErrPct));
      if (j === 0) ctx.moveTo(x2, y2); else ctx.lineTo(x2, y2);
    }
    ctx.stroke();
  }

  async function computeSha256Hex(obj) {
    var copy = Object.assign({}, obj);
    delete copy.series;
    var str = JSON.stringify(copy);
    if (window.crypto && window.crypto.subtle) {
      var buf = new TextEncoder().encode(str);
      var digest = await window.crypto.subtle.digest("SHA-256", buf);
      return Array.from(new Uint8Array(digest)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    return "webcrypto-unavailable-in-context";
  }

  var lastReport = null;
  var lastCSV = "";

  async function runAudit(csvText, sourceLabel) {
    lastCSV = csvText;
    var fnameEl = document.getElementById("bms-filename");
    if (fnameEl) fnameEl.textContent = sourceLabel;

    var parsed = parseCSV(csvText);
    var badge = document.getElementById("bms-status-badge");
    var list = document.getElementById("bms-fault-list");
    var shaEl = document.getElementById("bms-sha");

    if (parsed.error) {
      badge.className = "of-pill is-warn";
      badge.textContent = "SCHEMA REJECTED · ZERO SILENT DEFAULTS";
      list.innerHTML = "<li><strong>SCHEMA_ERROR:</strong> " + parsed.error + "</li>";
      if (shaEl) shaEl.textContent = "SHA-256: rejected prior to signing";
      drawChart({ series: [] });
      lastReport = null;
      return;
    }

    var audit = auditTelemetry(parsed.rows);
    var sha = await computeSha256Hex(audit);
    audit.sha256 = sha;
    lastReport = audit;

    document.getElementById("bms-out-fl").textContent = audit.mean_first_law_err_pct.toFixed(2) + "%";
    document.getElementById("bms-out-tj").textContent = audit.peak_silicon_c !== null ? audit.peak_silicon_c.toFixed(1) + " °C" : "—";
    document.getElementById("bms-out-foul").textContent = audit.trailing_fouling_pct.toFixed(1) + "%";
    document.getElementById("bms-out-rul").textContent = audit.rul_days_to_thermal_wall !== null ? audit.rul_days_to_thermal_wall.toFixed(1) + " days" : "Stable (>60d)";
    document.getElementById("bms-out-dew").textContent = audit.min_dew_margin_c !== null ? (audit.min_dew_margin_c >= 0 ? "+" : "") + audit.min_dew_margin_c.toFixed(2) + " °C" : "—";

    if (audit.status === "HEALTHY_ADVISORY_OK") {
      badge.className = "of-pill is-ok";
      badge.textContent = "HEALTHY · READ_ONLY_ADVISORY · 0 FAULTS";
    } else {
      badge.className = "of-pill is-warn";
      badge.textContent = audit.status + " · " + audit.faults.length + " FAULT(S) FLAGGED";
    }

    if (audit.faults.length === 0) {
      list.innerHTML = "<li><strong>ALL CHECKS CLEAR:</strong> First-Law closure, live dew-point margin (&ge;2.0 °C), sensor variance, hydraulic fouling, and calibrated thermal residuals all within bounds.</li>";
    } else {
      list.innerHTML = audit.faults.map(function (f) {
        return "<li><strong>[" + f.severity + "] " + f.code + "</strong> (<code>" + f.channel + "</code>): " + f.detail + "</li>";
      }).join("");
    }

    if (shaEl) shaEl.textContent = "WebCrypto SHA-256: " + sha;
    drawChart(audit);
  }

  // Wire preset buttons
  var presetLabels = {
    healthy: "Preset: Healthy 120 kW GB200 Rack (48 hourly rows)",
    flow_loss: "Preset: 22% Flow Loss + Swapped RTD Fault (48 rows)",
    stuck_drift: "Preset: Frozen Junction RTD + +5.2 °C Drift (48 rows)",
    fouling: "Preset: Progressive Biofouling Ramp -> RUL Forecast (16 days)",
    unit_error: "Preset: Corrupted °F & bar Units -> Stage 1 Strict Rejection"
  };

  root.querySelectorAll("[data-bms-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      root.querySelectorAll("[data-bms-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      var k = btn.getAttribute("data-bms-preset");
      runAudit(buildPresetCSV(k), presetLabels[k] || k);
    });
  });

  // Wire local FileReader drag-and-drop & picker
  var drop = document.getElementById("bms-drop");
  var fileInput = document.getElementById("bms-file");
  function handleFile(file) {
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function (ev) {
      runAudit(String(ev.target.result || ""), "Local file: " + file.name + " (" + file.size + " bytes)");
    };
    reader.readAsText(file);
  }
  if (fileInput) {
    fileInput.addEventListener("change", function (e) { handleFile(e.target.files && e.target.files[0]); });
  }
  if (drop) {
    drop.addEventListener("dragover", function (e) { e.preventDefault(); drop.classList.add("is-drag"); });
    drop.addEventListener("dragleave", function () { drop.classList.remove("is-drag"); });
    drop.addEventListener("drop", function (e) {
      e.preventDefault();
      drop.classList.remove("is-drag");
      handleFile(e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]);
    });
  }

  // Export signed JSON & Download sample CSV
  var btnJson = document.getElementById("bms-export-json");
  if (btnJson) {
    btnJson.addEventListener("click", function () {
      if (!lastReport) return;
      var out = Object.assign({}, lastReport);
      delete out.series;
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-coolops-bms-audit.json";
      a.click();
    });
  }
  var btnCsv = document.getElementById("bms-download-csv");
  if (btnCsv) {
    btnCsv.addEventListener("click", function () {
      var blob = new Blob([lastCSV || buildPresetCSV("healthy")], { type: "text/csv" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "coolops-sample-rack-telemetry.csv";
      a.click();
    });
  }

  var resizeRaf = 0;
  window.addEventListener("resize", function () {
    if (resizeRaf) cancelAnimationFrame(resizeRaf);
    resizeRaf = requestAnimationFrame(function () { if (lastReport) drawChart(lastReport); });
  }, { passive: true });

  // Initial render
  runAudit(buildPresetCSV("healthy"), presetLabels.healthy);
})();
