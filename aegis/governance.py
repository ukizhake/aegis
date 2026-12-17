"""Control-plane client for Aegis.

Same hop MendOnBend uses: POST /v1/control-plane/review before a local tool runs.
Over HTTP that review is a preview. It does not execute the tool.
"""

from __future__ import annotations

import os
from typing import Any

DEFAULT_ORG = "aegis"
DEFAULT_AGENT = "aegis"


def janus_configured() -> bool:
    base = (os.getenv("JANUS_GATEWAY_URL") or "").strip()
    key = (os.getenv("JANUS_API_KEY") or "").strip()
    return bool(base and key)


def _janus_config() -> tuple[str, str]:
    base = (os.getenv("JANUS_GATEWAY_URL") or "").strip().rstrip("/")
    key = (os.getenv("JANUS_API_KEY") or "").strip()
    if not base or not key:
        raise RuntimeError("Set JANUS_GATEWAY_URL and JANUS_API_KEY")
    return base, key


def _post(path: str, payload: dict[str, Any], *, timeout: float) -> dict[str, Any]:
    import requests

    base, key = _janus_config()
    response = requests.post(
        f"{base}{path}",
        json=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        timeout=timeout,
    )
    response.raise_for_status()
    body = response.json()
    if not isinstance(body, dict):
        raise TypeError(f"Janus {path} returned non-object JSON")
    return body


def review_tool_call(
    *,
    trace_id: str,
    prompt: str,
    tool_name: str,
    tool_payload: dict[str, Any],
    timeout: float | None = None,
) -> dict[str, Any]:
    """Preview the tool call. The gateway returns a disposition and does not run the tool."""
    timeout = timeout or float(os.getenv("JANUS_REVIEW_TIMEOUT", "30"))
    payload = {
        "prompt": prompt,
        "tool_name": tool_name,
        "tool_payload": tool_payload,
        "context": {
            "org_id": DEFAULT_ORG,
            "agent_id": DEFAULT_AGENT,
            "backend": "local",
            "trace_id": trace_id,
            "task_type": "tool_call",
            "governance_mode": "security",
        },
    }
    return _post("/v1/control-plane/review", payload, timeout=timeout)


def concierge_query(*, trace_id: str, query: str, timeout: float | None = None) -> dict[str, Any]:
    """Same concierge post MendOnBend's client uses. The catalog hop does not call it."""
    timeout = timeout or float(os.getenv("JANUS_CONCIERGE_TIMEOUT", "30"))
    payload = {
        "query": query,
        "top_k": 5,
        "user_context": {},
        "context": {
            "org_id": DEFAULT_ORG,
            "agent_id": DEFAULT_AGENT,
            "backend": "local",
            "trace_id": trace_id,
        },
    }
    return _post("/v1/control-plane/concierge", payload, timeout=timeout)


def tool_may_run(recommendation: str | None, disposition: str | None) -> bool:
    """The local tool runs on allow and modify. Block and escalate stop it."""
    if (disposition or "").strip().lower() in ("block", "deny", "escalate"):
        return False
    return (recommendation or "").strip().upper() in ("PROCEED", "REVIEW")


def disposition_of(body: dict[str, Any]) -> str:
    governance = body.get("governance") or {}
    disposition = governance.get("disposition") or body.get("decision") or ""
    return str(disposition).strip().lower()
