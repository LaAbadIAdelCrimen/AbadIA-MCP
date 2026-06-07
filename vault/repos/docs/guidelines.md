---
type: repo-doc
load_tier: 2
schema_version: 1
commit: 9eace52
last_sync: 2026-06-07T00:00:00Z
module: docs
tier: repo-doc
---

# Guidelines — docs

## Purpose

Three guideline documents describe the operational contracts for the AI agent and the MCP server. They are the primary onboarding resources for developers (and agents) who need to extend or operate the system.

## `agent_guidelines.md` — AI Agent Developer Guide

Targets junior Python developers and autonomous agents. Covers:
- **Architecture**: The agent is the "strategic thinker" — makes high-level game decisions via the MCP server as its action surface.
- **Core technologies**: Python 3.9+, Google Agents Developer Kit (ADK), MCPtools for Google.
- **Project structure**: `agent/agent.py` (entry point, tool loader, system prompt builder), `agent/prompts/` (executor.txt, main.txt, planner.txt).
- **Extension model**: How to add new tools and update prompts.

## `mcp_server_guidelines.md` — MCP Server Extension Guide

Covers how to add new tools, endpoints, and behaviors to the MCP server without breaking the existing contract.

## `server_info.md` — MCP Server Technical Reference

Detailed technical reference:
- **Architecture**: FastAPI + MCP SDK (FastMCP) with dual REST + SSE transport.
- **Core logic**: Orientation-based movement (`path2Pos`), orientation model (0=East, 1=South, 2=West, 3=North).
- **API surface**: Tool definitions, endpoint structure, Swagger docs at `/docs`.

## Evidence

- `docs/agent_guidelines.md`
- `docs/mcp_server_guidelines.md`
- `docs/server_info.md`
