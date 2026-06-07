---
type: relation
load_tier: 2
schema_version: 1
from: "[[repos/scripts/README|scripts]]"
to: "[[repos/server-core/README|server-core]]"
relation_type: code
tags: [relation, code]
---

# scripts → code → server-core

> One typed edge of the system graph. File path: `relations/code/scripts_code_server-core.md`.

## Type

Direct Python import dependency. Several scripts import server-core modules (`server.logic`, `server.game_data`, `server.config`) to exercise game logic offline or run integration diagnostics.

## Detail

| Touchpoint | Mechanism | Configuration |
|---|---|---|
| `server.logic.get_possible_moves_internal` | Python import | — (must run from repo root with PYTHONPATH) |
| `server.game_data.update_map_from_game_state`, `load_game_map`, `get_game_map` | Python import | — |
| `server.config` | Python import | — |

## Direction & contract

- **Caller / producer**: [[repos/scripts/README|scripts]].
- **Callee / consumer**: [[repos/server-core/README|server-core]].
- **Contract**: internal Python module API; no versioned contract.

## Evidence

- `scripts/test_movement_logic.py` — `from server.logic import get_possible_moves_internal`
- `scripts/test_map_update.py` — `from server.game_data import update_map_from_game_state, load_game_map, get_game_map`
- `vault/agent-context/repo-cards/scripts.md` — Key Dependencies table
