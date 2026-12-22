"""Stop hook: run the backend tests. If they fail, block the stop once and hand back the failure.

stop_hook_active is true when this hook already blocked the turn, so the second
attempt is allowed through and the loop cannot run forever.
"""

from __future__ import annotations

import subprocess

from common import PROJECT_ROOT, read_event, write_json


def main() -> None:
    event = read_event()
    if event.get("stop_hook_active") or event.get("stopHookActive"):
        return

    result = subprocess.run(
        ["uv", "run", "pytest", "-q"],
        cwd=PROJECT_ROOT / "backend",
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if result.returncode != 0:
        tail = "\n".join(result.stdout.splitlines()[-30:])
        write_json(
            {
                "decision": "block",
                "reason": "The backend tests failed. Fix the failing test or code, then finish again.\n" + tail,
            }
        )


if __name__ == "__main__":
    main()
