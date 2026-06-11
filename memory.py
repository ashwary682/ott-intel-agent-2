# memory.py — Hindsight Agent Memory Integration
"""
Memory module for the OTT Competitive Intelligence Agent.
Provides retain, recall, reflect, and helper functions with robust error
handling, retry logic, and a local in-memory cache fallback when the
Hindsight service is unavailable.
"""

import os
import requests
from datetime import datetime
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()

HINDSIGHT_API_KEY: str = os.getenv("HINDSIGHT_API_KEY", "")
HINDSIGHT_BANK_ID: str = os.getenv("HINDSIGHT_BANK_ID", "ott-intel-bank")
HINDSIGHT_BASE_URL: str = os.getenv(
    "HINDSIGHT_BASE_URL", "https://api.hindsight.vectorize.io"
)

HEADERS: Dict[str, str] = {
    "Authorization": f"Bearer {HINDSIGHT_API_KEY}",
    "Content-Type": "application/json",
}

# Simple in-memory cache used as a fallback when the remote service is unreachable.
_LOCAL_CACHE: List[Dict[str, Any]] = []


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _request_with_retry(
    method: str,
    url: str,
    json: Optional[Dict[str, Any]] = None,
    retries: int = 2,
) -> requests.Response:
    """Execute an HTTP request with a limited number of retries.

    Args:
        method:  HTTP verb (GET, POST, …).
        url:     Target URL.
        json:    JSON payload for POST/PUT requests.
        retries: Number of additional attempts after the first failure.

    Returns:
        A requests.Response object on success.

    Raises:
        The last exception encountered after all retries are exhausted.
    """
    attempt = 0
    while attempt <= retries:
        try:
            response = requests.request(
                method=method,
                url=url,
                json=json,
                headers=HEADERS,
                timeout=10,
            )
            response.raise_for_status()
            return response
        except Exception as exc:
            attempt += 1
            if attempt > retries:
                raise exc


# ---------------------------------------------------------------------------
# Core memory operations
# ---------------------------------------------------------------------------

def retain(content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Store a piece of information in the agent's long-term memory.

    Falls back to the local in-memory cache when the remote service is down.

    Args:
        content:  Text to store.
        metadata: Optional key/value data attached to the memory entry.

    Returns:
        A dict with a ``success`` flag and a human-readable ``message``.
    """
    payload = {
        "items": [
            {
                "content": content,
                "metadata": metadata or {
                    "source": "ott-intel-agent",
                    "timestamp": datetime.now().isoformat(),
                },
            }
        ]
    }
    url = f"{HINDSIGHT_BASE_URL}/v1/memory/{HINDSIGHT_BANK_ID}/retain"
    try:
        _request_with_retry("POST", url, json=payload)
        return {"success": True, "message": "Memory retained successfully."}
    except Exception as exc:
        _LOCAL_CACHE.append(
            {"content": content, "metadata": payload["items"][0]["metadata"]}
        )
        return {
            "success": False,
            "message": f"Remote retain failed ({exc}); stored locally as fallback.",
        }


def recall(query: str, top_k: int = 5) -> Dict[str, Any]:
    """Search memory for information relevant to a query.

    Falls back to a simple substring search over the local cache.

    Args:
        query: Natural-language search string.
        top_k: Maximum number of results to return.

    Returns:
        A dict with ``success``, ``results`` (list), and ``count``.
    """
    payload = {"query": query, "top_k": top_k}
    url = f"{HINDSIGHT_BASE_URL}/v1/memory/{HINDSIGHT_BANK_ID}/recall"
    try:
        response = _request_with_retry("POST", url, json=payload)
        data = response.json()
        results = data.get("results", [])
        return {"success": True, "results": results, "count": len(results)}
    except Exception as exc:
        matches = [
            item
            for item in _LOCAL_CACHE
            if query.lower() in item["content"].lower()
        ][:top_k]
        return {
            "success": False,
            "results": matches,
            "count": len(matches),
            "message": f"Remote recall failed ({exc}); returning cached results.",
        }


def reflect(query: str) -> Dict[str, Any]:
    """Reason over stored memories to produce an answer for a given query.

    Falls back to concatenating cached entries when the remote endpoint is down.

    Args:
        query: The question or topic to reason about.

    Returns:
        A dict with ``success``, ``answer``, and ``memories_used``.
    """
    payload = {"query": query}
    url = f"{HINDSIGHT_BASE_URL}/v1/memory/{HINDSIGHT_BANK_ID}/reflect"
    try:
        response = _request_with_retry("POST", url, json=payload, retries=1)
        data = response.json()
        return {
            "success": True,
            "answer": data.get("text", "No answer generated."),
            "memories_used": data.get("memories_used", 0),
        }
    except Exception as exc:
        combined = " ".join(item["content"] for item in _LOCAL_CACHE)
        fallback_answer = (
            f"(Fallback — remote unavailable) Based on cached data: "
            f"{combined[:300]}..."
        ) if combined else "No cached memories available to draw from."
        return {
            "success": False,
            "answer": fallback_answer,
            "memories_used": len(_LOCAL_CACHE),
            "message": f"Remote reflect failed ({exc}); using local cache.",
        }


def check_memory_connection() -> bool:
    """Quick health check — returns True if the remote service responds."""
    try:
        result = recall("health check", top_k=1)
        return result.get("success", False)
    except Exception:
        return False


# ---------------------------------------------------------------------------
# App-level convenience functions (used by app.py)
# ---------------------------------------------------------------------------

def retain_alert(
    platform: str,
    title: str,
    summary: str,
    impact: str,
    category: str,
) -> Dict[str, Any]:
    """Persist a structured intelligence alert into long-term memory.

    This is a thin wrapper around ``retain`` that formats the content
    consistently so it can be searched and recalled later.

    Args:
        platform: Platform name (e.g. "Netflix").
        title:    Short alert headline.
        summary:  Full alert summary text.
        impact:   Impact level — "high", "medium", or "low".
        category: Alert category (e.g. "Pricing", "Content", "Strategy").

    Returns:
        Result dict from ``retain``.
    """
    content = (
        f"[{platform}] {title}. "
        f"Impact: {impact}. Category: {category}. "
        f"Summary: {summary}"
    )
    metadata = {
        "platform": platform,
        "impact": impact,
        "category": category,
        "source": "ott-intel-agent",
        "timestamp": datetime.now().isoformat(),
    }
    return retain(content, metadata)


def get_platform_history(platform: str, top_k: int = 10) -> List[str]:
    """Retrieve all stored memories related to a specific platform.

    Args:
        platform: Platform name to search for.
        top_k:    Maximum number of memories to return.

    Returns:
        A list of memory content strings, or an empty list if none found.
    """
    result = recall(platform, top_k=top_k)
    memories = result.get("results", [])

    # Remote results are dicts with a "content" key; local cache entries are
    # also dicts with a "content" key — handle both uniformly.
    output: List[str] = []
    for mem in memories:
        if isinstance(mem, dict):
            output.append(mem.get("content", str(mem)))
        else:
            output.append(str(mem))
    return output


def get_trend_analysis() -> Dict[str, Any]:
    """Generate a macro-trend analysis from all stored memories.

    Returns:
        The full result dict from ``reflect``, always containing
        ``success``, ``answer``, and ``memories_used`` keys.
    """
    query = (
        "What are the dominant competitive trends across OTT platforms in India? "
        "Which platforms are growing, which are struggling, and what should a "
        "new entrant focus on?"
    )
    return reflect(query)