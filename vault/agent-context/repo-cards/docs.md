---
type: repo-card
load_tier: 1
schema_version: 1
repo: docs
source: docs
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
stack: generic
---

# docs — Repo Card

**The project's central knowledge base: specifications, ADRs, guidelines, plans, wiki, and production artefacts for AbadIA-MCP.**

## What it contains

The `docs/` directory is a structured documentation corpus that captures:

1. **Technical contracts** — `SPECS.md` (master index, HE v3.0) and modular spec files under `specs/` (≤200 lines each).
2. **Architecture decisions** — `adrs/` with timestamped ADR files recording key design choices.
3. **Plans** — `plans/` holds integration plans, refactor proposals, and feature walkthroughs.
4. **Research wiki** — `wiki/` is a research hub covering game concepts, lore, abbey knowledge, and exploration logs.
5. **Agent and developer guidelines** — `agent_guidelines.md`, `mcp_server_guidelines.md`, `server_info.md`.
6. **Production artefacts** — `production/` contains published packs, books, and manifestos; `harness/` holds harness workflow docs.
7. **Utilities** — `BACKLOG.md` (open tasks), `abadia_mcp.postman_collection.json` (API testing), `oldspecs.md` (archived legacy specs).

## Key files for agents

| File | Purpose |
|---|---|
| `docs/agent_guidelines.md` | Rules the AI agent must follow |
| `docs/mcp_server_guidelines.md` | How to extend the MCP server |
| `docs/server_info.md` | MCP server API reference |
| `docs/SPECS.md` | Entry point to all technical specs |

## Evidence

- `docs/SPECS.md`
- `docs/agent_guidelines.md`
- `docs/mcp_server_guidelines.md`
- `docs/adrs/`
- `docs/plans/`
- `docs/wiki/`
