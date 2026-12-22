"""preToolUse hook: deny terminal commands that delete, force-push or drop tables."""

from __future__ import annotations

import re

from common import pre_tool_deny, read_event, tool_name, tool_text, write_json

DANGEROUS = [
    re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r"),  # rm -rf in any flag order
    re.compile(r"\bgit\s+push\b.*\s--force(?!-with-lease)\b|\bgit\s+push\b.*\s-f\b"),
    re.compile(r"(?i)\bdrop\s+(table|database|schema)\b"),
    re.compile(r"\bgit\s+reset\s+--hard\b"),
]


def decide(event: dict) -> dict | None:
    # Returns a deny decision for a dangerous terminal command, else None.
    if "terminal" not in tool_name(event).lower() and "bash" not in tool_name(event).lower():
        return None
    command = tool_text(event)
    if any(pattern.search(command) for pattern in DANGEROUS):
        return pre_tool_deny("Blocked: this command deletes files, force-pushes or drops tables. Ask the user first.")
    return None


def main() -> None:
    result = decide(read_event())
    if result:
        write_json(result)


if __name__ == "__main__":
    main()
