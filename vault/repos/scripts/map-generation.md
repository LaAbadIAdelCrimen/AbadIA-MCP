---
type: repo-doc
load_tier: 2
schema_version: 1
title: Map Generation Utilities
repo: scripts
section: map-generation
commit: 9eace52
last_sync: 2026-06-06T00:00:00Z
---

# Map Generation Utilities

## Overview

Scripts responsible for seeding and visualising the game world map. They invoke `server.map_utils` and `server.game_data` to create, load, and render the multi-floor spatial data structure.

## generate_map.py

**Purpose:** Generates and persists the canonical default map fixture used by the server and tests.

**Invocation:**
```
python scripts/generate_map.py
```

**Behaviour:** Creates a 3-floor, 400×400 grid where every cell is initialised to `None` (empty/compact format) and calls `server.map_utils.save_map("default_map", map_data)` to write the result to `storage/default_map.json`. Idempotent — overwrites any previous default map.

**Inputs:** None (hardcoded dimensions: 3 floors, 400 × 400).  
**Outputs:** `storage/default_map.json`.

## test_draw_map.py

**Purpose:** Visual smoke-test that loads the default map, injects test fixtures (a character, an object, a wall), and renders an ASCII viewport centred on the test character.

**Invocation:**
```
python scripts/test_draw_map.py
```

**Behaviour:** Calls `server.map_utils.load_map` and `server.map_utils.draw_map_ascii`. Prints the ASCII grid to stdout. Requires `storage/default_map.json` to exist (run `generate_map.py` first).

**Inputs:** `storage/default_map.json` (runtime).  
**Outputs:** ASCII map printed to stdout; no files written.

## test_map_update.py

**Purpose:** Integration test that applies a sample game-state snapshot to the in-memory map and renders the result, verifying that `server.game_data.update_map_from_game_state` correctly projects character positions onto the grid.

**Invocation:**
```
python scripts/test_map_update.py
```

**Behaviour:** Loads `storage/default_map.json` via `server.game_data.load_game_map`, reads `storage/sample_game_status.json`, calls `update_map_from_game_state`, retrieves the updated map with `get_game_map`, then renders an ASCII viewport centred on Guillermo's position.

**Inputs:** `storage/default_map.json`, `storage/sample_game_status.json`.  
**Outputs:** ASCII map printed to stdout; no files written.

## Evidence

- `scripts/generate_map.py`
- `scripts/test_draw_map.py`
- `scripts/test_map_update.py`
- `server/map_utils.py` (imported: `save_map`, `load_map`, `draw_map_ascii`)
- `server/game_data.py` (imported: `update_map_from_game_state`, `load_game_map`, `get_game_map`)
