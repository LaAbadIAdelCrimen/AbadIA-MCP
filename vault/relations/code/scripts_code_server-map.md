---
type: relation
load_tier: 2
schema_version: 1
from: "[[repos/scripts/README|scripts]]"
to: "[[repos/server-map/README|server-map]]"
relation_type: code
tags: [relation, code]
---

# scripts → code → server-map

> One typed edge of the system graph. File path: `relations/code/scripts_code_server-map.md`.

## Type

Direct Python import dependency. Map-generation and test scripts import `server.map_utils` and `server.map_definitions` (both in the server-map module scope) to generate, load, and render ASCII maps.

## Detail

| Touchpoint | Mechanism | Configuration |
|---|---|---|
| `server.map_utils.save_map`, `load_map`, `draw_map_ascii` | Python import | — |
| `server.map_utils.draw_map_ascii` (via `server.game_data`) | Python import | — |

## Direction & contract

- **Caller / producer**: [[repos/scripts/README|scripts]].
- **Callee / consumer**: [[repos/server-map/README|server-map]].
- **Contract**: internal Python module API; no versioned contract.

## Evidence

- `scripts/generate_map.py` — `from server.map_utils import save_map`
- `scripts/test_draw_map.py` — `from server.map_utils import load_map, draw_map_ascii`
- `scripts/test_map_update.py` — `from server.map_utils import draw_map_ascii`
- `vault/agent-context/repo-cards/scripts.md` — Key Dependencies table: "map scripts | server.map_utils, server.game_data"
