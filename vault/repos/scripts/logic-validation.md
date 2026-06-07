---
type: repo-doc
load_tier: 2
schema_version: 1
title: Logic Validation Utilities
repo: scripts
section: logic-validation
commit: 9eace52
last_sync: 2026-06-06T00:00:00Z
---

# Logic Validation Utilities

## Overview

Scripts that exercise or replicate the movement and pathfinding logic of the server. They serve as pre-inference filters, integration tests, and smoke-test harnesses against live server endpoints.

## logic_validator.py

**Purpose:** Standalone movement-constraint checker that replicates the 2×2 volumetric walkability logic from `server/logic.py` for use as a lightweight pre-inference filter — so the agent can validate moves locally without a full server round-trip.

**Invocation:**
```
python scripts/logic_validator.py
```

**Behaviour:** Defines `validate_move(x, y, floor, game_status, game_map)` which checks the four cells of the agent's 2×2 footprint at the target position. The `__main__` block prints a canned success message to stdout.

**Inputs:** Called programmatically with position coordinates, game status, and map data.  
**Outputs:** `True`/`False` (function return); stdout message when run directly.

**Named entities:** `validate_move`.

## test_movement_logic.py

**Purpose:** Unit test for `server.logic.get_possible_moves_internal`. Uses `unittest.mock` to inject a synthetic 256×256 floor and a mock game state (Guillermo at 136,168; an NPC blocking East; a wall blocking North) and asserts the correct moves are excluded.

**Invocation:**
```
python scripts/test_movement_logic.py
```

**Behaviour:** Patches `server.logic.get_full_game_state_internal` and `server.logic.get_game_map`, calls `get_possible_moves_internal()`, and prints the resulting possible-moves dict with pass/fail verdicts for North (wall-blocked) and East (NPC-blocked).

**Inputs:** No external files; all state mocked in-memory.  
**Outputs:** Stdout verdict messages.

**Named entities:** `test_movement_validation`, `get_possible_moves_internal`.

## test_pathfinding.py

**Purpose:** End-to-end smoke test that calls the live `/tools/find_path_to_location` HTTP endpoint and prints the JSON response.

**Invocation:**
```
python scripts/test_pathfinding.py
```

**Behaviour:** First GETs `http://localhost:8000/status` to confirm the server is up, then POSTs to `/tools/find_path_to_location` with `dest_x=140, dest_y=170, floor=0`. Prints the JSON path result or an error message.

**Inputs:** Running server at `localhost:8000`.  
**Outputs:** JSON path response printed to stdout.

## Evidence

- `scripts/logic_validator.py`
- `scripts/test_movement_logic.py`
- `scripts/test_pathfinding.py`
- `server/logic.py` (referenced: `get_possible_moves_internal`, `check_volume_walkable`)
