"""Graphical 'How Does It Work?' inline SVG visual explainers for Periastra flagship products.

Every SVG uses explicit viewBox="0 0 260 120" coordinates with generously padded labels
so text NEVER clips or overlaps at any viewport width (320px to 2560px).
"""

from __future__ import annotations


def _card(step: str, tag: str, svg_inner: str, title: str, desc: str, eq: str) -> str:
    return f"""
      <article class="hiw-card">
        <div class="hiw-step-row">
          <span class="hiw-step-pill">{step}</span>
          <span class="hiw-step-tag">{tag}</span>
        </div>
        <div class="hiw-svg-wrap" aria-hidden="true">
          <svg viewBox="0 0 260 120" width="260" height="120" xmlns="http://www.w3.org/2000/svg" role="presentation">
            <rect width="260" height="120" fill="#070605"/>
            <g stroke="rgba(212,155,84,0.08)" stroke-width="1">
              <line x1="0" y1="30" x2="260" y2="30"/><line x1="0" y1="60" x2="260" y2="60"/><line x1="0" y1="90" x2="260" y2="90"/>
              <line x1="65" y1="0" x2="65" y2="120"/><line x1="130" y1="0" x2="130" y2="120"/><line x1="195" y1="0" x2="195" y2="120"/>
            </g>
            {svg_inner}
          </svg>
        </div>
        <h3>{title}</h3>
        <p>{desc}</p>
        <div class="hiw-eq">{eq}</div>
      </article>"""


