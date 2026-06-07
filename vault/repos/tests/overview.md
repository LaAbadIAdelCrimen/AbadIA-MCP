---
type: repo-doc
load_tier: 2
schema_version: 1
repo: tests
source: tests
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
stack: python
tags: [tests, overview]
---

# tests — Overview

> When to load: understanding the test strategy, coverage scope, and how the suite is organized.

## Purpose

The `tests/` suite validates AbadIA-MCP across three layers: unit tests targeting individual server modules, integration tests exercising the FastAPI surface via `TestClient`, and scenario runners that drive the live Ollama-backed agent through narrative dilemmas. The suite is built with `pytest` and uses `unittest.mock` extensively to isolate server-side dependencies.

## Test layers

| Layer | Files | What it verifies |
|---|---|---|
| Unit — server logic | `test_logic_extended.py`, `test_movement_v2.py`, `test_monastic_navigation.py`, `test_map_utils.py`, `test_game_data_extended.py`, `test_internal_data.py`, `test_common_extended.py` | Internal algorithms (A*, pathfinding, cell access, state management) in isolation from the running game |
| Integration — API | `test_functional_server.py`, `test_server_extended.py` | FastAPI endpoints and MCP tools end-to-end using `TestClient`; mocks external game backend |
| Agent structure | `test_agent.py` | Root agent wiring: correct `Agent` type, `LiteLlm` model, expected tool set registered |
| Placeholder | `test_initial.py` | Single `assert True` — scaffolding for future tests |
| Scenario runners | `run_multiple_scenarios.py`, `run_reasoning_test.py` | Live integration against Ollama; feeds narrative dilemmas and inspects agent reasoning |
| Fixture | `pruebas_pecado_input.json` | JSON dilemma corpus consumed by `run_reasoning_test.py` |

## Tooling

- Runner: `pytest` (standard invocation from repo root).
- Mocking: `unittest.mock.patch` and `MagicMock` for game-backend and HTTP calls.
- Integration helper: `fastapi.testclient.TestClient` for HTTP-layer tests without a live server.
- Live runner: subprocess-based execution that requires Ollama on port 11434.

## Evidence

- `tests/test_agent.py` — agent structure assertions
- `tests/test_initial.py` — placeholder
- `tests/test_functional_server.py` — API integration tests
- `tests/test_server_extended.py` — extended MCP/REST coverage
- `tests/test_logic_extended.py` — logic module unit tests
- `tests/test_movement_v2.py` — cardinal movement unit tests
- `tests/test_monastic_navigation.py` — walkability and navigation unit tests
- `tests/test_map_utils.py` — map I/O unit tests
- `tests/test_game_data_extended.py` — game_data module unit tests
- `tests/test_internal_data.py` — internal_game_data unit tests
- `tests/test_common_extended.py` — common module unit tests
- `tests/run_multiple_scenarios.py` — multi-scenario live runner
- `tests/run_reasoning_test.py` — dilemma reasoning live runner
- `tests/pruebas_pecado_input.json` — dilemma fixture corpus

## Open questions

- TBD: No `pytest.ini` or `conftest.py` found — confirm whether coverage reporting or custom markers are configured elsewhere.
