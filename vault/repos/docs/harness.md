---
type: repo-doc
load_tier: 2
schema_version: 1
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
module: docs
tier: repo-doc
---

# Harness — docs

## Purpose

The `harness/` directory contains documentation specific to the Claude Code harness and ralph-loop workflow used to develop and maintain AbadIA-MCP. This is meta-documentation about the development process itself, not the application.

## Contents

### `harness/ralph-graph-vault-workflow.md`
Documents the workflow for building and maintaining the graph-vault using the ralph loop. Describes how the `graph-vault` skill interacts with the ralph orchestration system to progressively document modules.

### `harness/skills/`
Skill-specific documentation for the harness. Contains guidance on how individual skills are structured and invoked within the claude-code / ralph ecosystem.

## Relationship to other docs

The harness docs complement:
- `adrs/006-experiential-harness.md` — the ADR that justified the harness approach.
- `production/pack-008-experiential-harness/` — the published pack describing it.
- `production/pack-015-ralph-loop/` — the Ralph Loop standard pack.

## Evidence

- `docs/harness/ralph-graph-vault-workflow.md`
- `docs/harness/skills`
