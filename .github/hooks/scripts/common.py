"""Shared helpers for the hook scripts.

Hook input has no cwd, so the project root is found from this file's location.
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def read_event() -> dict:
    # Return an empty event on bad input so the hook falls back to default behaviour.
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return {}
    return event if isinstance(event, dict) else {}


def tool_name(event: dict) -> str:
    return str(event.get("toolName") or event.get("tool_name") or "")


def tool_text(event: dict) -> str:
    # Every string in the tool arguments, including nested ones.
    args = event.get("toolArgs") or event.get("tool_input") or {}

    def collect(value) -> str:
        if isinstance(value, str):
            return value
        if isinstance(value, dict):
            return " ".join(collect(item) for item in value.values())
        if isinstance(value, list):
            return " ".join(collect(item) for item in value)
        return ""

    return collect(args)


def pre_tool_deny(reason: str) -> dict:
    return {"permissionDecision": "deny", "permissionDecisionReason": reason}


def write_json(value: dict) -> None:
    print(json.dumps(value))
