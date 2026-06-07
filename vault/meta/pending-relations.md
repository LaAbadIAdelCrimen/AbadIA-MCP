---
type: meta
load_tier: 2
schema_version: 1
---

# Pending Relations — Suspected but Unconfirmed

Dependencies suspected from reading module docs but lacking direct code evidence to emit a confirmed edge.

## server-core → server-map (code)

**Suspicion**: `server/main.py` and `server/logic.py` likely call `server.map_utils` / `server.game_data` for map-based pathfinding (e.g., `find_path_to_location`, `get_game_map`). If confirmed, would produce `relations/code/server-core_code_server-map.md`.

**Why not emitted**: The repo-cards describe server-core as "game runtime" and server-map as "map storage/rendering" with the note that server-core's tools include `get_game_map` and `find_path_to_location` — likely using map module internals. However, these two modules share the `server/` directory with blurred boundaries; the distinction is architectural (subdir modules), not physical directories. No direct `from server.map_utils import` or `from server.map_definitions import` found in server-core's main entry points during this scan. Requires deeper source inspection before emitting.

## docs → server-core (other)

**Suspicion**: `docs/server_info.md` and `docs/mcp_server_guidelines.md` document server-core's API. This is documentation coverage, not a code/runtime dependency; no edge category fits cleanly. Not emitted as there is no executable dependency.
