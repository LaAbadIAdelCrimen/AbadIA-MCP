---
type: repo-doc
load_tier: 2
schema_version: 1
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
module: docs
tier: repo-doc
---

# ADRs — docs

## Purpose

The `adrs/` directory records architectural decisions using the standard ADR format. Each ADR captures a decision, its context, the alternatives considered, and the rationale for the chosen approach. They provide the "why" behind the system's design.

## Active ADRs

| ID | Title | Status |
|---|---|---|
| ADR-001 | Adoption of Harness Engineering v3.0 | Accepted |
| ADR-002 | Modular Documentation & The Vault Pattern | Accepted |
| ADR-003 | Agent UX: Persona & Journeys for Autonomous Logic | Accepted |
| ADR-004 | MCP Server as the Monastic Action Layer | Accepted |
| ADR-005 | Autonomous Planning Engine (ST-Loop) | Proposed |
| ADR-006 | Multisensory Sensors and Evolutive Learning | Accepted |
| ADR-011 | Monastic Rule Induction | TBD |

## Key decisions captured

- **HE v3.0** (ADR-001): The entire project is structured around Harness Engineering v3.0, a methodology for deterministic AI-agent pipelines.
- **Vault pattern** (ADR-002): Documentation is organized as a progressive-disclosure vault rather than a flat wiki, making it legible to autonomous agents.
- **MCP as action layer** (ADR-004): The MCP server is the sole action surface — agents never touch game internals directly.
- **ST-Loop engine** (ADR-005): The autonomous planning loop is stateless; state lives on disk between iterations.

## Evidence

- `docs/adrs/index.md`
- `docs/adrs/001-he-v3-adoption.md`
- `docs/adrs/002-modular-truth.md`
- `docs/adrs/003-agent-ux-persona.md`
- `docs/adrs/004-mcp-server-spec.md`
- `docs/adrs/005-st-loop-engine.md`
- `docs/adrs/006-experiential-harness.md`
- `docs/adrs/011-monastic-rule-induction.md`
