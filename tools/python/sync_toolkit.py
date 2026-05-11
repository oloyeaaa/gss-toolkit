"""
sync_toolkit.py — Mirror curated GSS skills + tools into the public gss-toolkit repo
and generate catalog.json consumed by /toolkit on gtmsignalstudio.com.

Run from anywhere:
    python tools/python/sync_toolkit.py

What it does:
  1. Scans .claude/skills/*/SKILL.md, parses YAML frontmatter
  2. Scans tools/python/*.py and tools/extensions/*
  3. Filters out moat / proprietary items
  4. Writes catalog.json to:
        - <gss>/tools/python/toolkit-catalog.json (canonical)
        - <web>/src/data/toolkit-catalog.json (consumed by /toolkit page)
  5. Copies included files into <gss>/../gss-toolkit-staging/
       skills/<name>/SKILL.md + supporting files
       tools/python/<name>.py
       tools/extensions/<name>/
       README.md (auto-generated)
  6. Prints next-step git commands

Categories (from skill prefix):
  cm- = Content
  ri- = Research
  so- = Sales & Outreach
  fo- = Founder Ops
  bi- = Business Intelligence
  pe- = Platform Engineering
"""
from __future__ import annotations

import json
import re
import shutil
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

GSS_ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = GSS_ROOT / ".claude" / "skills"
PY_DIR = GSS_ROOT / "tools" / "python"
EXT_DIR = GSS_ROOT / "tools" / "extensions"

STAGING_DIR = GSS_ROOT.parent / "gss-toolkit-staging"
WEB_ROOT = GSS_ROOT.parent / "gtmsignalstudio-web"
WEB_CATALOG = WEB_ROOT / "src" / "data" / "toolkit-catalog.json"
GSS_CATALOG = PY_DIR / "toolkit-catalog.json"

PUBLIC_REPO_URL = "https://github.com/oloyeaaa/gss-toolkit"

# Moat — keep private
SKILL_EXCLUDE = {
    "ri-citation-scope",
    "so-sales-team",
    "so-signal-stack-blueprint",
}

# Python tools to exclude (proprietary integrations, internal helpers)
PY_EXCLUDE = {
    # Internal / one-off scripts
    "_format_transcript.py",
    "_generate_week04may_charts.py",
    "_generate_week27_charts.py",
    "_vtt_to_transcript.py",
    # Proprietary / private base integrations
    "airtable_push.py",
    "push_campaign_tracker.py",
    "signal_report_push.py",
    "signal_stack_blueprint_pdf.py",
    # Citation Scope engine (moat)
    "citation_scope.py",
    "citation_scope_airtable.py",
    "citation_scope_analyzer.py",
    "citation_scope_clients.py",
    "citation_scope_intelligence.py",
    "citation_scope_prompts.py",
    "citation_scope_report_pdf.py",
    "citation_supply_chain.py",
}

CATEGORY_LABELS = {
    "cm": "Content",
    "ri": "Research",
    "so": "Sales & Outreach",
    "fo": "Founder Ops",
    "bi": "Business Intelligence",
    "pe": "Platform Engineering",
}

# ---------------------------------------------------------------------------
# Frontmatter parser (no PyYAML dependency)
# ---------------------------------------------------------------------------

FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def parse_frontmatter(text: str) -> dict:
    """Minimal YAML-ish parser sufficient for SKILL.md (name + description)."""
    m = FM_RE.match(text)
    if not m:
        return {}
    body = m.group(1)
    out: dict = {}
    key = None
    buf: list[str] = []
    for line in body.splitlines():
        if re.match(r"^[a-zA-Z_][a-zA-Z0-9_-]*\s*:", line):
            if key is not None:
                out[key] = " ".join(s.strip() for s in buf).strip()
            k, _, v = line.partition(":")
            key = k.strip()
            v = v.strip()
            if v.startswith(">") or v.startswith("|"):
                buf = []
            else:
                buf = [v] if v else []
        elif key is not None:
            buf.append(line.strip())
    if key is not None:
        out[key] = " ".join(s.strip() for s in buf).strip()
    return out


def extract_triggers(description: str) -> list[str]:
    """Pull quoted trigger phrases out of a SKILL.md description."""
    triggers = re.findall(r'"([^"]+)"', description)
    # De-dupe, preserve order
    seen, out = set(), []
    for t in triggers:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------


