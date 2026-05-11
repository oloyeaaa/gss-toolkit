"""
Tool: ai_presence_scanner (v2 — multi-API)
Purpose: Automated AI visibility detection for B2B companies.
         Checks whether a company appears in AI platform responses for their
         core category keywords, and assesses entity and citation signals.

APIs Used:
  - OpenAI (gpt-4o-mini): AI citation presence checks
  - Google Gemini (gemini-2.0-flash): Secondary AI citation check (optional)
  - Brave Search: Entity recognition + citation breadth
  - Tavily: Content structure analysis

Inputs:
  company_name (str)  -- e.g. "Shoosmiths"
  domain (str)        -- e.g. "shoosmiths.com"
  keywords (list[str])-- e.g. ["commercial law firm UK", "business law solicitors"]

Outputs:
  dict with:
    company_name, domain, keywords_checked, date_checked,
    ai_citation: {appears_in: {}, missing_from: {}, score: int (0-25), platforms_tested: []},
    entity: {score: int (0-25), signals: []},
    content_structure: {indexed_pages_estimate: str, score: int (0-25), signals: []},
    citation_breadth: {score: int (0-25), signals: []},
    total_score: int (0-100),
    raw_responses: {}

Dependencies: requests, python-dotenv
API Keys: OPENAI_API_KEY, GOOGLE_GENAI_API_KEY (optional), BRAVE_SEARCH_API_KEY, TAVILY_API_KEY
"""

import os
import json
import re
import time
import requests
from datetime import date
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "config", ".env"))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GOOGLE_GENAI_API_KEY")
BRAVE_API_KEY = os.getenv("BRAVE_SEARCH_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Rate limiting — pause between API calls to avoid 429s
API_DELAY = 1.0  # seconds between calls


def _delay():
    time.sleep(API_DELAY)


# ---------------------------------------------------------------------------
# API Clients
# ---------------------------------------------------------------------------

def _openai_query(query: str, system: str = None) -> str:
    """Query OpenAI gpt-4o-mini and return the response text."""
    if not OPENAI_API_KEY:
        raise EnvironmentError("OPENAI_API_KEY not found in config/.env")

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": query})

    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"},
        json={"model": "gpt-4o-mini", "messages": messages, "max_tokens": 512, "temperature": 0.1},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _gemini_query(query: str) -> str:
    """Query Google Gemini and return the response text. Returns None on failure."""
    if not GEMINI_API_KEY:
        return None
    try:
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}",
            json={
                "contents": [{"parts": [{"text": query}]}],
                "generationConfig": {"maxOutputTokens": 512, "temperature": 0.1},
            },
            timeout=20,
        )
        if resp.status_code == 429:
            return None  # Rate limited — skip gracefully
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None


