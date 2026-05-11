"""
Tool: accessibility_correlation
Purpose: Join the April AI Visibility benchmark with fresh accessibility scans
         and report whether the two scores correlate. Feeds the May Strategy
         post hypothesis: do high AI-visibility sites also have clean
         accessible HTML?
Inputs:
  --benchmark (str) path to benchmark CSV with Domain + Total Score columns
                    (default: April 2026 edition)
  --sample (str)    one of: all | top-bottom | top | bottom (default: all)
  --n (int)         sample size when --sample is top/bottom/top-bottom
                    (top-bottom takes N from each end, default 10)
  --out (str)       output CSV path
  --timeout (int)   per-request timeout (default 15)
Outputs:
  Combined CSV: domain, sector, ai_score, a11y_score + all sub-scores
  Console: Pearson correlation, group means (top vs bottom AI quartile),
           and a per-axis breakdown.
Dependencies: requests, beautifulsoup4 (from accessibility_scanner)
API Keys: None
"""

import argparse
import csv
import os
import sys
from datetime import date
from statistics import mean, pstdev

sys.path.insert(0, os.path.dirname(__file__))
from accessibility_scanner import scan, FIELDS as A11Y_FIELDS

DEFAULT_BENCHMARK = os.path.join("research", "registry", "companies.csv")