def build_skill_entries() -> list[dict]:
    entries: list[dict] = []
    for skill_dir in sorted(SKILLS_DIR.iterdir()):
        if not skill_dir.is_dir():
            continue
        if skill_dir.name in SKILL_EXCLUDE:
            continue
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            continue
        text = skill_md.read_text(encoding="utf-8", errors="ignore")
        fm = parse_frontmatter(text)
        prefix = skill_dir.name.split("-", 1)[0]
        description = fm.get("description", "")
        # Strip trailing trigger sentence for cleaner display
        clean_desc = re.split(r"\s*Triggers? on:?\s*", description, maxsplit=1)[0].strip()
        entries.append(
            {
                "id": skill_dir.name,
                "kind": "skill",
                "name": fm.get("name", skill_dir.name),
                "slug": skill_dir.name,
                "category": CATEGORY_LABELS.get(prefix, "Other"),
                "category_key": prefix,
                "description": clean_desc or description,
                "triggers": extract_triggers(description)[:5],
                "github_url": f"{PUBLIC_REPO_URL}/tree/main/skills/{skill_dir.name}",
            }
        )
    return entries


def build_python_entries() -> list[dict]:
    entries: list[dict] = []
    for py in sorted(PY_DIR.glob("*.py")):
        if py.name in PY_EXCLUDE or py.name.startswith("_"):
            continue
        text = py.read_text(encoding="utf-8", errors="ignore")
        # Grab module docstring first line(s) as description
        doc = ""
        m = re.search(r'^\s*"""(.*?)"""', text, re.DOTALL)
        if m:
            doc = m.group(1).strip().splitlines()[0].strip()
        if not doc:
            # Fall back to first comment block
            for line in text.splitlines()[:20]:
                if line.startswith("# ") and len(line) > 4:
                    doc = line.lstrip("# ").strip()
                    break
        entries.append(
            {
                "id": py.stem,
                "kind": "cli",
                "name": py.stem,
                "slug": py.stem,
                "category": "Python CLI",
                "category_key": "cli",
                "description": doc or f"Python CLI: {py.stem}",
                "triggers": [],
                "github_url": f"{PUBLIC_REPO_URL}/blob/main/tools/python/{py.name}",
            }
        )
    return entries


def build_extension_entries() -> list[dict]:
    entries: list[dict] = []
    if not EXT_DIR.exists():
        return entries
    for ext in sorted(EXT_DIR.iterdir()):
        if not ext.is_dir():
            continue
        readme = ext / "README.md"
        desc = f"Chrome extension: {ext.name}"
        if readme.exists():
            text = readme.read_text(encoding="utf-8", errors="ignore")
            for line in text.splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    desc = line
                    break
        entries.append(
            {
                "id": ext.name,
                "kind": "extension",
                "name": ext.name,
                "slug": ext.name,
                "category": "Chrome Extension",
                "category_key": "extension",
                "description": desc,
                "triggers": [],
                "github_url": f"{PUBLIC_REPO_URL}/tree/main/extensions/{ext.name}",
            }
        )
    return entries


# ---------------------------------------------------------------------------
# Staging
# ---------------------------------------------------------------------------


