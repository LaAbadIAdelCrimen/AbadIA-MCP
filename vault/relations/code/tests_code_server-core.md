---
type: relation
load_tier: 2
schema_version: 1
from: "[[repos/tests/README|tests]]"
to: "[[repos/server-core/README|server-core]]"
relation_type: code
tags: [relation, code]
---

# tests → code → server-core

> One typed edge of the system graph. File path: `relations/code/tests_code_server-core.md`.

## Type

Direct Python import dependency. The test suite imports server-core modules to exercise pathfinding, game state logic, HTTP helpers, and API endpoints.

## Detail

| Touchpoint | Mechanism | Configuration |
|---|---|---|
| `server.main.app` | `fastapi.testclient.TestClient` | — |
| `server.logic.*` (pathfinding, movement, walkability) | Python import | — |
| `server.internal_game_data.*` | Python import | — |
| `server.config` | Python import | — |

## Direction & contract

- **Caller / producer**: [[repos/tests/README|tests]].
- **Callee / consumer**: [[repos/server-core/README|server-core]].
- **Contract**: internal Python module API; no versioned contract.

## Evidence

- `tests/test_functional_server.py` — `from server.main import app`
- `tests/test_server_extended.py` — `from server.main import app`
- `tests/test_logic_extended.py` — `from server.logic import ...`
- `tests/test_movement_v2.py` — `from server.logic import move_cardinal_internal, wait_internal`
- `tests/test_monastic_navigation.py` — `from server.logic import check_volume_walkable, is_cell_occupied_by_any_character`
- `tests/test_internal_data.py` — `from server.internal_game_data import ...`
