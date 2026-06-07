---
type: repo-card
load_tier: 1
schema_version: 1
repo: server-core
source: server
commit: 00295fe
last_sync: 2026-06-06T16:00:56Z
stack: python
tags: [server-core, repo-card]
---

# server-core — Repo Card

> Tier-1 summary (≤ ~1000 tokens). Load first for any task touching this repo.

- **Purpose**: Core logic and runtime of AbadIA-MCP, an MCP server that wraps the AbadIA game ("The Name of the Rose", Vigasoco engine) and exposes it as AI-callable tools for an LLM agent to observe and control play.
- **Stack**: python.
- **Entry points**: `server/main.py` — initializes a `FastMCP` instance named `"AbadIA-MCP"` and registers all game-control tools via `@mcp.tool()`.
- **Key domains/entities**: game state, characters (Guillermo, Adso), locations, directional/cardinal commands, game data and internal game data stores.
- **Public API surface (MCP tools)**: `move_to_location`, `investigate_location`, `talk_to_character`, `get_full_game_state`, `send_game_command`, `find_path_to_location`, `get_possible_moves`, `move_cardinal`, `wait_action`, `toggle_adso`, `get_game_map`, `initialize_game_map`, `get_current_game_status`, `save_current_game_status`, `reset_game`.
- **Integrations**: MCP SDK (`mcp.server.fastmcp`), FastAPI, Pydantic, `requests` (HTTP calls to the AbadIA game backend via `ABADIA_SERVER_URL`), `python-dotenv`.
- **Data**: game status persisted under `STORE_PATH`; config (`PROJECT_ROOT`, `STORE_PATH`, `ABADIA_SERVER_URL`) in `server/config.py`.
- **Deep docs**: [[repos/server-core/README]]

## Common pitfalls

- TBD: needs human enrichment.
