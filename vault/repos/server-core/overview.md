---
type: repo-doc
load_tier: 1
schema_version: 1
repo: server-core
source: server
commit: 00295fe
last_sync: 2026-06-06T16:01:31Z
stack: python
tags: [server-core, overview]
---

# server-core — Overview

> When to load: understand what AbadIA-MCP's server does, its entry points, and the MCP tools it exposes to AI agents.

## Purpose

AbadIA-MCP is a Model Context Protocol (MCP) server that wraps the AbadIA game (a Vigasoco-engine implementation of "The Name of the Rose") and exposes it as a set of AI-callable tools. The server allows an LLM agent to observe and control the game — moving characters, investigating locations, talking to NPCs, and retrieving the full game state — through a structured, JSON-based protocol.

## Entry Point and MCP Integration

`main.py` is the sole entry point. It initializes a `FastMCP` instance named `"AbadIA-MCP"` and registers all game-control tools using the `@mcp.tool()` decorator. The server is driven by the official MCP SDK (`mcp.server.fastmcp`). FastAPI is imported but tools are routed exclusively through FastMCP.

## Exposed MCP Tools

| Tool | Intent |
|---|---|
| `toggle_adso` | Switches Adso between Follow/Wait via the `S` command |
| `move_to_location(location)` | Navigates Guillermo to a named location |
| `investigate_location(location)` | Moves to and investigates a named location |
| `talk_to_character(character)` | Navigates to and starts dialogue with a character |
| `get_full_game_state()` | Returns the complete current game state JSON |
| `send_game_command(command)` | Sends a low-level directional command (UP/DOWN/LEFT/RIGHT/SPACE/S) |
| `find_path_to_location(location)` | Returns a step-by-step path to a named location |
| `get_possible_moves()` | Lists valid moves from the current position |
| `move_cardinal(direction)` | Performs a cardinal/diagonal move (N/NE/E/SE/S/SW/W/NW) |
| `wait_action()` | Advances game time without moving |
| `get_game_map()` | Returns the current discovered map |
| `initialize_game_map()` | Resets/initializes map data |
| `get_current_game_status()` | Returns current status snapshot |
| `save_current_game_status()` | Persists game state to storage |
| `reset_game()` | Resets all game data |

## Package Dependencies

Runtime dependencies declared or imported: `fastapi`, `pydantic`, `mcp` (SDK), `requests`, `python-dotenv`.

## Evidence

- `server/main.py` — entry point, MCP tool registrations, FastMCP initialization.
- `server/config.py` — `PROJECT_ROOT`, `STORE_PATH`, `ABADIA_SERVER_URL` env var.
- `server/common.py` — `sendCmd` HTTP helper, `session_id` global, request wrappers.

## Open questions

- TBD: Is there a `pyproject.toml` or `requirements.txt` declaring pinned versions?
