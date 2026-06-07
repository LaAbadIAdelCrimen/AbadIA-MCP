---
type: repo-card
load_tier: 1
schema_version: 1
title: scripts — Repo Card
repo: scripts
tier: 1
commit: 9eace52
last_sync: 2026-06-06T00:00:00Z
---

# scripts — Tier-1 Repo Card

**Stack:** Python 3 + Bash  
**Source path:** `scripts/`  
**14 utilities** (13 `.py` + 1 `.sh`) grouped into four functional areas.

## Functional Areas

### Map Generation
- **`generate_map.py`** — seeds `storage/default_map.json` (3 floors, 400×400, compact-null format).
- **`test_draw_map.py`** — visual smoke-test: loads default map, places test fixtures, renders ASCII viewport.
- **`test_map_update.py`** — integration test: applies `storage/sample_game_status.json` to the in-memory map and renders the result.

### Logic Validation
- **`logic_validator.py`** — offline 2×2 footprint walkability check (mirrors `server/logic.py`).
- **`test_movement_logic.py`** — unit test for `get_possible_moves_internal` with mocked state and map.
- **`test_pathfinding.py`** — end-to-end smoke test hitting `/tools/find_path_to_location` on a live server.

### MCP & Server Diagnostics
- **`check_connection.py`** — connects to `http://127.0.0.1:8000/mcp` via Streamable HTTP and lists available tools.
- **`inspect_toolset.py`** — static introspection of `McpToolset` (no server required).
- **`test_fastmcp.py`** — minimal FastMCP smoke test (tool registration + `list_tools`).
- **`test_agent_loading.py`** — unit test for `agent.agent.load_tools_from_mcp` with mocked HTTP.

### Knowledge Synthesis
- **`dreamer.py`** — GBrain Layer 8; extracts bold-delimited concepts from today's session logs into `~/wiki/concepts/`.
- **`analyze_sin.py`** — queries local Ollama (`deepseek-r1:1.5b`) to analyse an Obsequium-loss event; appends to `~/wiki/concepts/lecciones-aprendidas.md`.
- **`st_loop.py`** — HE v3.0 ST-Loop demo: vault consult → atomic task generation → harness requirement.

### CI & Quality
- **`complexity-ratchet.sh`** — coverage gate (≥ 90% on `server/`) via pytest-cov; blocks commit on failure.

## Key Dependencies

| Script(s) | Imports from |
|---|---|
| map scripts | `server.map_utils`, `server.game_data` |
| movement/pathfinding | `server.logic` |
| MCP diagnostics | `google.adk`, `mcp.server.fastmcp`, `httpx` |
| agent loading | `agent.agent` |
| dreamer / analyze_sin | stdlib + `ollama` CLI |
