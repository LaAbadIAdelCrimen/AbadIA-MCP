---
type: relation
load_tier: 2
schema_version: 1
from: "[[repos/tests/README|tests]]"
to: "[[repos/agent/README|agent]]"
relation_type: code
tags: [relation, code]
---

# tests → code → agent

> One typed edge of the system graph. File path: `relations/code/tests_code_agent.md`.

## Type

Direct Python import dependency. `test_agent.py` imports `agent.agent` to verify the root agent's type, model, and tool registration.

## Detail

| Touchpoint | Mechanism | Configuration |
|---|---|---|
| `agent.agent` (module import) | Python import | — |
| `agent.agent.toggle_adso`, `move_to_location`, `investigate_location`, etc. | Python import | — |

## Direction & contract

- **Caller / producer**: [[repos/tests/README|tests]].
- **Callee / consumer**: [[repos/agent/README|agent]].
- **Contract**: internal Python module API; no versioned contract.

## Evidence

- `tests/test_agent.py` — `from agent import agent` and `from agent.agent import toggle_adso, move_to_location, ...`
- `vault/agent-context/repo-cards/tests.md` — "Agent structure | test_agent.py | Root agent wiring"
