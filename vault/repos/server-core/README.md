---
type: repo-doc
load_tier: 2
schema_version: 1
repo: server-core
source: server
commit: 00295fe
last_sync: 2026-06-06T16:00:56Z
stack: python
tags: [server-core, index]
---

# server-core — Section Index

> Deep docs for the AbadIA-MCP server's core logic and runtime (excludes the
> game map and HTTP API, which live in the `server-map` module).

## Sections

- [[repos/server-core/overview]] — Purpose, entry point, MCP integration, and the full table of exposed MCP tools.

## Scope

Core logic and runtime under `server/`: `main.py`, `logic.py`, `game_data.py`,
`internal_game_data.py`, `common.py`, `config.py`, `logger_config.py`,
`ansi_colors.py`. Excludes `map_definitions.py`, `map_utils.py`, and `api/`.

## Repo card

- [[agent-context/repo-cards/server-core]]
