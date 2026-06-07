---
type: repo-doc
load_tier: 2
schema_version: 1
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
module: docs
tier: repo-doc
---

# Specs — docs

## Purpose

The `specs/` directory, together with `SPECS.md` (the master index), defines the technical contracts of AbadIA-MCP. All specs are modularized to stay under 200 lines, following the **Agent Legibility Gate** principle: any spec must be graspable by an autonomous agent in one read.

## Master index (`SPECS.md`)

Groups specs into three layers:
1. **Strategic layer** — user personas (Guillermo, Adso, El Cronista) and user journeys (standardized agent workflows).
2. **Technical contracts** — movement logic (2×2 volume rule, cardinal mapping), data models (JSON schemas, game state), environmental sensors (vision, sound, smell).
3. **Operational specs** — logging refinery (monitoring, telemetry, structured logging).

## Individual spec files

| File | Content |
|---|---|
| `specs/mcp-api.md` | Tool definitions and API endpoints exposed by the MCP server |
| `specs/movement.md` | 2×2 volume rule and orientation-based cardinal mapping |
| `specs/movement-v2.md` | Revised movement spec |
| `specs/data-models.md` | JSON schemas and game-state structures |
| `specs/environmental-sensors.md` | Vision, sound, smell processing contracts |
| `specs/logging-refinery.md` | Structured logging and telemetry contracts |
| `specs/navigation-map.md` | Monastery map navigation contracts |
| `specs/persistence-harness.md` | State persistence contracts |
| `specs/user-journeys/` | Standardized workflows for autonomous agents |
| `specs/user-personas/` | Persona definitions (Guillermo, Adso, El Cronista) |

## Conventions

- Each spec is self-contained and cites its own invariants.
- Specs reference ADRs for the "why" behind a design decision.
- `oldspecs.md` holds superseded specs (archived; do not treat as live contracts).

## Evidence

- `docs/SPECS.md`
- `docs/specs/mcp-api.md`
- `docs/specs/movement.md`
- `docs/specs/data-models.md`
- `docs/specs/environmental-sensors.md`
- `docs/specs/logging-refinery.md`
- `docs/specs/navigation-map.md`
- `docs/specs/persistence-harness.md`
- `docs/specs/user-journeys`
- `docs/specs/user-personas`
- `docs/oldspecs.md`
