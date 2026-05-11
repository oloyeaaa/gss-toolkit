"""
Tool: registry_build
Purpose: Build the canonical AI Visibility company registry by unioning all
         benchmark-results CSVs across studies and editions, normalising
         schemas, deduping on domain (most recent scan wins).
Inputs:
  --research-root (str) defaults to "research"
  --out-dir (str)       defaults to "research/registry"
Outputs:
  research/registry/companies.csv
  research/registry/companies.json
  research/registry/SOURCES.md (human-readable list of files unioned)
Dependencies: standard library only
API Keys: None
Usage:
  python tools/python/registry_build.py
  python tools/python/registry_build.py --out-dir research/registry
"""

import argparse
import csv
import glob
import json
import os
import sys
from datetime import date

CANONICAL_FIELDS = [
    "company",
    "domain",
    "sector",
    "study",
    "edition",
    "cohort",
    "ai_total_score",
    "ai_citation_presence",
    "ai_entity_recognition",
    "ai_content_structure",
    "ai_citation_breadth",
    "keywords_checked",
    "date_scanned",
    "platforms_tested",
    "source_file",
]


def study_from_path(path: str) -> str:
    """Infer study slug from file path. e.g. research/ai-visibility-uk-law-firms-2026/... -> ai-visibility-uk-law-firms-2026."""
    norm = path.replace("\\", "/")
    parts = norm.split("/")
    if "research" in parts:
        i = parts.index("research")
        if i + 1 < len(parts):
            return parts[i + 1]
    return "unknown"


def edition_from_path(path: str) -> str:
    norm = path.replace("\\", "/")
    if "/editions/" in norm:
        after = norm.split("/editions/", 1)[1]
        return after.split("/")[0]
    return ""


def safe_int(value, default=0):
    try:
        return int((value or "").strip())
    except (ValueError, AttributeError):
        return default


def normalise_row(row: dict, source_file: str) -> dict:
    """Map a row from any known CSV schema to the canonical schema."""
    domain = (row.get("Domain") or row.get("domain") or "").strip().lower()
    if not domain:
        return {}
    return {
        "company": (row.get("Company") or "").strip(),
        "domain": domain,
        "sector": (row.get("Sector") or "").strip(),
        "study": study_from_path(source_file),
        "edition": (row.get("Edition") or edition_from_path(source_file)).strip(),
        "cohort": (row.get("Cohort") or "").strip(),
        "ai_total_score": safe_int(row.get("Total Score (0-100)")),
        "ai_citation_presence": safe_int(row.get("Citation Presence (0-25)")),
        "ai_entity_recognition": safe_int(row.get("Entity Recognition (0-25)")),
        "ai_content_structure": safe_int(row.get("Content Structure (0-25)")),
        "ai_citation_breadth": safe_int(row.get("Citation Breadth (0-25)")),
        "keywords_checked": (row.get("Keywords Checked") or "").strip(),
        "date_scanned": (row.get("Date Scanned") or "").strip(),
        "platforms_tested": (row.get("Platforms Tested") or "").strip(),
        "source_file": source_file.replace("\\", "/"),
    }


def discover_sources(research_root: str) -> list[str]:
    patterns = [
        os.path.join(research_root, "**", "benchmark-results.csv"),
        os.path.join(research_root, "**", "benchmark-results-all.csv"),
    ]
    found = set()
    for pat in patterns:
        for path in glob.glob(pat, recursive=True):
            # Skip the registry's own outputs
            if os.path.normpath("research/registry") in os.path.normpath(path):
                continue
            found.add(os.path.normpath(path))
    # Stable order
    return sorted(found)


def read_source(path: str) -> list[dict]:
    rows = []
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                norm = normalise_row(r, path)
                if norm:
                    rows.append(norm)
    except Exception as e:
        print(f"  ! Skipped {path}: {e}", file=sys.stderr)
    return rows


