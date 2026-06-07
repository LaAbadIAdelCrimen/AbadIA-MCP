---
type: repo-doc
load_tier: 2
schema_version: 1
title: Knowledge Synthesis & Reflection Tools
repo: scripts
section: knowledge-synthesis
commit: 9eace52
last_sync: 2026-06-06T00:00:00Z
---

# Knowledge Synthesis & Reflection Tools

## Overview

Scripts that operate on session logs and agent outputs to synthesise knowledge into a local wiki (`~/wiki`) and to perform domain-contextualised reflection using an LLM. These tools implement the GBrain Layer 8 "Dreamer" pattern and the Obsequium-analysis workflow.

## dreamer.py

**Purpose:** Semantic synthesis of session log files into the Research Hub wiki (`~/wiki`). Implements GBrain Layer 8 (the Dreamer, Alpha v1.0) — extracts bold-delimited concept terms from Markdown logs and creates or updates per-concept files under `~/wiki/concepts/`.

**Invocation:**
```
python scripts/dreamer.py
```

**Behaviour (main block):** Scans `~/wiki/logs/` for log files whose filename contains today's date (format `YYYYMMDD`) and ending in `.md`. For each matching file, calls `synthesize_log(log_path)`, which uses a regex heuristic (`**term**`) to extract concept names, normalises them to kebab-case filenames, and either creates a new concept file or appends an "Updated during Dream Cycle" entry to an existing one.

**Named entities:** `synthesize_log`, `ensure_dirs`, `WIKI_PATH`, `LOG_DIR`, `CONCEPTS_DIR`, `ENTITIES_DIR`.

**Note:** The file contains a merge-conflict artifact (unresolved `<<<<<<< HEAD` block) with an alternative `extract_thoughts_from_log` function that parses `[THOUGHT LOG]` prefixes and JSON-embedded `thought` fields from ADK agent logs. Both variants exist in the file; the conflict must be resolved before production use.

**Inputs:** `~/wiki/logs/*.md` files matching today's date.  
**Outputs:** Markdown files under `~/wiki/concepts/`; `~/wiki/entities/` directory created but not written to by current logic.

## analyze_sin.py

**Purpose:** Domain-contextualised reflection tool. Given a description of a rule violation ("sin" — loss of Obsequium) committed by Guillermo, queries a local LLM (Ollama `deepseek-r1:1.5b`) for a monastic-authority analysis and appends the result to a lessons-learned wiki page.

**Invocation:**
```
python scripts/analyze_sin.py 'descripción del suceso'
```

**Behaviour:** Formats a Spanish-language prompt asking the LLM to identify the violated monastic rule, explain its significance in the Horarium/location context, and give corrective advice. Calls `ollama run deepseek-r1:1.5b` via `subprocess.run` (timeout 120 s). Appends the timestamped result to `~/wiki/concepts/lecciones-aprendidas.md`.

**Named entities:** `analyze_sin`.

**Inputs:** CLI argument — free-text description of the incident; Ollama service running locally with `deepseek-r1:1.5b` pulled.  
**Outputs:** Appended entry in `~/wiki/concepts/lecciones-aprendidas.md`; analysis text printed to stdout.

## st_loop.py

**Purpose:** Demonstration of the HE v3.0 ST-Loop (Sense–Think–Loop) planning pattern. Given a natural-language goal, prints a structured sequence: vault consultation (services, security policies), atomic task generation, and harness-requirement definition (Beyoncé Rule).

**Invocation:**
```
python scripts/st_loop.py
```

**Behaviour (main block):** Calls `st_loop_demonstration("Arrive at the abbey and meet the Abbot.")` which prints a step-by-step mock of the ST-Loop: reads available tools from a vault services path, reads security policies, generates a three-task plan (`T001`–`T003`), and names the required verification harness (`tests/test_meeting_abbot.py`). All vault/policy reads are mocked in-memory; no actual files are read.

**Named entities:** `st_loop_demonstration`.

**Inputs:** None (hardcoded demo goal).  
**Outputs:** Structured plan printed to stdout.

## Evidence

- `scripts/dreamer.py`
- `scripts/analyze_sin.py`
- `scripts/st_loop.py`
