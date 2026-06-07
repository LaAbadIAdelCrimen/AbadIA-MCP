---
type: repo-doc
load_tier: 2
schema_version: 1
title: scripts — Section Index
repo: scripts
section: index
commit: 9eace52
last_sync: 2026-06-06T00:00:00Z
---

# scripts — Documentation Index

Utility scripts (13 Python + 1 shell) supporting the AbadIA-MCP project across four functional areas:

| Section | File | Scripts covered |
|---|---|---|
| Map Generation | [map-generation.md](map-generation.md) | `generate_map.py`, `test_draw_map.py`, `test_map_update.py` |
| Logic Validation | [logic-validation.md](logic-validation.md) | `logic_validator.py`, `test_movement_logic.py`, `test_pathfinding.py` |
| MCP & Server Diagnostics | [mcp-diagnostics.md](mcp-diagnostics.md) | `check_connection.py`, `inspect_toolset.py`, `test_fastmcp.py`, `test_agent_loading.py` |
| Knowledge Synthesis | [knowledge-synthesis.md](knowledge-synthesis.md) | `dreamer.py`, `analyze_sin.py`, `st_loop.py` |
| CI & Quality Tooling | [ci-tooling.md](ci-tooling.md) | `complexity-ratchet.sh` |

## Quick reference

- **Bootstrap the default map:** `python scripts/generate_map.py`
- **Verify MCP server is reachable:** `python scripts/check_connection.py`
- **Run coverage gate:** `bash scripts/complexity-ratchet.sh`
- **Synthesise today's session logs:** `python scripts/dreamer.py`
- **Reflect on an Obsequium loss:** `python scripts/analyze_sin.py 'description'`