def dedupe_by_domain_latest(rows: list[dict]) -> list[dict]:
    """Keep the row with the most recent date_scanned per domain.
    Falls back to highest ai_total_score when dates tie or are missing."""
    by_domain: dict[str, dict] = {}
    for r in rows:
        d = r["domain"]
        existing = by_domain.get(d)
        if not existing:
            by_domain[d] = r
            continue
        # Compare: newer date wins, then higher total score
        new_date = r.get("date_scanned") or ""
        old_date = existing.get("date_scanned") or ""
        if new_date > old_date:
            by_domain[d] = r
        elif new_date == old_date and r["ai_total_score"] > existing["ai_total_score"]:
            by_domain[d] = r
    return sorted(by_domain.values(), key=lambda x: x["domain"])


def write_csv(rows: list[dict], path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CANONICAL_FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in CANONICAL_FIELDS})


def write_json(rows: list[dict], path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)


def write_sources_doc(sources: list[str], counts: dict, out_path: str, total: int, dedup: int) -> None:
    today = date.today().isoformat()
    lines = [
        "# AI Visibility Registry - Sources",
        "",
        f"Built: {today}",
        f"Total raw rows unioned: {total}",
        f"Unique domains after dedup: {dedup}",
        "",
        "## Source files",
        "",
    ]
    for s in sources:
        lines.append(f"- `{s.replace(chr(92), '/')}` ({counts.get(s, 0)} rows)")
    lines.append("")
    lines.append("## Schema")
    lines.append("")
    lines.append("Canonical columns: " + ", ".join(f"`{c}`" for c in CANONICAL_FIELDS))
    lines.append("")
    lines.append("## Dedup rule")
    lines.append("")
    lines.append("Within duplicate domains, the row with the most recent `date_scanned` wins. Ties broken by highest `ai_total_score`.")
    lines.append("")
    lines.append("## Adding a new study")
    lines.append("")
    lines.append("Drop a `benchmark-results.csv` (or `benchmark-results-all.csv`) anywhere under `research/<study-name>/` and re-run `python tools/python/registry_build.py`. The build auto-discovers it.")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--research-root", default="research")
    p.add_argument("--out-dir", default=os.path.join("research", "registry"))
    args = p.parse_args()

    sources = discover_sources(args.research_root)
    if not sources:
        sys.exit(f"No benchmark CSVs found under {args.research_root}")

    print(f"Discovered {len(sources)} source files:")
    all_rows: list[dict] = []
    counts: dict = {}
    for s in sources:
        rows = read_source(s)
        counts[s] = len(rows)
        all_rows.extend(rows)
        print(f"  {len(rows):>4}  {s}")

    print(f"\nTotal raw rows: {len(all_rows)}")
    deduped = dedupe_by_domain_latest(all_rows)
    print(f"Unique domains: {len(deduped)}")

    csv_path = os.path.join(args.out_dir, "companies.csv")
    json_path = os.path.join(args.out_dir, "companies.json")
    sources_path = os.path.join(args.out_dir, "SOURCES.md")
    write_csv(deduped, csv_path)
    write_json(deduped, json_path)
    write_sources_doc(sources, counts, sources_path, len(all_rows), len(deduped))
    os.makedirs(os.path.join(args.out_dir, "scans"), exist_ok=True)

    print(f"\nWrote:")
    print(f"  {csv_path}")
    print(f"  {json_path}")
    print(f"  {sources_path}")
    print(f"  {os.path.join(args.out_dir, 'scans')}/  (for future joined scans)")

    # Quick distribution stats
    by_study = {}
    by_sector = {}
    for r in deduped:
        by_study[r["study"]] = by_study.get(r["study"], 0) + 1
        sec = r["sector"] or "(unspecified)"
        by_sector[sec] = by_sector.get(sec, 0) + 1
    print("\nBy study:")
    for k, v in sorted(by_study.items()):
        print(f"  {v:>4}  {k}")
    print(f"\nBy sector ({len(by_sector)} sectors, top 10):")
    for k, v in sorted(by_sector.items(), key=lambda x: -x[1])[:10]:
        print(f"  {v:>4}  {k}")


if __name__ == "__main__":
    main()
