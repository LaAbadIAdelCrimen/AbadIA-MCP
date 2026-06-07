---
type: repo-doc
load_tier: 2
schema_version: 1
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
module: docs
tier: repo-doc
---

# Artifacts — docs

## Purpose

Miscellaneous artifacts and archived content in `docs/` that do not belong to the structured documentation sections above.

## `abadia_mcp.postman_collection.json`

A Postman collection for manually testing the MCP server REST API. Contains pre-configured requests for all public endpoints. Useful for integration testing and exploring the API surface without running the AI agent.

## `BACKLOG.md`

Informal backlog of open tasks, ideas, and deferred work for the project. Not a formal issue tracker — a scratchpad for items that are known but not yet planned.

## `oldspecs.md`

Archived legacy specifications that have been superseded by the modular specs in `specs/`. Kept for historical reference. Do not use as a live contract — use `specs/` instead.

## `vault-legacy/`

The previous non-graph-vault documentation system. Contains:
- `index.md` — old vault entry point.
- `adrs/` — ADRs in the legacy format.
- `build.md`, `harness.md`, `security.md`, `services.md`, `standards.md`, `standards/` — legacy topic files.

This is a historical artefact. The current vault (graph-vault in `vault/`) supersedes it entirely.

## Evidence

- `docs/abadia_mcp.postman_collection.json`
- `docs/BACKLOG.md`
- `docs/oldspecs.md`
- `docs/vault-legacy/index.md`
- `docs/vault-legacy/build.md`
- `docs/vault-legacy/services.md`
