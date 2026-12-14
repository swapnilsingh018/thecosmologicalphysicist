#!/usr/bin/env python3
"""Render the self-contained dark-mode Periastra SkillTree OS dashboard HTML."""
from __future__ import annotations

import json
from typing import Any


def render_dashboard_html(state: dict[str, Any]) -> str:
    safe_json = (
        json.dumps(state, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Periastra SkillTree OS — Command Center</title>
  <style>
    :root {{
      --bg: #08090b;
      --card: rgba(17, 19, 24, 0.92);
      --card-hi: rgba(25, 27, 33, 0.98);
      --line: rgba(245, 242, 236, 0.095);
      --line-hi: rgba(235, 181, 104, 0.36);
      --ink: #f5f2ec;
      --ink-2: #b3aea4;
      --ink-3: #7d7870;
      --green: #54ba91;
      --amber: #ebb568;
      --blue: #ebb568;
      --purple: #c9a272;
      --rose: #e06d5b;
      --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      --sans: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background:
        radial-gradient(900px 540px at 50% 24%, rgba(235, 181, 104, 0.09), transparent 65%),
        radial-gradient(700px 440px at 18% 72%, rgba(224, 109, 91, 0.055), transparent 60%),
        radial-gradient(700px 440px at 84% 72%, rgba(84, 186, 145, 0.055), transparent 60%),
        var(--bg);
      color: var(--ink);
      font-family: var(--sans);
      line-height: 1.45;
      min-height: 100vh;
    }}
    .shell {{ max-width: 1460px; margin: 0 auto; padding: 20px 22px 48px; }}
    .topbar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px; margin-bottom: 14px; }}
    .brand-title {{ display: flex; align-items: center; gap: 12px; }}
    .brand-dot {{ width: 12px; height: 12px; border-radius: 50%; background: var(--green); box-shadow: 0 0 14px var(--green); }}
    .brand-title h1 {{ margin: 0; font-size: 1.25rem; letter-spacing: -0.02em; font-weight: 700; }}
    .brand-sub {{ font-size: 0.78rem; color: var(--ink-2); font-family: var(--mono); }}
    .meta-pills {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-family: var(--mono); font-size: 0.74rem; }}
    .pill {{ padding: 5px 10px; border-radius: 999px; background: var(--card); border: 1px solid var(--line); color: var(--ink-2); }}
    .pill strong {{ color: var(--ink); }}

    .action-bar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 14px; padding: 10px 14px; border-radius: 6px; background: rgba(235, 181, 104, 0.06); border: 1px solid rgba(235, 181, 104, 0.24); }}
    .action-btns {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .btn {{ padding: 7px 12px; border-radius: 8px; border: 1px solid var(--line-hi); background: rgba(255, 255, 255, 0.06); color: var(--ink); font-size: 0.76rem; font-family: var(--mono); cursor: pointer; }}
    .btn:hover {{ background: rgba(255, 255, 255, 0.14); }}
    .btn-primary {{ background: rgba(52, 211, 153, 0.18); border-color: rgba(52, 211, 153, 0.45); color: #d1fae5; }}
    .btn-primary:hover {{ background: rgba(52, 211, 153, 0.28); }}
    .btn-danger {{ background: rgba(251, 113, 133, 0.14); border-color: rgba(251, 113, 133, 0.4); color: #ffe4e6; }}
    .btn-sm {{ padding: 5px 9px; border-radius: 7px; border: 1px solid var(--line-hi); background: rgba(255, 255, 255, 0.06); color: var(--ink); font-size: 0.72rem; font-family: var(--mono); cursor: pointer; white-space: nowrap; }}
    .btn-sm:hover {{ background: rgba(255, 255, 255, 0.14); }}
    .toast {{ font-family: var(--mono); font-size: 0.74rem; color: var(--ink-2); }}

    .panel {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 14px 16px; backdrop-filter: blur(8px); }}
    .panel-head {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 10px; }}
    .panel-title {{ font-size: 0.74rem; letter-spacing: 0.09em; text-transform: uppercase; font-family: var(--mono); color: var(--ink-2); margin: 0; }}
    .panel-badge {{ font-size: 0.7rem; font-family: var(--mono); color: var(--ink-3); }}

    .inputs-strip {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .conn-chip {{ display: inline-flex; align-items: center; gap: 7px; padding: 6px 10px; border-radius: 9px; background: rgba(255, 255, 255, 0.025); border: 1px solid var(--line); font-size: 0.77rem; color: var(--ink); }}
    .conn-dot {{ width: 7px; height: 7px; border-radius: 50%; }}
    .conn-dot.connected {{ background: var(--green); box-shadow: 0 0 8px var(--green); }}
    .conn-dot.plugin_ready {{ background: var(--amber); opacity: 0.85; }}
    .conn-tag {{ font-family: var(--mono); font-size: 0.66rem; color: var(--ink-3); }}

    .stage-grid {{ display: grid; grid-template-columns: 310px minmax(360px, 1fr) 310px; gap: 14px; margin-top: 14px; align-items: start; }}
    .col-stack {{ display: flex; flex-direction: column; gap: 12px; }}
    .dept-card {{ background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 12px 13px; transition: border-color 0.15s ease, background 0.15s ease; }}
    .dept-card:hover {{ border-color: var(--line-hi); background: var(--card-hi); }}
    .dept-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }}
    .dept-name {{ display: flex; align-items: center; gap: 7px; font-size: 0.75rem; font-weight: 700; letter-spacing: 0.06em; font-family: var(--mono); }}
    .dept-swatch {{ width: 8px; height: 8px; border-radius: 50%; }}
    .dept-count {{ font-family: var(--mono); font-size: 0.68rem; color: var(--ink-3); }}
    .agent-list {{ display: flex; flex-direction: column; gap: 5px; }}
    .agent-btn {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; width: 100%; text-align: left; padding: 6px 8px; border-radius: 8px; background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.045); color: var(--ink); font-size: 0.77rem; cursor: pointer; }}
    .agent-btn:hover {{ background: rgba(255, 255, 255, 0.06); border-color: var(--line-hi); }}
    .status-tag {{ font-family: var(--mono); font-size: 0.63rem; padding: 2px 6px; border-radius: 999px; text-transform: lowercase; white-space: nowrap; }}
    .st-active, .st-done {{ background: rgba(52, 211, 153, 0.14); color: var(--green); }}
    .st-ready {{ background: rgba(96, 165, 250, 0.14); color: var(--blue); }}
    .st-planned {{ background: rgba(148, 163, 184, 0.12); color: var(--ink-2); }}
    .st-waiting_for_you {{ background: rgba(245, 158, 11, 0.16); color: var(--amber); }}

    .constellation-wrap {{ position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 560px; padding: 12px; }}
    .constellation-wrap svg {{ width: 100%; max-width: 560px; height: auto; display: block; }}
    .constellation-hint {{ margin-top: 6px; font-family: var(--mono); font-size: 0.72rem; color: var(--ink-3); text-align: center; }}
    .svg-node {{ cursor: pointer; }}
    .svg-node:hover circle {{ filter: brightness(1.35); }}

    .bottom-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 14px; }}
    .score-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
    .kpi {{ background: rgba(255, 255, 255, 0.025); border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; }}
    .kpi-lbl {{ font-size: 0.69rem; font-family: var(--mono); color: var(--ink-2); display: block; }}
    .kpi-val {{ font-size: 1.32rem; font-weight: 700; margin-top: 2px; letter-spacing: -0.02em; }}
    .kpi-sub {{ font-size: 0.68rem; color: var(--ink-3); font-family: var(--mono); }}
    .cap-bar {{ margin-top: 10px; height: 6px; border-radius: 999px; background: rgba(255, 255, 255, 0.07); overflow: hidden; }}
    .cap-fill {{ height: 100%; background: linear-gradient(90deg, var(--green), var(--amber)); border-radius: 999px; }}

    .queue-list, .log-list {{ display: flex; flex-direction: column; gap: 8px; max-height: 280px; overflow-y: auto; }}
    .queue-item {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 9px 11px; border-radius: 10px; background: rgba(245, 158, 11, 0.06); border: 1px solid rgba(245, 158, 11, 0.22); }}
    .queue-item strong {{ font-size: 0.82rem; display: block; }}
    .queue-item span {{ font-size: 0.72rem; color: var(--ink-2); font-family: var(--mono); }}
    .queue-actions {{ display: flex; gap: 6px; flex-wrap: wrap; }}

    .log-row {{ display: grid; grid-template-columns: 74px 168px 1fr auto; gap: 8px; align-items: center; padding: 6px 8px; border-radius: 8px; background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.75rem; }}
    .log-ts {{ font-family: var(--mono); font-size: 0.68rem; color: var(--ink-3); }}
    .log-agent {{ font-family: var(--mono); font-size: 0.71rem; color: var(--blue); overflow: hidden; text-overflow: ellipsis; }}
    .log-msg {{ color: var(--ink-2); }}

    .wf-controls {{ display: flex; gap: 8px; margin-bottom: 10px; }}
    .wf-search {{ flex: 1; padding: 7px 10px; border-radius: 8px; border: 1px solid var(--line-hi); background: rgba(255, 255, 255, 0.04); color: var(--ink); font-family: var(--mono); font-size: 0.76rem; }}
    .wf-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 7px; max-height: 220px; overflow-y: auto; }}
    .wf-chip {{ text-align: left; padding: 7px 9px; border-radius: 8px; background: rgba(255, 255, 255, 0.025); border: 1px solid var(--line); color: var(--ink-2); font-family: var(--mono); font-size: 0.71rem; cursor: pointer; }}
    .wf-chip:hover {{ border-color: var(--blue); color: var(--ink); }}

    .modal-backdrop {{ position: fixed; inset: 0; background: rgba(3, 6, 12, 0.8); display: none; align-items: center; justify-content: center; padding: 20px; z-index: 50; }}
    .modal-backdrop.open {{ display: flex; }}
    .modal {{ width: min(820px, 100%); max-height: 86vh; display: flex; flex-direction: column; background: #0e1320; border: 1px solid var(--line-hi); border-radius: 14px; overflow: hidden; }}
    .modal-head {{ display: flex; align-items: center; justify-content: space-between; padding: 13px 16px; border-bottom: 1px solid var(--line); }}
    .modal-head h2 {{ margin: 0; font-size: 0.96rem; font-family: var(--mono); }}
    .modal-body {{ padding: 16px; overflow-y: auto; font-family: var(--mono); font-size: 0.78rem; white-space: pre-wrap; color: #dbe4ff; line-height: 1.55; }}
    .modal-foot {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; padding: 10px 16px; border-top: 1px solid var(--line); background: rgba(255, 255, 255, 0.02); font-family: var(--mono); font-size: 0.72rem; color: var(--ink-2); }}

    .form-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-family: var(--sans); }}
    .form-grid label {{ display: flex; flex-direction: column; gap: 4px; font-size: 0.76rem; color: var(--ink-2); }}
    .form-grid label.wide {{ grid-column: 1 / -1; }}
    .form-grid input, .form-grid textarea {{ padding: 8px 10px; border-radius: 8px; border: 1px solid var(--line-hi); background: rgba(255,255,255,0.04); color: var(--ink); font-family: var(--mono); font-size: 0.76rem; }}

    @media (max-width: 1120px) {{
      .stage-grid {{ grid-template-columns: 1fr; }}
      .bottom-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="shell">
    <header class="topbar">
      <div class="brand-title">
        <span class="brand-dot"></span>
        <div>
          <h1>Periastra SkillTree OS</h1>
          <div class="brand-sub" id="subtitle"></div>
        </div>
      </div>
      <div class="meta-pills" id="meta-pills"></div>
    </header>

    <div class="action-bar">
      <div class="action-btns">
        <button class="btn btn-primary" id="btn-morning" type="button">Run Morning Page</button>
        <button class="btn" id="btn-add-opp" type="button">+ Score Opportunity</button>
        <button class="btn" id="btn-log-hours" type="button">+ Log Hours (20h Cap)</button>
        <button class="btn" id="btn-refresh" type="button">Refresh</button>
      </div>
      <span class="toast" id="toast"></span>
    </div>

    <section class="panel">
      <div class="panel-head">
        <h2 class="panel-title">Connected Inputs &amp; Plugin Surface</h2>
        <span class="panel-badge" id="conn-summary"></span>
      </div>
      <div class="inputs-strip" id="inputs-strip"></div>
    </section>

    <section class="stage-grid">
      <div class="col-stack" id="left-col"></div>
      <div class="panel constellation-wrap">
        <div class="panel-head" style="width:100%">
          <h2 class="panel-title">SkillTree Constellation · 8 Clusters · 48 Documented Units</h2>
          <span class="panel-badge">Click any node to inspect .md playbook</span>
        </div>
        <svg id="tree-svg" viewBox="0 0 560 520" role="img" aria-label="Periastra SkillTree radial graph"></svg>
        <div class="constellation-hint" id="svg-hover">Hover or click a cluster hub or leaf agent to inspect its documented workflow.</div>
      </div>
      <div class="col-stack" id="right-col"></div>
    </section>

    <section class="bottom-grid">
      <div class="panel">
        <div class="panel-head">
          <h2 class="panel-title">01 · Scoreboard (Live Local State)</h2>
          <span class="panel-badge">Florence CET · Student Permit Guard Active</span>
        </div>
        <div class="score-grid" id="score-grid"></div>
        <div class="cap-bar"><div class="cap-fill" id="cap-fill" style="width:0%"></div></div>
      </div>

      <div class="panel">
        <div class="panel-head">
          <h2 class="panel-title">02 · Needs Your Yes (Human Sign-Off Queue)</h2>
          <span class="panel-badge" id="queue-badge"></span>
        </div>
        <div class="queue-list" id="queue-list"></div>
      </div>

      <div class="panel">
        <div class="panel-head">
          <h2 class="panel-title">03 · Agent Activity Log</h2>
          <span class="panel-badge">ops/agent_log_*.jsonl</span>
        </div>
        <div class="log-list" id="log-list"></div>
      </div>

      <div class="panel">
        <div class="panel-head">
          <h2 class="panel-title">04 · Documented Workflows (ops/skilltree/)</h2>
          <span class="panel-badge" id="wf-count"></span>
        </div>
        <div class="wf-controls">
          <input class="wf-search" id="wf-search" type="search" placeholder="Filter 48 .md playbooks (e.g. rlvr, openfoam, visa, pricing)...">
        </div>
        <div class="wf-grid" id="wf-grid"></div>
      </div>
    </section>
  </div>

  <div class="modal-backdrop" id="modal-bg" role="dialog" aria-modal="true">
    <div class="modal">
      <div class="modal-head">
        <h2 id="modal-title">Workflow</h2>
        <button class="btn-sm" id="modal-close" type="button">Close (Esc)</button>
      </div>
      <div class="modal-body" id="modal-body"></div>
      <div class="modal-foot">
        <span id="modal-meta"></span>
        <div class="queue-actions" id="modal-actions"></div>
      </div>
    </div>
  </div>

  <script>
    let STATE = {safe_json};
    const IS_LIVE_API = location.protocol === 'http:' || location.protocol === 'https:';
    const $ = id => document.getElementById(id);
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));

    function setToast(msg) {{ $('toast').textContent = msg; }}

    async function apiPost(endpoint, payload) {{
      if (!IS_LIVE_API) {{
        setToast('Static preview mode — run .\\\\tools\\\\launch_dashboard.ps1 for live buttons.');
        return null;
      }}
      setToast('Running ' + endpoint + '...');
      const res = await fetch(endpoint, {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify(payload || {{}})
      }});
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || ('HTTP ' + res.status));
      if (data.state) {{
        STATE = data.state;
        renderAll();
      }}
      return data;
    }}

    function openModal(title, bodyText, meta = '', actions = []) {{
      $('modal-title').textContent = title;
      $('modal-body').textContent = bodyText;
      $('modal-meta').textContent = meta;
      const box = $('modal-actions');
      box.innerHTML = '';
      for (const act of actions) {{
        const b = document.createElement('button');
        b.type = 'button';
        b.className = act.cls || 'btn-sm';
        b.textContent = act.label;
        b.onclick = act.onClick;
        box.appendChild(b);
      }}
      $('modal-bg').classList.add('open');
    }}

    function openFormModal(title, fieldsHtml, submitLabel, onSubmit) {{
      $('modal-title').textContent = title;
      $('modal-body').innerHTML = `<form id="dyn-form" class="form-grid">${{fieldsHtml}}</form>`;
      $('modal-meta').textContent = IS_LIVE_API ? 'Executes directly on local Periastra OS server' : 'Launch via .\\\\tools\\\\launch_dashboard.ps1 to enable live writes';
      const box = $('modal-actions');
      box.innerHTML = '';
      const sub = document.createElement('button');
      sub.type = 'button';
      sub.className = 'btn btn-primary';
      sub.textContent = submitLabel;
      sub.onclick = async () => {{
        const form = $('dyn-form');
        const fd = new FormData(form);
        const obj = Object.fromEntries(fd.entries());
        try {{
          await onSubmit(obj);
          $('modal-bg').classList.remove('open');
        }} catch (err) {{
          setToast('Error: ' + err.message);
        }}
      }};
      box.appendChild(sub);
      $('modal-bg').classList.add('open');
    }}

    $('modal-close').onclick = () => $('modal-bg').classList.remove('open');
    $('modal-bg').onclick = e => {{ if (e.target === $('modal-bg')) $('modal-bg').classList.remove('open'); }};
    document.addEventListener('keydown', e => {{ if (e.key === 'Escape') $('modal-bg').classList.remove('open'); }});

    $('btn-morning').onclick = async () => {{
      try {{
        const r = await apiPost('/api/morning', {{}});
        if (r) setToast('Morning Page complete: CV exported, brand queue & hours refreshed.');
      }} catch (e) {{ setToast('Morning run failed: ' + e.message); }}
    }};
    $('btn-refresh').onclick = async () => {{
      if (!IS_LIVE_API) {{ location.reload(); return; }}
      const res = await fetch('/api/state');
      STATE = await res.json();
      renderAll();
      setToast('Refreshed live state.');
    }};
    $('btn-add-opp').onclick = () => {{
      openFormModal(
        'Score New Opportunity & Draft Peer Note',
        `
          <label>Source<input name="source" value="Kolabtree" required></label>
          <label>Organisation<input name="org" placeholder="e.g. ThermCore GmbH"></label>
          <label class="wide">Title<input name="title" placeholder="e.g. OpenFOAM CHT cold-plate verification" required></label>
          <label class="wide">URL<input name="url" placeholder="https://..."></label>
          <label class="wide">Technical Summary<textarea name="summary" rows="4" placeholder="Paste the client's physics/engineering requirement..." required></textarea></label>
        `,
        'Score & Draft Note',
        async obj => {{
          const r = await apiPost('/api/opportunity', obj);
          if (r) setToast(`Scored ${{r.result.fit_score}}/100 and drafted peer note.`);
        }}
      );
    }};
    $('btn-log-hours').onclick = () => {{
      openFormModal(
        'Log Consulting Hours (Florence 20h/wk Guard)',
        `
          <label>Hours<input name="hours" type="number" step="0.5" min="0.5" value="2.0" required></label>
          <label>Client / Platform<input name="client" placeholder="e.g. OpenTrain AI" required></label>
          <label class="wide">Work Note<input name="note" placeholder="e.g. RLVR PDE verifier audit"></label>
        `,
        'Log Hours',
        async obj => {{
          const r = await apiPost('/api/hours', obj);
          if (r) setToast(`Logged hours. Week total: ${{r.result.this_week_hours}}h / ${{r.result.weekly_cap_hours}}h.`);
        }}
      );
    }};

    function makeDeptCard(cluster) {{
      const el = document.createElement('div');
      el.className = 'dept-card';
      el.innerHTML = `
        <div class="dept-head">
          <span class="dept-name"><span class="dept-swatch" style="background:${{esc(cluster.color)}}"></span>${{esc(cluster.code)}} · ${{esc(cluster.name)}}</span>
          <span class="dept-count">${{cluster.active_count}}/${{cluster.agent_count}} active</span>
        </div>
        <div class="agent-list"></div>
      `;
      const list = el.querySelector('.agent-list');
      for (const a of cluster.agents) {{
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'agent-btn';
        btn.innerHTML = `<span>${{esc(a.title)}}</span><span class="status-tag st-${{esc(a.status)}}">${{esc(a.status)}}</span>`;
        btn.onclick = () => openModal(a.file, a.content, `Node: ${{a.runs_on || 'Laptop A'}} · Wave ${{a.wave}} · Trigger: ${{a.trigger}} · Sign-off: ${{a.approval_required ? 'Required' : 'Auto-log'}}`);
        list.appendChild(btn);
      }}
      return el;
    }}

    function makeKbCard() {{
      const el = document.createElement('div');
      el.className = 'dept-card';
      el.innerHTML = `
        <div class="dept-head">
          <span class="dept-name"><span class="dept-swatch" style="background:#e2e8f0"></span>KB · KNOWLEDGE (READ BY ALL)</span>
          <span class="dept-count">${{STATE.knowledge.length}} docs</span>
        </div>
        <div class="agent-list"></div>
      `;
      const list = el.querySelector('.agent-list');
      for (const k of STATE.knowledge) {{
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'agent-btn';
        btn.innerHTML = `<span>${{esc(k.title)}}</span><span class="status-tag st-active">shared</span>`;
        btn.onclick = () => openModal(k.file, k.content, 'Shared Physics & Brand Brain · Read by all 42 agents');
        list.appendChild(btn);
      }}
      return el;
    }}

    function drawConstellation() {{
      const svg = $('tree-svg');
      svg.innerHTML = '';
      const ns = 'http://www.w3.org/2000/svg';
      const mk = (tag, attrs = {{}}) => {{
        const el = document.createElementNS(ns, tag);
        for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
        return el;
      }};
      const cx = 280, cy = 260, rHub = 112, rLeaf = 205;

      for (const r of [64, 112, 168, 215]) {{
        svg.appendChild(mk('circle', {{ cx, cy, r, fill: 'none', stroke: 'rgba(255,255,255,0.045)', 'stroke-dasharray': r === 112 ? 'none' : '3 5' }}));
      }}

      svg.appendChild(mk('circle', {{ cx, cy, r: 34, fill: 'rgba(96,165,250,0.12)', stroke: 'rgba(226,232,240,0.45)', 'stroke-width': 1.5 }}));
      const coreTxt = mk('text', {{ x: cx, y: cy - 3, 'text-anchor': 'middle', fill: '#eef2ff', 'font-size': 11, 'font-family': 'monospace', 'font-weight': 'bold' }});
      coreTxt.textContent = 'PERIASTRA';
      svg.appendChild(coreTxt);
      const coreSub = mk('text', {{ x: cx, y: cy + 12, 'text-anchor': 'middle', fill: '#9aa6c4', 'font-size': 9, 'font-family': 'monospace' }});
      coreSub.textContent = 'KB · 48 UNITS';
      svg.appendChild(coreSub);

      const allHubs = [
        ...STATE.clusters.map(c => ({{ code: c.code, name: c.short, color: c.color, items: c.agents }})),
        {{ code: 'KB', name: 'Knowledge', color: '#e2e8f0', items: STATE.knowledge }}
      ];

      allHubs.forEach((hub, i) => {{
        const angle = -Math.PI / 2 + (i * 2 * Math.PI) / allHubs.length;
        const hx = cx + rHub * Math.cos(angle);
        const hy = cy + rHub * Math.sin(angle);

        svg.appendChild(mk('line', {{ x1: cx, y1: cy, x2: hx, y2: hy, stroke: hub.color, 'stroke-opacity': 0.28, 'stroke-width': 1.2 }}));

        const spread = 0.52;
        hub.items.forEach((item, j) => {{
          const frac = hub.items.length > 1 ? (j / (hub.items.length - 1)) - 0.5 : 0;
          const la = angle + frac * spread;
          const lr = rLeaf + (j % 2 === 0 ? 12 : -8);
          const lx = cx + lr * Math.cos(la);
          const ly = cy + lr * Math.sin(la);

          svg.appendChild(mk('line', {{ x1: hx, y1: hy, x2: lx, y2: ly, stroke: hub.color, 'stroke-opacity': item.status === 'active' ? 0.45 : 0.18, 'stroke-width': 1 }}));

          const lg = mk('g', {{ class: 'svg-node' }});
          lg.appendChild(mk('circle', {{
            cx: lx, cy: ly, r: item.status === 'active' ? 5.2 : 3.8,
            fill: item.status === 'active' ? hub.color : '#1b2234',
            stroke: hub.color, 'stroke-width': 1.3
          }}));
          lg.addEventListener('mouseenter', () => {{ $('svg-hover').textContent = `${{item.file}} — ${{item.title}} [${{item.runs_on || 'Shared'}} · ${{item.status}}]`; }});
          lg.addEventListener('click', () => openModal(item.file, item.content, `Node: ${{item.runs_on || 'Shared KB'}} · Cluster: ${{item.cluster}} · Status: ${{item.status}} · Trigger: ${{item.trigger}}`));
          svg.appendChild(lg);
        }});

        const hg = mk('g', {{ class: 'svg-node' }});
        hg.appendChild(mk('circle', {{ cx: hx, cy: hy, r: 17, fill: '#0c101b', stroke: hub.color, 'stroke-width': 2 }}));
        const ht = mk('text', {{ x: hx, y: hy + 3.5, 'text-anchor': 'middle', fill: '#eef2ff', 'font-size': 10, 'font-family': 'monospace', 'font-weight': 'bold' }});
        ht.textContent = hub.code;
        hg.appendChild(ht);
        hg.addEventListener('mouseenter', () => {{ $('svg-hover').textContent = `${{hub.code}} · ${{hub.name}} (${{hub.items.length}} documented units)`; }});
        hg.addEventListener('click', () => {{
          const summary = hub.items.map(x => `- ${{x.file}} [${{x.status}}]: ${{x.title}}`).join('\\n');
          openModal(`${{hub.code}} · ${{hub.name}}`, summary, `${{hub.items.length}} documented workflows in this cluster`);
        }});
        svg.appendChild(hg);
      }});
    }}

    function renderWorkflows(q = '') {{
      const term = q.trim().toLowerCase();
      const items = STATE.workflows.filter(w => !term || w.file.toLowerCase().includes(term) || w.title.toLowerCase().includes(term) || w.content.toLowerCase().includes(term));
      $('wf-count').textContent = `${{items.length}} / ${{STATE.workflows.length}} .md files`;
      $('wf-grid').innerHTML = '';
      for (const w of items) {{
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'wf-chip';
        b.textContent = w.file;
        b.onclick = () => openModal(w.file, w.content, `Node: ${{w.runs_on || 'Shared KB'}} · Status: ${{w.status}} · Trigger: ${{w.trigger}}`);
        $('wf-grid').appendChild(b);
      }}
    }}

    async function decide(item, decision) {{
      try {{
        const r = await apiPost('/api/decision', {{ table: item.table, id: item.id, decision }});
        if (r) {{
          $('modal-bg').classList.remove('open');
          setToast(`Marked ${{item.kind}} #${{item.id}} as ${{decision}}.`);
        }}
      }} catch (e) {{ setToast('Action failed: ' + e.message); }}
    }}

    function renderAll() {{
      const sb = STATE.scoreboard;
      $('subtitle').textContent = `${{STATE.owner}} · ${{STATE.location}} · Updated ${{STATE.generated_at}}`;
      $('meta-pills').innerHTML = [
        `<span class="pill">Mode <strong>${{IS_LIVE_API ? 'Live Server' : 'Static Snapshot'}}</strong></span>`,
        `<span class="pill">Active Agents <strong>${{sb.active_agents}} / ${{sb.total_agents}}</strong></span>`,
        `<span class="pill">Needs Your Yes <strong>${{sb.pending_signoffs}}</strong></span>`,
        `<span class="pill">Weekly Hours <strong>${{sb.hours_week}} / ${{sb.hours_week_cap}}h</strong></span>`
      ].join('');

      const liveConn = STATE.connections.filter(c => c.status === 'connected').length;
      $('conn-summary').textContent = `${{liveConn}} live · ${{STATE.connections.length - liveConn}} plugins / nodes ready`;
      $('inputs-strip').innerHTML = STATE.connections.map(c => `
        <div class="conn-chip" title="${{esc(c.detail)}}">
          <span class="conn-dot ${{esc(c.status)}}"></span>
          <span>${{esc(c.name)}}</span>
          <span class="conn-tag">${{c.status === 'connected' ? 'live' : 'ready'}}</span>
        </div>
      `).join('');

      $('left-col').innerHTML = '';
      $('right-col').innerHTML = '';
      const leftIds = ['01-signal-radar', '02-peer-outreach', '05-delivery-ops', '07-back-office-compliance'];
      const rightIds = ['03-scoping-deals', '04-technical-authority', '06-proof-engine'];
      for (const id of leftIds) {{ const c = STATE.clusters.find(x => x.id === id); if (c) $('left-col').appendChild(makeDeptCard(c)); }}
      for (const id of rightIds) {{ const c = STATE.clusters.find(x => x.id === id); if (c) $('right-col').appendChild(makeDeptCard(c)); }}
      $('right-col').appendChild(makeKbCard());

      drawConstellation();

      const kpis = [
        ['Active Agents', `${{sb.active_agents}} / ${{sb.total_agents}}`, 'Wave 1 online'],
        ['Needs Your Yes', `${{sb.pending_signoffs}}`, 'awaiting sign-off'],
        ['Posts Queued', `${{sb.posts_queued}}`, `${{sb.posts_approved}} approved`],
        ['Opportunities', `${{sb.opportunities_scored}}`, `${{sb.active_leads}} active leads`],
        ['Weekly Hours', `${{sb.hours_week}}h`, `of ${{sb.hours_week_cap}}h permit cap`],
        ['Agent Runs', `${{sb.agent_runs}}`, 'per-node JSONL logs']
      ];
      $('score-grid').innerHTML = kpis.map(([l, v, s]) => `
        <div class="kpi"><span class="kpi-lbl">${{esc(l)}}</span><div class="kpi-val">${{esc(v)}}</div><div class="kpi-sub">${{esc(s)}}</div></div>
      `).join('');
      $('cap-fill').style.width = `${{Math.min(100, sb.hours_week_pct)}}%`;

      $('queue-badge').textContent = `${{STATE.pending_approvals.length}} waiting`;
      $('queue-list').innerHTML = '';
      if (!STATE.pending_approvals.length) {{
        $('queue-list').innerHTML = '<div class="kpi-sub" style="padding:10px">Queue clear. No drafts waiting for approval.</div>';
      }} else {{
        STATE.pending_approvals.forEach(item => {{
          const row = document.createElement('div');
          row.className = 'queue-item';
          row.innerHTML = `<div><strong>${{esc(item.kind)}}: ${{esc(item.title)}}</strong><span>${{esc(item.meta)}}</span></div>`;
          const acts = document.createElement('div');
          acts.className = 'queue-actions';

          const rev = document.createElement('button');
          rev.type = 'button';
          rev.className = 'btn-sm';
          rev.textContent = 'Review';
          rev.onclick = () => openModal(
            `${{item.kind}} — ${{item.title}}`,
            item.preview || '(No file preview)',
            item.meta,
            IS_LIVE_API ? [
              {{ label: 'Approve', cls: 'btn btn-primary', onClick: () => decide(item, 'approved') }},
              {{ label: 'Skip', cls: 'btn btn-danger', onClick: () => decide(item, 'rejected') }}
            ] : [
              {{ label: 'Copy approve cmd', cls: 'btn-sm', onClick: () => navigator.clipboard?.writeText(item.cmd_approve) }}
            ]
          );
          acts.appendChild(rev);

          if (IS_LIVE_API) {{
            const ok = document.createElement('button');
            ok.type = 'button';
            ok.className = 'btn-sm btn-primary';
            ok.textContent = 'Approve';
            ok.onclick = () => decide(item, 'approved');
            acts.appendChild(ok);
          }}

          row.appendChild(acts);
          $('queue-list').appendChild(row);
        }});
      }}

      $('log-list').innerHTML = STATE.agent_log.map(l => `
        <div class="log-row">
          <span class="log-ts">${{esc((l.timestamp || '').slice(11, 19))}}</span>
          <span class="log-agent">${{esc(l.agent_id)}}${{l.node ? ' · ' + esc(l.node.replace('laptop_', '')) : ''}}</span>
          <span class="log-msg">${{esc(l.summary)}}</span>
          <span class="status-tag st-${{esc(l.status)}}">${{esc((l.status || '').replace(/_/g, ' '))}}</span>
        </div>
      `).join('');

      renderWorkflows($('wf-search').value);
    }}

    $('wf-search').addEventListener('input', e => renderWorkflows(e.target.value));
    renderAll();
    setToast(IS_LIVE_API ? 'Connected to live local Periastra SkillTree OS server.' : 'Viewing static snapshot. Run .\\\\tools\\\\launch_dashboard.ps1 for interactive buttons.');
  </script>
</body>
</html>
"""
