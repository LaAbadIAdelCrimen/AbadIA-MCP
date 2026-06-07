---
type: repo-doc
load_tier: 2
schema_version: 1
title: CI & Quality Tooling
repo: scripts
section: ci-tooling
commit: 9eace52
last_sync: 2026-06-06T00:00:00Z
---

# CI & Quality Tooling

## Overview

Shell scripts that enforce quality gates in CI / pre-commit hooks. Currently one script implements the coverage ratchet.

## complexity-ratchet.sh

**Purpose:** Pre-commit / CI gate that runs the full test suite with coverage and blocks the commit if coverage on `server/` falls below 90%. Implements the "Beyoncé Rule" (if you liked it, you should have put a test on it).

**Invocation:**
```
bash scripts/complexity-ratchet.sh
```
or as a git pre-commit hook.

**Behaviour:**
1. Runs `./venv/bin/pytest --cov=server tests/` using the project's virtualenv pytest.
2. If pytest exits 0 (tests pass, coverage ≥ threshold), prints a success banner and exits 0.
3. If pytest exits non-zero (tests fail or coverage < 90%), prints a failure banner with the Beyoncé Rule reminder and exits 1, blocking the commit.

**Configuration:** Coverage threshold is hardcoded to `THRESHOLD=90`. Coverage settings (omit paths, fail-under) are delegated to `pyproject.toml` (pytest-cov reads it automatically).

**Inputs:** Project virtualenv at `./venv/`; test suite under `tests/`; `pyproject.toml` coverage config.  
**Outputs:** Exit code 0 (pass) or 1 (fail); banner messages to stdout.

**Named entities:** `VENV_PATH`, `THRESHOLD`.

## Evidence

- `scripts/complexity-ratchet.sh`
- `tests/` (test suite executed)
- `pyproject.toml` (coverage configuration)
