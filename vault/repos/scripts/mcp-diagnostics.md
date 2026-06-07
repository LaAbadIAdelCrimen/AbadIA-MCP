---
type: repo-doc
load_tier: 2
schema_version: 1
title: MCP & Server Diagnostics
repo: scripts
section: mcp-diagnostics
commit: 9eace52
last_sync: 2026-06-06T00:00:00Z
---

# MCP & Server Diagnostics

## Overview

Scripts for verifying MCP connectivity, introspecting the ADK `McpToolset` class, and testing the FastMCP framework itself. They support development-time validation of the MCP server setup.

## check_connection.py

**Purpose:** Connects to the running MCP server via Streamable HTTP and prints the list of exposed tools, verifying that the MCP handshake and tool discovery work end-to-end.

**Invocation:**
```
python scripts/check_connection.py
```

**Behaviour:** Uses `google.adk.tools.mcp_tool.mcp_toolset.McpToolset.from_config` with `type: streamable_http` pointing to `http://127.0.0.1:8000/mcp`. On success prints each tool's name and description. Closes the exit stack cleanly. On failure prints an error and instructs the user to ensure `server.py` is running.

**Inputs:** Running MCP server at `http://127.0.0.1:8000/mcp`.  
**Outputs:** Tool list printed to stdout.

**Named entities:** `connect_and_get_tools`, `McpToolset`, `StreamableHTTPConnectionParams`.

## inspect_toolset.py

**Purpose:** Static introspection utility that prints the public methods and attributes of `McpToolset` without requiring a running server. Useful for understanding the ADK MCP client API surface.

**Invocation:**
```
python scripts/inspect_toolset.py
```

**Behaviour:** Uses `inspect.getmembers` to enumerate all non-dunder attributes and all functions of `McpToolset`, then prints `dir(McpToolset)`. No network calls made.

**Inputs:** None.  
**Outputs:** Method signatures and attribute names printed to stdout.

**Named entities:** `McpToolset`.

## test_fastmcp.py

**Purpose:** Minimal smoke test that instantiates a `FastMCP` server, registers a toy tool (`foo`), calls `list_tools()`, and prints the serialised tool schema. Verifies that the `mcp` library is installed and functional.

**Invocation:**
```
python scripts/test_fastmcp.py
```

**Behaviour:** Creates `FastMCP("test")`, decorates `foo(a: int)` with `@m.tool()`, awaits `m.list_tools()`, and prints a JSON-serialisable dict of `name`, `description`, and `inputSchema` for each tool.

**Inputs:** None.  
**Outputs:** JSON-like list printed to stdout.

**Named entities:** `FastMCP`, `foo`.

## test_agent_loading.py

**Purpose:** Unit test for `agent.agent.load_tools_from_mcp`. Mocks `httpx.Client.get` to return a fake tool list and verifies that the agent's tool-loading logic parses it without errors.

**Invocation:**
```
python scripts/test_agent_loading.py
```

**Behaviour:** Patches `sys.modules['agent']` with a stub, imports `load_tools_from_mcp` from `agent.agent`, mocks the HTTP response to return two tools (`move_to_location`, `get_full_game_state`), and calls `load_tools_from_mcp()`. Prints success message if no exception is raised.

**Inputs:** No external network or files; all HTTP responses mocked.  
**Outputs:** `"Tools loaded successfully (mocked)"` printed to stdout.

**Named entities:** `load_tools_from_mcp`, `test_load_tools`.

## Evidence

- `scripts/check_connection.py`
- `scripts/inspect_toolset.py`
- `scripts/test_fastmcp.py`
- `scripts/test_agent_loading.py`
- `agent/agent.py` (referenced: `load_tools_from_mcp`)
