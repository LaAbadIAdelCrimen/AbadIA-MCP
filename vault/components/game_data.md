---
type: component
load_tier: 2
schema_version: 1
owner_repo: "[[repos/server-core/README|server-core]]"
tags: [component, game_data]
---

# game_data

> Shared component/library reused across ≥ 2 repos. Owned by [[repos/server-core/README|server-core]].

## Purpose

Manages in-memory game state: cell-level map access, game status persistence, map loading/saving, and map synchronization from live game state. Used by `scripts` (map update tests) and `tests` (game data unit tests).

## Public API surface

| Symbol | Kind | Notes |
|---|---|---|
| `get_cell(floor, x, y)` | function | Returns cell data at position. (`server/game_data.py:11`) |
| `set_cell(floor, x, y, cell_data)` | function | Sets cell data at position. (`server/game_data.py:26`) |
| `save_game_status(response)` | function | Persists game status dict to storage. (`server/game_data.py:40`) |
| `get_game_status()` | function | Loads and returns the current game status dict. (`server/game_data.py:51`) |
| `load_game_map(map_name)` | function | Loads a named map into the in-memory game map. (`server/game_data.py:55`) |
| `get_game_map()` | function | Returns the current in-memory map. (`server/game_data.py:62`) |
| `update_map_from_game_state(game_status)` | function | Syncs the map with dynamic entities from a game status dict. (`server/game_data.py:144`) |
| `reset_game_data()` | function | Resets all in-memory game state. (`server/game_data.py:188`) |

## Consumers

- [[repos/scripts/README|scripts]] — `test_map_update.py` imports `update_map_from_game_state`, `load_game_map`, `get_game_map`.
- [[repos/tests/README|tests]] — `test_game_data_extended.py` imports multiple functions from `server.game_data`.

## Evidence

- `server/game_data.py` (owner source)
- `scripts/test_map_update.py:from server.game_data import update_map_from_game_state, load_game_map, get_game_map`
- `tests/test_game_data_extended.py:from server.game_data import (...)`
