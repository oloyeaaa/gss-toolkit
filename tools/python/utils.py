"""
Tool: utils
Purpose: Shared utility functions for all GTM Signal Studio tools
Dependencies: None (standard library only)
"""

import os
import json
import re
from datetime import datetime


def load_settings() -> dict:
    """Load project settings from config/settings.json."""
    settings_path = os.path.join(os.path.dirname(__file__), "..", "config", "settings.json")
    try:
        with open(settings_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"newsletter": {"current_issue_number": 1}}


def save_settings(settings: dict) -> None:
    """Save project settings to config/settings.json."""
    settings_path = os.path.join(os.path.dirname(__file__), "..", "config", "settings.json")
    with open(settings_path, "w") as f:
        json.dump(settings, f, indent=2)


def get_date_stamp() -> str:
    """Return current date as YYYY-MM-DD string."""
    return datetime.now().strftime("%Y-%m-%d")


def slugify(text: str) -> str:
    """Convert text to URL-safe slug."""
    slug = text.lower().strip()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_]+', '-', slug)
    slug = re.sub(r'-+', '-', slug)
    return slug.strip('-')


def log_execution(routine_name: str, result: dict) -> None:
    """Append an execution record to logs/execution-log.md."""
    log_path = os.path.join(os.path.dirname(__file__), "..", "logs", "execution-log.md")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)

    entry = f"""
## {get_date_stamp()} — {routine_name}

routine: {routine_name}
date: {get_date_stamp()}
success: {result.get('success', False)}
errors: {result.get('errors', 'none')}
quality: {result.get('quality', 'N/A')}
improvements: {result.get('improvements', 'none')}
files_updated: {result.get('files_updated', 'none')}

---
"""
    with open(log_path, "a") as f:
        f.write(entry)
    print(f"[TOOL: utils.log_execution] Logged execution for {routine_name}")


if __name__ == "__main__":
    print("Settings:", json.dumps(load_settings(), indent=2))
    print("Date:", get_date_stamp())
    print("Slug:", slugify("Domain Reputation Decay in B2B"))