def read_benchmark(path: str) -> list[dict]:
    """Read either the unified registry (lowercase canonical schema) or a
    raw benchmark-results.csv (legacy 'Total Score (0-100)' headers)."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])
        is_registry = "ai_total_score" in cols and "domain" in cols
        for r in reader:
            if is_registry:
                domain = (r.get("domain") or "").strip()
                try:
                    ai = int((r.get("ai_total_score") or "0").strip())
                except ValueError:
                    ai = 0
                company = (r.get("company") or "").strip()
                sector = (r.get("sector") or "").strip()
            else:
                domain = (r.get("Domain") or "").strip()
                try:
                    ai = int((r.get("Total Score (0-100)") or "0").strip())
                except ValueError:
                    ai = 0
                company = (r.get("Company") or "").strip()
                sector = (r.get("Sector") or "").strip()
            if domain:
                rows.append({"company": company, "domain": domain, "sector": sector, "ai_score": ai})
    return rows


def pick_sample(rows: list[dict], mode: str, n: int) -> list[dict]:
    s = sorted(rows, key=lambda r: r["ai_score"])
    if mode == "all":
        return rows
    if mode == "bottom":
        return s[:n]
    if mode == "top":
        return s[-n:]
    if mode == "top-bottom":
        return s[:n] + s[-n:]
    raise ValueError(f"Unknown sample mode: {mode}")


def pearson(xs: list[float], ys: list[float]) -> float:
    if len(xs) < 2 or len(set(xs)) < 2 or len(set(ys)) < 2:
        return 0.0
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = (sum((x - mx) ** 2 for x in xs)) ** 0.5
    dy = (sum((y - my) ** 2 for y in ys)) ** 0.5
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def quartile_means(rows: list[dict]) -> dict:
    valid = [r for r in rows if r["a11y_score"] is not None]
    if len(valid) < 4:
        return {}
    s = sorted(valid, key=lambda r: r["ai_score"])
    q = max(1, len(s) // 4)
    bottom = s[:q]
    top = s[-q:]
    return {
        "bottom_ai_n": len(bottom),
        "bottom_ai_mean_ai": mean(r["ai_score"] for r in bottom),
        "bottom_ai_mean_a11y": mean(r["a11y_score"] for r in bottom),
        "top_ai_n": len(top),
        "top_ai_mean_ai": mean(r["ai_score"] for r in top),
        "top_ai_mean_a11y": mean(r["a11y_score"] for r in top),
    }


COMBINED_FIELDS = [
    "company", "domain", "sector", "ai_score",
    "a11y_score", "fetched", "status",
    "lang_score", "title_score", "heading_score", "alt_score",
    "landmark_score", "link_score", "form_score", "skip_score", "button_score",
    "img_total", "img_with_alt", "link_total", "link_descriptive",
    "form_input_total", "form_input_labelled", "h1_count",
    "has_main", "has_nav", "notes",
]


def main():
    p = argparse.ArgumentParser(description="Join AI visibility benchmark with accessibility scans.")
    p.add_argument("--benchmark", default=DEFAULT_BENCHMARK)
    p.add_argument("--sample", default="all", choices=["all", "top", "bottom", "top-bottom"])
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--out")
    p.add_argument("--timeout", type=int, default=15)
    args = p.parse_args()

    if not os.path.exists(args.benchmark):
        sys.exit(f"Benchmark not found: {args.benchmark}")

    rows = read_benchmark(args.benchmark)
    print(f"Loaded {len(rows)} benchmark rows from {args.benchmark}")
    sample = pick_sample(rows, args.sample, args.n)
    print(f"Sample: {args.sample} ({len(sample)} sites)\n")

    today = date.today().isoformat()
    if args.out:
        out_path = args.out
    elif args.sample == "all":
        out_path = os.path.join("research", "registry", "scans", f"accessibility_{today}.csv")
    else:
        out_path = os.path.join("outputs", f"accessibility_correlation_{args.sample}_{today}.csv")

    combined: list[dict] = []
    for i, r in enumerate(sample, 1):
        scan_r = scan(r["domain"], timeout=args.timeout)
        a11y = scan_r["total_score"] if scan_r["fetched"] == "yes" else None
        merged = {**r, "a11y_score": a11y}
        for k in A11Y_FIELDS:
            if k == "url":
                continue
            if k == "total_score":
                continue
            merged[k] = scan_r.get(k, "")
        combined.append(merged)
        ai_str = f"{r['ai_score']:>3}"
        a11y_str = f"{a11y:>3}" if a11y is not None else " — "
        print(f"  [{i:>3}/{len(sample)}] AI {ai_str}  A11y {a11y_str}  {r['domain']}")

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COMBINED_FIELDS)
        w.writeheader()
        for row in combined:
            w.writerow({k: row.get(k, "") for k in COMBINED_FIELDS})

    print(f"\nWrote {len(combined)} rows to {out_path}")

    pairs = [
        (r["ai_score"], r["a11y_score"])
        for r in combined if r["a11y_score"] is not None
    ]
    print("\n-- Correlation report --")
    print(f"Sites with valid scans: {len(pairs)}/{len(combined)}")
    if len(pairs) < 3:
        print("Not enough data for correlation.")
        return

    xs, ys = zip(*pairs)
    r = pearson(list(xs), list(ys))
    print(f"Pearson r (AI vs A11y): {r:+.3f}")
    print(f"  AI    mean {mean(xs):.1f}  sd {pstdev(xs):.1f}")
    print(f"  A11y  mean {mean(ys):.1f}  sd {pstdev(ys):.1f}")

    qm = quartile_means(combined)
    if qm:
        print("\nBy AI quartile:")
        print(f"  Bottom-quartile AI (n={qm['bottom_ai_n']}): "
              f"AI {qm['bottom_ai_mean_ai']:.1f}  A11y {qm['bottom_ai_mean_a11y']:.1f}")
        print(f"  Top-quartile    AI (n={qm['top_ai_n']}): "
              f"AI {qm['top_ai_mean_ai']:.1f}  A11y {qm['top_ai_mean_a11y']:.1f}")
        delta = qm["top_ai_mean_a11y"] - qm["bottom_ai_mean_a11y"]
        print(f"  A11y delta (top - bottom): {delta:+.1f} pts")

    print("\nPer-axis a11y means (full sample):")
    for axis in ["lang_score", "title_score", "heading_score", "alt_score",
                 "landmark_score", "link_score", "form_score",
                 "skip_score", "button_score"]:
        vals = [r.get(axis) for r in combined if isinstance(r.get(axis), (int, float))]
        if vals:
            print(f"  {axis:<16} {mean(vals):>5.1f}")


if __name__ == "__main__":
    main()
