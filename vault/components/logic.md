---
type: component
load_tier: 2
schema_version: 1
owner_repo: "[[repos/server-core/README|server-core]]"
tags: [component, logic]
---

# logic

> Shared component/library reused across ≥ 2 repos. Owned by [[repos/server-core/README|server-core]].

## Purpose

Implements game logic internals: movement (cardinal and location-based), pathfinding (A*), NPC interaction, game command dispatch, and cell/volume walkability checks. Consumed by `scripts` (movement validation) and `tests` (logic unit and functional tests).

## Public API surface

| Symbol | Kind | Notes |
|---|---|---|
| `get_full_game_state_internal()` | function | Returns full game state dict. (`server/logic.py:28`) |
| `send_game_command_internal(command)` | function | Sends a raw command to the game; returns response dict. (`server/logic.py:37`) |
| `move_cardinal_internal(direction)` | function | Moves player in a cardinal direction. (`server/logic.py:46`) |
| `wait_internal()` | function | Advances game tick without moving. (`server/logic.py:73`) |
| `move_to_location_internal(location)` | function | Pathfinds and moves to a named location. (`server/logic.py:79`) |
| `investigate_location_internal(location)` | function | Investigates a location. (`server/logic.py:93`) |
| `talk_to_character_internal(character)` | function | Triggers dialogue with a named character. (`server/logic.py:100`) |
| `find_path_to_location_internal(dest_x, dest_y, floor)` | function | Returns a path list using A*. (`server/logic.py:111`) |
| `is_cell_occupied_by_any_character(x, y, floor, character_id, game_status)` | function | Checks cell occupancy. (`server/logic.py:205`) |
| `check_volume_walkable(game_map, floor, x, y, current_height, character_id, game_status)` | function | Validates if a volume is walkable. (`server/logic.py:228`) |
| `get_possible_moves_internal()` | function | Returns dict of currently possible moves. (`server/logic.py:250`) |

## Consumers

- [[repos/scripts/README|scripts]] — `test_movement_logic.py` imports `get_possible_moves_internal`.
- [[repos/tests/README|tests]] — `test_logic_extended.py`, `test_monastic_navigation.py`, `test_movement_v2.py` import multiple logic functions.

## Evidence

- `server/logic.py` (owner source)
- `scripts/test_movement_logic.py:from server.logic import get_possible_moves_internal`
- `tests/test_logic_extended.py:from server.logic import (...)`
- `tests/test_monastic_navigation.py:from server.logic import check_volume_walkable, is_cell_occupied_by_any_character`
- `tests/test_movement_v2.py:from server.logic import move_cardinal_internal, wait_internal`
