---
type: relation
load_tier: 2
schema_version: 1
from: "[[repos/agent/README|agent]]"
to: "[[repos/server-core/README|server-core]]"
relation_type: http
tags: [relation, http]
---

# agent → http → server-core

> One typed edge of the system graph. File path: `relations/http/agent_http_server-core.md`.

## Type

Synchronous HTTP calls from the agent runtime to the MCP server (server-core). The agent uses `httpx` to call FastMCP tool endpoints exposed by server-core.

## Detail

| Touchpoint | Mechanism | Configuration |
|---|---|---|
| MCP tool endpoints (move_to_location, investigate_location, talk_to_character, etc.) | `httpx.Client` via ADK `McpToolset` | `MCP_SERVER_URL` env var (default: `http://localhost:8000`) |

## Direction & contract

- **Caller / producer**: [[repos/agent/README|agent]].
- **Callee / consumer**: [[repos/server-core/README|server-core]].
- **Contract**: MCP tool protocol over HTTP (Streamable HTTP transport); tool list defined in `server/main.py`.

## Evidence

- `agent/agent.py` — `MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000")` and `mcp_client = httpx.Client(base_url=MCP_SERVER_URL)`
- `vault/agent-context/repo-cards/agent.md` — "The agent calls the MCP server (see server-core) via HTTP at MCP_SERVER_URL"
- `vault/agent-context/repo-cards/server-core.md` — public API surface: MCP tools
