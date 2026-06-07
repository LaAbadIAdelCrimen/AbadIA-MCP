---
type: repo-doc
load_tier: 2
schema_version: 1
repo: tests
source: tests
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
stack: python
tags: [tests, coverage]
---

# tests — Per-file Coverage Map

> When to load: tracing which test file covers which server module or behaviour.

## test_agent.py → agent module

Verifies `agent.root_agent` is a properly wired `google.adk.agents.Agent` instance backed by `LiteLlm` with model `ollama/gemma4:e4b`. Asserts the complete tool list (`toggle_adso`, `move_to_location`, `investigate_location`, `talk_to_character`, `get_full_game_state`, `send_game_command`, `find_path`, `get_possible_moves`, `thought`) is registered. Uses `patch` to avoid importing a live Ollama connection.

## test_initial.py → scaffold

Single `test_placeholder` that asserts `True`. Acts as a structural placeholder to be replaced by targeted tests.

## test_functional_server.py → server/main.py (FastAPI app)

Integration layer tests via `TestClient(app)`. Mocks `get_full_game_state_internal` and game-backend HTTP calls. Covers the primary REST endpoints that return game state JSON, verifying response shape and HTTP status codes.

## test_server_extended.py → server/main.py + MCP tools

Extended coverage of all MCP tool handlers and REST routes exposed by `server/main.py`. Mocks `get_full_game_state_internal` and patches game-backend requests. Verifies that all MCP-registered tools (map, movement, investigation, dialogue commands) return well-formed responses.

## test_logic_extended.py → server/logic.py

Unit tests for: A* search (`a_star_search`), heuristic computation, neighbour enumeration, walkability checks (`check_volume_walkable`), character-collision detection (`is_cell_occupied_by_any_character`), path reconstruction and command serialisation, and the high-level game-command wrappers (`move_to_location_internal`, `investigate_location_internal`, `talk_to_character_internal`, `send_game_command_internal`, `get_full_game_state_internal`). Fixtures supply mock game maps and status objects.

## test_movement_v2.py → server/logic.py (cardinal movement)

Focused tests for `move_cardinal_internal` and `wait_internal`. Patches `get_game_status` and `send_game_command_internal`; validates that cardinal moves update character position and orientation, and that `wait_internal` issues the correct game command.

## test_monastic_navigation.py → server/logic.py (walkability)

Tests `check_volume_walkable` and `is_cell_occupied_by_any_character` with a synthetic 3-floor 50×50 grid fixture. Verifies boundary conditions, cell height thresholds, and multi-character occupancy detection.

## test_map_utils.py → server/map_utils.py

Integration-style tests for `load_map`, `save_map`, and `draw_map_ascii` using `tmp_path` fixtures. Patches `server.map_utils.STORE_PATH` to redirect file I/O to a temporary directory; verifies serialisation round-trip and ASCII rendering output.

## test_game_data_extended.py → server/game_data.py

Tests the game-data CRUD surface: `get_cell`, `set_cell`, `save_game_status`, `get_game_status`, `get_game_map`, `initialize_and_truncate_map`, `reset_game_data`, `update_map_from_game_state`, `load_game_map`, `initialize_map`, `_update_dynamic_entities`. Uses a `clean_game_data` fixture that calls `reset_game_data()` before each test to ensure isolation.

## test_internal_data.py → server/internal_game_data.py

Tests `update_internal_game_data`, `reset_internal_game_data`, `get_internal_game_data` through a full cycle: reset → update with game status → retrieve and assert derived fields (e.g., `investigation_notes` keyed by character name).

## test_common_extended.py → server/common.py

Unit tests for `sendCmd` HTTP wrapper. Patches `server.common.requests.get` to return mock responses; verifies correct JSON parsing and status-code handling.

## Evidence

- `tests/test_agent.py`
- `tests/test_initial.py`
- `tests/test_functional_server.py`
- `tests/test_server_extended.py`
- `tests/test_logic_extended.py`
- `tests/test_movement_v2.py`
- `tests/test_monastic_navigation.py`
- `tests/test_map_utils.py`
- `tests/test_game_data_extended.py`
- `tests/test_internal_data.py`
- `tests/test_common_extended.py`

## Open questions

- TBD: Coverage percentage for each module is not tracked via `.coveragerc`; confirm if coverage reporting is run in CI.
