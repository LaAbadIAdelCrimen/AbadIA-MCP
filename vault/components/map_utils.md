---
type: component
load_tier: 2
schema_version: 1
owner_repo: "[[repos/server-map/README|server-map]]"
tags: [component, map_utils]
---

# map_utils

> Shared component/library reused across ≥ 2 repos. Owned by [[repos/server-map/README|server-map]].

## Purpose

Provides map I/O and ASCII rendering utilities for the AbadIA game map. Shared by `scripts` (map generation and visualization tooling) and `tests` (map unit tests), both of which import directly from `server.map_utils`.

## Public API surface

| Symbol | Kind | Notes |
|---|---|---|
| `load_map(map_name)` | function | Loads a named map from `storage/<name>.json`; returns list of floors. (`server/map_utils.py:14`) |
| `save_map(map_name, map_data)` | function | Persists a map list to `storage/<name>.json`. (`server/map_utils.py:22`) |
| `draw_map_ascii(map_data, floor, center_x, center_y, cells)` | function | Returns an ASCII string representation of a map floor. (`server/map_utils.py:28`) |

## Consumers

- [[repos/scripts/README|scripts]] — `generate_map.py` calls `save_map`; `test_draw_map.py` calls `load_map` and `draw_map_ascii`; `test_map_update.py` calls `draw_map_ascii`.
- [[repos/tests/README|tests]] — `test_map_utils.py` imports and exercises `load_map`, `save_map`, `draw_map_ascii`.

## Evidence

- `server/map_utils.py` (owner source)
- `scripts/generate_map.py:from server.map_utils import save_map`
- `scripts/test_draw_map.py:from server.map_utils import load_map, draw_map_ascii`
- `scripts/test_map_update.py:from server.map_utils import draw_map_ascii`
- `tests/test_map_utils.py:from server.map_utils import load_map, save_map, draw_map_ascii`
