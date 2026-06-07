---
type: repo-card
load_tier: 1
schema_version: 1
repo: tests
source: tests
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
stack: python
tags: [tests, repo-card]
---

# tests — Repo Card

> Tier-1 summary. Load this card to decide whether to load deeper test docs.

## What this module is

The `tests/` suite validates AbadIA-MCP across unit, integration, and live-agent layers using `pytest` and `unittest.mock`.

## Test layers at a glance

| Layer | Key files | Verifies |
|---|---|---|
| Unit — server logic | `test_logic_extended.py`, `test_movement_v2.py`, `test_monastic_navigation.py`, `test_map_utils.py`, `test_game_data_extended.py`, `test_internal_data.py`, `test_common_extended.py` | Pathfinding (A*), walkability, game-data CRUD, HTTP helpers — all in isolation |
| Integration — API | `test_functional_server.py`, `test_server_extended.py` | FastAPI endpoints and MCP tools via `TestClient` with mocked backend |
| Agent structure | `test_agent.py` | Root agent wiring: correct type, model, and tool registration |
| Placeholder | `test_initial.py` | Scaffold (`assert True`) |
| Live runners | `run_multiple_scenarios.py`, `run_reasoning_test.py` | End-to-end reasoning over narrative dilemmas against live Ollama |
| Fixture | `pruebas_pecado_input.json` | Dilemma corpus for reasoning regression tests |

## Key facts for agents

- 11 `test_*.py` files runnable with plain `pytest` from repo root (no live services needed).
- 2 standalone runner scripts require **Ollama on port 11434**; not CI-safe without it.
- No `conftest.py` or `pytest.ini` found; no coverage reporting configured.
- Isolation achieved via `unittest.mock.patch`; integration tests use `fastapi.testclient.TestClient`.

## Deeper docs

- [overview.md](../../repos/tests/overview.md) — strategy, layers, tooling
- [coverage.md](../../repos/tests/coverage.md) — per-file module mapping
- [runners-fixtures.md](../../repos/tests/runners-fixtures.md) — live runners and fixture corpus

## Evidence

- `tests/` — source directory
- `vault/repos/tests/` — documentation files
