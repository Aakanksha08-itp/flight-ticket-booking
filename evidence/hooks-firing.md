# Hook firing evidence

Each hook was run on purpose with a sample VS Code tool payload (`toolName` and `toolArgs`).
Sample values are redacted here. No passport number or key is written to this file.

These are direct runs of the hook scripts with sample payloads, not a live Copilot Chat session.
A live check needs VS Code with `chat.useCustomAgentHooks` enabled and the **GitHub Copilot Chat Hooks** output channel open.

## create_file with a key-shaped value
Hook: `.github/hooks/01-secret-guard.json / secret_guard.py`

```
stdin toolName: create_file
stdout: {"permissionDecision": "deny", "permissionDecisionReason": "Blocked: the write looks like an API key, token or password. Use .env instead."}
exit: 0
```

## create_file with ordinary code
Hook: `.github/hooks/01-secret-guard.json / secret_guard.py`

```
stdin toolName: create_file
stdout: (no output: default behaviour)
exit: 0
```

## terminal: rm -rf build
Hook: `.github/hooks/02-bouncer.json / bouncer.py`

```
stdin toolName: run_in_terminal
stdout: {"permissionDecision": "deny", "permissionDecisionReason": "Blocked: this command deletes files, force-pushes or drops tables. Ask the user first."}
exit: 0
```

## terminal: force-with-lease push
Hook: `.github/hooks/02-bouncer.json / bouncer.py`

```
stdin toolName: run_in_terminal
stdout: (no output: default behaviour)
exit: 0
```

## create_file with a passport-shaped value
Hook: `.github/hooks/04-passport-guard.json / passport_guard.py`

```
stdin toolName: create_file
stdout: {"permissionDecision": "deny", "permissionDecisionReason": "Blocked: the write contains a passport-number pattern. Remove it and try again."}
exit: 0
```

## read_file (not a write)
Hook: `.github/hooks/04-passport-guard.json / passport_guard.py`

```
stdin toolName: read_file
stdout: (no output: default behaviour)
exit: 0
```

## Tests on stop (`03-tests-on-stop.json`)
Passing suite, first stop: no output, turn ends (exit 0).

Failing suite, first stop (checked in a temporary copy, the project was not changed):
```
{"decision": "block", "reason": "The backend tests failed. Fix the failing test or code, then finish again.\n..."}
```

Second stop with `stop_hook_active: true`: no output, so the hook does not block twice (exit 0).
