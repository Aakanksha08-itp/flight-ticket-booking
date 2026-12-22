# Research

- Hooks: the `preToolUse` command hook receives `toolName` and `toolArgs`. A deny is returned as JSON with `permissionDecision` and `permissionDecisionReason`. Command hooks fail closed on errors. VS Code sends tool names such as `create_file` and `run_in_terminal`.
- Fetch MCP: `uvx mcp-server-fetch` exposes a `fetch` tool.
- Opening hours: the Delhi and Dubai airport home pages had no hours text. Changi returned 404. No verified public source has been found, so the stretch goal is open.
- City resolution: the model returns a city, country and 3-letter airport code. Accuracy is not checked against an airport database. A wrong code would show in the reply but not break the booking.
- Model limits: `openai/gpt-4o-mini`, temperature 0, max 60 tokens. An OpenRouter key with no remaining credit returns HTTP 403 on every call.
