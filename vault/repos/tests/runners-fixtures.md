---
type: repo-doc
load_tier: 2
schema_version: 1
repo: tests
source: tests
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
stack: python
tags: [tests, runners, fixtures]
---

# tests — Runners and Fixtures

> When to load: understanding how live scenario testing works and what fixture data is used.

## run_multiple_scenarios.py

A standalone script (not a pytest test) that exercises the live agent over a curated set of narrative dilemmas. It launches the agent as a subprocess and feeds each scenario prompt in turn, then captures and prints the agent's response.

**Scenarios covered** (hardcoded in the script):
- *Jorge at Scriptorium* — confront or follow the blind monk.
- *Abbot Query* — accuse Malachia or request more time.
- *Vespers Bell* — attend Vespers or continue searching the labyrinth.
- *Kitchen Key* — take a risk or avoid suspicion.
- *Scared Adso* — invoke monastic authority or comfort the novice.
- *Labyrinth Navigation* — multi-step pathfinding dilemma.

**Requirements**: Ollama running on port 11434; the agent module importable from the repo root.

**Role**: Smoke-test for end-to-end agent reasoning; not suitable for CI without a live Ollama instance.

## run_reasoning_test.py

A standalone script that reads dilemma prompts from `tests/pruebas_pecado_input.json`, invokes the agent subprocess for each, and prints structured output showing the reasoning chain and chosen action.

**Requirements**: Ollama on port 11434; `tests/pruebas_pecado_input.json` present at the project root.

**Role**: Regression harness for dilemma-reasoning quality; outputs are inspected manually or captured for comparison.

## pruebas_pecado_input.json

JSON array of dilemma objects consumed by `run_reasoning_test.py`. Each object contains:
- A narrative context (location, risk, Obsequium level).
- Two options (A and B) with associated consequences.
- A task prompt requesting the agent to reason and name an action or tool.

**Role**: Fixture corpus for moral-reasoning evaluation; changing this file changes the scope of the reasoning test.

## Evidence

- `tests/run_multiple_scenarios.py`
- `tests/run_reasoning_test.py`
- `tests/pruebas_pecado_input.json`

## Open questions

- TBD: No CI job found that runs these runners; confirm whether they are executed manually only or gated by some external workflow.
