---
type: repo-card
load_tier: 1
schema_version: 1
repo: server-map
source: server
commit: 00295fe
last_sync: 2026-06-06T18:00:00Z
stack: python
tags: [server-map, tier-1]
---

# server-map — Game Map System

**Purpose**: Manages the game world's spatial representation—storage, rendering, and querying of map data.

## Core Abstractions

- **Cell**: Dictionary with optional keys: `c` (character ID), `o` (object ID), `h` (height/terrain).
- **Floor**: 2D array of cells (rows and columns).
- **Map**: List of floors, persisted as JSON files.

## Key Operations

- **Storage**: `load_map(name)` reads map JSON; `save_map(name, data)` writes it.
- **Rendering**: `draw_map_ascii(data, floor, center_x, center_y, cells)` outputs a viewport with ANSI colors.
  - Terrain: green (h < 12), blue water (12 ≤ h < 16), walls (h ≥ 16).
  - Entities: red objects (o > 0), yellow characters (c > 0).
  - Grid anchors every 16 cells.
- **Mappings**: CHARACTER_SYMBOLS and OBJECT_SYMBOLS link IDs to single-character glyphs.

## Boundaries

- **In scope**: Map data structures, persistence, ASCII rendering, symbol tables.
- **Out of scope**: Game runtime, character movement, game logic (server-core).
- **API future**: `server/api/` and `server/api/v1/` are namespace packages; no REST endpoints implemented yet.

## Open Questions

- Coordinate system origin and axis orientation?
- Constraints on floor count, grid dimensions, or height ranges?
- How are character/object IDs assigned and validated?

## Evidence

- `server/map_utils.py` — persistence and rendering.
- `server/map_definitions.py` — symbol lookup tables.
- `server/api/__init__.py`, `server/api/v1/__init__.py` — API placeholder structure.