def render_how_it_works(product_id: str) -> str:
    """Return a complete graphical 'How Does It Work?' section for the given flagship product."""
    if product_id == "coolops":
        heading = "How Does Periastra CoolOps Work?"
        tag = "Visual Architecture · Solving the PUE Paradox in 4 Steps"
        intro = (
            "Raising liquid-cooling supply temperature cuts chiller power (lower PUE) while exponentially "
            "increasing silicon leakage and HBM4 refresh throttling. CoolOps solves the full coupled physics "
            "and 180-second fault transient every control interval before dispatching a signed setpoint."
        )
        cards = [
            _card(
                "Step 01",
                "The PUE Paradox",
                """
                <line x1="26" y1="98" x2="244" y2="98" stroke="#5b5044" stroke-width="1.2"/>
                <line x1="26" y1="18" x2="26" y2="98" stroke="#5b5044" stroke-width="1.2"/>
                <path d="M 32 32 Q 110 76 238 88" fill="none" stroke="#8ab4d8" stroke-width="1.7" stroke-dasharray="4 3"/>
                <path d="M 32 88 Q 160 84 238 22" fill="none" stroke="#f87171" stroke-width="1.7" stroke-dasharray="4 3"/>
                <path d="M 32 42 Q 126 98 238 28" fill="none" stroke="#f4be57" stroke-width="2.6"/>
                <circle cx="132" cy="74" r="5" fill="#6ee7b7" stroke="#070605" stroke-width="1.5"/>
                <text x="132" y="61" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="9" font-weight="700">T_sup* OPT</text>
                <text x="58" y="25" fill="#8ab4d8" font-family="monospace" font-size="8">Chiller kW ↓</text>
                <text x="172" y="25" fill="#f87171" font-family="monospace" font-size="8">Leakage ↑</text>
                <text x="135" y="112" text-anchor="middle" fill="#9c8f7f" font-family="monospace" font-size="8.5">Supply Temp T_sup (16 → 40 °C)</text>
                """,
                "1. Exposes the PUE Paradox",
                "Chiller watts fall as coolant warms, but CMOS static leakage and JEDEC HBM4 refresh power spike exponentially — creating a sharp U-shaped cost minimum in $/Effective-PFLOP-hr.",
                "min $/PFLOP-hr = Grid(T_amb, TOU) / MFU(T_hbm)",
            ),
            _card(
                "Step 02",
                "2×2 Newton Core",
                """
                <rect x="14" y="26" width="62" height="28" rx="4" fill="#16120d" stroke="#d49b54" stroke-width="1.3"/>
                <text x="45" y="43" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8.5">Silicon T_j</text>
                <rect x="14" y="68" width="62" height="28" rx="4" fill="#16120d" stroke="#d49b54" stroke-width="1.3"/>
                <text x="45" y="85" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8.5">HBM4 T_m</text>
                <rect x="102" y="34" width="66" height="54" rx="5" fill="#1b150e" stroke="#f4be57" stroke-width="1.8"/>
                <text x="135" y="55" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="9.5" font-weight="700">2×2</text>
                <text x="135" y="69" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8.5">Newton</text>
                <text x="135" y="81" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="7.5">5 iters</text>
                <rect x="192" y="38" width="56" height="46" rx="4" fill="#0d1a16" stroke="#6ee7b7" stroke-width="1.5"/>
                <text x="220" y="57" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8.5" font-weight="700">1st Law</text>
                <text x="220" y="71" text-anchor="middle" fill="#d7efe5" font-family="monospace" font-size="8">4.1e-16</text>
                <path d="M 76 40 L 101 52 M 76 82 L 101 70 M 168 61 L 191 61" stroke="#f4be57" stroke-width="1.6" class="hiw-flow-anim"/>
                """,
                "2. Exact Coupled Physics Solve",
                "Damped 2×2 Newton–Raphson closes Gnielinski cold-plate convection, microchannel fouling, exponential CMOS leakage, and 2^(ΔT/10) HBM4 refresh to machine precision.",
                "Q_in(T_j, T_hbm) == m_dot·c_p·ΔT  (err ≤ 4.07e-16)",
            ),
            _card(
                "Step 03",
                "180s N+1 Survival",
                """
                <line x1="24" y1="96" x2="244" y2="96" stroke="#5b5044" stroke-width="1.2"/>
                <line x1="24" y1="42" x2="244" y2="42" stroke="#f87171" stroke-width="1.3" stroke-dasharray="5 3"/>
                <text x="242" y="36" text-anchor="end" fill="#f87171" font-family="monospace" font-size="8.5" font-weight="700">85 °C HBM4 WALL</text>
                <path d="M 28 74 C 72 64, 118 34, 240 20" fill="none" stroke="#f87171" stroke-width="2" stroke-dasharray="4 3"/>
                <path d="M 28 84 C 82 76, 148 56, 240 50" fill="none" stroke="#6ee7b7" stroke-width="2.5"/>
                <circle cx="240" cy="50" r="4" fill="#6ee7b7"/>
                <text x="136" y="74" fill="#6ee7b7" font-family="monospace" font-size="8.5" font-weight="700">CoolOps SAFE</text>
                <text x="134" y="111" text-anchor="middle" fill="#9c8f7f" font-family="monospace" font-size="8.5">1-of-3 CDU Pump Trip (t = 0 → 180 s)</text>
                """,
                "3. Simulated 180s Fault Gate",
                "Before approving any candidate setpoint in simulation, an RK2 transient ODE evaluates an instantaneous 1-of-3 CDU pump trip. Stage 2 (CO-12) upgrades this to no-recovery failure modes with ≥3 °C margin.",
                "0 / 43,512 hottest-wk overheat hrs (259 sim facilities)",
            ),
            _card(
                "Step 04",
                "TES + SHA-256 BMS",
                """
                <rect x="16" y="24" width="68" height="32" rx="4" fill="#16120d" stroke="#8ab4d8" stroke-width="1.3"/>
                <text x="50" y="38" text-anchor="middle" fill="#8ab4d8" font-family="monospace" font-size="8">Off-Peak TOU</text>
                <text x="50" y="50" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8">Charge TES</text>
                <rect x="16" y="66" width="68" height="32" rx="4" fill="#16120d" stroke="#f4be57" stroke-width="1.3"/>
                <text x="50" y="80" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8">Peak Grid</text>
                <text x="50" y="92" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8">Discharge</text>
                <path d="M 85 40 L 122 58 M 85 82 L 122 64" stroke="#f4be57" stroke-width="1.8" class="hiw-flow-anim"/>
                <rect x="124" y="32" width="122" height="58" rx="6" fill="#0d1a16" stroke="#6ee7b7" stroke-width="1.7"/>
                <text x="185" y="52" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="9" font-weight="700">BMS SETPOINT</text>
                <text x="185" y="66" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8">(T_sup*, Flow*, TES)</text>
                <text x="185" y="80" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8">SHA-256 SIGNED</text>
                """,
                "4. Read-Only Advisory First & SIL OT Stack",
                "Defaults strictly to READ_ONLY_ADVISORY (facility BMS/PLC stays authoritative; physical_facility_validated: false) over binary Modbus-TCP, TLS Redfish, SQLite WAL hash-chained provenance logs, and HMAC RBAC.",
                "READ_ONLY_ADVISORY · Stage 1 active · 7-stage validation path",
            ),
        ]

    elif product_id == "pnn":
        heading = "How Does Periastra PNN Work?"
        tag = "Visual Architecture · Exact Conservation + Conformal Certification in 4 Steps"
        intro = (
            "Vanilla PINNs penalize physics only in the loss function, allowing 15–21% conservation drift and "
            "silent catastrophic errors out-of-distribution. Periastra PNN enforces exact conservation in the "
            "forward pass and wraps every prediction in a distribution-free conformal error certificate."
        )
        cards = [
            _card(
                "Step 01",
                "Buckingham-Π Lift",
                """
                <rect x="14" y="34" width="60" height="52" rx="4" fill="#16120d" stroke="#d49b54" stroke-width="1.3"/>
                <text x="44" y="55" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8.5">CAD μ</text>
                <text x="44" y="70" text-anchor="middle" fill="#9c8f7f" font-family="monospace" font-size="7.5">P, k, B, I₀</text>
                <path d="M 75 60 L 106 60" stroke="#f4be57" stroke-width="1.8" class="hiw-flow-anim"/>
                <rect x="108" y="24" width="64" height="72" rx="5" fill="#1b150e" stroke="#f4be57" stroke-width="1.6"/>
                <text x="140" y="46" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="9" font-weight="700">Π-Lift</text>
                <text x="140" y="61" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.8">Pe, Stekly</text>
                <text x="140" y="74" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.8">I/I_c(B,T)</text>
                <text x="140" y="87" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="7.2">Fourier NN</text>
                <path d="M 173 60 L 198 60" stroke="#f4be57" stroke-width="1.8" class="hiw-flow-anim"/>
                <rect x="200" y="38" width="48" height="44" rx="4" fill="#16120d" stroke="#8ab4d8" stroke-width="1.3"/>
                <text x="224" y="57" text-anchor="middle" fill="#8ab4d8" font-family="monospace" font-size="9">u_raw</text>
                <text x="224" y="71" text-anchor="middle" fill="#9c8f7f" font-family="monospace" font-size="7.5">0.2 ms</text>
                """,
                "1. Dimensionless Lift & Proposal",
                "Validates physical bounds first (rejecting NaN/Inf inputs), lifts CAD parameters into dimensionless Buckingham-Π groups, and generates a sub-millisecond Fourier-ResPNN field proposal.",
                "phi(μ) = [μ_norm, Pe, Stekly, I/I_c] (< 0.25 ms)",
            ),
            _card(
                "Step 02",
                "Hard Projection Π_FVM",
                """
                <line x1="22" y1="88" x2="238" y2="52" stroke="#6ee7b7" stroke-width="2.4"/>
                <text x="192" y="45" fill="#6ee7b7" font-family="monospace" font-size="8.5" font-weight="700">A u = b Plane</text>
                <circle cx="112" cy="24" r="5" fill="#f87171"/>
                <text x="130" y="27" fill="#f87171" font-family="monospace" font-size="8.5">u_raw (leaks 21%)</text>
                <line x1="112" y1="29" x2="120" y2="71" stroke="#f4be57" stroke-width="2" class="hiw-flow-anim"/>
                <rect x="119" y="63" width="7" height="7" fill="none" stroke="#f4be57" stroke-width="1.1"/>
                <circle cx="120" cy="72" r="5.5" fill="#6ee7b7" stroke="#070605" stroke-width="1.5"/>
                <text x="136" y="96" fill="#f4be57" font-family="monospace" font-size="8.5" font-weight="700">u* = Π_FVM(u_raw)</text>
                <text x="136" y="109" fill="#9c8f7f" font-family="monospace" font-size="8">1st-Law Err ≤ 7.6e-15</text>
                """,
                "2. Orthogonal Conservation Projection",
                "Projects the neural output orthogonally onto the exact First-Law conservation hyperplane A u = b in float64 — preserving exact gradients while reducing energy balance error to 10⁻¹⁵.",
                "u* = u_raw − Aᵀ(AAᵀ)⁻¹(Au_raw − b)",
            ),
            _card(
                "Step 03",
                "Conformal Safety Ball",
                """
                <line x1="186" y1="16" x2="186" y2="104" stroke="#f87171" stroke-width="2" stroke-dasharray="5 3"/>
                <text x="192" y="28" fill="#f87171" font-family="monospace" font-size="8.5" font-weight="700">T_wall</text>
                <text x="192" y="40" fill="#f87171" font-family="monospace" font-size="7.5">Burnout</text>
                <circle cx="76" cy="50" r="32" fill="rgba(110,231,183,0.14)" stroke="#6ee7b7" stroke-width="1.6"/>
                <circle cx="76" cy="50" r="3.2" fill="#6ee7b7"/>
                <text x="76" y="38" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="7.2" font-weight="700">ID ±Δ_cert</text>
                <text x="76" y="68" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="7.2">FAST PASS</text>
                <circle cx="164" cy="82" r="24" fill="rgba(244,190,87,0.15)" stroke="#f4be57" stroke-width="1.6" stroke-dasharray="3 2"/>
                <circle cx="164" cy="82" r="3.2" fill="#f4be57"/>
                <text x="132" y="102" text-anchor="end" fill="#f4be57" font-family="monospace" font-size="7.8">Touches Wall → FVM</text>
                """,
                "3. PDE Oracle & Conformal Gate",
                "Evaluates the discrete PDE stencil defect in <0.5 ms and multiplies by calibrated split-conformal quantile q̂(1−α). If the error ball touches the thermal safety wall, fast path is blocked.",
                "Δ_cert = q̂(1−α)·max(r_PDE, r_floor) · 96.3% cov",
            ),
            _card(
                "Step 04",
                "Zero-Miss + Active ML",
                """
                <rect x="16" y="20" width="96" height="32" rx="4" fill="#0d1a16" stroke="#6ee7b7" stroke-width="1.5"/>
                <text x="64" y="34" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8.2" font-weight="700">05A · Fast Path</text>
                <text x="64" y="46" text-anchor="middle" fill="#d7efe5" font-family="monospace" font-size="7.5">SHA-256 Certified</text>
                <rect x="16" y="66" width="96" height="32" rx="4" fill="#21180e" stroke="#f4be57" stroke-width="1.5"/>
                <text x="64" y="80" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8.2" font-weight="700">05B · Exact FVM</text>
                <text x="64" y="92" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.5">0.00 K Err Fallback</text>
                <path d="M 113 82 C 154 82, 148 38, 174 38" fill="none" stroke="#f4be57" stroke-width="1.7" class="hiw-flow-anim"/>
                <rect x="176" y="22" width="72" height="76" rx="5" fill="#16120d" stroke="#d49b54" stroke-width="1.4"/>
                <text x="212" y="42" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8.2" font-weight="700">Active ML</text>
                <text x="212" y="57" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.8">W1: 100%</text>
                <text x="212" y="70" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="7.8">W2: 37.5%</text>
                <text x="212" y="83" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8" font-weight="700">W3: 6.2%</text>
                """,
                "4. Exact Fallback & Self-Healing Loop",
                "Out-of-distribution designs auto-route to the exact FVM/ODE solver (0 / 200 unsafe false clearances), then feed back via ridge-replay to cut future OOD fallback from 100% to 6.2%.",
                "0 / 200 unsafe clears (vs 43 / 200 Soft-PINN)",
            ),
        ]

    elif product_id == "rlvr":
        heading = "How Does Periastra RLVR Work?"
        tag = "Visual Architecture · Stopping GRPO Reward Hacking in 4 Steps"
        intro = (
            "During RLVR / GRPO post-training, LLMs rapidly discover shortcuts, hardcoded lookups, or AST escapes "
            "that fool naive scalar graders 60% of the time. Periastra RLVR enforces physical conservation and "
            "hidden symmetry perturbations before any positive reward is ever emitted."
        )
        cards = [
            _card(
                "Step 01",
                "Zero Memorization",
                """
                <rect x="16" y="24" width="66" height="72" rx="5" fill="#16120d" stroke="#d49b54" stroke-width="1.4"/>
                <text x="49" y="45" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8.5" font-weight="700">Seed + L</text>
                <text x="49" y="61" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.8">9 Physics</text>
                <text x="49" y="74" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.8">Envs (∞)</text>
                <text x="49" y="87" text-anchor="middle" fill="#9c8f7f" font-family="monospace" font-size="7.2">Float64</text>
                <path d="M 83 60 L 116 36 M 83 60 L 116 60 M 83 60 L 116 84" stroke="#f4be57" stroke-width="1.5" class="hiw-flow-anim"/>
                <rect x="118" y="22" width="128" height="22" rx="3" fill="#14110d" stroke="#6ee7b7" stroke-width="1.2"/>
                <text x="182" y="36" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8">3D-HBM4 · EV 4C · LEO</text>
                <rect x="118" y="49" width="128" height="22" rx="3" fill="#14110d" stroke="#d49b54" stroke-width="1.2"/>
                <text x="182" y="63" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8">CHT FVM · MAC Div-Free</text>
                <rect x="118" y="76" width="128" height="22" rx="3" fill="#14110d" stroke="#8ab4d8" stroke-width="1.2"/>
                <text x="182" y="90" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8">Symplectic · Bayes · RG</text>
                """,
                "1. Procedurally Infinite Tasks",
                "Each rollout draws a fresh random physical regime (parameters, dimensions, stiff walls) across 9 industrial & physics domains — making static benchmark memorization impossible.",
                "9 infinite Float64 domains · 450–1,261 verif/s",
            ),
            _card(
                "Step 02",
                "AST + python -I",
                """
                <rect x="16" y="28" width="70" height="64" rx="5" fill="#211210" stroke="#f87171" stroke-width="1.4"/>
                <text x="51" y="49" text-anchor="middle" fill="#f87171" font-family="monospace" font-size="8.2" font-weight="700">LLM Code</text>
                <text x="51" y="64" text-anchor="middle" fill="#d9c6c2" font-family="monospace" font-size="7.5">import os?</text>
                <text x="51" y="77" text-anchor="middle" fill="#d9c6c2" font-family="monospace" font-size="7.5">__subcls__?</text>
                <path d="M 87 60 L 116 60" stroke="#f4be57" stroke-width="1.8" class="hiw-flow-anim"/>
                <polygon points="154,22 190,42 190,78 154,98 118,78 118,42" fill="#18130d" stroke="#f4be57" stroke-width="1.8"/>
                <text x="154" y="57" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8.8" font-weight="700">AST</text>
                <text x="154" y="70" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="7.5">python -I</text>
                <path d="M 191 60 L 214 60" stroke="#6ee7b7" stroke-width="1.8" class="hiw-flow-anim"/>
                <rect x="215" y="40" width="34" height="40" rx="4" fill="#0d1a16" stroke="#6ee7b7" stroke-width="1.4"/>
                <text x="232" y="63" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8" font-weight="700">SAFE</text>
                """,
                "2. Static AST & Subprocess Sandbox",
                "Parses the completion AST to block reflection escapes, file/network I/O, and forbidden imports before executing inside an isolated, memory- and timeout-capped python -I worker.",
                "Zero host code execution · timeout-enforced",
            ),
            _card(
                "Step 03",
                "Physical IPT Traps",
                """
                <rect x="16" y="38" width="60" height="44" rx="4" fill="#16120d" stroke="#d49b54" stroke-width="1.3"/>
                <text x="46" y="57" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="8.2">Nominal</text>
                <text x="46" y="71" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="7.5">Task x₀</text>
                <path d="M 77 50 L 116 30 M 77 60 L 116 60 M 77 70 L 116 90" stroke="#f4be57" stroke-width="1.6" class="hiw-flow-anim"/>
                <rect x="118" y="18" width="128" height="23" rx="4" fill="#1b150e" stroke="#f4be57" stroke-width="1.3"/>
                <text x="182" y="33" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="7.8">IPT 1: +ΔT / SO(2) / Unit</text>
                <rect x="118" y="48" width="128" height="23" rx="4" fill="#1b150e" stroke="#6ee7b7" stroke-width="1.3"/>
                <text x="182" y="63" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="7.8">IPT 2: 1st-Law / Div == 0</text>
                <rect x="118" y="78" width="128" height="23" rx="4" fill="#211210" stroke="#f87171" stroke-width="1.3"/>
                <text x="182" y="93" text-anchor="middle" fill="#f87171" font-family="monospace" font-size="7.8">IPT 3: 1.12× Stiff Wall</text>
                """,
                "3. Conservation & Physical IPT",
                "Re-runs the candidate silently under hidden coordinate rotations, unit rescalings, reverse-time checks, and supercritical walls. Any cheat or conservation breach is immediately zero-gated.",
                "if r_cons < 0.5 or r_ipt < 0.5: reward = 0.0",
            ),
            _card(
                "Step 04",
                "GRPO Advantage Flip",
                """
                <line x1="24" y1="96" x2="242" y2="96" stroke="#5b5044" stroke-width="1.2"/>
                <line x1="24" y1="18" x2="24" y2="96" stroke="#5b5044" stroke-width="1.2"/>
                <path d="M 28 78 C 82 54, 150 28, 238 22" fill="none" stroke="#6ee7b7" stroke-width="2.5"/>
                <path d="M 28 76 C 84 62, 132 82, 238 89" fill="none" stroke="#f87171" stroke-width="2" stroke-dasharray="4 3"/>
                <text x="176" y="34" fill="#6ee7b7" font-family="monospace" font-size="8.2" font-weight="700">RLVR 94.8%</text>
                <text x="170" y="78" fill="#f87171" font-family="monospace" font-size="8">Naive Collapse</text>
                <text x="134" y="111" text-anchor="middle" fill="#9c8f7f" font-family="monospace" font-size="8.5">GRPO Post-Training Steps (0 → 200)</text>
                """,
                "4. Clean GRPO Convergence & Receipt",
                "Because exploits get 0.0000 reward (negative group advantage), GRPO suppresses reward hacking to 0 / 190 bypasses while valid physical solvers earn SHA-256 signed receipts.",
                "0 / 190 cheats bypass (vs 114 / 190 naive)",
            ),
        ]

    else:  # guard / lawbench
        heading = "How Does Periastra Guard Work?"
        tag = "Visual Architecture · Drop-In Conservation Firewall in 4 Steps"
        intro = (
            "Periastra Guard wraps any existing PyTorch, JAX, FNO, or POD neural surrogate without retraining it "
            "from scratch — enforcing double-precision conservation laws, gating out-of-envelope queries, and "
            "issuing verifiable SHA-256 certificates."
        )
        cards = [
            _card(
                "Step 01",
                "Intercept Raw Field",
                """
                <rect x="16" y="28" width="76" height="64" rx="5" fill="#211210" stroke="#f87171" stroke-width="1.4"/>
                <text x="54" y="49" text-anchor="middle" fill="#f87171" font-family="monospace" font-size="8.2" font-weight="700">Raw FNO</text>
                <text x="54" y="64" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.6">22–41% Leak</text>
                <text x="54" y="78" text-anchor="middle" fill="#d9c6c2" font-family="monospace" font-size="7.4">div(u) ≠ 0</text>
                <path d="M 93 60 L 146 60" stroke="#f4be57" stroke-width="2" class="hiw-flow-anim"/>
                <rect x="148" y="24" width="96" height="72" rx="5" fill="#18130d" stroke="#f4be57" stroke-width="1.7"/>
                <text x="196" y="47" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8.6" font-weight="700">Guard Layer</text>
                <text x="196" y="62" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.8">Float64 Cast</text>
                <text x="196" y="76" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="7.5">NaN Fail-Safe</text>
                """,
                "1. Intercepts Unconstrained Surrogates",
                "Sits directly downstream of any neural PDE or CSV field output, disabling fp16/bf16 autocast drift and failing closed immediately on IEEE-754 NaN/Inf or infeasible physical bounds.",
                "Zero retraining · < 0.05 ms PyTorch/stdlib wrap",
            ),
            _card(
                "Step 02",
                "Dykstra & MAC Curl",
                """
                <rect x="14" y="22" width="108" height="34" rx="4" fill="#0d1a16" stroke="#6ee7b7" stroke-width="1.4"/>
                <text x="68" y="37" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8.2" font-weight="700">Dykstra Enthalpy</text>
                <text x="68" y="49" text-anchor="middle" fill="#d7efe5" font-family="monospace" font-size="7.5">A y = b &amp; y ≥ T_min</text>
                <rect x="14" y="64" width="108" height="34" rx="4" fill="#16120d" stroke="#8ab4d8" stroke-width="1.4"/>
                <text x="68" y="79" text-anchor="middle" fill="#8ab4d8" font-family="monospace" font-size="8.2" font-weight="700">2D Staggered Curl</text>
                <text x="68" y="91" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.5">div_h(u,v) == 0</text>
                <path d="M 123 39 L 154 55 M 123 81 L 154 65" stroke="#f4be57" stroke-width="1.7" class="hiw-flow-anim"/>
                <rect x="156" y="34" width="90" height="52" rx="5" fill="#0d1a16" stroke="#f4be57" stroke-width="1.6"/>
                <text x="201" y="54" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8.4" font-weight="700">EXACT LAW</text>
                <text x="201" y="69" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8">2.7×10⁻¹⁷ div</text>
                """,
                "2. Double-Precision Conservation Kernels",
                "Applies Dykstra alternating projections for global Debye/First-Law enthalpy plus positivity bounds, and discrete de Rham MAC curls for exact divergence-free MHD/CFD velocity fields.",
                "1.26×10⁻¹³% leak · −28.5% Cryo OOD RMSE",
            ),
            _card(
                "Step 03",
                "3-Channel OOD Gate",
                """
                <ellipse cx="92" cy="60" rx="56" ry="34" fill="rgba(110,231,183,0.10)" stroke="#6ee7b7" stroke-width="1.6"/>
                <text x="92" y="42" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8" font-weight="700">q₉₀ Conformal</text>
                <circle cx="72" cy="62" r="3" fill="#6ee7b7"/>
                <circle cx="96" cy="56" r="3" fill="#6ee7b7"/>
                <circle cx="110" cy="68" r="3" fill="#6ee7b7"/>
                <circle cx="84" cy="72" r="3" fill="#6ee7b7"/>
                <circle cx="206" cy="36" r="5" fill="#f87171"/>
                <line x1="146" y1="50" x2="200" y2="38" stroke="#f87171" stroke-width="1.5" stroke-dasharray="3 2"/>
                <text x="204" y="56" text-anchor="middle" fill="#f87171" font-family="monospace" font-size="8" font-weight="700">OOD Catch</text>
                <text x="204" y="70" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="7.5">d_M · σ · r_pre</text>
                """,
                "3. Conformal & Mahalanobis Trust Gate",
                "Scores every query across three independent channels — Mahalanobis covariance distance d_M, ensemble spread σ_ens, and projection shift r_pre — catching correlated and in-envelope drift.",
                "97.6% ID Pass · 100% MHD/HBM OOD Escalation",
            ),
            _card(
                "Step 04",
                "Fallback + SHA-256",
                """
                <rect x="16" y="22" width="106" height="34" rx="4" fill="#0d1a16" stroke="#6ee7b7" stroke-width="1.5"/>
                <text x="69" y="37" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8.2" font-weight="700">CERTIFIED</text>
                <text x="69" y="49" text-anchor="middle" fill="#d7efe5" font-family="monospace" font-size="7.5">495× Surrogate</text>
                <rect x="16" y="64" width="106" height="34" rx="4" fill="#21180e" stroke="#f4be57" stroke-width="1.5"/>
                <text x="69" y="79" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8.2" font-weight="700">ESCALATE</text>
                <text x="69" y="91" text-anchor="middle" fill="#f5efe6" font-family="monospace" font-size="7.5">C++17 / OpenFOAM</text>
                <path d="M 123 39 L 154 55 M 123 81 L 154 65" stroke="#f4be57" stroke-width="1.7" class="hiw-flow-anim"/>
                <rect x="156" y="28" width="90" height="64" rx="5" fill="#16120d" stroke="#d49b54" stroke-width="1.5"/>
                <text x="201" y="49" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="8.2" font-weight="700">cert.v1</text>
                <text x="201" y="64" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="8">SHA-256</text>
                <text x="201" y="79" text-anchor="middle" fill="#9c8f7f" font-family="monospace" font-size="7.3">CI Verified</text>
                """,
                "4. Automated Fallback & Verification Certificate",
                "Safe in-envelope calls return up to 495× faster than FVM; excursions auto-escalate to C++/OpenFOAM, and every decision emits a canonical SHA-256 JSON receipt verifiable in CI.",
                "646 FVM Runs Verified · 1-bit tamper caught",
            ),
        ]

    return f"""
      <section class="rlvr-sec" id="how-it-works" aria-labelledby="h-hiw">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-hiw">{heading}</h2>
            <span class="rlvr-sec-tag">{tag}</span>
          </div>
          <p class="rlvr-intro">{intro}</p>
          <div class="hiw-grid">
            {"".join(cards)}
          </div>
        </div>
      </section>"""
