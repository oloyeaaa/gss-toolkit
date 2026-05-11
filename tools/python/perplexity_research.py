"""
Tool: perplexity_research
Purpose: Research a B2B GTM topic using Perplexity Sonar API, returning sources, statistics, and a suggested angle
Inputs: topic (str), num_sources (int, default 5)
Outputs: dict with success, data (research object), error
Dependencies: requests, python-dotenv
API Keys: PERPLEXITY_API_KEY (from config/.env)
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", "..", "config", ".env"))


def perplexity_research(topic: str, num_sources: int = 5) -> dict:
    """
    Research a topic using Perplexity Sonar API for newsletter content.

    Args:
        topic: The B2B GTM topic to research
        num_sources: Target number of sources to find (default: 5)

    Returns:
        dict: success (bool), data (research results), error (str or None)
              data contains: {sources: [], statistics: [], key_findings: [],
                             suggested_angle: str, raw_response: str, citations: []}
    """
    try:
        if not topic:
            return {"success": False, "data": None, "error": "Missing required input: topic"}

        api_key = os.getenv("PERPLEXITY_API_KEY")
        if not api_key:
            return {"success": False, "data": None, "error": "PERPLEXITY_API_KEY not found in config/.env"}

        url = "https://api.perplexity.ai/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        system_prompt = (
            "You are a research assistant for a B2B newsletter called 'The GTM Signal'. "
            "Your job is to find recent, specific, data-backed information on the given topic. "
            "Focus on: industry statistics, failure rates, infrastructure problems, "
            "counter-intuitive findings, and evidence that contradicts conventional wisdom. "
            "Return your findings in this exact JSON structure:\n"
            "{\n"
            '  "sources": [{"title": "", "url": "", "key_point": ""}],\n'
            '  "statistics": [{"stat": "", "source": "", "context": ""}],\n'
            '  "key_findings": ["finding 1", "finding 2"],\n'
            '  "suggested_angle": "One sentence diagnostic angle"\n'
            "}\n"
            f"Find at least {num_sources} sources with specific numbers. "
            "Prioritise data from the last 6 months."
        )

        payload = {
            "model": "sonar-pro",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Research this B2B GTM topic for a newsletter: {topic}"}
            ],
            "search_recency_filter": "month",
            "return_citations": True,
            "temperature": 0.1
        }

        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()

        result = response.json()
        content = result["choices"][0]["message"]["content"]
        citations = result.get("citations", [])

        try:
            research_data = json.loads(content)
        except json.JSONDecodeError:
            research_data = {
                "sources": [],
                "statistics": [],
                "key_findings": [content],
                "suggested_angle": ""
            }

        research_data["raw_response"] = content
        research_data["citations"] = citations

        if not research_data.get("sources") and not research_data.get("key_findings"):
            return {"success": False, "data": research_data, "error": "Research returned no sources or findings"}

        print(f"[TOOL: perplexity_research] Success. Found {len(research_data.get('sources', []))} sources.")
        return {"success": True, "data": research_data, "error": None}

    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code if e.response else "unknown"
        print(f"[TOOL: perplexity_research] HTTP Error: {status_code}")
        return {"success": False, "data": None, "error": f"Perplexity API error (HTTP {status_code}): {str(e)}"}

    except requests.exceptions.Timeout:
        print("[TOOL: perplexity_research] Error: Request timed out")
        return {"success": False, "data": None, "error": "Perplexity API request timed out (60s)"}

    except Exception as e:
        print(f"[TOOL: perplexity_research] Error: {str(e)}")
        return {"success": False, "data": None, "error": str(e)}


if __name__ == "__main__":
    test_result = perplexity_research("email deliverability and domain reputation in B2B outbound")
    print(json.dumps(test_result, indent=2, default=str))
