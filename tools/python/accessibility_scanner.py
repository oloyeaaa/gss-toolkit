"""
Tool: accessibility_scanner
Purpose: Score a website's accessibility on the structural signals that also
         drive AI citation (semantic HTML, alt text, landmarks, link clarity).
         Built to test the hypothesis that high AI-visibility sites also score
         well on accessibility -- feeds the May Strategy/Systems posts.
Inputs:
  --url (str)   single URL to scan, e.g. "stripe.com"
  --batch (str) path to CSV with a 'url' column (and optional 'name', 'domain')
  --out (str)   output CSV path (default: outputs/accessibility_<date>.csv)
  --timeout (int) request timeout in seconds (default 15)
Outputs:
  CSV with columns:
    url, fetched, status, total_score (0-100),
    lang_score, title_score, heading_score, alt_score, landmark_score,
    link_score, form_score, skip_score, button_score,
    img_total, img_with_alt, link_total, link_descriptive,
    form_input_total, form_input_labelled, h1_count, has_main, has_nav,
    notes
Dependencies: requests, beautifulsoup4
API Keys: None required
"""

import argparse
import csv
import os
import re
import sys
from datetime import date
from urllib.parse import urlparse, urljoin

import requests
from bs4 import BeautifulSoup

USER_AGENT = (
    "Mozilla/5.0 (compatible; GSS-AccessibilityScanner/1.0; "
    "+https://gtmsignalstudio.com)"
)

VAGUE_LINK_TEXTS = {
    "click here", "click", "here", "read more", "more", "learn more",
    "link", "this link", "this", "read", "details", "info",
}


