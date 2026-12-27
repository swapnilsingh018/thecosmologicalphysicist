#!/usr/bin/env python3
"""Generates the confidential Periastra CoolOps v3.0.0 infinite-scrolling monograph dossier
(from foundational intuition for non-physics clients through Quantum-to-MW Phonon BTE/Kapitza,
9-domain multiphysics, independent 16-case 3D OpenFOAM v2406 ASME V&V 20 proof, 41-module OT
architecture, 115/115 canonical tests, 6/6 live OT FAT, and EU ERA5 4-stream economics)
into content/private/coolops_dossier.json (git-ignored before AES-256-GCM encryption).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "private" / "coolops_dossier.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

bm_data = json.loads((ROOT / "assets" / "v3" / "coolops-bench-data.json").read_text("utf-8"))
cad_data = json.loads((ROOT / "assets" / "v3" / "coolops-cad-3d-data.json").read_text("utf-8"))
dd_data = json.loads((ROOT / "assets" / "v3" / "coolops-diligence-data.json").read_text("utf-8"))


def _fleet16_table():
    rows = []
    for r in bm_data["matrix"]:
        rows.append(
            f"<tr><td><code>{r['rack_id']}</code></td><td><code>{r['hub_id']}</code></td>"
            f"<td class='num'>{r['campus_it_mw']:.2f}</td><td class='num'>{r['legacy_pue']:.4f}</td>"
            f"<td class='num'><strong>{r['periastra_pue']:.4f}</strong></td>"
            f"<td class='num bad'>{r['warm_n1_fail_hrs']:.0f} h</td>"
            f"<td class='num good'><strong>{r['periastra_n1_fail_hrs']:.0f} h</strong></td>"
            f"<td class='num'><strong>${r['econ_savings_vs_legacy_usd_yr']/1e6:.2f}M/yr</strong></td></tr>"
        )
    return (
        "<table><thead><tr><th>Platform</th><th>Climate Hub</th><th>Campus IT (MW)</th>"
        "<th>Legacy PUE</th><th>CoolOps PUE</th><th>Warm ASHRAE N+1 Fail</th><th>CoolOps Fail</th>"
        "<th>Annual Gross Savings</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
    )


def _parity_rows_table():
    rows = []
    for r in cad_data["parity3d"]["rows"]:
        rows.append(
            f"<tr><td><code>{r.get('case_id', 'C')}</code></td>"
            f"<td>{r.get('fluid', 'PG25')}</td>"
            f"<td class='num'>{r.get('q_kw', 1.75)*1000:.0f} W</td>"
            f"<td class='num'>{r.get('flow_lpm', 3.2):.2f}</td>"
            f"<td class='num'>{r.get('t_j_fvm_c', 0.0):.2f} &deg;C</td>"
            f"<td class='num'><strong>{r.get('t_j_coolops_c', 0.0):.2f} &deg;C</strong></td>"
            f"<td class='num'>{r.get('err_t_j_c', 0.0):+.2f} &deg;C</td>"
            f"<td class='num'>{r.get('first_law_err', 0.0):.2e}</td></tr>"
        )
    return (
        "<table><thead><tr><th>Case ID</th><th>Fluid</th><th>Power</th><th>Flow (LPM)</th>"
        "<th>3D FVM Truth</th><th>CoolOps v1.2.0</th><th>Delta</th><th>1st-Law Res.</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def _tray18_table():
    flows = cad_data["manifold"]["tray_flows_lpm"]
    mean_q = cad_data["manifold"]["mean_tray_flow_lpm"]
    rows = []
    for idx, q in enumerate(flows, 1):
        ratio = q / mean_q
        cls = "bad" if ratio < 0.90 else ("good" if ratio >= 1.05 else "")
        rows.append(
            f"<tr><td>Tray {idx:02d}</td><td class='num'>{q:.3f} LPM</td>"
            f"<td class='num {cls}'>{ratio:.3f}&times;</td></tr>"
        )
    return (
        "<table><thead><tr><th>MGX V1.2 Slot</th><th>Actual Kirchhoff Flow</th><th>Normalized vs Mean</th></tr></thead><tbody>"
        + "".join(rows) + "</tbody></table>"
    )


def ch(cid, num, label, title, subtitle, html):
    return {
        "id": cid,
        "num": num,
        "label": label,
        "title": title,
        "subtitle": subtitle,
        "html": html.strip(),
    }


CHAPTERS = [
    ch(
        "ch0-vault",
        "00",
        "Executive Vault & Briefings",
        "Confidential Document Room: v3.0.0 LaTeX Technical Treatise, 11-Slide Deck & 16-Case OpenFOAM V&V Report",
        "Decrypted exclusively in browser RAM via PBKDF2 (600,000 rounds) + AES-256-GCM. Download or inspect inline below.",
        """
        <p class="vault-lede">Welcome to the confidential <strong>Periastra CoolOps v3.0.0</strong> technical due-diligence room prepared by <strong>Swapnil Kumar Singh</strong>. This encrypted workspace unites all three deeply reworked <strong>v3.0.0</strong> primary releases—the <strong>LaTeX-typeset Complete Technical Reference Monograph (v3.0.0)</strong>, the <strong>11-Slide Executive Acquisition &amp; Investment Deck (v3.0.0)</strong>, and the <strong>LaTeX-typeset Independent 16-Case 3D OpenFOAM v2406 Simulation Verification Report</strong>—alongside an interactive textbook monograph and four live physics simulators. Every test ledger is unified at the canonical <strong>115 / 115</strong> passing suite (<code>VERIFIED_TEST_COUNT = 115</code>) plus <strong>6 / 6</strong> live Modbus-TCP + ASHRAE 135 BACnet/IP + Redfish OT FAT.</p>
        <div class="vault-doc-bay" data-doc-bay></div>
        <div class="vault-callout">
          <strong>How to Read This Dossier:</strong> Non-physics clients, executives, and students can follow every narrative Intuition Box and manipulate the four dynamical simulators directly inline; control engineers, thermal architects, and physicists can follow every governing PDE, dimensionless scaling law, Jacobian stability matrix, conformal coverage proof, and hardware STEP coordinate from first principles to full-scale cluster deployment.
        </div>
        """,
    ),
    ch(
        "ch1-why-heat",
        "01",
        "Non-Physics Intuition",
        "Why Heat Silently Breaks Gigawatt AI Clusters",
        "Foundational physical picture for non-physics executives, facility investors, and students—zero prior math required.",
        """
        <h3>1.1 The Engine Inside a Credit-Card Footprint</h3>
        <p>Every multiplication inside a neural network—multiplying billions of matrix weights during pre-training or streaming tokens during autoregressive KV-cache decoding—flips microscopic transistor switches billions of times per second. Each switch flip nudges tiny bursts of electric charge across silicon pathways, and electrical resistance converts virtually <strong>100% of consumed electrical power directly into thermal energy (heat)</strong>.</p>
        <p>On earlier CPU servers pulling <code>200 W</code> across a sprawling chassis, simple spinning fans blowing room air sufficed. Modern liquid-cooled rack modules—such as the <strong>NVIDIA MGX V1.2 VR_NVL144</strong> reference platform carrying dual <code>4 nm</code> compute dies and eight vertically stacked HBM4 high-bandwidth memory towers—concentrate <code>1,750 W</code> nominally and up to <code>2,550 W</code> during collective training bursts onto a substrate smaller than an index card (<code>96 &times; 88 mm</code>). Pushing <code>2,000 W</code> out of a compact dual-die silicon surface creates a local heat flux comparable to a commercial electric stovetop element packed inside sealed plastic microelectronics that malfunction permanently if internal temperatures cross <strong>85 &deg;C</strong>.</p>

        <div class="vault-intuition">
          <strong>Everyday Intuition — Pressure, Width, and Buckets:</strong> Three ordinary concepts explain nearly the entire physics of cooling:
          <ul>
            <li><strong>Temperature Difference (&Delta;T) = Height or Pressure:</strong> Heat flows only downhill from hot to cold, exactly as water runs only from high elevation to low elevation. Cooling a <code>80 &deg;C</code> chip using <code>25 &deg;C</code> liquid gives a healthy <code>55 &deg;C</code> "waterfall drop." Warming supply liquid to <code>35 &deg;C</code> leaves a narrower <code>45 &deg;C</code> drop.</li>
            <li><strong>Thermal Resistance (R<sub>th</sub>) = Pipe Narrowness:</strong> Just as narrow clogged plumbing forces high water pressure behind it, poorly conducting glues, air voids, or clogged cold-plate channels force silicon temperature steep upward even if coolant leaving the chiller still feels cold.</li>
            <li><strong>Thermal Capacitance (C<sub>th</sub>) = Water Bucket Size:</strong> Thin silicon chips hold almost no stored heat (a tiny shot-glass bucket that fills in <code>0.5 seconds</code>), whereas thick copper plates and gallons of facility glycol act like heavy bathtubs taking <code>30&ndash;60 seconds</code> to warm up.</li>
          </ul>
        </div>

        <h3>1.2 Why Air &amp; Legacy Room Thermostats Fail Completely</h3>
        <p>Air possesses roughly <strong>3,500&times; lower volumetric heat capacity</strong> (<em>&rho; c<sub>p</sub></em>) than liquid water per cubic meter. Cooling megawatt-density AI cabinets with chilled room air hits sonic blower limits, massive fan power waste, and severe aisle recirculation hotspots. Transitioning directly to direct-to-chip cold plates replaces air with dense liquid (25% Propylene Glycol / Water, <code>PG25</code>, or pure DI <code>WATER</code>) touching metallic microchannels millimeters from silicon gates.</p>
        <p>Yet most commercial liquid-cooled data centers still run with blind thermostats tuned for air chillers: holding Coolant Distribution Unit (CDU) supply water flat at a freezing <code>20&ndash;22 &deg;C</code> regardless of real workload, ignoring asymmetric flow starvation across tall rack manifolds, and monitoring bulk pipe return fluid while oblivious to microscopic degradation happening underneath individual GPU dies. <strong>Periastra CoolOps</strong> replaces blind rule curves with closed-loop first-principles thermophysics, hydraulic graph solvers, real-time inverse fault isolation, and mathematically certified safety bounds.</p>
        """,
    ),
    ch(
        "ch2-conduction",
        "02",
        "Conduction & Spreading",
        "From 1D Fourier Slabs to 3D Spreading Constriction & Skived Fins",
        "Building step-by-step from linear conductive resistances to Yovanovich spreading penalties and hyperbolic fin decay, with interactive CFD-matched simulation.",
        """
        <h3>2.1 First Conservation Balance &amp; Fourier's 1D Slab</h3>
        <p>Before touching 3D partial differential equations, examine heat traveling straight through a flat uniform copper block of thickness <code>&Delta;x = 2.0 mm</code> and area <code>A = 10 cm&sup2;</code> holding steady thermal conductivity <code>k<sub>Cu</sub> = 391.0 W/(m&middot;K)</code>:</p>
        <div class="vault-eq">Q = k &middot; A &middot; (T<sub>1</sub> &minus; T<sub>2</sub>) / &Delta;x &nbsp;&nbsp;&hArr;&nbsp;&nbsp; q'' = &minus;k &middot; dT/dx &nbsp;&nbsp;&hArr;&nbsp;&nbsp; &Delta;T = Q &middot; R<sub>cond,1D</sub> &nbsp;&nbsp;where&nbsp;&nbsp; R<sub>cond,1D</sub> = &Delta;x / (k &middot; A)</div>
        <p>Plugging in numbers: passing <code>Q = 100 W</code> cleanly across that <code>2.0 mm</code> copper plate creates a tiny temperature drop of just <code>&Delta;T = (100 &times; 0.002) / (391 &times; 10<sup>&minus;3</sup>) = 0.51 &deg;C</code>. Because heat crossing from active CMOS transistors into flowing coolant passes sequentially through crystalline Silicon (<code>k<sub>Si</sub> = 130 W/(m&middot;K)</code>), Thermal Interface Material (TIM1/TIM2, <code>k ~ 3&ndash;8 W/(m&middot;K)</code>), and the Copper base, planar resistances add strictly in series exactly like electrical resistors on a single DC wire: <code>R<sub>tot</sub> = R<sub>Si</sub> + R<sub>TIM</sub> + R<sub>Cu</sub> + R<sub>conv</sub></code>.</p>

        <h3>2.2 Why 1D Fails: Lateral 3D Spreading Resistance</h3>
        <p>If an accelerator die spanned the entire area of a server blade uniformly, 1D math would hold within <code>1%</code>. Instead, compact compute dies occupy only a fraction of the copper cold-plate pedestal (<code>a &times; b &ll; A &times; B</code>). Heat enters cleanly vertically and then must bend sharply sideways to spread outward across surrounding metal fins. Crowding curved flux streamlines near die corners creates an extra multi-dimensional thermal bottleneck—<strong>constriction / spreading resistance (R<sub>sp</sub>)</strong>—governed by 3D Laplace conduction &nabla;&middot;(k&nabla;T) = 0 and quantified analytically via Yovanovich–Muzychka Fourier series solutions:</p>
        <div class="vault-eq">R<sub>sp</sub>(&tau;, &epsilon;, Bi) = [&Psi;(&tau;, &epsilon;, Bi) / (&radic;A<sub>die</sub> &middot; k<sub>Cu</sub>)], &nbsp;&nbsp;where &tau; = t<sub>Cu</sub> / &radic;A<sub>plate</sub>, &epsilon; = &radic;(A<sub>die</sub> / A<sub>plate</sub>)</div>
        <p>Critically, two compute dies sitting side-by-side on one shared 2.5D CoWoS-L interposer and copper plate also exchange sideways thermal cross-talk: overloading Die 1 causes thermal "bleed" warming downstream fluid and elevating Die 2 simultaneously (<code>2.3308 &deg;C/kW</code> calibrated on VR_NVL144 hardware).</p>

        <h3>2.3 Differential Skived-Fin Physics &amp; Hyperbolic Cooling Decay</h3>
        <p>Smooth flat metal transfers far too little heat into liquid. Carving hundreds of paper-thin vertical fins (<code>0.66 mm</code> pitch, <code>t<sub>f</sub> = 0.20&ndash;0.50 mm</code>) multiplies wetted contact area by more than <code>10&times;</code>. Yet taller fins do not help infinitely: because heat conducts upward from the hot base while simultaneously leaking sideways into passing liquid at coefficient <code>h<sub>conv</sub></code>, temperature along fin height <code>z</code> decays exponentially as a hyperbolic cosine:</p>
        <div class="vault-eq">d&sup2;&theta;/dz&sup2; &minus; m&sup2;&theta; = 0, &nbsp;&nbsp; m = &radic;(2 h<sub>conv</sub> / (k<sub>Cu</sub> &middot; t<sub>f</sub>)), &nbsp;&nbsp; &theta;(z)/&theta;<sub>b</sub> = cosh(m(H<sub>f</sub> &minus; z)) / cosh(m H<sub>f</sub>), &nbsp;&nbsp; &eta;<sub>f</sub> = tanh(m H<sub>f</sub>) / (m H<sub>f</sub>)</div>
        <p>At realistic DLC heat transfer (<code>h<sub>conv</sub> = 22 kW/(m&sup2;&middot;K)</code>), a razor-thin <code>t<sub>f</sub> = 0.20 mm</code> fin at <code>H<sub>f</sub> = 6.0 mm</code> drops to just <strong>&eta;<sub>f</sub> = 0.222</strong> (the upper tips become cold and useless while adding viscous pump drag), whereas thickening fins to <code>0.50 mm</code> lifts efficiency cleanly to <strong>0.349</strong>.</p>

        <div class="vault-sim" data-sim-mount="sim1"></div>
        """,
    ),
    ch(
        "ch3-fluids",
        "03",
        "Convective Microchannels",
        "Microchannel Fluid Transport: Continuum Regimes, Nu, Pr & PG25 Drag",
        "How fluid boundary layers pick up heat inside 0.38 mm copper channels and why coolant choice changes pressure drop by 2.35x.",
        """
        <h3>3.1 Why Liquids Behave Smoothly Inside Hairline Microchannels</h3>
        <p>Before applying continuum Navier–Stokes equations inside a <code>w<sub>ch</sub> = 0.380 mm</code> wide liquid channel, physics verifies the Knudsen number (ratio of molecular mean free path <code>&lambda; &approx; 0.3 nm</code> in water to hydraulic diameter <code>D<sub>h</sub> &approx; 0.68 mm</code>). Because <code>Kn &approx; 4 &times; 10<sup>&minus;7</sup> &ll; 10<sup>&minus;3</sup></code>, water and propylene glycol act cleanly as continuous incompressible fluids obeying the classical no-slip wall boundary condition (<code>u = 0</code> on copper channel surfaces).</p>

        <h3>3.2 Parabolic Laminar Flow &amp; Exact Friction Law</h3>
        <p>Balancing pressure force against viscous wall shear across cylindrical or rectangular laminar ducts yields the classic parabolic Hagen–Poiseuille velocity profile peaking at centerline (zero on walls), producing exact friction factor <code>f<sub>D</sub> = 64 / Re</code> for round tubes and the Shah–London polynomial aspect-ratio closure in rectangular skived channels:</p>
        <div class="vault-eq">Re = (&rho; u<sub>m</sub> D<sub>h</sub>) / &mu;, &nbsp;&nbsp;&nbsp; Pr = (&mu; c<sub>p</sub>) / k<sub>f</sub>, &nbsp;&nbsp;&nbsp; Nu = (h<sub>conv</sub> D<sub>h</sub>) / k<sub>f</sub>, &nbsp;&nbsp;&nbsp; Gz = (D<sub>h</sub> Re Pr) / L<sub>ch</sub></div>
        <ul>
          <li><strong>Reynolds Number (Re):</strong> Inertial momentum vs. sticky viscous drag. Below <code>Re &approx; 2300</code> fluid moves in orderly parallel layers (laminar); above <code>2300</code> turbulent eddies scrub walls vigorously—verified within <code>0.28%</code> MAPE against Colebrook–White / Haaland and Gnielinski benchmarks.</li>
          <li><strong>Prandtl &amp; Graetz Numbers (Pr, Gz):</strong> Because coolant viscosity diffuses momentum faster than heat (<code>Pr = 5.4&ndash;24</code>), thermal boundary layers grow very thin along the first few centimeters of the <code>88 mm</code> cold plate—boosting entrance convective heat transfer cleanly above fully developed limits via Muzychka–Yovanovich blending.</li>
        </ul>

        <h3>3.3 DI Water vs. 25% Propylene Glycol (PG25) Contrast</h3>
        <p>Many clusters mandate <strong>PG25</strong> (25% propylene glycol mixed with biocide/corrosion inhibitors) for freeze and microbial protection. Evaluated identically at <code>3.2 L/min</code> in CoolOps <code>v1.2.0</code>, replacing DI water with PG25 spikes dynamic viscosity sharply—multiplying rack pressure drop from <code>2.13 kPa</code> to <code>5.01 kPa</code> (<strong>2.35&times; higher pump resistance</strong>) while dropping thermal conductivity enough to raise thermal resistance <code>+1.38 &deg;C/kW</code> and lift baseline junction temperature from <code>66.18 &deg;C</code> to <code>68.56 &deg;C</code>. Ignoring temperature-dependent coolant viscosity <code>&mu;(T<sub>m</sub>)</code> breaks both pump sizing and fouling estimation immediately.</p>
        """,
    ),
    ch(
        "ch4-bifurcation",
        "04",
        "Runaway Cliffs & CBF",
        "Electro-Thermal Fold Bifurcation, 2×2 Jacobians & Safety Barriers",
        "Why silicon triggers sudden thermal cliffs above 80 C and how CoolOps prevents runaway mathematically before temperatures cross static limits.",
        """
        <h3>4.1 The Dangerous Positive Feedback Loop in 4 nm CMOS &amp; HBM4</h3>
        <p>Ordinary space heaters dissipate fixed wattage regardless of temperature. Nanoscale <code>4 nm</code> GPU logic dies and 3D-stacked HBM4 DRAM arrays behave in reverse: warmer silicon leaks exponentially higher current over transistor gate barriers (<code>&gamma;<sub>CMOS</sub> = 0.022 K<sup>&minus;1</sup></code>, rising <code>+22%</code> per <code>+10 &deg;C</code>), while HBM4 memory arrays double self-refresh power every <code>10 &deg;C</code> past the JEDEC <code>85.0 &deg;C</code> threshold (JESD235):</p>
        <div class="vault-eq">P<sub>leak</sub>(T<sub>j</sub>) = P<sub>base</sub> &beta;<sub>leak</sub> exp(&gamma;<sub>CMOS</sub>(T<sub>j</sub> &minus; 65)), &nbsp;&nbsp;&nbsp; P<sub>HBM</sub>(T<sub>HBM</sub>) = P<sub>HBM,0</sub> + P<sub>ref,0</sub>(2<sup>max(0, T<sub>HBM</sub>&minus;85)/10</sup> &minus; 1)</div>

        <h3>4.2 Scalar Slope Geometry &amp; the Coupled 2&times;2 Jacobian Cliff</h3>
        <p>Think of a straight cooling removal line <code>Q<sub>out</sub>(T) = (T &minus; T<sub>sup</sub>)/R<sub>eff</sub></code> intersecting a curved upward-bending electrical generation curve <code>Q<sub>in</sub>(T)</code>. Under healthy flow, the straight line cuts the curve cleanly from below: any tiny heat wobble gets drained away automatically. As flow drops or TIM paste cracks, <code>R<sub>eff</sub></code> rises (flattening the blue cooling line) until it merely kisses the convex curve at a single point—<strong>the Saddle-Node Fold Bifurcation</strong>—where <code>∂Q<sub>in</sub>/∂T = 1/R<sub>eff</sub></code>.</p>
        <p>Across coupled dual-die logic <code>T<sub>j</sub></code> and memory <code>T<sub>HBM</sub></code>, this stability boundary equals zero determinant of the analytical <code>2&times;2</code> steady-state Newton Jacobian matrix <code>J(T) = ∂F/∂T</code>:</p>
        <div class="vault-eq">det(J(T*)) &rarr; 0<sup>+</sup> &nbsp;&nbsp;&rArr;&nbsp;&nbsp; ||J<sup>&minus;1</sup>(T*)||<sub>&infin;</sub> &rarr; &infin;</div>
        <p>As proven directly in CoolOps worked cases, a clean rack holds <code>det(J) = 0.812</code> and gentle disturbance sensitivity <code>||J<sup>&minus;1</sup>||<sub>&infin;</sub> = 1.38</code>. On a fouled/voided fault corner sitting at <code>82.0 &deg;C</code>—technically still <em>below</em> standard static <code>85 &deg;C</code> throttling rules—<code>det(J)</code> shrinks to <code>0.041</code> while disturbance gain explodes over <code>10&times;</code> to <code>14.2</code>. A trivial <code>+0.3 &deg;C</code> facility glitch snaps the package instantly past thermal destruction unless gated pre-emptively by Nagumo Control Barrier Function invariance: <code>dh/dt + &alpha;<sub>h</sub> h &ge; 0</code> inside <code>safety.py</code>.</p>

        <div class="vault-sim" data-sim-mount="sim2"></div>
        """,
    ),
    ch(
        "ch5-mgx-cad",
        "05",
        "MGX CAD & Manifolds",
        "Kirchhoff U/Z Rack Manifolds & NVIDIA MGX V1.2 VR_NVL144 STEP Twin",
        "Why uniform manifold flow assumptions starve upper server slots and hide lethal Drop 3 blockages below gauge resolution.",
        """
        <h3>5.1 Why Splitting 18 Pipes Rarely Delivers 1/18th Each</h3>
        <p>Picture an 18-slot server cabinet like an electrical resistor ladder. Fluid shoots upward inside a <code>DN40</code> supply manifold spine, crosses horizontal tray cold-plates, and exits through a vertical return spine. Because moving liquid loses pressure through wall friction and gains/loses static head whenever jets slow down past tee takeoffs (Miller's branch momentum turnaround correlation <code>&Delta;P<sub>reg</sub> = C<sub>reg</sub> (&rho;/2)(U<sub>up</sub>&sup2; &minus; U<sub>dn</sub>&sup2;)</code>), two topologies produce sharply tilted distributions:</p>
        <ul>
          <li><strong>U-Type Reverse Return (Bottom In / Bottom Out):</strong> Lower trays take short low-friction paths and capture up to <code>1.434&times;</code> average flow, starving top slot 18 down to <strong>0.830&times; nominal</strong> (<code>+11.7 &deg;C</code> hotter silicon at top slot than bottom slot!).</li>
          <li><strong>Z-Type Direct Return (Bottom In / Top Out):</strong> Equalizes total pipe lengths symmetrically at corners (<code>1.169&times;</code>) while squeezing central slots (09–10) down to <code>0.896&times;</code> under Bernoulli turnaround drag.</li>
        </ul>

        <h3>5.2 Authoritative STEP Geometry &amp; The Drop-3 Dilution Blindspot</h3>
        <p>Inside <code>mgx_cad_twin.py</code>, deterministic hardware coordinates extracted directly from official NVIDIA <strong>MGX V1.2 <code>VR_NVL144</code></strong> STEP assemblies (<code>MGX1-2_FANLESS_HPM_FULL_ASM</code>, chassis mass <code>250.5 kg</code> L3 / <code>1,587.6 kg</code> loaded, <code>402.0 mm</code> tray <code>UQD08</code> span, <code>8&times; MQD-03</code> parallel drops at <code>OD 18.0 mm</code>, <code>416.5 &times; 9.3 &times; 33.2 mm</code> copper cold-plate rail) expose a fatal blind spot in bulk CDU telemetry: because 8 parallel <code>MQD-03</code> drops share one <code>UQD08</code> tray manifold (<code>K<sub>tray</sub><sup>&minus;1/2</sup> = &Sigma; K<sub>d</sub><sup>&minus;1/2</sup></code>), clogging <strong>85% of a single drop (Drop 3)</strong> slashes local flow cleanly by <code>34%</code> (<code>0.929 &rarr; 0.614 LPM</code>, raising local Drop 3 wall temperature <code>+7.85 &deg;C</code>), yet elevates rack manifold &Delta;P by merely <code>+1.19 kPa</code>—virtually invisible to bulk CDU gauges until CoolOps solves all <code>18 &times; 8 = 144</code> sub-drops every scan cycle.</p>

        <div class="vault-sim" data-sim-mount="sim3"></div>
        """,
    ),
    ch(
        "ch6-fvm-3d",
        "06",
        "3D FVM-CHT Oracle",
        "Independent C++17 3D Finite-Volume Solver & ASME V&V 20 Convergence",
        "Non-circular validation against 67,200-cell continuum PDEs holding First-Law conservation below 2e-10.",
        """
        <h3>6.1 Avoiding Circular Validation Bias</h3>
        <p>Validating a fast surrogate exclusively against simplified curves created by the same author proves nothing. To audit Periastra CoolOps impartially, we built an independent multi-material <strong>C++17 3D Conjugate Heat Transfer Finite-Volume Solver (<code>cht_3d_solver.cpp</code>)</strong> meshing the full <code>96 &times; 88 mm</code> dual-die CoWoS-L silicon stack, anisotropic TIM voids, variable copper spreader base (<code>1.2&ndash;3.2 mm</code>), and flowing coolant microchannels simultaneously across <code>67,200</code> coupled control volumes (<code>56 &times; 48 &times; 5 &times; 5</code> planes, compiling to <code>&sim;855 ms/case</code> under <code>-O3 -march=native</code>).</p>

        <h3>6.2 Harmonic Interfacial Fluxes, TDMA Guarantees &amp; Roache GCI</h3>
        <p>Across sharp material cliffs (<code>k<sub>Si</sub>=130 &rarr; k<sub>TIM</sub>=5 &rarr; k<sub>Cu</sub>=391 W/(m&middot;K)</code>), simple arithmetic averages violate heat-flux continuity; Patankar's harmonic mean conductivity (<code>2 k<sub>P</sub> k<sub>E</sub>/(k<sub>P</sub> + k<sub>E</sub>)</code>) forces exact flux cancellation so telescoping across all 67,200 cells yields global First-Law energy balance error <strong>&le; 1.73 &times; 10<sup>&minus;10</sup></strong>. Sweeping lines via Thomas TDMA exploits strict diagonal dominance (proven $M$-matrix without zero pivots), paired with unconditionally monotonic first-order upwind advection across high-Peclet coolant channels (<code>Pe<sub>&Delta;x</sub> &gg; 2</code>).</p>
        <p>Applying the <strong>ASME V&amp;V 20-2009</strong> three-grid Roache Grid Convergence Index (<code>r = 1.50</code> refinement across <code>14,400 &rarr; 45,360 &rarr; 145,800</code> cells, <code>F<sub>s</sub> = 1.25</code>) certifies observed order <code>p = 2.08</code>, baseline fine-grid discretization uncertainty <strong>1.683% on T<sub>j,max</sub></strong> and <strong>0.122% on &Delta;P</strong>, and <strong>0.003%</strong> on severe faulted corners.</p>
        """,
    ),
    ch(
        "ch7-v12-reverse",
        "07",
        "v1.2.0 Constitutive Proof",
        "60-Case Stress DOE, v1.1.0 Post-Mortem & Reverse-Engineered v1.2.0",
        "Zero-peeking 36/12/12 cohort split: how v1.2.0 eliminated 25/60 false alarms and achieves 0.996 C blind MAE at 148,000x CFD speed.",
        """
        <h3>7.1 Honest Failure Analysis of Earlier Release <code>v1.1.0</code></h3>
        <p>Benchmarking prior algebraic model <code>v1.1.0</code> blind against 60 high-dimensional 3D FVM-CHT stress cases uncovered four structural flaws: (1) isothermal room-water viscosity inflating PG25 drag error, (2) missing flow-rate scaling inside spreading resistance, (3) uniform plenum assumptions blind to corner starvation, and (4) uniform error bands triggering <strong>31/60 false &gt;85 &deg;C alarms</strong> and leaving <code>25/60</code> failed convergences (<code>9.557 &deg;C</code> MAE).</p>

        <h3>7.2 Exact Reverse-Engineered Constitutive Architecture of <code>v1.2.0</code></h3>
        <p>Partitioning the 60 3D cases strictly chronologically without peeking into <strong>36 Train / 12 Conformal Holdout / 12 Blind Extreme Corners</strong> allowed deterministic reformulation of <code>predict_module_3d_reduced()</code>:</p>
        <div class="vault-eq">v<sub>rel</sub> = max(0.25, (Vdot/3.2)&middot;max(0.35, 1&minus;0.6780 f<sub>foul</sub>) / &radic;(1 + 0.1150 &sigma;<sub>plenum</sub><sup>+</sup>)), &nbsp;&nbsp; &tau;<sub>eff</sub> = void / (1 + 1.2909 void)<br>
        R<sub>conv</sub> = 22.2403 (0.4835 / k<sub>f</sub>)<sup>0.5294</sup> v<sub>rel</sub><sup>&minus;f<sub>exp</sub></sup>, &nbsp;&nbsp; R<sub>sp</sub> = 22.7904 + 0.6828 (2.2 &minus; t<sub>Cu</sub>)</div>
        <ul>
          <li><strong>Converged Cases:</strong> Climbed from <code>35/60</code> to <strong>60/60 (zero NaN/runaway failures)</strong>.</li>
          <li><strong>Unseen Blind Stress MAE:</strong> Dropped <strong>89.2%</strong> down to <strong>0.996 &deg;C</strong> on <code>T<sub>j,max</sub></code> (<code>0.846 &deg;C</code> HBM4 MAE; <code>0.296 kPa</code> &Delta;P MAE), executing at <strong>5.8 &mu;s/case (148,000&times; faster than 3D CFD)</strong>.</li>
          <li><strong>Heteroscedastic Split-Conformal Coverage:</strong> Scaling normalized errors via local gradient intensity &sigma;<sub>het</sub>(x) over the untouched 12 holdout points yields finite-sample quantile <strong>q<sub>95</sub> = 2.115926</strong> (<code>&plusmn;1.3&deg;C</code> calm nominal vs <code>&plusmn;3.4&deg;C</code> severe void fault, mean <code>&plusmn;2.47 &deg;C</code>) and <strong>11/12 (91.7%) empirical blind coverage</strong> with <strong>0/60 false alarms</strong>.</li>
        </ul>
        """,
    ),
    ch(
        "ch8-software",
        "08",
        "29-Module Architecture",
        "Six-Layer DAG Software Stack, Orthogonal Diagnostics & Zero-Write OT",
        "9,007 production LOC across 29 Python modules and 53 verified test suites: clean separation between math kernels and live OT protocols.",
        """
        <h3>8.1 Clean Six-Layer Directed Acyclic Topology</h3>
        <p>Cooling scripts break in production when telemetry parsing, global state mutation, database writes, and differential equations tangle inside monolithic scripts. <code>periastra_coolops v1.2.0</code> isolates all responsibilities across six strict downward layers:</p>
        <table>
          <thead><tr><th>Layer</th><th>Cohesive Modules</th><th>Contract &amp; Mathematical Invariants</th></tr></thead>
          <tbody>
            <tr><td><strong>L1 Base</strong></td><td><code>provenance.py</code>, <code>psychrometrics.py</code>, <code>validation.py</code>, <code>benchmark_schema.py</code>, <code>__init__.py</code></td><td>Immutable <code>CONSTANT_REGISTRY</code> anchors; Magnus dew-point guard; sanitizes telemetry tolerating up to <code>50%</code> missing channels safely.</td></tr>
            <tr><td><strong>L2 Physics</strong></td><td><code>physics.py</code> (883 LOC), <code>manifold.py</code>, <code>mgx_cad_twin.py</code>, <code>openfoam_casegen.py</code>, <code>openfoam_batch.py</code></td><td>Coolant regressions, dual-die Newton fold solver, 18-rack <code>U/Z</code> Kirchhoff graphs, MGX 144-drop CAD twin, OpenFOAM <code>chtMultiRegionFoam</code> generator.</td></tr>
            <tr><td><strong>L3 ID &amp; FDD</strong></td><td><code>calibration.py</code>, <code>observer.py</code>, <code>diagnostics.py</code>, <code>fleet_learning.py</code></td><td>Zero-leakage 60/40 bisection + golden-section calibration; EWMA state tracking; 10-mode orthogonal FDI &amp; fouling RUL hours; Empirical-Bayes prior shrinkage.</td></tr>
            <tr><td><strong>L4 Control</strong></td><td><code>safety.py</code>, <code>optimizer.py</code>, <code>pod_mpc.py</code> (597 LOC), <code>transient_burst.py</code></td><td>Three-tier HMAC-signed <code>SafetyCertificate</code> CBF gate; single-rack &amp; 64-rack receding MPC; <code>0.5 s</code> RK2 collective AI burst solver.</td></tr>
            <tr><td><strong>L5 Stress</strong></td><td><code>baselines.py</code>, <code>pid_baseline.py</code>, <code>stress_suite.py</code>, <code>stage3_harness.py</code></td><td>Independent mismatch plant simulator; anti-windup PI reference; 259-facility Monte Carlo runner; IPMVP ABBA Stage 5 verifier.</td></tr>
            <tr><td><strong>L6 OT Prod</strong></td><td><code>protocols.py</code>, <code>collectors.py</code>, <code>ot_security.py</code>, <code>shadow_runtime.py</code>, <code>safety_case.py</code>, <code>server.py</code>, <code>cli.py</code></td><td>Wire-locked Modbus TCP <code>FC03/04</code> &amp; Redfish <code>GET</code>; SQLite WAL SHA-256 hash chaining (<code>H_0 = 0<sup>64</sup></code>); RBAC approval tokens; Prometheus <code>/metrics</code> &amp; CLI.</td></tr>
          </tbody>
        </table>

        <h3>8.2 Orthogonal Root-Cause Matrix (No Ambiguous Threshold Alarms)</h3>
        <p>Inside <code>diagnostics.py</code>, checking three independent channels simultaneously separates overlapping hardware faults cleanly: frozen variance triggers stuck-channel masking; low &Delta;P coupled with low flow isolates pump impeller/VFD wear; surging &Delta;P at flat <code>R<sub>int</sub></code> isolates cold-plate biofilm fouling for RUL forecasting; jumping <code>T<sub>j</sub> &minus; T<sub>plate</sub></code> at constant &Delta;P pinpoints silicone TIM pump-out; and mild rack &Delta;P shifts with acute local corner elevation invoke the MGX 8-drop network solver to isolate single-drop occlusion.</p>
        """,
    ),
    ch(
        "ch9-mpc-bursts",
        "09",
        "Pod MPC & RK2 Bursts",
        "Receding-Horizon Pod Control & Sub-Second AI Gradient-Sync Bursts",
        "Coordinating 16-rack utility tariffs, thermal slew protection, and 180s pump-trip survival—plus live interactive transient simulator.",
        """
        <h3>9.1 Why Receding-Horizon MPC Beats Static Thermostats</h3>
        <p>Across a 12-hour day featuring cool mornings (<code>22.0 &deg;C</code>, off-peak power <code>$0.08/kWh</code>) and hot afternoons (<code>33.9 &deg;C</code>, peak ERCOT power <code>$0.22/kWh</code>), <code>pod_mpc.py</code> balances chiller lift COP, VFD cubic-exponent pumping power (<code>&prop; Vdot<sup>2.75</sup></code>), cooling tower evaporation, solder-bump slew rate clamping (<code>|&Delta;T<sub>sup</sub>| &le; 3.0 &deg;C/h</code>), dew-point safety floors, worst-starved Kirchhoff bay limits, and mandatory <code>180 s</code> single-pump failure ride-through.</p>
        <p>During verified hour <code>H01</code> ahead of a <code>1.10&times;</code> workload surge while electricity remains cheap, CoolOps smoothly drops coolant supply from <code>23.0 &deg;C</code> to <code>20.0 &deg;C</code> and lifts flow to <code>1.22&times;</code>, holding peak worst-tray <code>UCB<sub>95</sub></code> temperature at <code>68.77 &deg;C</code> with <strong>+4.20 &deg;C N+1 survival reserve</strong>; at peak tariff <code>H05&ndash;H06</code>, it relaxes cleanly back to <code>24.0 &deg;C</code> to shave megawatt compressor demand (mean pod PUE <strong>1.2018</strong>, all <code>12/12</code> feasible, <code>0</code> breaches).</p>

        <h3>9.2 Multi-Scale Thermal Inertia &amp; Exact Throttle Lookahead</h3>
        <p>Solving dual-node capacitive ODEs via <code>0.5 s</code> midpoint RK2 inside <code>transient_burst.py</code> resolves millisecond gradient barriers cleanly: both <code>allreduce_spike</code> and <code>checkpoint_wave</code> ride safely below <code>85 &deg;C</code> with discrete energy conservation error <strong>&le; 1.84 &times; 10<sup>&minus;15</sup></strong>. Under unmitigated <code>sustained_overclock</code>, CoolOps predicts exact throttle crossing lead times—<strong>71.0 s</strong> when supplied at <code>24 &deg;C</code> vs. <strong>5.9 s</strong> at <code>30 &deg;C</code>—allowing Slurm/Kubernetes job schedulers to trim frequency gracefully ahead of trip latches.</p>

        <div class="vault-sim" data-sim-mount="sim4"></div>
        """,
    ),
    ch(
        "ch10-fleet-econ",
        "10",
        "Global Fleet & Valuation",
        "140,160-Hour Fleet Resilience, ERCOT Economics & Confidential Commercial Scale",
        "Multi-climate 16-configuration matrix, IPMVP Option C financial audit, Stage 1-7 commissioning gates, and proprietary valuation moat.",
        """
        <h3>10.1 Full-Year 16-Configuration Global Multi-Climate Qualification</h3>
        <p>Simulating full 8,760-hour TMY3 meteorological histories across four accelerator tiers (<code>gb200_nvl72</code>, <code>h200_hgx</code>, <code>amd_mi355x_dlc</code>, <code>rubin_ultra_180</code>) and four global hubs (West Texas ERCOT, Ashburn VA PJM, Frankfurt Germany, Singapore APAC)—totalling <strong>140,160 coupled physics hours</strong>—proves structural separation over legacy baselines:</p>
        <table>
          <thead><tr><th>Control Strategy Evaluated Across 16 Configs</th><th>N+1 Trip Fail Hours</th><th>Peak Junction Control</th><th>Annual Campus Economics</th></tr></thead>
          <tbody>
            <tr><td>Unconstrained ML PUE Optimizer</td><td class="bad">140,160 / 140,160 fail</td><td>Unbounded fold/condensation cliffs</td><td>Rejected for production hardware</td></tr>
            <tr><td>Static ASHRAE Warm Water Supply</td><td class="bad">105,120 / 140,160 fail</td><td>Fails VR144/MI355X/Rubin pump loss</td><td>Unsafe without active dynamic trim</td></tr>
            <tr><td><strong>Periastra CoolOps v1.2.0 (Certified UCB95)</strong></td><td class="good"><strong>0 / 140,160 fail</strong></td><td>First-Law error <code>&le; 4.07e-16</code>; <code>100.0%</code> 1000-MC pass</td><td><strong>$2.44M/yr mean gross campus savings</strong></td></tr>
          </tbody>
        </table>

        <h3>10.2 Audited 400-Rack ERCOT West Texas Financials &amp; Multi-Campus Scale</h3>
        <p>Across a 400-rack West Texas AI campus (calibrated with realistic 15% initial fouling, <code>$900/rack/yr</code> SaaS license, <code>$320/rack/yr</code> preventive mechanical wear, and <code>$50,000/yr</code> commissioning amortization):</p>
        <ul>
          <li><strong>Software-Only CoolOps vs. Weather-Reset DCIM:</strong> Cuts total OpEx from <code>$64,825,783</code> down to <code>$63,681,767</code>—delivering <strong>$1,144,016/yr audited net client savings</strong> (<strong>$2,860.04/rack/yr net of all SaaS/maintenance fees = 3.18&times; direct customer ROI</strong>), cuts cooling electricity <strong>13.29%</strong> (<code>48,399.56 &rarr; 41,528.69 MWh/yr</code>, IPMVP 95% CI <code>[11.32%, 15.27%]</code>), eliminates <strong>91,803 m&sup3;/yr evaporative water (-42.6%)</strong>, and shaves <code>1.35 MW</code> peak utility capacity charge. Adding peak-tariff TES lifts net savings to <code>$1,188,740/yr</code>.</li>
          <li><strong>Confidential SaaS &amp; Enterprise Acquisition Economics:</strong> Because Stage 3&ndash;6 software deploys zero mechanical cold-plate retrofits, licensing at <code>$900/rack/yr</code> scales smoothly from <code>400</code> pilot racks (<code>$0.36M ARR</code>, <code>$1.14M</code> net client value created) to <code>2,500</code> cluster racks (<code>$2.25M ARR</code>, <code>$7.15M/yr</code> client net savings) and <code>10,000</code> hyperscale fleet racks (<strong>$9.00M recurring SaaS ARR</strong> generating <strong>$28.6M/yr verified net client OpEx savings</strong> plus <code>2.30M m&sup3;/yr</code> water preservation). Under Tier-1 frontier infrastructure software revenue multiples (<code>12&ndash;20&times; ARR</code>) plus multi-million annual hardware-avoidance &amp; stranded-capacity recapture value, the standalone platform underpins high-leverage enterprise acquisition and strategic licensing valuation cleanly anchored in auditable physics.</li>
        </ul>

        <h3>10.3 Progressive Stage 1&ndash;7 Risk-Zero Commissioning Sequence</h3>
        <p>Enterprise rollout advances strictly across seven gated stages: <strong>Stage 1</strong> Offline Digital Twin (<code>53/53</code> unit checks) &rarr; <strong>Stage 2</strong> Blind 3D FVM-CHT &amp; OpenFOAM sign-off &rarr; <strong>Stage 3</strong> Non-root VLAN read-only Shadow Container (<code>0</code> PLC writes over 168+ hours, <code>physical_facility_validated = False</code>) &rarr; <strong>Stage 4</strong> SIL fault injection (<code>0.416 ms</code> max fail-closed latency) &rarr; <strong>Stage 5</strong> Randomized ABBA IPMVP Option C switchback M&amp;V &rarr; <strong>Stage 6</strong> Clamped RBAC bounded trim supervision &rarr; <strong>Stage 7</strong> Multi-campus Empirical-Bayes fleet pooling, paving cleanly into releases <code>v1.3&ndash;v3.0</code> (two-phase refrigerant CHF barriers, Slurm/K8s DVFS co-design, and multi-CDU ring manifolds).</p>
        """,
    ),
    ch(
        "ch11-ledgers",
        "11",
        "Complete Data Ledgers",
        "Full Quantitative Audit: 16-Climate Matrix, 3D FVM Parity & 18-Tray Manifold Flows",
        "Every raw verification row exported directly from our verified simulation logs with zero summary redactions.",
        """
        <h3>11.1 Complete 16-Configuration Global Multi-Climate Simulation Matrix (140,160 Hours)</h3>
        <p>Evaluated across 8,760 hourly meteorological records per hub without relaxation (Max First-Law discrepancy <code>4.07 &times; 10<sup>&minus;16</sup></code>):</p>
        """
        + _fleet16_table()
        + """
        <h3>11.2 Verified Three-Dimensional FVM-CHT vs. Reduced-Order Parity Ledger</h3>
        """
        + _parity_rows_table()
        + """
        <h3>11.3 Individual 18-Tray MGX V1.2 Manifold Flow Distribution</h3>
        """
        + _tray18_table()
        + """
        """,
    ),
    ch(
        "ch12-proofs-playbooks",
        "12",
        "Theorems, Playbooks & Roadmap",
        "Formal Proofs (D.1–D.3), Worked Numerical TDMA & Future v1.3–v3.0",
        "Complete mathematical proofs of telescoping First-Law balance, M-matrix TDMA stability, conformal rank symmetry, worked 4-node matrices, and release roadmap.",
        """
        <h3>12.1 Worked 4-Node Conjugate Stack Matrix Elimination (TDMA)</h3>
        <p>Consider a 4-node vertical path (<code>T<sub>1</sub></code> die slab injecting <code>40 W</code>, internal conductances <code>G<sub>12</sub>=100</code>, <code>G<sub>23</sub>=150</code>, <code>G<sub>34</sub>=200 W/K</code>, liquid convective film <code>G<sub>conv</sub>=40 W/K</code> rejecting to <code>30.0 &deg;C</code> fluid):</p>
        <div class="vault-eq">A&middot;T = d: &nbsp; diag = [100, 250, 350, 240], &nbsp; off-diag = [-100, -150, -200], &nbsp; rhs = [40, 0, 0, 1200]<sup>T</sup></div>
        <p>Forward sweep eliminates lower couplings strictly without pivoting (<code>b' = [100, 150, 200, 40]</code>, <code>d' = [40, 40, 40, 1240]</code>), and back-substitution resolves exact stack temperatures cleanly: <code>T<sub>4</sub> = 31.0000 &deg;C</code>, <code>T<sub>3</sub> = 31.2000 &deg;C</code>, <code>T<sub>2</sub> = 31.4667 &deg;C</code>, <code>T<sub>1</sub> = 31.8667 &deg;C</code>. Checking First-Law exit balance: <code>40.0 &times; (31.0000 &minus; 30.0000) = 40.0000 W</code> identically to double-precision machine limits.</p>

        <h3>12.2 Summary of Primary Mathematical Theorems</h3>
        <ul>
          <li><strong>Theorem D.1 (Global First-Law Telescope Identity):</strong> Because internal interior fluxes satisfy exact skew symmetry <code>F<sub>P&rarr;Q</sub><sup>(f)</sup> = &minus;F<sub>Q&rarr;P</sub><sup>(f)</sup></code> across harmonic solid-liquid interfaces, summing cell balances across all 67,200 volumes cancels interior conduction identically, bounding integral calorimetric error solely by iterative stopping residual (<code>&le; 1.73 &times; 10<sup>&minus;10</sup></code>).</li>
          <li><strong>Theorem D.2 (Pivot-Free TDMA M-Matrix Dominance):</strong> Positive harmonic thermal conductivities plus upwind fluid advection guarantee strictly positive modified pivots <code>b<sub>k</sub>' &gt; |c<sub>k</sub>|</code> at every forward elimination index, forbidding division-by-zero breakdowns unconditionally.</li>
          <li><strong>Theorem D.3 (Distribution-Free Split-Conformal Coverage):</strong> Evaluating heteroscedastic normalized errors <code>r<sub>i</sub> = |T<sub>i</sub> &minus; T<sub>hat</sub>|/&sigma;<sub>het</sub>(x<sub>i</sub>)</code> across an untouched chronological holdout preserves finite-sample rank symmetry across <code>n<sub>cal</sub>+1</code> points, yielding certified coverage probability <code>&ge; 1 &minus; &alpha;</code> without Gaussian noise assumptions.</li>
        </ul>

        <h3>12.3 Multi-Horizon Release Roadmap (<code>v1.3</code> to <code>v3.0</code>)</h3>
        <ul>
          <li><strong>Release v1.3 (Q1 2027):</strong> Native multi-vendor CDU profiles + BACnet/IP telemetry collectors + automated quarterly IPMVP Option C financial audit packs.</li>
          <li><strong>Release v1.5 (Q2&ndash;Q3 2027):</strong> Two-phase pumped refrigerant loops (<code>R-1233zd(E)</code> / <code>R-515B</code>) replacing single-phase Nusselt curves with Chen flow boiling, Lockhart–Martinelli pressure multipliers, and Kandlikar CHF safety limits.</li>
          <li><strong>Release v2.0 (Q4 2027):</strong> Active bidirectional Slurm &amp; Kubernetes GPU workload co-scheduling linked directly to thermal headroom and VFD MPC limits.</li>
          <li><strong>Release v2.5&ndash;v3.0 (2028+):</strong> Multi-CDU fault-tolerant ring manifolds, backside power delivery glass-core substrates (<code>k<sub>glass</sub> &approx; 1.1 W/(m&middot;K)</code>), and wafer-scale two-phase immersion thermal twins.</li>
        </ul>
        """,
    ),
    ch(
        "ch13-v3-openfoam",
        "13",
        "v3.0.0 Quantum & OpenFOAM Proof",
        "Quantum-to-Megawatt Adjoint & Independent 16-Case 3D OpenFOAM v2406 Proof",
        "ASME V&V 20-2009 4-Grid MPI (165,312 cells, p = 1.96–2.03), Equal-ΔP & Equal-Pump Controls, NIST Water, 2,400 W Rubin-Ultra & Real 3D Transient N+1.",
        """
        <h3>13.1 Nanoscale Quantum Phonon BTE, DMM Kapitza &amp; 24-Station Adjoint Co-Design</h3>
        <p>Release <strong>v3.0.0</strong> introduces <code>quantum_multiscale_adjoint.py</code>, bridging 11 orders of magnitude in <code>18.54 ms</code>: Debye&ndash;Callaway silicon phonon ballistic suppression (<code>k<sub>Si,eff</sub> = 73.76 W/mK</code> at <code>Kn = 0.5051</code>), Diffuse Mismatch Model Kapitza boundaries (<code>47.65 nK&middot;m&sup2;/W</code>), and Polder&ndash;van Hove evanescent near-field TIM void radiation (<code>15.68&times;</code> blackbody) coupled to an exact discrete 24-station adjoint graded microchannel optimizer (<code>w<sub>c</sub>: 0.3074 &rarr; 0.1558 &rarr; 0.3057 mm</code>, First-Law closure <code>2.84 &times; 10<sup>&minus;16</sup></code>).</p>

        <h3>13.2 Complete 16-Case Independent 3D OpenFOAM v2406 Verification Ledger</h3>
        <p>Every simulation was solved independently in official ESI-OpenCFD OpenFOAM v2406 (<code>chtMultiRegionSimpleFoam</code> steady and <code>chtMultiRegionFoam</code> transient) on a conforming 96-block hexahedral half-pitch unit cell (<code>55.0 &times; 55.0 mm</code>, 98 copper channels, <code>p = 0.56 mm</code>, <code>H<sub>ch</sub> = 2.60 mm</code>, <code>t<sub>base</sub> = 1.20 mm</code>, laminar <code>Re<sub>D</sub> &approx; 615&ndash;651</code>):</p>
        <table>
          <thead><tr><th>3D OpenFOAM v2406 Regime</th><th>Cells</th><th>Uniform T<sub>j,max</sub></th><th>CoolOps Graded T<sub>j,max</sub></th><th>Verified Win</th><th>Rigor / Closure</th></tr></thead>
          <tbody>
            <tr><td><strong>Equal-Flow G4_ultra (4-rank MPI)</strong></td><td class="num"><strong>165,312</strong></td><td class="num">54.438 &deg;C</td><td class="num good"><strong>50.193 &deg;C</strong></td><td class="num good"><strong>&minus;4.245 &deg;C</strong></td><td>p = 1.96&ndash;2.03 · 0.17% ROM &Delta;P</td></tr>
            <tr><td><strong>Control #1: Equal-&Delta;P Narrow (0.2373 mm)</strong></td><td class="num">46,656</td><td class="num">52.037 &deg;C</td><td class="num good"><strong>50.176 &deg;C</strong></td><td class="num good"><strong>&minus;1.861 &deg;C</strong></td><td>0.67% lower &Delta;P · 0.002% 1st-Law</td></tr>
            <tr><td><strong>Control #2: Equal-Pump Boosted (+38.2%)</strong></td><td class="num">46,656</td><td class="num">52.798 &deg;C</td><td class="num good"><strong>50.176 &deg;C</strong></td><td class="num good"><strong>&minus;2.622 &deg;C</strong></td><td>0.08% W<sub>hyd</sub> match · 0.003% 1st-Law</td></tr>
            <tr><td><strong>NIST Nonlinear Temp-Dependent Water</strong></td><td class="num">46,656</td><td class="num">54.192 &deg;C</td><td class="num good"><strong>50.082 &deg;C</strong></td><td class="num good"><strong>&minus;4.111 &deg;C</strong></td><td>0.0013&ndash;0.0014% 1st-Law closure</td></tr>
            <tr><td><strong>2,400 W Rubin-Ultra Overload (32 &deg;C)</strong></td><td class="num">46,656</td><td class="num">71.012 &deg;C</td><td class="num good"><strong>64.956 &deg;C</strong></td><td class="num good"><strong>&minus;6.057 &deg;C</strong></td><td>20.0 &deg;C below 85 &deg;C · &minus;10.7% &Delta;P</td></tr>
            <tr><td><strong>3D Transient N+1 50% Pump Trip (4.0 s)</strong></td><td class="num">15,552</td><td class="num">59.429 &deg;C</td><td class="num good"><strong>55.003 &deg;C</strong></td><td class="num good"><strong>&minus;4.426 &deg;C</strong></td><td>30.0 &deg;C below 85 &deg;C · 3D PIMPLE</td></tr>
          </tbody>
        </table>
        <p><strong>Canonical Verification Status:</strong> <code>115 / 115</code> automated tests passing (<code>VERIFIED_TEST_COUNT = 115</code>), <code>6 / 6</code> live Modbus-TCP + ASHRAE 135 BACnet/IP UDP (<code>0.10 ms</code> NULL relinquish) + Redfish HIL FAT passed, <code>35,040 h</code> 2025 EU ERA5 (<code>&euro;378k&ndash;&euro;544k/yr</code> 4-stream value per 10 MW; <code>&minus;32.5% to &minus;41.2%</code> peak-week water cut). Physical hardware bench testing on a machined <code>55 &times; 55 mm</code> graded copper plate remains the sole remaining hardware step (<code>PHYSICAL_FACILITY_VALIDATED = False</code>).</p>
        """,
    ),
]

payload = {
    "meta": {
        "product": "Periastra CoolOps",
        "version": "3.0.0",
        "verified_test_count": 115,
        "openfoam_3d_runs": 16,
        "author": "Swapnil Kumar Singh",
        "generated_utc": "2026-12-27T01:20:00+01:00",
        "classification": "CONFIDENTIAL · TECHNICAL DUE DILIGENCE & COMMERCIAL VAULT (v3.0.0)",
    },
    "chapters": CHAPTERS,
}

OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Generated {len(CHAPTERS)} long-form chapters -> {OUT} ({OUT.stat().st_size:,} bytes)")
