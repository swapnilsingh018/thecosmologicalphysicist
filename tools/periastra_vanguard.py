#!/usr/bin/env python3
"""
Periastra Pillar 00 Sub-Pillar — Vanguard: Daily Frontier Technologies & Engineering Intelligence.

Automated daily evening briefing (18:30 CET) delivered inside Pillar 00 (00 · Ephemeris)
and synced into `ops/vanguard_daily.json` + `ops/digests/vanguard_evening_report.md`.

Capabilities (100% free public APIs + local periastra_llm failover, zero paid dependencies):
  1. Live Frontier Tech News Radar:
     - Queries arXiv Atom API (`quant-ph`, `cs.CR`, `physics.app-ph`, `physics.comp-ph`, `cs.AR`)
       for newest breakthroughs in Quantum Computing, Post-Quantum Cryptography, Photonics,
       Cryogenic / HPC Chip Engineering, Fusion/Energy, and Scientific AI.
     - Queries Hacker News Algolia API with strict frontier-engineering relevance filters
       (zero crypto-coin hype, zero consumer gossip).
  2. Detailed Basics -> Advanced Daily Report:
     - Selects the highest-signal breakthrough of the day (or rotating frontier engineering domain).
     - Compiles a structured 4-level technical briefing (First Principles -> Architecture & Scaling ->
       State-of-the-Art Bottlenecks -> Practical Engineering Leverage) using `periastra_llm`
       when keys are configured, with a high-rigor deterministic technical briefing fallback.
  3. Persists structured JSON (`ops/vanguard_daily.json`) for live rendering inside Pillar 00
     on `os.html` + clean Markdown (`ops/digests/vanguard_evening_report.md`) for Telegram delivery.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

USER_AGENT = "PeriastraVanguard/1.0 (+https://www.swapnilsingh.co.in)"

FRONTIER_DOMAINS: list[dict[str, Any]] = [
    {
        "id": "pqc",
        "domain": "Post-Quantum Cryptography (Lattice & Hash-Based Security)",
        "arxiv_query": "cat:cs.CR AND (post-quantum OR ML-KEM OR ML-DSA OR lattice cryptography OR Kyber OR Dilithium)",
        "hn_query": "post-quantum cryptography ML-KEM NIST",
        "basics": (
            "Classical public-key security (RSA, ECC) relies on integer factorization and discrete logarithms, "
            "both broken in polynomial time by Shor's algorithm on a fault-tolerant quantum computer. "
            "Post-quantum cryptography (PQC) replaces those problems with mathematical problems—primarily "
            "Module Learning With Errors (MLWE) on high-dimensional lattices and stateless hash trees—believed "
            "hard for both classical and quantum adversaries."
        ),
        "intermediate": (
            "NIST standardized ML-KEM (FIPS 203, Kyber) for key encapsulation and ML-DSA (FIPS 204, Dilithium) "
            "plus SLH-DSA (FIPS 205) for digital signatures. Security rests on recovering a short secret vector "
            "s from b = A·s + e (mod q) with small noise e over polynomial ring R_q = Z_q[X]/(X^n + 1). "
            "Number Theoretic Transforms (NTT) accelerate polynomial multiplication from O(n^2) to O(n log n)."
        ),
        "advanced": (
            "Current engineering bottlenecks center on hybrid TLS 1.3 handshake packet fragmentation (ML-KEM-768 "
            "ciphertexts are 1,088 bytes vs. 32 bytes for X25519), constant-time masked hardware implementations "
            "resistant to side-channel power/EM attacks, and migration of long-lived root certificates against "
            "'harvest-now, decrypt-later' adversaries."
        ),
        "leverage": (
            "High-value intersections with computational physics & systems engineering: hardware-accelerated NTT "
            "kernels, formal side-channel verification, and zero-trust PQC migration for scientific HPC & cloud fleets."
        ),
    },
    {
        "id": "qec",
        "domain": "Fault-Tolerant Quantum Computing & qLDPC Error Correction",
        "arxiv_query": "cat:quant-ph AND (error correction OR qLDPC OR logical qubit OR neutral atom OR superconducting)",
        "hn_query": "quantum error correction logical qubit qLDPC",
        "basics": (
            "Physical qubits decohere within microseconds to milliseconds due to thermal photons, flux noise, "
            "and control crosstalk. Quantum Error Correction (QEC) encodes a single protected 'logical qubit' "
            "across many noisy physical qubits so stabilizer measurements detect errors without collapsing the "
            "encoded quantum information."
        ),
        "intermediate": (
            "The standard 2D surface code achieves a high physical error threshold (~1%) using nearest-neighbor "
            "connectivity, but requires O(d^2) physical qubits per logical qubit (roughly 1,000 physical qubits "
            "for 10^-12 logical error). Quantum Low-Density Parity-Check (qLDPC) codes—such as bivariate bicycle "
            "codes—exploit non-local connectivity to achieve constant-rate encoding (10x lower qubit overhead)."
        ),
        "advanced": (
            "The hardest open engineering frontier is real-time syndrome decoding below the ~1 microsecond "
            "superconducting cycle budget (FPGA/ASIC decoders for belief-propagation + ordered-statistics decoding), "
            "magic-state distillation overhead for non-Clifford T-gates, and cryogenic microwave wiring thermal "
            "budgets at the 10–20 mK mixing-chamber stage."
        ),
        "leverage": (
            "Direct bridge to your physics & numerical background: cryogenic thermal-load modeling inside dilution "
            "refrigerators, tensor-network QEC decoders, and Hamiltonian simulation algorithms for strongly correlated matter."
        ),
    },
    {
        "id": "photonics",
        "domain": "Silicon Photonics, Co-Packaged Optics & AI Interconnects",
        "arxiv_query": "cat:physics.app-ph AND (silicon photonics OR co-packaged optics OR optical interconnect)",
        "hn_query": "silicon photonics co-packaged optics AI interconnect",
        "basics": (
            "Copper electrical traces hit severe resistive loss and skin-effect attenuation above 100–224 Gbps "
            "per lane, forcing AI clusters to burn massive power moving bits between GPUs rather than computing. "
            "Silicon photonics encodes data onto laser wavelengths routed through microscopic silicon waveguides "
            "directly onto the compute package."
        ),
        "intermediate": (
            "Co-Packaged Optics (CPO) places photonic integrated circuits (PICs) millimeters from switch/GPU "
            "silicon using dense wavelength-division multiplexing (DWDM) and micro-ring modulators (MRMs), "
            "cutting interconnect energy from ~15–20 pJ/bit down toward <2–5 pJ/bit while boosting shoreline bandwidth."
        ),
        "advanced": (
            "Micro-ring modulators exhibit extreme thermal sensitivity (~0.07–0.1 nm/K resonance shift), meaning "
            "thermal crosstalk from adjacent 1,200 W+ GPU dies detunes optical channels unless closed-loop micro-heaters "
            "and precision liquid-cooled thermal engineering hold local die gradients within tight bounds."
        ),
        "leverage": (
            "Directly reinforces your thermal/multiphysics moat: coupled electro-thermal-optical simulation of CPO "
            "packages and 3D-stacked HBM4/GPU cold-plate architectures."
        ),
    },
    {
        "id": "fusion_hts",
        "domain": "High-Temperature Superconducting (HTS) Magnets & Compact Fusion",
        "arxiv_query": "cat:physics.plasm-ph AND (stellarator OR tokamak OR REBCO OR fusion OR MHD)",
        "hn_query": "fusion stellarator REBCO HTS magnet tokamak",
        "basics": (
            "Magnetic confinement fusion traps 100-million-Kelvin deuterium-tritium plasma inside strong magnetic "
            "fields. Because fusion power density scales as B^4 (fourth power of magnetic field strength), "
            "doubling the magnet field shrinks the required reactor volume by roughly an order of magnitude."
        ),
        "intermediate": (
            "Rare-Earth Barium Copper Oxide (REBCO) HTS tapes enable 12–20 Tesla toroidal/stellarator coils "
            "operating around 20 K instead of 4.2 K liquid helium. Both compact tokamaks and quasi-isodynamic "
            "stellarators now optimize 3D coil geometry using differentiable MHD equilibria and adjoint sensitivity."
        ),
        "advanced": (
            "Key unsolved engineering barriers: quench detection and thermal runaway protection in non-insulated "
            "REBCO windings (slow normal-zone propagation velocity ~cm/s risks local coil burnout), 14.1 MeV "
            "neutron irradiation damage to first-wall materials, and tritium breeding blanket MHD liquid-metal pressure drops."
        ),
        "leverage": (
            "High-demand advisory & simulation domain: 3D liquid-metal MHD duct losses, HTS quench multiphysics "
            "verifiers, and stellarator optimization workflows."
        ),
    },
    {
        "id": "cryo_hpc",
        "domain": "3D Chiplet Thermal Architecture, Two-Phase Cooling & Exascale HPC",
        "arxiv_query": "cat:physics.flu-dyn AND (microchannel OR two-phase cooling OR heat transfer OR adjoint topology)",
        "hn_query": "liquid cooling HBM4 chiplet thermal microchannel datacenter",
        "basics": (
            "Next-generation AI accelerators exceed 1,000–2,000 W per socket with localized hot-spot fluxes "
            "beyond 150–300 W/cm^2, far past air-cooling limits. Direct-to-chip liquid cooling and two-phase "
            "boiling microchannels absorb latent heat directly above the silicon junction."
        ),
        "intermediate": (
            "Two-phase flow boiling leverages latent heat of vaporization (h_fg) for near-isothermal cooling, "
            "governed by conjugate heat transfer (CHT), nucleate boiling correlations, and Critical Heat Flux (CHF) "
            "dryout margins. Adjoint topology optimization shapes manifold flow fields to minimize Delta-P and peak T_j simultaneously."
        ),
        "advanced": (
            "Frontier bottlenecks include two-phase Ledinegg flow instabilities across parallel microchannels, "
            "thermal interface material (TIM) Kapitza boundary resistance in 16–32-Hi HBM4 vertical stacks, "
            "and real-time conservation-preserving neural PDE surrogates that stay safe out-of-distribution."
        ),
        "leverage": (
            "Core pillar of your Periastra CoolOps & workbench portfolio—directly monetizable across AI datacenter "
            "hardware and thermal infrastructure teams."
        ),
    },
    {
        "id": "sciml_verifiers",
        "domain": "Neuro-Symbolic Scientific AI, RLVR & Physics-Certified Surrogates",
        "arxiv_query": "cat:physics.comp-ph AND (neural operator OR physics-informed OR differentiable solver OR PDE)",
        "hn_query": "neural operator PDE scientific AI reinforcement learning verifier",
        "basics": (
            "Standard large models and unconstrained neural networks hallucinate physically impossible states "
            "(violating conservation of mass, momentum, energy, or dimensional scaling) when evaluated outside "
            "their training distribution. Scientific AI pairs learned models with hard mathematical verifiers."
        ),
        "intermediate": (
            "Reinforcement Learning with Verifiable Rewards (RLVR) trains reasoning models against deterministic "
            "physics/code checkers rather than noisy human preferences, while projection-layer neural operators "
            "(FVM/MAC curl projections) enforce discrete conservation laws to float64 machine precision (~10^-15)."
        ),
        "advanced": (
            "The central challenge is preventing reward hacking (models gaming weak unit checks without satisfying "
            "asymptotic scaling, symmetry, or boundary stability) and providing distribution-free uncertainty bounds "
            "via split-conformal prediction over stiff coupled PDE regimes."
        ),
        "leverage": (
            "Directly aligns with your Physical IPT 5-gate verifier framework, LawBench, and paid AI-evaluation / "
            "scientific RLVR contracts."
        ),
    },
    {
        "id": "neuromorphic_space",
        "domain": "Orbital Compute, Optical Space Links & Edge Neuromorphic Hardware",
        "arxiv_query": "cat:cs.AR AND (neuromorphic OR analog computing OR optical computing OR radiation-hardened)",
        "hn_query": "neuromorphic computing photonic chip space laser link",
        "basics": (
            "Von Neumann digital architectures spend most energy shuttling weights between DRAM and SRAM rather "
            "than performing arithmetic. Analog in-memory compute, event-driven neuromorphic chips, and free-space "
            "optical inter-satellite links tackle energy and bandwidth walls from physical first principles."
        ),
        "intermediate": (
            "Spiking/event-driven silicon processes sparse temporal deltas at milliwatt power envelopes, while "
            "coherent laser inter-satellite links (100+ Gbps) replace RF bottlenecks in LEO constellations—turning "
            "spacecraft fleets into distributed optical sensing and compute fabrics."
        ),
        "advanced": (
            "Hard physical limits remain device-to-device analog conductance drift, ADC/DAC conversion energy "
            "dominating crossbar array savings, radiative heat rejection in vacuum (T^4 Stefan-Boltzmann scaling "
            "with zero convection), and single-event upsets in advanced CMOS nodes."
        ),
        "leverage": (
            "Connects space thermal power engineering, radiation physics, and ultra-low-power hardware modeling "
            "for aerospace and deep-tech R&D."
        ),
    },
]


def _now_cet() -> dt.datetime:
    utc_now = dt.datetime.now(dt.timezone.utc)
    offset_h = 2 if 4 <= utc_now.month <= 10 else 1
    return utc_now + dt.timedelta(hours=offset_h)


def _http_get(url: str, timeout: int = 12) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_arxiv_frontier(query: str, max_results: int = 4) -> list[dict[str, str]]:
    """Fetch freshest frontier preprints from public arXiv Atom API (zero key needed)."""
    url = (
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode(
            {
                "search_query": query,
                "start": 0,
                "max_results": max_results,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            }
        )
    )
    items: list[dict[str, str]] = []
    try:
        xml_txt = _http_get(url, timeout=12)
        root = ET.fromstring(xml_txt)
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns):
            title = re.sub(r"\s+", " ", (entry.findtext("a:title", "", ns) or "")).strip()
            summary = re.sub(r"\s+", " ", (entry.findtext("a:summary", "", ns) or "")).strip()
            link = (entry.findtext("a:id", "", ns) or "").strip()
            pub = (entry.findtext("a:published", "", ns) or "")[:10]
            if title and link:
                items.append(
                    {
                        "source": "arXiv",
                        "date": pub,
                        "title": title[:160],
                        "url": link,
                        "takeaway": (summary[:210].rsplit(" ", 1)[0] + "…") if len(summary) > 215 else summary,
                    }
                )
    except Exception:
        return []
    return items


def fetch_hn_frontier(query: str, max_results: int = 3) -> list[dict[str, str]]:
    """Fetch high-signal frontier engineering news via free HN Algolia API."""
    url = (
        "https://hn.algolia.com/api/v1/search_by_date?"
        + urllib.parse.urlencode(
            {
                "query": query,
                "tags": "story",
                "numericFilters": "points>15",
                "hitsPerPage": max_results * 2,
            }
        )
    )
    items: list[dict[str, str]] = []
    try:
        data = json.loads(_http_get(url, timeout=10))
        for hit in data.get("hits") or []:
            title = str(hit.get("title") or "").strip()
            story_url = str(hit.get("url") or "").strip()
            if not story_url and hit.get("objectID"):
                story_url = f"https://news.ycombinator.com/item?id={hit['objectID']}"
            pts = int(hit.get("points") or 0)
            created = str(hit.get("created_at") or "")[:10]
            if not title or re.search(r"\b(bitcoin|memecoin|nft|casino|influencer|tiktok)\b", title, re.I):
                continue
            items.append(
                {
                    "source": f"HN ({pts} pts)",
                    "date": created,
                    "title": title[:150],
                    "url": story_url,
                    "takeaway": f"Active frontier engineering discussion ({pts} points, {int(hit.get('num_comments') or 0)} comments).",
                }
            )
            if len(items) >= max_results:
                break
    except Exception:
        return []
    return items


def select_daily_domain(target_date: dt.date | None = None) -> dict[str, Any]:
    day = target_date or _now_cet().date()
    return FRONTIER_DOMAINS[day.toordinal() % len(FRONTIER_DOMAINS)]


def load_vanguard_state(ops_dir: pathlib.Path) -> dict[str, Any]:
    p = ops_dir / "vanguard_daily.json"
    if p.exists():
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return raw
        except Exception:
            pass
    dom = select_daily_domain()
    return {
        "as_of": _now_cet().date().isoformat(),
        "domain_id": dom["id"],
        "domain": dom["domain"],
        "subject": f"Vanguard Evening Report — {dom['domain']}",
        "levels": {
            "basics": dom["basics"],
            "intermediate": dom["intermediate"],
            "advanced": dom["advanced"],
            "leverage": dom["leverage"],
        },
        "news": [],
        "markdown": "",
        "provider": "deterministic",
        "history": [],
    }


def _try_llm_synthesis(
    ops_dir: pathlib.Path,
    dom: dict[str, Any],
    news: list[dict[str, str]],
) -> tuple[dict[str, str] | None, str]:
    """Optionally enrich the Basics -> Advanced report with live breakthrough context via free periastra_llm."""
    try:
        import periastra_llm

        if not news:
            return None, "deterministic"
        headlines = "\n".join(f"- [{n['source']} | {n['date']}] {n['title']}: {n['takeaway']}" for n in news[:5])
        sys_p = (
            "You are Vanguard, a Principal Frontier Technologies & Engineering Research Lead writing for a "
            "computational physicist. Produce crisp, zero-hype, mathematically honest technical mastery notes "
            "from Basics to Advanced. Return STRICT JSON with keys: basics, intermediate, advanced, leverage. "
            "Each value 2-4 dense, concrete sentences (plain text, no markdown bullets, no hype words)."
        )
        usr_p = (
            f"Today's Frontier Domain: {dom['domain']}\n"
            f"Latest live breakthroughs retrieved today:\n{headlines}\n\n"
            f"Synthesize today's Basics -> Intermediate -> Advanced -> Engineering Leverage briefing grounded "
            f"in these fresh developments."
        )
        res = periastra_llm.generate_text(
            ops_dir,
            "vanguard-frontier-analyst",
            sys_p,
            usr_p,
            max_tokens=700,
            enforce_style_gate=False,
        )
        if not res or not res.get("text"):
            return None, "deterministic"
        txt = str(res["text"]).strip()
        m = re.search(r"\{.*\}", txt, re.S)
        if not m:
            return None, "deterministic"
        parsed = json.loads(m.group(0))
        if all(isinstance(parsed.get(k), str) and len(parsed[k].strip()) > 30 for k in ("basics", "intermediate", "advanced", "leverage")):
            return (
                {k: parsed[k].strip() for k in ("basics", "intermediate", "advanced", "leverage")},
                f"{res.get('provider', 'llm')}:{res.get('model', '')}",
            )
    except Exception:
        pass
    return None, "deterministic"


def compile_vanguard_evening_report(
    ops_dir: pathlib.Path,
    *,
    target_date: dt.date | None = None,
    allow_network: bool = True,
) -> dict[str, Any]:
    """Fetch live frontier news and compile today's detailed Basics -> Advanced evening report."""
    day = target_date or _now_cet().date()
    day_iso = day.isoformat()
    day_label = day.strftime("%A, %d %b %Y")
    dom = select_daily_domain(day)

    news: list[dict[str, str]] = []
    if allow_network:
        news.extend(fetch_arxiv_frontier(dom["arxiv_query"], max_results=4))
        news.extend(fetch_hn_frontier(dom["hn_query"], max_results=3))
        # Deduplicate by normalized title
        seen: set[str] = set()
        deduped: list[dict[str, str]] = []
        for item in news:
            k = re.sub(r"\W+", "", item["title"].lower())[:48]
            if k and k not in seen:
                seen.add(k)
                deduped.append(item)
        news = deduped[:6]

    llm_levels, provider = (_try_llm_synthesis(ops_dir, dom, news) if allow_network else (None, "deterministic"))
    levels = llm_levels or {
        "basics": dom["basics"],
        "intermediate": dom["intermediate"],
        "advanced": dom["advanced"],
        "leverage": dom["leverage"],
    }

    lines: list[str] = [
        f"# 00 · Ephemeris / Vanguard — Evening Frontier Report ({day_label})",
        f"**Focus Domain:** {dom['domain']}",
        "",
        "## 1. First Principles (Basics)",
        levels["basics"],
        "",
        "## 2. Core Architecture & Governing Mechanics (Intermediate)",
        levels["intermediate"],
        "",
        "## 3. State-of-the-Art & Open Bottlenecks (Advanced)",
        levels["advanced"],
        "",
        "## 4. Engineering & Research Leverage",
        levels["leverage"],
        "",
        "## 5. Today's Live Frontier Radar",
    ]
    if news:
        for n in news:
            lines.append(f"- **[{n['source']} · {n['date']}]** [{n['title']}]({n['url']}) — {n['takeaway']}")
    else:
        lines.append("- Offline compilation mode — live arXiv & frontier engineering links populate automatically on the 18:30 CET cloud run.")

    md = "\n".join(lines).strip()

    prev = load_vanguard_state(ops_dir)
    history = [h for h in (prev.get("history") or []) if h.get("as_of") != day_iso]
    history.append(
        {
            "as_of": day_iso,
            "domain_id": dom["id"],
            "domain": dom["domain"],
            "news_count": len(news),
            "provider": provider,
        }
    )

    payload: dict[str, Any] = {
        "as_of": day_iso,
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "domain_id": dom["id"],
        "domain": dom["domain"],
        "subject": f"18:30 Vanguard Report ({day_label}) — {dom['domain']}",
        "levels": levels,
        "news": news,
        "markdown": md,
        "provider": provider,
        "history": history[-14:],
    }

    ops_dir.mkdir(parents=True, exist_ok=True)
    (ops_dir / "vanguard_daily.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path = ops_dir / "digests" / "vanguard_evening_report.md"
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(md + "\n", encoding="utf-8")
    payload["md_path"] = str(md_path)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periastra Vanguard — Daily Evening Frontier Tech Report (Basics -> Advanced).")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    parser.add_argument("--offline", action="store_true", help="Compile deterministic report without outbound HTTP or Telegram send.")
    args = parser.parse_args(argv)

    rep = compile_vanguard_evening_report(args.ops_dir, allow_network=not args.offline)
    out: dict[str, Any] = {
        "ok": True,
        "as_of": rep["as_of"],
        "domain": rep["domain"],
        "news_count": len(rep["news"]),
        "provider": rep["provider"],
        "md_path": rep["md_path"],
    }
    if not args.offline:
        import periastra_notify

        out["delivery"] = periastra_notify.send_pillar_telegram(
            args.ops_dir, "scientist", rep["subject"], rep["markdown"]
        )
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