def normalise_url(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        return ""
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    return raw


def fetch(url: str, timeout: int) -> tuple[str | None, int | None, str | None]:
    try:
        r = requests.get(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*"},
            timeout=timeout,
            allow_redirects=True,
        )
        return r.text, r.status_code, None
    except requests.RequestException as e:
        return None, None, str(e)[:200]


def score_lang(soup: BeautifulSoup) -> tuple[int, dict]:
    html = soup.find("html")
    lang = (html.get("lang") if html else "") or ""
    return (5 if lang.strip() else 0), {"lang": lang.strip()}


def score_title(soup: BeautifulSoup) -> tuple[int, dict]:
    t = soup.find("title")
    text = (t.get_text(strip=True) if t else "") or ""
    bad = (not text) or text.lower() in {"untitled", "document", "home"}
    return (0 if bad else 5), {"title": text[:80]}


def score_headings(soup: BeautifulSoup) -> tuple[int, dict]:
    headings = soup.find_all(re.compile(r"^h[1-6]$"))
    levels = [int(h.name[1]) for h in headings]
    h1s = [h for h in headings if h.name == "h1"]
    score = 0
    # Single h1 (8)
    if len(h1s) == 1:
        score += 8
    elif len(h1s) == 2:
        score += 4
    # h1 has non-empty text (4)
    if h1s and h1s[0].get_text(strip=True):
        score += 4
    # No skipped levels (8) -- e.g. h2 -> h4 with no h3 = skip
    if levels:
        seen = set()
        skipped = False
        prev = 0
        for lvl in levels:
            if prev and lvl > prev + 1:
                skipped = True
                break
            prev = max(prev, lvl)
            seen.add(lvl)
        if not skipped:
            score += 8
    return score, {"h1_count": len(h1s), "heading_count": len(headings)}


def score_alt(soup: BeautifulSoup) -> tuple[int, dict]:
    imgs = soup.find_all("img")
    total = len(imgs)
    if total == 0:
        return 20, {"img_total": 0, "img_with_alt": 0}
    with_alt = 0
    for img in imgs:
        # Decorative images: alt="" with aria-hidden or role="presentation" is OK
        if img.has_attr("alt"):
            alt = (img.get("alt") or "").strip()
            if alt:
                with_alt += 1
            elif (
                img.get("aria-hidden") == "true"
                or img.get("role") == "presentation"
            ):
                with_alt += 1  # intentionally decorative
    pct = with_alt / total
    return round(20 * pct), {"img_total": total, "img_with_alt": with_alt}


def score_landmarks(soup: BeautifulSoup) -> tuple[int, dict]:
    has_main = bool(
        soup.find("main") or soup.find(attrs={"role": "main"})
    )
    has_nav = bool(
        soup.find("nav") or soup.find(attrs={"role": "navigation"})
    )
    has_header = bool(
        soup.find("header") or soup.find(attrs={"role": "banner"})
    )
    has_footer = bool(
        soup.find("footer") or soup.find(attrs={"role": "contentinfo"})
    )
    score = sum(
        3.75 for x in (has_main, has_nav, has_header, has_footer) if x
    )
    return round(score), {
        "has_main": has_main,
        "has_nav": has_nav,
        "has_header": has_header,
        "has_footer": has_footer,
    }


def link_text_of(a) -> str:
    # Prefer aria-label, then visible text, then title, then alt of nested img
    label = (a.get("aria-label") or "").strip()
    if label:
        return label
    text = a.get_text(" ", strip=True)
    if text:
        return text
    title = (a.get("title") or "").strip()
    if title:
        return title
    img = a.find("img")
    if img:
        return (img.get("alt") or "").strip()
    return ""


def score_links(soup: BeautifulSoup) -> tuple[int, dict]:
    links = [a for a in soup.find_all("a") if a.get("href")]
    total = len(links)
    if total == 0:
        return 15, {"link_total": 0, "link_descriptive": 0}
    descriptive = 0
    for a in links:
        text = link_text_of(a).strip().lower()
        if not text:
            continue
        if text in VAGUE_LINK_TEXTS:
            continue
        if len(text) < 3:
            continue
        descriptive += 1
    pct = descriptive / total
    return round(15 * pct), {
        "link_total": total,
        "link_descriptive": descriptive,
    }


def score_forms(soup: BeautifulSoup) -> tuple[int, dict]:
    inputs = soup.find_all(["input", "textarea", "select"])
    inputs = [
        i for i in inputs
        if (i.get("type") or "").lower() not in {"hidden", "submit", "button"}
    ]
    total = len(inputs)
    if total == 0:
        return 10, {"form_input_total": 0, "form_input_labelled": 0}
    labelled = 0
    label_for = {
        (lbl.get("for") or "").strip()
        for lbl in soup.find_all("label")
        if lbl.get("for")
    }
    for inp in inputs:
        if inp.get("aria-label") or inp.get("aria-labelledby"):
            labelled += 1
            continue
        iid = (inp.get("id") or "").strip()
        if iid and iid in label_for:
            labelled += 1
            continue
        # wrapped <label>...<input>...</label>
        if inp.find_parent("label") is not None:
            labelled += 1
            continue
    pct = labelled / total
    return round(10 * pct), {
        "form_input_total": total,
        "form_input_labelled": labelled,
    }


def score_skip_link(soup: BeautifulSoup) -> tuple[int, dict]:
    # Look at the first few links for skip-to-content patterns
    for a in soup.find_all("a", href=True)[:5]:
        href = a["href"].lower()
        text = link_text_of(a).lower()
        if href.startswith("#") and (
            "skip" in text or "main" in text or "content" in text
        ):
            return 5, {"skip_link": True}
    return 0, {"skip_link": False}


def score_buttons(soup: BeautifulSoup) -> tuple[int, dict]:
    btns = soup.find_all("button") + soup.find_all(
        attrs={"role": "button"}
    )
    total = len(btns)
    if total == 0:
        return 5, {"button_total": 0, "button_named": 0}
    named = 0
    for b in btns:
        if b.get("aria-label") or b.get("aria-labelledby"):
            named += 1
            continue
        if b.get_text(strip=True):
            named += 1
            continue
        # icon-only with title
        if b.get("title"):
            named += 1
    pct = named / total
    return round(5 * pct), {"button_total": total, "button_named": named}


def scan(url: str, timeout: int = 15) -> dict:
    url = normalise_url(url)
    html, status, err = fetch(url, timeout)
    base = {
        "url": url,
        "fetched": "yes" if html else "no",
        "status": status,
        "total_score": 0,
        "lang_score": 0,
        "title_score": 0,
        "heading_score": 0,
        "alt_score": 0,
        "landmark_score": 0,
        "link_score": 0,
        "form_score": 0,
        "skip_score": 0,
        "button_score": 0,
        "img_total": 0,
        "img_with_alt": 0,
        "link_total": 0,
        "link_descriptive": 0,
        "form_input_total": 0,
        "form_input_labelled": 0,
        "h1_count": 0,
        "has_main": False,
        "has_nav": False,
        "notes": err or "",
    }
    if not html:
        return base

    soup = BeautifulSoup(html, "html.parser")

    lang_s, lang_d = score_lang(soup)
    title_s, title_d = score_title(soup)
    head_s, head_d = score_headings(soup)
    alt_s, alt_d = score_alt(soup)
    land_s, land_d = score_landmarks(soup)
    link_s, link_d = score_links(soup)
    form_s, form_d = score_forms(soup)
    skip_s, _ = score_skip_link(soup)
    btn_s, _ = score_buttons(soup)

    total = (
        lang_s + title_s + head_s + alt_s + land_s
        + link_s + form_s + skip_s + btn_s
    )

    base.update({
        "total_score": total,
        "lang_score": lang_s,
        "title_score": title_s,
        "heading_score": head_s,
        "alt_score": alt_s,
        "landmark_score": land_s,
        "link_score": link_s,
        "form_score": form_s,
        "skip_score": skip_s,
        "button_score": btn_s,
        "img_total": alt_d["img_total"],
        "img_with_alt": alt_d["img_with_alt"],
        "link_total": link_d["link_total"],
        "link_descriptive": link_d["link_descriptive"],
        "form_input_total": form_d["form_input_total"],
        "form_input_labelled": form_d["form_input_labelled"],
        "h1_count": head_d["h1_count"],
        "has_main": land_d["has_main"],
        "has_nav": land_d["has_nav"],
    })
    return base


FIELDS = [
    "url", "fetched", "status", "total_score",
    "lang_score", "title_score", "heading_score", "alt_score",
    "landmark_score", "link_score", "form_score", "skip_score", "button_score",
    "img_total", "img_with_alt", "link_total", "link_descriptive",
    "form_input_total", "form_input_labelled", "h1_count",
    "has_main", "has_nav", "notes",
]


def write_results(rows: list[dict], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in FIELDS})


