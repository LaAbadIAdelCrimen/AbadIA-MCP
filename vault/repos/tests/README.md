---
type: repo-index
load_tier: 1
schema_version: 1
repo: tests
source: tests
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
stack: python
tags: [tests, index]
---

# tests — Index

> When to load: entry point for any query about the AbadIA-MCP test suite.

## Sections

| File | What it covers |
|---|---|
| [overview.md](overview.md) | Test strategy, layer breakdown, tooling |
| [coverage.md](coverage.md) | Per-file mapping of each test to the module/behaviour it verifies |
| [runners-fixtures.md](runners-fixtures.md) | Live scenario runners and the dilemma fixture corpus |

## Quick summary

The suite has three layers: **unit tests** for server modules (logic, movement, map, game data, common), **integration tests** for FastAPI endpoints and MCP tools via `TestClient`, and **live scenario runners** that require Ollama on port 11434. Fourteen files total: 11 `test_*.py`, 2 standalone runners, and 1 JSON fixture.

## Evidence

- `tests/` — source directory for all files in this module
