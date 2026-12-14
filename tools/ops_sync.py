#!/usr/bin/env python3
"""Sync INSPIRE-HEP metrics/publications, audit PyPI package drift, and export a CV.

Zero external dependencies (Python 3.10+ stdlib only).
Private CV output writes to `.gitignore`-d `ops/cv/` so the git working tree
remains clean for the hourly website autopilot.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = ROOT / "content"
PROFILE_PATH = CONTENT_DIR / "profile.json"
PUBS_PATH = CONTENT_DIR / "publications.json"
PROJECTS_PATH = CONTENT_DIR / "projects.json"
LAB_PATH = CONTENT_DIR / "periastra_lab.json"
OPS_CV_DIR = ROOT / "ops" / "cv"

INSPIRE_AUTHOR_ID = "2052015"
PACKAGES = [
    ("periastra-coolops", ROOT / "periastra-coolops" / "pyproject.toml"),
    ("periastra-rlvr", ROOT / "periastra-rlvr" / "pyproject.toml"),
    ("periastra-guard", ROOT / "periastra-guard" / "pyproject.toml"),
    ("periastra-adjoint-cht", ROOT / "periastra-adjoint-cht" / "pyproject.toml"),
]


def _fetch_json(url: str, timeout: float = 15.0) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "periastra-ops-sync/1.0 (https://www.swapnilsingh.co.in)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _local_pyproject_version(path: pathlib.Path) -> str | None:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    m = re.search(r'(?m)^\s*version\s*=\s*["\']([^"\']+)["\']', text)
    return m.group(1) if m else None


def check_pypi() -> list[dict]:
    report: list[dict] = []
    for name, pyproject in PACKAGES:
        local_ver = _local_pyproject_version(pyproject)
        pypi_ver: str | None = None
        status = "unpublished"
        try:
            data = _fetch_json(f"https://pypi.org/pypi/{name}/json")
            pypi_ver = data.get("info", {}).get("version")
            if local_ver == pypi_ver:
                status = "synced"
            else:
                status = "version_drift"
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                status = "not_on_pypi"
            else:
                status = f"http_{exc.code}"
        except Exception as exc:
            status = f"offline:{type(exc).__name__}"
        report.append(
            {
                "package": name,
                "local_version": local_ver,
                "pypi_version": pypi_ver,
                "status": status,
            }
        )
    return report


def fetch_inspire_summary(author_id: str = INSPIRE_AUTHOR_ID) -> dict:
    q = urllib.parse.quote(f"authors.record.$ref:{author_id}")
    fields = urllib.parse.quote(
        "titles,citation_count,arxiv_eprints,dois,publication_info,earliest_date"
    )
    url = f"https://inspirehep.net/api/literature?size=100&q={q}&fields={fields}"
    payload = _fetch_json(url)
    hits = payload.get("hits", {}).get("hits", [])
    counts: list[int] = []
    papers: list[dict] = []
    for hit in hits:
        meta = hit.get("metadata", {})
        cites = int(meta.get("citation_count") or 0)
        counts.append(cites)
        titles = meta.get("titles") or []
        title = titles[0].get("title", "") if titles else ""
        arxivs = [a.get("value") for a in (meta.get("arxiv_eprints") or []) if a.get("value")]
        dois = [d.get("value").lower() for d in (meta.get("dois") or []) if d.get("value")]
        papers.append(
            {
                "title": title,
                "citations": cites,
                "arxiv": arxivs[0] if arxivs else None,
                "doi": dois[0] if dois else None,
                "earliest_date": meta.get("earliest_date"),
            }
        )
    counts.sort(reverse=True)
    h_index = sum(1 for i, c in enumerate(counts, start=1) if c >= i)
    return {
        "author_id": author_id,
        "checked_on": dt.date.today().isoformat(),
        "total_records": len(hits),
        "citation_sum": sum(counts),
        "h_index": h_index,
        "papers": papers,
    }


def sync_inspire(apply: bool = False) -> dict:
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    pubs = json.loads(PUBS_PATH.read_text(encoding="utf-8"))
    summary = fetch_inspire_summary()

    known_arxiv = set()
    known_doi = set()
    for bucket in ("articles", "preprints", "in_review"):
        for item in pubs.get(bucket, []):
            if item.get("arxiv"):
                known_arxiv.add(str(item["arxiv"]).strip())
            if item.get("doi"):
                known_doi.add(str(item["doi"]).strip().lower())

    missing_records = []
    for p in summary["papers"]:
        if p["arxiv"] and p["arxiv"] in known_arxiv:
            continue
        if p["doi"] and p["doi"] in known_doi:
            continue
        missing_records.append(p)

    old_metrics = dict(profile.get("metrics", {}))
    updated = False
    new_cites = summary["citation_sum"]
    new_h = summary["h_index"]
    month_label = dt.date.today().strftime("%B %Y")

    # Never downgrade metrics if INSPIRE lags Google Scholar; only update upward or on h-index growth.
    if apply:
        metrics = profile.setdefault("metrics", {})
        if new_cites > int(metrics.get("citations", 0)):
            metrics["citations"] = new_cites
            metrics["citations_display"] = f"{(new_cites // 10) * 10}+"
            metrics["as_of"] = month_label
            updated = True
        if new_h > int(metrics.get("h_index", 0)):
            metrics["h_index"] = new_h
            metrics["as_of"] = month_label
            updated = True
        if updated:
            PROFILE_PATH.write_text(
                json.dumps(profile, indent=1, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

    return {
        "checked_on": summary["checked_on"],
        "inspire_total_records": summary["total_records"],
        "inspire_citations": new_cites,
        "inspire_h_index": new_h,
        "profile_citations_before": old_metrics.get("citations"),
        "profile_h_index_before": old_metrics.get("h_index"),
        "profile_updated": updated,
        "unlisted_inspire_records": missing_records,
    }


def export_cv(out_path: pathlib.Path | None = None) -> pathlib.Path:
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    pubs = json.loads(PUBS_PATH.read_text(encoding="utf-8"))
    lab = json.loads(LAB_PATH.read_text(encoding="utf-8"))

    target = out_path or (OPS_CV_DIR / "swapnil_kumar_singh_cv.md")
    target.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = [
        f"# {profile['name']}",
        f"**{profile['title']}** | Florence, Italy (CET) | {profile['email']} | https://www.swapnilsingh.co.in",
        "",
        profile["lede"],
        "",
        "## Technical toolkit",
    ]
    for group in profile.get("toolkit", []):
        lines.append(f"- **{group['area']}:** {group['items']}")

    lines.extend(["", "## Engineering software & verification engines (Periastra Labs)"])
    for portal in lab.get("portals", [])[:4]:
        title = portal["title"].replace("{COOLOPS_VER}", "v0.9.0")
        specs = "; ".join(f"{k}: {v}" for k, v in portal.get("specs", []))
        lines.append(f"- **{title}** (`https://www.swapnilsingh.co.in/{portal['href']}`): {specs}")

    lines.extend(["", "## Engineering experience"])
    for item in profile.get("engineering", []):
        lines.append(
            f"- **{item['role']}**, {item['org']} ({item['place']}, {item['dates']}): {item['text']}"
        )

    lines.extend(["", "## Research appointments"])
    for item in profile.get("appointments", [])[:6]:
        lines.append(
            f"- **{item['role']}**, {item['org']} ({item['place']}, {item['dates']}): {item['text']}"
        )

    lines.extend(["", "## Education"])
    for edu in profile.get("education", []):
        lines.append(f"- **{edu['degree']}**, {edu['place']} ({edu['dates']}): {edu['detail']}")

    lines.extend(["", "## Selected peer-reviewed publications & preprints"])
    selected = [a for a in pubs.get("articles", []) if a.get("selected")] + pubs.get("preprints", [])[:2]
    for pub in selected:
        ref = pub.get("doi") or (f"arXiv:{pub['arxiv']}" if pub.get("arxiv") else "")
        venue = pub.get("venue") or "Preprint"
        lines.append(f"- {pub['title']} ({venue}, {pub['year']}) [{ref}]")

    lines.extend(
        [
            "",
            "## Engagement terms",
            "- Scope, deliverables, and fee structure are defined per technical brief after reviewing geometry, equations, or data.",
            "- Mutual NDA available prior to reviewing proprietary CAD, meshes, or telemetry.",
            "- Full code and model ownership transferred to client upon delivery.",
            f"- Generated automatically from content/*.json on {dt.date.today().isoformat()}.",
            "",
        ]
    )

    target.write_text("\n".join(lines), encoding="utf-8")
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periastra site, INSPIRE, PyPI, and CV sync CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("sync-inspire", help="Fetch INSPIRE-HEP metrics and unlisted papers.")
    p_ins.add_argument("--apply", action="store_true", help="Update content/profile.json metrics if higher.")

    sub.add_parser("check-pypi", help="Compare local package versions with live PyPI.")

    p_cv = sub.add_parser("export-cv", help="Export up-to-date Markdown CV from content/*.json.")
    p_cv.add_argument("--out", type=pathlib.Path, default=None, help="Output file path (default: ops/cv/...).")

    args = parser.parse_args(argv)
    if args.cmd == "sync-inspire":
        result = sync_inspire(apply=args.apply)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "check-pypi":
        print(json.dumps(check_pypi(), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "export-cv":
        path = export_cv(args.out)
        print(json.dumps({"exported": str(path)}, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
