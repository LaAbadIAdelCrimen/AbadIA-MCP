---
type: repo-doc
load_tier: 1
schema_version: 1
repo: server-map
source: server
commit: 00295fe
last_sync: 2026-06-06T18:00:00Z
stack: python
tags: [server-map, index]
---

# server-map — Documentation Index

The `server-map` module encompasses the game map system, including storage, rendering, and API surface for map operations.

## Sections

- **[Domain Model](domain-model.md)** — Core data structures for cells, floors, and maps; character and object mappings.
- **[APIs and Utilities](apis.md)** — Map storage/loading, ASCII rendering, and API package structure.

## Quick reference

| Aspect | Coverage |
|--------|----------|
| **Data structures** | Cell dict with optional `c` (char), `o` (object), `h` (height) keys; floors as 2D arrays; maps as lists of floors. |
| **Persistence** | JSON-based storage via `load_map()` and `save_map()` functions. |
| **Rendering** | ASCII viewport rendering with color support; 16-cell grid anchors. |
| **Entity mapping** | CHARACTER_SYMBOLS and OBJECT_SYMBOLS lookup tables for display glyphs. |
| **API surface** | `server/api/` and `server/api/v1/` packages; currently namespace-only (no endpoints implemented). |

## Related documentation

- **server-core**: Runtime logic, game state, and main entry point (separate module).
- **Coordinate system**: TBD (origin, axis orientation to be documented).
- **Future REST API**: `server/api/v1/` is reserved for endpoint implementation.
