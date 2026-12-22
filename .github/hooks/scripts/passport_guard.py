"""preToolUse hook: deny writes that contain a passport-number pattern.

A passport number is one capital letter followed by seven digits.
Write tools are matched by name. VS Code sends names such as create_file and
run_in_terminal, so the match is on substrings.
"""

from __future__ import annotations

import re

from common import pre_tool_deny, read_event, tool_name, tool_text, write_json

PASSPORT_PATTERN = re.compile(r"(?<![A-Za-z0-9])[A-Za-z][0-9]{7}(?![A-Za-z0-9])")
WRITE_MARKERS = ("create", "edit", "replace", "apply_patch", "write", "terminal", "bash", "powershell")


def is_write_tool(name: str) -> bool:
    lowered = name.lower()
    return any(marker in lowered for marker in WRITE_MARKERS)


def decide(event: dict) -> dict | None:
    # Returns a deny decision for a write that contains a passport pattern, else None.
    if not is_write_tool(tool_name(event)):
        return None
    if PASSPORT_PATTERN.search(tool_text(event)):
        return pre_tool_deny("Blocked: the write contains a passport-number pattern. Remove it and try again.")
    return None


def main() -> None:
    result = decide(read_event())
    if result:
        write_json(result)


if __name__ == "__main__":
    main()
