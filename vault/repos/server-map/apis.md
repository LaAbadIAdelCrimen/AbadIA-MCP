---
type: repo-doc
load_tier: 2
schema_version: 1
repo: server-map
source: server
commit: 00295fe
last_sync: 2026-06-06T00:00:00Z
stack: python
tags: [server-map, apis]
---

# server-map — Map APIs and Utilities

> When to load: Understanding the map rendering and storage APIs, including the ASCII display system and map data persistence.

## Map Storage and Loading

The `map_utils.py` module provides persistent storage operations for map data. Maps are stored as JSON files in a configurable storage directory (`STORE_PATH`). The module exposes two key functions:

- `load_map(map_name: str) -> list`: Loads a map from JSON storage, returning an empty list if the map doesn't exist.
- `save_map(map_name: str, map_data: list)`: Persists map data to a JSON file in the storage directory.

The map data is structured as a list of floors, where each floor is a 2D array of cells.

## ASCII Map Rendering

The `draw_map_ascii` function renders a portion of a map in terminal-compatible ASCII format with color support:

- **Parameters**: Takes the full map data, a floor number, center coordinates (x, y), and a cell window size.
- **Output**: Returns a colored string representation of the map viewport, with row labels in the format `YYY|...`.
- **Color scheme**: Uses terminal ANSI codes (`RED`, `GREEN`, `BLUE`, `YELLOW`, `WHITE`) to differentiate elements:
  - Ground/floor cells: green `.`
  - Water/shallow cells: blue `#` (height 12–15)
  - Walls/barriers: `P` (height ≥ 16)
  - Objects (obj_id > 0): red `O`
  - Characters (char_id > 0): yellow `C`
  - Empty/out-of-bounds: white `-` or green `+` at grid anchors (every 16 cells)
- **Cell structure**: Each map cell is a dict with optional keys: `c` (character ID), `o` (object ID), `h` (height).

## Map Definitions

The `map_definitions.py` module contains static lookup tables for symbolic rendering:

- `CHARACTER_SYMBOLS`: Maps character IDs to single-character glyphs (e.g., `1: "G"` for Guillermo, `2: "a"` for Adso).
- `OBJECT_SYMBOLS`: Maps object IDs to single-character glyphs (e.g., `1: "k"` for Key, `2: "b"` for Book).

These tables are intended to be extended as game content grows.

## API Package Structure

The `server/api/` and `server/api/v1/` packages are currently structured as empty namespace packages:

- `server/api/__init__.py`: Empty; marks `api` as a Python package.
- `server/api/v1/__init__.py`: Empty; marks `api.v1` as a Python package.
- No `endpoints.py` or route handlers are currently implemented.

This structure serves as an extension point for future REST API endpoints.

## Evidence

- `server/map_utils.py` — Map storage, loading, and ASCII rendering utilities.
- `server/map_definitions.py` — Symbol lookup tables for characters and objects.
- `server/api/__init__.py` — API package marker (empty).
- `server/api/v1/__init__.py` — API v1 package marker (empty).

## Open questions

- TBD: What is the coordinate system convention (origin, axis orientation)?
- TBD: Are there specific constraints on cell height values or character/object ID ranges?
- TBD: Future REST endpoint design for querying and mutating maps.
