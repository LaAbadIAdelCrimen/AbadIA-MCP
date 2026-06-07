---
type: meta
load_tier: 2
schema_version: 1
---

# Pending components (suspected, not yet evidenced with ≥ 2 consumers)

## server.common

- **Owner candidate**: `server-core`
- **Suspected consumers**: `tests` (confirmed: `test_common_extended.py` imports `sendCmd`)
- **Missing consumer**: no evidence of consumption outside `tests`; only 1 confirmed consumer. Not promoted.
- **Action**: re-evaluate if `scripts` or `agent` adds an import of `server.common`.

## server.config

- **Owner candidate**: `server-core`
- **Suspected consumers**: `tests` (confirmed: `test_map_utils.py` imports `server.config`)
- **Missing consumer**: no evidence of consumption outside `tests`; only 1 confirmed consumer. Not promoted.
- **Action**: re-evaluate if `scripts` or `agent` adds an import of `server.config`.

## server.main (app)

- **Owner candidate**: `server-core`
- **Suspected consumers**: `tests` (confirmed: `test_functional_server.py` and `test_server_extended.py` import `app` and endpoint functions)
- **Note**: both imports are in the same module (`tests`); only 1 consumer module. Not promoted.
- **Action**: re-evaluate if `agent` or another module imports `server.main.app`.