def stage_files(entries: list[dict]) -> None:
    if STAGING_DIR.exists():
        # Wipe only our managed subfolders to preserve .git
        for sub in ("skills", "tools", "extensions"):
            p = STAGING_DIR / sub
            if p.exists():
                shutil.rmtree(p)
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    (STAGING_DIR / "skills").mkdir(exist_ok=True)
    (STAGING_DIR / "tools" / "python").mkdir(parents=True, exist_ok=True)
    (STAGING_DIR / "extensions").mkdir(exist_ok=True)

    # Patterns to redact from text files in staging (kept generic for public repo)
    redactions = [
        (re.compile(r"app[A-Z0-9]{14}", re.I), "appXXXXXXXXXXXXXX"),
        (re.compile(r"tbl[A-Z0-9]{14}", re.I), "tblXXXXXXXXXXXXXX"),
        (re.compile(r"\(tbl[A-Z0-9]{14}\)", re.I), ""),
        (re.compile(r"\(app[A-Z0-9]{14}\)", re.I), ""),
        (re.compile(r"you@example.com"']*"), "you@example.com"),
        (re.compile(r"C:\\Users\\Oloye\\[^\s\"'`]*"), "<your-path>"),
        (re.compile(r"<your-path>"'`]*"), "<your-path>"),
    ]

    def redact_text_files(root: Path) -> None:
        for p in root.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in {".md", ".txt", ".json", ".py", ".js", ".ts", ".html"}:
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            new = text
            for pat, repl in redactions:
                new = pat.sub(repl, new)
            if new != text:
                p.write_text(new, encoding="utf-8")

    ignore = shutil.ignore_patterns(
        ".venv", "venv", "__pycache__", "node_modules",
        "*.pyc", ".DS_Store", ".env", ".env.*",
    )
    for e in entries:
        if e["kind"] == "skill":
            src = SKILLS_DIR / e["slug"]
            dst = STAGING_DIR / "skills" / e["slug"]
            shutil.copytree(src, dst, ignore=ignore)
        elif e["kind"] == "cli":
            src = PY_DIR / f"{e['slug']}.py"
            dst = STAGING_DIR / "tools" / "python" / f"{e['slug']}.py"
            shutil.copy2(src, dst)
        elif e["kind"] == "extension":
            src = EXT_DIR / e["slug"]
            dst = STAGING_DIR / "extensions" / e["slug"]
            shutil.copytree(src, dst, ignore=ignore)

    redact_text_files(STAGING_DIR)

    # Copy catalog + write README
    (STAGING_DIR / "catalog.json").write_text(
        json.dumps({"generated_at": datetime.utcnow().isoformat() + "Z", "items": entries}, indent=2),
        encoding="utf-8",
    )
    (STAGING_DIR / "README.md").write_text(build_readme(entries), encoding="utf-8")
    (STAGING_DIR / "LICENSE").write_text(MIT_LICENSE, encoding="utf-8")


def build_readme(entries: list[dict]) -> str:
    by_cat: dict[str, list[dict]] = {}
    for e in entries:
        by_cat.setdefault(e["category"], []).append(e)

    lines = [
        "# GSS Toolkit",
        "",
        "Skills, CLIs, and Chrome extensions used to run [GTM Signal Studio](https://gtmsignalstudio.com).",
        "All built with [Claude Code](https://claude.com/claude-code).",
        "",
        f"Browse the catalogue on the website: <https://gtmsignalstudio.com/toolkit>",
        "",
        "## Install a skill",
        "",
        "```bash",
        "# Copy any skill folder into your project's .claude/skills/",
        "git clone https://github.com/oloyeaaa/gss-toolkit",
        "cp -r gss-toolkit/skills/cm-blog-writer ./.claude/skills/",
        "```",
        "",
        "Claude Code auto-loads skills from `.claude/skills/`. Trigger by name or by phrase listed in each SKILL.md.",
        "",
        "## Run a Python CLI",
        "",
        "```bash",
        "cd gss-toolkit/tools/python",
        "pip install -r requirements.txt  # if present",
        "python ai_presence_scanner.py --help",
        "```",
        "",
        "## Catalogue",
        "",
    ]
    for cat in sorted(by_cat):
        lines.append(f"### {cat}")
        lines.append("")
        for e in sorted(by_cat[cat], key=lambda x: x["name"]):
            path = (
                f"skills/{e['slug']}"
                if e["kind"] == "skill"
                else (
                    f"tools/python/{e['slug']}.py"
                    if e["kind"] == "cli"
                    else f"extensions/{e['slug']}"
                )
            )
            lines.append(f"- [`{e['name']}`]({path}) — {e['description']}")
        lines.append("")
    lines += [
        "## License",
        "",
        "MIT. See [LICENSE](LICENSE).",
        "",
        "## About",
        "",
        "Built by [Oloye Adeosun](https://gtmsignalstudio.com/about). Enterprise marketing practitioner publishing what works.",
        "",
    ]
    return "\n".join(lines)


MIT_LICENSE = """MIT License

Copyright (c) 2026 Oloye Adeosun / GTM Signal Studio

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.
"""


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    skills = build_skill_entries()
    clis = build_python_entries()
    exts = build_extension_entries()
    entries = skills + clis + exts

    catalog = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "repo_url": PUBLIC_REPO_URL,
        "counts": {
            "skills": len(skills),
            "clis": len(clis),
            "extensions": len(exts),
            "total": len(entries),
        },
        "items": entries,
    }

    GSS_CATALOG.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    if WEB_ROOT.exists():
        WEB_CATALOG.parent.mkdir(parents=True, exist_ok=True)
        WEB_CATALOG.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
        print(f"[ok] wrote web catalog: {WEB_CATALOG}")
    else:
        print(f"[warn] web repo not found at {WEB_ROOT} — skipped web catalog write")

    stage_files(entries)

    print(f"\n[ok] catalog: {len(skills)} skills, {len(clis)} CLIs, {len(exts)} extensions")
    print(f"[ok] staged at: {STAGING_DIR}")
    print("\nNext steps:")
    print(f"  cd {STAGING_DIR}")
    print("  git init && git add . && git commit -m 'Initial toolkit'")
    print(f"  gh repo create oloyeaaa/gss-toolkit --public --source=. --remote=origin --push")


if __name__ == "__main__":
    main()
