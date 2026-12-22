"""preToolUse hook: deny writes that look like an API key, token or password.

The patterns are built from parts so this file does not match itself.
"""

from __future__ import annotations

import re

from common import pre_tool_deny, read_event, tool_name, tool_text, write_json

KEY_PATTERNS = [
    re.compile("sk" + r"-[A-Za-z0-9_\-]{20,}"),  # OpenAI and OpenRouter style keys
    re.compile("gh" + r"[pousr]_[A-Za-z0-9]{30,}"),  # GitHub tokens
    re.compile("AK" + r"IA[0-9A-Z]{16}"),  # AWS access key IDs
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}"),
]
WRITE_MARKERS = ("create", "edit", "replace", "apply_patch", "write")


def decide(event: dict) -> dict | None:
    # Returns a deny decision for a write that contains a key-shaped string, else None.
    name = tool_name(event).lower()
    if not any(marker in name for marker in WRITE_MARKERS):
        return None
    text = tool_text(event)
    if any(pattern.search(text) for pattern in KEY_PATTERNS):
        return pre_tool_deny("Blocked: the write looks like an API key, token or password. Use .env instead.")
    return None


def main() -> None:
    result = decide(read_event())
    if result:
        write_json(result)


if __name__ == "__main__":
    main()
