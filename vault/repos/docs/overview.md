---
type: repo-doc
load_tier: 2
schema_version: 1
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
module: docs
tier: repo-doc
---

# Overview — docs

The `docs/` directory is the central knowledge base of the AbadIA-MCP project. It is not executable code but a structured documentation corpus that captures architecture decisions, technical specifications, operational guidelines, production artefacts (books, packs), and a research wiki. It serves both human contributors and AI agents (via the vault and repo-cards) navigating the project.

## Purpose

- Ground truth for system contracts (specs, ADRs).
- Onboarding reference for developers and autonomous agents.
- Repository of strategic, literary, and lore production content generated around the project.
- Source of guidelines that the AI agent runtime reads to understand its own rules.

## Top-level structure

| Path | Role |
|---|---|
| `SPECS.md` | Master specs index (HE v3.0 entry point) |
| `specs/` | Modular technical contracts (≤200 lines each) |
| `adrs/` | Architecture Decision Records |
| `plans/` | Integration plans, refactor proposals, walkthroughs |
| `wiki/` | Research hub — concepts, lore, game knowledge, logs |
| `agent_guidelines.md` | Developer/agent onboarding for the AI agent |
| `mcp_server_guidelines.md` | MCP server extension guide |
| `server_info.md` | Technical reference for the MCP server API |
| `production/` | Published packs, books, manifestos |
| `harness/` | Harness-specific workflow docs |
| `BACKLOG.md` | Open tasks and ideas |
| `oldspecs.md` | Archived legacy specifications |
| `abadia_mcp.postman_collection.json` | Postman collection for API testing |
| `vault-legacy/` | Previous non-graph-vault documentation (historical) |

## Evidence

- `docs/SPECS.md`
- `docs/agent_guidelines.md`
- `docs/mcp_server_guidelines.md`
- `docs/server_info.md`
- `docs/BACKLOG.md`
