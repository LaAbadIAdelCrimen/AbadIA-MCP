---
type: repo-doc
load_tier: 2
schema_version: 1
repo: server-map
source: server
commit: 00295fe
last_sync: 2026-06-06T18:00:00Z
stack: python
tags: [server-map, domain-model]
---

# server-map — Domain Model

> When to load: Understanding the core data structures that represent map grids, cells, and game entities within the map system.

## Cell Structure

Map cells are the atomic units of the game world. Each cell is represented as a dictionary with optional keys that describe its properties:

- `c` (character ID): Integer ID of a character occupying the cell; 0 or absent if unoccupied.
- `o` (object ID): Integer ID of an object in the cell; 0 or absent if empty.
- `h` (height): Integer representing elevation or terrain height. Ranges include:
  - `h < 12`: Passable ground/floor terrain
  - `12 <= h < 16`: Water or shallow terrain
  - `h >= 16`: Walls or impassable barriers

This structure allows flexible encoding of cell state without requiring a fixed schema per cell.

## Floor and Map Structure

A map is represented as a **list of floors**, where each floor is a 2D array of cells:

```
map: list[list[list[dict]]]
  floor: list[list[dict]]
    row: list[dict]
      cell: dict with keys {c?, o?, h?}
```

Coordinates are zero-indexed. The rendering system uses `(x, y)` coordinates where:
- `y` is the row index (vertical position)
- `x` is the column index (horizontal position)

## Character and Object Mappings

Game entities (characters and objects) are identified by integer IDs. Two lookup tables in `map_definitions.py` map these IDs to human-readable symbols for display:

- **CHARACTER_SYMBOLS**: Maps character ID → single-character glyph (e.g., `1: "G"` for Guillermo, `2: "a"` for Adso).
- **OBJECT_SYMBOLS**: Maps object ID → single-character glyph (e.g., `1: "k"` for Key, `2: "b"` for Book).

These tables are designed to be extended as game content grows.

## Evidence

- `server/map_utils.py#load_map` — Loads map JSON structure from storage.
- `server/map_utils.py#draw_map_ascii` — Renders cell data; documents height tiers and entity IDs.
- `server/map_definitions.py` — CHARACTER_SYMBOLS and OBJECT_SYMBOLS mappings.

## Open questions

- TBD: What is the coordinate system origin (top-left, bottom-left, center)?
- TBD: Are there constraints on floor count, row/column dimensions, or height ranges?
- TBD: How are character and object IDs assigned and validated?
- TBD: Does the system support sparse floors (e.g., null cells for uninitialized areas)?
