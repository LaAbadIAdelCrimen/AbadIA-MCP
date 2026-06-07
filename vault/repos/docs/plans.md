---
type: repo-doc
load_tier: 2
schema_version: 1
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
module: docs
tier: repo-doc
---

# Plans — docs

## Purpose

The `plans/` directory contains implementation plans, refactor proposals, and walkthroughs. Plans describe how a feature or change should be implemented; walkthroughs record how it was actually executed (step-by-step transcripts of an implementation run). This dual format supports reproducibility and retrospective learning.

## Contents

| File | Type | Subject |
|---|---|---|
| `agent_integration_walkthrough.md` | Walkthrough | How the AI agent was integrated with the MCP server |
| `agent_mcp_integration_plan.md` | Plan | Plan for agent ↔ MCP integration |
| `doc_unification_plan.md` | Plan | Documentation consolidation strategy |
| `doc_unification_walkthrough.md` | Walkthrough | Execution record of doc unification |
| `mcp_sse_refactor_proposal.md` | Plan | Proposal to refactor MCP transport to SSE |
| `mcp_sse_refactor_walkthrough.md` | Walkthrough | SSE refactor execution record |
| `movement_validation_walkthrough.md` | Walkthrough | Movement validation implementation |
| `movement_volume_correction_plan.md` | Plan | Fix for movement volume calculation |
| `PLN-001-navigation-refactor-he-v3.md` | Plan | Navigation refactor aligned with HE v3.0 |

## Pattern

Plans follow a structured format: goal → approach → steps → risks. Walkthroughs are chronological records of actual execution, useful for tracing what was done and why deviations occurred.

## Evidence

- `docs/plans/agent_integration_walkthrough.md`
- `docs/plans/agent_mcp_integration_plan.md`
- `docs/plans/doc_unification_plan.md`
- `docs/plans/mcp_sse_refactor_proposal.md`
- `docs/plans/mcp_sse_refactor_walkthrough.md`
- `docs/plans/movement_validation_walkthrough.md`
- `docs/plans/movement_volume_correction_plan.md`
- `docs/plans/PLN-001-navigation-refactor-he-v3.md`
