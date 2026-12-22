# MCP proof

Server: `fetch-docs` in `.vscode/mcp.json`, started with `uvx mcp-server-fetch`. The name is distinct from any other server.

This transcript is from a direct MCP client session (Python `mcp` package) that reads `.vscode/mcp.json` and calls the server. It is not a Copilot Chat transcript, so it proves the server works. The live check is still needed: in Copilot Chat, ask the question below in Agent mode and keep the transcript.

```
server: fetch-docs (from .vscode/mcp.json)
tools: ['fetch']
tool call: fetch-docs/fetch url=https://example.com
is_error: False
first line: Contents of https://example.com/:
```

Live check, to run in Copilot Chat:

```
Answer this using only the fetch-docs MCP tools. Before answering, list every tool
call you made, with the server name. Do not use the terminal.
What is the first heading on https://example.com?
```

The answer must name `fetch-docs` and its `fetch` tool.