def read_batch(path: str) -> list[str]:
    urls = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            url = (row.get("url") or row.get("domain") or row.get("URL") or "").strip()
            if url:
                urls.append(url)
    return urls


def print_single(result: dict) -> None:
    print(f"\nURL: {result['url']}")
    print(f"Status: {result['status']}  Total: {result['total_score']}/100\n")
    print(f"  lang        {result['lang_score']:>3}/5")
    print(f"  title       {result['title_score']:>3}/5")
    print(f"  headings    {result['heading_score']:>3}/20  (h1s: {result['h1_count']})")
    print(f"  alt text    {result['alt_score']:>3}/20  ({result['img_with_alt']}/{result['img_total']} imgs)")
    print(f"  landmarks   {result['landmark_score']:>3}/15  (main: {result['has_main']}, nav: {result['has_nav']})")
    print(f"  links       {result['link_score']:>3}/15  ({result['link_descriptive']}/{result['link_total']} descriptive)")
    print(f"  forms       {result['form_score']:>3}/10  ({result['form_input_labelled']}/{result['form_input_total']} labelled)")
    print(f"  skip link   {result['skip_score']:>3}/5")
    print(f"  buttons     {result['button_score']:>3}/5")
    if result.get("notes"):
        print(f"\nNotes: {result['notes']}")


def main():
    p = argparse.ArgumentParser(description="Accessibility scanner for AI-visibility correlation studies.")
    p.add_argument("--url", help="Single URL to scan")
    p.add_argument("--batch", help="CSV file with a 'url' column")
    p.add_argument("--out", help="Output CSV path")
    p.add_argument("--timeout", type=int, default=15)
    args = p.parse_args()

    if not args.url and not args.batch:
        p.error("Provide --url or --batch")

    today = date.today().isoformat()
    default_out = os.path.join("outputs", f"accessibility_{today}.csv")
    out_path = args.out or default_out

    rows: list[dict] = []
    if args.url:
        result = scan(args.url, timeout=args.timeout)
        print_single(result)
        rows.append(result)
    else:
        urls = read_batch(args.batch)
        print(f"Scanning {len(urls)} URLs...")
        for i, u in enumerate(urls, 1):
            r = scan(u, timeout=args.timeout)
            rows.append(r)
            print(f"  [{i}/{len(urls)}] {r['url']}  ->  {r['total_score']}/100  ({r['notes'] or 'ok'})")

    write_results(rows, out_path)
    print(f"\nWrote {len(rows)} row(s) to {out_path}")


if __name__ == "__main__":
    main()