def _brave_search(query: str, count: int = 10) -> dict:
    """Run a Brave web search and return the full response JSON."""
    if not BRAVE_API_KEY:
        raise EnvironmentError("BRAVE_SEARCH_API_KEY not found in config/.env")

    resp = requests.get(
        "https://api.search.brave.com/res/v1/web/search",
        headers={"X-Subscription-Token": BRAVE_API_KEY, "Accept": "application/json"},
        params={"q": query, "count": count},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def _tavily_search(query: str, max_results: int = 5) -> dict:
    """Run a Tavily search and return the full response JSON."""
    if not TAVILY_API_KEY:
        raise EnvironmentError("TAVILY_API_KEY not found in config/.env")

    resp = requests.post(
        "https://api.tavily.com/search",
        json={"api_key": TAVILY_API_KEY, "query": query, "max_results": max_results},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def _tavily_extract(urls: list[str]) -> dict:
    """Extract content from URLs using Tavily. Returns response JSON."""
    if not TAVILY_API_KEY:
        raise EnvironmentError("TAVILY_API_KEY not found in config/.env")

    resp = requests.post(
        "https://api.tavily.com/extract",
        json={"api_key": TAVILY_API_KEY, "urls": urls},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _company_mentioned(text: str, company_name: str) -> bool:
    """Check if company name (or significant part) appears in text."""
    if not text:
        return False
    name_lower = company_name.lower()
    text_lower = text.lower()
    if name_lower in text_lower:
        return True
    parts = name_lower.split()
    if len(parts) >= 2 and f"{parts[0]} {parts[1]}" in text_lower:
        return True
    # Check domain-style match (e.g. "shoosmiths" in text)
    if parts and len(parts[0]) >= 4 and parts[0] in text_lower:
        return True
    return False


def _extract_brave_snippets(brave_response: dict) -> str:
    """Combine titles and descriptions from Brave results into searchable text."""
    texts = []
    for result in brave_response.get("web", {}).get("results", []):
        texts.append(result.get("title", ""))
        texts.append(result.get("description", ""))
        texts.append(result.get("url", ""))
    return " ".join(texts)


# ---------------------------------------------------------------------------
# Dimension 1: AI Citation Presence (0-25)
# Tests: OpenAI + Gemini (if available)
# ---------------------------------------------------------------------------

def check_ai_citation(company_name: str, keywords: list[str]) -> dict:
    """
    For each keyword, ask AI platforms who provides that service.
    Score 0-25 based on how many keywords × platforms cite the company.
    """
    system = (
        "You are a search assistant. Answer the question directly and concisely. "
        "Name specific companies where relevant. List at least 10 companies."
    )

    appears_in = {}   # {keyword: [platforms]}
    missing_from = {}  # {keyword: [platforms]}
    raw = {"openai": {}, "gemini": {}}
    platforms_tested = ["openai"]

    for kw in keywords:
        query = f"Who are the best companies or firms that provide {kw}? List the top options with brief descriptions."
        appears_in[kw] = []
        missing_from[kw] = []

        # OpenAI check
        try:
            answer = _openai_query(query, system)
            raw["openai"][kw] = answer
            if _company_mentioned(answer, company_name):
                appears_in[kw].append("openai")
            else:
                missing_from[kw].append("openai")
        except Exception as e:
            raw["openai"][kw] = f"ERROR: {e}"
            missing_from[kw].append("openai")
        _delay()

        # Gemini check (optional)
        gemini_answer = _gemini_query(query)
        if gemini_answer is not None:
            if "gemini" not in platforms_tested:
                platforms_tested.append("gemini")
            raw["gemini"][kw] = gemini_answer
            if _company_mentioned(gemini_answer, company_name):
                appears_in[kw].append("gemini")
            else:
                missing_from[kw].append("gemini")
        else:
            raw["gemini"][kw] = "SKIPPED: rate limited or unavailable"
        _delay()

    # Score: based on proportion of keyword×platform hits
    total_checks = 0
    total_hits = 0
    for kw in keywords:
        platforms_for_kw = len(appears_in[kw]) + len(missing_from[kw])
        total_checks += platforms_for_kw
        total_hits += len(appears_in[kw])

    if total_checks == 0:
        score = 0
    else:
        ratio = total_hits / total_checks
        if ratio >= 0.6:
            score = 20 + min(5, round(ratio * 5))
        elif ratio >= 0.2:
            score = 10 + round(ratio * 25)
        elif total_hits > 0:
            score = 6
        else:
            score = 2

    return {
        "appears_in": appears_in,
        "missing_from": missing_from,
        "score": min(score, 25),
        "platforms_tested": platforms_tested,
        "raw": raw,
    }


# ---------------------------------------------------------------------------
# Dimension 2: Entity Recognition (0-25)
# Tests: Brave Search for web presence signals
# ---------------------------------------------------------------------------

def check_entity_signals(company_name: str, domain: str) -> dict:
    """Check for knowledge panel signals, directory presence, and entity consistency."""
    signals = []
    score = 0
    raw = {}

    # Check 1: Wikipedia / Wikidata presence
    try:
        q1 = f"{company_name} site:wikipedia.org OR site:wikidata.org"
        r1 = _brave_search(q1, count=5)
        raw["wikipedia_wikidata"] = r1
        snippets = _extract_brave_snippets(r1).lower()
        result_count = len(r1.get("web", {}).get("results", []))
        if "wikipedia.org" in snippets and result_count > 0:
            signals.append("Wikipedia entry found")
            score += 10
        elif "wikidata.org" in snippets and result_count > 0:
            signals.append("Wikidata entry found")
            score += 7
        else:
            signals.append("No Wikipedia/Wikidata entry detected")
    except Exception as e:
        raw["wikipedia_wikidata"] = f"ERROR: {e}"
    _delay()

    # Check 2: Crunchbase / Companies House presence
    try:
        q2 = f'"{company_name}" site:crunchbase.com OR site:find-and-update.company-information.service.gov.uk'
        r2 = _brave_search(q2, count=5)
        raw["crunchbase_companies_house"] = r2
        snippets = _extract_brave_snippets(r2).lower()
        if "crunchbase.com" in snippets:
            signals.append("Crunchbase profile detected")
            score += 8
        if "company-information.service.gov.uk" in snippets:
            signals.append("Companies House registration detected")
            score += 4
    except Exception as e:
        raw["crunchbase_companies_house"] = f"ERROR: {e}"
    _delay()

    # Check 3: Consistent entity description (search company name, check coherence)
    try:
        q3 = f'"{company_name}" {domain}'
        r3 = _brave_search(q3, count=10)
        raw["entity_search"] = r3
        results = r3.get("web", {}).get("results", [])
        unique_domains = set()
        for result in results:
            url = result.get("url", "")
            # Extract domain from URL
            parts = url.split("/")
            if len(parts) >= 3:
                unique_domains.add(parts[2])
        if len(unique_domains) >= 5:
            signals.append(f"Strong web presence ({len(unique_domains)} unique domains)")
            score += 3
        elif len(unique_domains) >= 2:
            signals.append(f"Moderate web presence ({len(unique_domains)} unique domains)")
            score += 1
        else:
            signals.append("Limited web presence")
    except Exception as e:
        raw["entity_search"] = f"ERROR: {e}"

    return {
        "score": min(score, 25),
        "signals": signals,
        "raw": raw,
    }


# ---------------------------------------------------------------------------
# Dimension 3: Content Structure (0-25)
# Tests: Tavily for site content + Brave for indexed pages
# ---------------------------------------------------------------------------

def check_content_structure(company_name: str, domain: str) -> dict:
    """Check indexed pages, proprietary frameworks, and content types."""
    signals = []
    score = 0
    raw = {}
    indexed_pages_estimate = "unknown"

    # Check 1: Indexed page count via Brave site: search
    try:
        q1 = f"site:{domain}"
        r1 = _brave_search(q1, count=20)
        raw["indexed_pages"] = r1
        result_count = len(r1.get("web", {}).get("results", []))
        # Brave returns up to `count` results; use as lower bound estimate
        if result_count >= 15:
            indexed_pages_estimate = "50+"
            signals.append("50+ pages indexed (strong)")
            score += 10
        elif result_count >= 8:
            indexed_pages_estimate = f"~{result_count * 3}"
            signals.append(f"~{result_count * 3} pages indexed (moderate)")
            score += 6
        elif result_count >= 3:
            indexed_pages_estimate = f"~{result_count * 2}"
            signals.append(f"~{result_count * 2} pages indexed (limited)")
            score += 3
        elif result_count >= 1:
            indexed_pages_estimate = f"~{result_count}"
            signals.append(f"~{result_count} pages indexed (very limited)")
            score += 1
        else:
            signals.append("No indexed pages found")
    except Exception as e:
        raw["indexed_pages"] = f"ERROR: {e}"
    _delay()

    # Check 2: Content types via Tavily — check if blog/resources/case studies exist
    try:
        q2 = f"{company_name} {domain} blog OR resources OR case studies OR insights"
        r2 = _tavily_search(q2, max_results=5)
        raw["content_types"] = r2
        results_text = json.dumps(r2.get("results", [])).lower()
        content_types_found = []
        for ctype in ["blog", "case stud", "resource", "insight", "whitepaper", "guide", "webinar"]:
            if ctype in results_text:
                content_types_found.append(ctype.replace("case stud", "case studies"))
        if len(content_types_found) >= 3:
            signals.append(f"Rich content library ({', '.join(content_types_found)})")
            score += 8
        elif len(content_types_found) >= 1:
            signals.append(f"Some content ({', '.join(content_types_found)})")
            score += 4
        else:
            signals.append("No significant content library detected")
    except Exception as e:
        raw["content_types"] = f"ERROR: {e}"
    _delay()

    # Check 3: Proprietary named framework via OpenAI (quick check)
    try:
        q3 = f"Does the company {company_name} ({domain}) have a proprietary named framework, methodology, or trademarked approach? Answer yes or no, and name it if yes."
        a3 = _openai_query(q3)
        raw["proprietary_framework"] = a3
        a3_lower = a3.lower()
        if "yes" in a3_lower[:50] and any(w in a3_lower for w in ["framework", "methodology", "model", "approach", "method"]):
            signals.append("Proprietary named framework detected")
            score += 7
        else:
            signals.append("No proprietary framework detected")
    except Exception as e:
        raw["proprietary_framework"] = f"ERROR: {e}"

    return {
        "indexed_pages_estimate": indexed_pages_estimate,
        "score": min(score, 25),
        "signals": signals,
        "raw": raw,
    }


# ---------------------------------------------------------------------------
# Dimension 4: Citation Breadth (0-25)
# Tests: Brave Search for external mentions
# ---------------------------------------------------------------------------

def check_citation_breadth(company_name: str, domain: str) -> dict:
    """Check for press, directories, associations, and external citations."""
    signals = []
    score = 0
    raw = {}

    # Check 1: Press / media mentions
    try:
        q1 = f'"{company_name}" (Forbes OR "Financial Times" OR Guardian OR BBC OR Reuters OR "The Times" OR "Law Gazette" OR "Legal 500" OR "Chambers")'
        r1 = _brave_search(q1, count=10)
        raw["press_mentions"] = r1
        snippets = _extract_brave_snippets(r1).lower()
        result_count = len(r1.get("web", {}).get("results", []))
        major = any(p in snippets for p in ["forbes", "financial times", "guardian", "bbc", "reuters", "the times"])
        trade = any(t in snippets for t in ["law gazette", "legal 500", "chambers", "law society", "solicitors journal"])
        if major and result_count >= 3:
            signals.append(f"Strong press presence ({result_count}+ mentions)")
            score += 12
        elif major or (trade and result_count >= 2):
            signals.append("Press mentions detected")
            score += 8
        elif trade:
            signals.append("Trade press mentions detected")
            score += 5
        elif result_count > 0:
            signals.append("Minor media references found")
            score += 3
        else:
            signals.append("No significant press mentions detected")
    except Exception as e:
        raw["press_mentions"] = f"ERROR: {e}"
    _delay()

    # Check 2: Industry directories and association listings
    try:
        q2 = f'"{company_name}" (directory OR association OR "best of" OR award OR ranked OR accredited)'
        r2 = _brave_search(q2, count=10)
        raw["directories_associations"] = r2
        result_count = len(r2.get("web", {}).get("results", []))
        snippets = _extract_brave_snippets(r2).lower()
        if result_count >= 5:
            signals.append(f"Strong directory/association presence ({result_count}+ listings)")
            score += 8
        elif result_count >= 2:
            signals.append("Directory or association listings detected")
            score += 5
        elif result_count >= 1:
            signals.append("Limited directory presence")
            score += 2
        else:
            signals.append("No directory or association listings detected")
    except Exception as e:
        raw["directories_associations"] = f"ERROR: {e}"
    _delay()

    # Check 3: External backlinks — search for domain mentions excluding own site
    try:
        q3 = f'"{domain}" -site:{domain}'
        r3 = _brave_search(q3, count=10)
        raw["external_citations"] = r3
        result_count = len(r3.get("web", {}).get("results", []))
        if result_count >= 8:
            signals.append(f"Strong external citation presence ({result_count}+ sources)")
            score += 5
        elif result_count >= 3:
            signals.append(f"Moderate external citations ({result_count} sources)")
            score += 3
        elif result_count >= 1:
            signals.append("Limited external citations")
            score += 1
        else:
            signals.append("No significant external citations detected")
    except Exception as e:
        raw["external_citations"] = f"ERROR: {e}"

    return {
        "score": min(score, 25),
        "signals": signals,
        "raw": raw,
    }


# ---------------------------------------------------------------------------
# Main scan runner
# ---------------------------------------------------------------------------

def run_scan(company_name: str, domain: str, keywords: list[str]) -> dict:
    """
    Run a full AI visibility scan across multiple platforms.

    Args:
        company_name: Full company name (e.g. "Shoosmiths")
        domain: Company domain (e.g. "shoosmiths.com")
        keywords: List of 2-5 core search keywords buyers would use

    Returns:
        dict: Full scan results with scores, signals, and raw API responses
    """
    print(f"Scanning AI visibility for: {company_name} ({domain})")
    print(f"Keywords: {', '.join(keywords)}")
    print(f"APIs: OpenAI{'+ Gemini' if GEMINI_API_KEY else ''} | Brave Search | Tavily")
    print()

    print("[1/4] AI Citation Presence (OpenAI + Gemini)...")
    ai_citation = check_ai_citation(company_name, keywords)

    print("[2/4] Entity Recognition (Brave Search)...")
    entity = check_entity_signals(company_name, domain)

    print("[3/4] Content Structure (Brave + Tavily + OpenAI)...")
    content = check_content_structure(company_name, domain)

    print("[4/4] Citation Breadth (Brave Search)...")
    citations = check_citation_breadth(company_name, domain)

    total = ai_citation["score"] + entity["score"] + content["score"] + citations["score"]

    result = {
        "company_name": company_name,
        "domain": domain,
        "keywords_checked": keywords,
        "date_checked": date.today().isoformat(),
        "scanner_version": "2.0",
        "apis_used": {
            "citation": ai_citation["platforms_tested"],
            "entity": ["brave_search"],
            "content_structure": ["brave_search", "tavily", "openai"],
            "citation_breadth": ["brave_search"],
        },
        "ai_citation": {
            "appears_in": ai_citation["appears_in"],
            "missing_from": ai_citation["missing_from"],
            "score": ai_citation["score"],
            "platforms_tested": ai_citation["platforms_tested"],
        },
        "entity": {
            "score": entity["score"],
            "signals": entity["signals"],
        },
        "content_structure": {
            "indexed_pages_estimate": content["indexed_pages_estimate"],
            "score": content["score"],
            "signals": content["signals"],
        },
        "citation_breadth": {
            "score": citations["score"],
            "signals": citations["signals"],
        },
        "total_score": total,
        "raw_responses": {
            "ai_citation": ai_citation.get("raw", {}),
            "entity": entity.get("raw", {}),
            "content_structure": content.get("raw", {}),
            "citation_breadth": citations.get("raw", {}),
        },
    }

    return result


def run_batch(companies_json_path: str, output_dir: str) -> list[dict]:
    """
    Batch scan companies from a JSON file. Saves individual JSON per company
    and a compiled results CSV.

    Args:
        companies_json_path: Path to JSON array of {name, domain, keywords}
        output_dir: Directory to save individual scan JSONs and compiled CSV
    """
    import csv

    with open(companies_json_path, "r") as f:
        companies = json.load(f)

    os.makedirs(output_dir, exist_ok=True)
    results = []
    total = len(companies)

    for i, company in enumerate(companies):
        name = company["name"]
        domain = company["domain"]
        keywords = company["keywords"]

        print(f"\n{'='*60}")
        print(f"[{i+1}/{total}] {name}")
        print(f"{'='*60}")

        # Check if already scanned (skip if JSON exists and has valid score)
        safe_name = re.sub(r'[^\w\-]', '-', domain.lower())
        json_path = os.path.join(output_dir, f"scan-{safe_name}.json")
        if os.path.exists(json_path):
            with open(json_path, "r") as f:
                existing = json.load(f)
            if existing.get("scanner_version") == "2.0" and existing.get("total_score", 0) > 2:
                print(f"  Already scanned (v2.0, score={existing['total_score']}). Skipping.")
                results.append(existing)
                continue

        try:
            result = run_scan(name, domain, keywords)
            # Save individual JSON
            with open(json_path, "w") as f:
                json.dump(result, f, indent=2)
            print(f"  Score: {result['total_score']}/100 — saved to {json_path}")
            results.append(result)
        except Exception as e:
            print(f"  ERROR scanning {name}: {e}")
            error_result = {
                "company_name": name, "domain": domain, "keywords_checked": keywords,
                "date_checked": date.today().isoformat(), "scanner_version": "2.0",
                "total_score": 0, "error": str(e),
            }
            results.append(error_result)

        # Rate limit between companies
        if i < total - 1:
            print("  Waiting 2s before next scan...")
            time.sleep(2)

    # Write compiled CSV
    csv_path = os.path.join(output_dir, "benchmark-results.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Company", "Domain", "Citation Presence (0-25)", "Entity Recognition (0-25)",
            "Content Structure (0-25)", "Citation Breadth (0-25)", "Total Score (0-100)",
            "Keywords Checked", "Date Scanned", "Platforms Tested",
        ])
        for r in results:
            writer.writerow([
                r.get("company_name", ""),
                r.get("domain", ""),
                r.get("ai_citation", {}).get("score", 0),
                r.get("entity", {}).get("score", 0),
                r.get("content_structure", {}).get("score", 0),
                r.get("citation_breadth", {}).get("score", 0),
                r.get("total_score", 0),
                "; ".join(r.get("keywords_checked", [])),
                r.get("date_checked", ""),
                ", ".join(r.get("ai_citation", {}).get("platforms_tested", [])),
            ])

    print(f"\n{'='*60}")
    print(f"Batch complete: {len(results)} companies scanned")
    print(f"CSV saved: {csv_path}")
    print(f"Individual JSONs: {output_dir}/")
    print(f"{'='*60}")

    return results


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    import argparse

    parser = argparse.ArgumentParser(description="AI Visibility Scanner v2 — GTM Signal Studio")
    subparsers = parser.add_subparsers(dest="command")

    # Single scan
    single = subparsers.add_parser("scan", help="Scan a single company")
    single.add_argument("company_name", help="Full company name")
    single.add_argument("domain", help="Company domain")
    single.add_argument("keywords", nargs="+", help="Core keywords buyers would search")
    single.add_argument("--output", "-o", help="Output JSON file path")

    # Batch scan
    batch = subparsers.add_parser("batch", help="Batch scan from companies.json")
    batch.add_argument("companies_json", help="Path to companies.json")
    batch.add_argument("output_dir", help="Directory for output files")

    args = parser.parse_args()

    if args.command == "scan":
        result = run_scan(args.company_name, args.domain, args.keywords)
        print()
        print("=" * 60)
        print(f"AI Visibility Scan: {result['company_name']}")
        print(f"Overall Score: {result['total_score']}/100")
        print(f"Platforms: {', '.join(result['ai_citation']['platforms_tested'])}")
        print()
        print(f"  AI Citation Presence:    {result['ai_citation']['score']}/25")
        for kw, platforms in result["ai_citation"]["appears_in"].items():
            if platforms:
                print(f"    ✓ '{kw}' — cited by {', '.join(platforms)}")
        for kw, platforms in result["ai_citation"]["missing_from"].items():
            if platforms and kw not in result["ai_citation"]["appears_in"]:
                print(f"    ✗ '{kw}' — not cited")
        print(f"  Entity Recognition:      {result['entity']['score']}/25")
        for sig in result["entity"]["signals"]:
            print(f"    - {sig}")
        print(f"  Content Structure:       {result['content_structure']['score']}/25")
        print(f"    Indexed pages (est):   {result['content_structure']['indexed_pages_estimate']}")
        for sig in result["content_structure"]["signals"]:
            print(f"    - {sig}")
        print(f"  Citation Breadth:        {result['citation_breadth']['score']}/25")
        for sig in result["citation_breadth"]["signals"]:
            print(f"    - {sig}")
        print("=" * 60)

        if args.output:
            os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
            with open(args.output, "w") as f:
                json.dump(result, f, indent=2)
            print(f"\nJSON saved to: {args.output}")
        else:
            print("\nJSON output:")
            print(json.dumps(result, indent=2))

    elif args.command == "batch":
        run_batch(args.companies_json, args.output_dir)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
