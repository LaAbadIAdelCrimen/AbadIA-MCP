---
type: relation
load_tier: 2
schema_version: 1
from: "[[repos/scripts/README|scripts]]"
to: "[[repos/agent/README|agent]]"
relation_type: code
tags: [relation, code]
---

# scripts → code → agent

> One typed edge of the system graph. File path: `relations/code/scripts_code_agent.md`.

## Type

Direct Python import dependency. The agent-loading test script imports `agent.agent.load_tools_from_mcp` to unit-test tool discovery with mocked HTTP.

## Detail

| Touchpoint | Mechanism | Configuration |
|---|---|---|
| `agent.agent.load_tools_from_mcp` | Python import (inside test function with mocked HTTP) | — |

## Direction & contract

- **Caller / producer**: [[repos/scripts/README|scripts]].
- **Callee / consumer**: [[repos/agent/README|agent]].
- **Contract**: internal Python module API; no versioned contract.

## Evidence

- `scripts/test_agent_loading.py` — `from agent.agent import load_tools_from_mcp`
- `vault/agent-context/repo-cards/scripts.md` — Key Dependencies: "agent loading | agent.agent"
