---
type: repo-card
load_tier: 1
schema_version: 1
repo: agent
source: agent
commit: 9eace52
last_sync: 2026-06-06T18:16:00Z
stack: python
---

# agent — Repo Card

**A Google ADK-based LLM agent that investigates abbey mysteries while respecting monastic order rules.**

## What it does

The agent module implements an intelligent character (William of Baskerville) powered by Google's Agent Development Kit (ADK) and Anthropic's LiteLLM backend. It:

1. **Navigates the abbey game world** through a set of MCP tools (`move_to_location`, `investigate_location`, `talk_to_character`, etc.)
2. **Gathers clues and solves puzzles** using reasoning and observation
3. **Balances investigation with monastic duties** — adheres to prayer times, curfew, and the obedience meter to avoid expulsion

## Structure

- `agent.py` — agent runtime (ADK initialization, tool definitions, MCP calls)
- `core/` — placeholder for future agent-specific utilities
- `prompts/main.txt` — primary system prompt (character, goals, rules)
- `prompts/planner.txt` — planning prompt (currently empty)
- `prompts/executor.txt` — execution prompt (currently empty)

## Integration

The agent calls the **MCP server** (see `server-core`) via HTTP at `MCP_SERVER_URL` (default: `http://localhost:8000`). It uses LiteLLM to run inference locally without telemetry, powered by Anthropic's Claude models.

## Key constraints

- **Obsequium meter**: Disobedience to monastic rules depletes it; reaching zero ends the game.
- **Prayer times**: Must attend liturgy services (Matins, Prime, Terce, Sext, None, Vespers, Compline).
- **Night curfew**: Must return to cell after Compline and stay until morning.

## Evidence

- `agent/agent.py` — agent and tool implementations
- `agent/prompts/main.txt` — character and rules prompt
