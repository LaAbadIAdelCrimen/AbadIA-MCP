---
type: relation
load_tier: 2
schema_version: 1
from: "[[repos/tests/README|tests]]"
to: "[[repos/server-map/README|server-map]]"
relation_type: code
tags: [relation, code]
---

# tests → code → server-map

> One typed edge of the system graph. File path: `relations/code/tests_code_server-map.md`.

## Type

Direct Python import dependency. `test_map_utils.py` imports `server.map_utils` (server-map scope) to test map persistence and ASCII rendering.

## Detail

| Touchpoint | Mechanism | Configuration |
|---|---|---|
| `server.map_utils.load_map`, `save_map`, `draw_map_ascii` | Python import | `server.config` for STORE_PATH |

## Direction & contract

- **Caller / producer**: [[repos/tests/README|tests]].
- **Callee / consumer**: [[repos/server-map/README|server-map]].
- **Contract**: internal Python module API; no versioned contract.

## Evidence

- `tests/test_map_utils.py` — `import server.config` and `from server.map_utils import load_map, save_map, draw_map_ascii`
- `vault/repos/tests/coverage.md` — test_map_utils.py maps to server-map module
