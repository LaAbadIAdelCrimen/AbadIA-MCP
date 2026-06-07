---
type: repo-doc
load_tier: 1
schema_version: 1
repo: agent
source: agent
commit: 9eace52
last_sync: 2026-06-06T18:16:00Z
stack: python
tags: [agent, overview]
---

# agent — Overview

> When to load: understand the agent's purpose, its integration with the MCP server, the core reasoning loop, and the system prompts that guide its behavior.

## Purpose

The agent is a Google ADK-based intelligent assistant (using Anthropic's LiteLLM) that acts as William of Baskerville, a master detective investigating the mysteries at an abbey in a Vigasoco-engine game. It is responsible for:

- **Interactive investigation**: navigating the game world, talking to characters, gathering clues
- **Rule adherence**: respecting monastic order rules (prayer times, curfew, obedience meter)
- **Decision-making**: balancing exploration with mandatory liturgy and obligations
- **Tool use**: leveraging the MCP server's tools to observe and control the game state

## Architecture

The agent module consists of:

1. **Main agent runtime** (`agent.py`): Initializes the Google ADK Agent with LiteLLM backend, loads prompts, and defines static ADK-compliant tools that wrap HTTP calls to the MCP server.

2. **Core package** (`core/`): Placeholder for potential future agent-specific utilities and extensions (currently minimal).

3. **Prompt system** (three files):
   - `prompts/main.txt`: The primary system prompt establishing William of Baskerville's character, goals (uncover the truth), and the rules of the Benedictine order (prayer times, curfew, obsequium meter). Also instructs the agent to balance investigation with monastic duties.
   - `prompts/planner.txt`: (Currently empty; would specify planning/reasoning structure if populated.)
   - `prompts/executor.txt`: (Currently empty; would specify execution-specific behavior if populated.)

## Integration Points

- **MCP Server coupling**: The agent's tools (`toggle_adso`, `move_to_location`, `investigate_location`, `talk_to_character`, `get_full_game_state`, `send_game_command`, `find_path_to_location`, `get_possible_moves`, `move_cardinal`, `wait_action`, `get_game_map`, `initialize_game_map`, `get_current_game_status`, `save_current_game_status`, `reset_game`) all make HTTP POST/GET calls to the MCP server (default: `http://localhost:8000`). The base URL is configurable via the `MCP_SERVER_URL` environment variable.

- **LiteLLM model inference**: Uses LiteLLM (telemetry disabled, local cost mapping enabled) to run the inference loop. Model selection and parameters are driven by the ADK runtime.

## Key Interfaces

### Tools exposed to the agent:
- `toggle_adso()` → `{"status": "Follow|Wait"}`
- `move_to_location(location: str)` → game response
- `investigate_location(location: str)` → investigation result
- `talk_to_character(character: str)` → dialogue state
- `get_full_game_state()` → game JSON
- `send_game_command(command: str)` → acknowledgment
- And others (see server-core for full list)

### Configuration:
- `MCP_SERVER_URL`: HTTP endpoint for the game server (default: `http://localhost:8000`)
- `MAIN_PROMPT_PATH`, `GOALS_PATH`, `STRATEGIES_PATH`, `PERSONA_PATH`, `JOURNEYS_PATH`: File paths for contextual game data (goals, strategies, persona, journeys).

## Workflow (at runtime)

1. Agent is initialized with ADK runtime and LiteLLM backend.
2. Main prompt is loaded from disk.
3. On each turn:
   - Agent reasons about the current game state (via `get_full_game_state()`).
   - Selects an appropriate tool call based on goals and constraints (rules of the order).
   - Executes the tool, getting a response from the MCP server.
   - Iterates until the mystery is solved or the obsequium meter reaches zero.

## Evidence

- `agent/agent.py` — agent initialization, MCP tool wrappers, HTTP client setup, file loading helpers.
- `agent/__init__.py` — package entry point (empty).
- `agent/core/__init__.py` — core subpackage entry point (empty, placeholder for future utilities).
- `agent/prompts/main.txt` — primary system prompt (character, goals, rules, balance).
- `agent/prompts/planner.txt` — planning prompt (empty, placeholder).
- `agent/prompts/executor.txt` — execution prompt (empty, placeholder).

## Notes

- The agent relies on the MCP server being running and accessible at the configured URL.
- The obsequium meter (obedience) is a critical game constraint; if it reaches zero, the agent is expelled and the game ends.
- LiteLLM telemetry is disabled to allow offline/local execution.
- The planner and executor prompts are currently empty; they are reserved for future extensions to specialize planning and execution behavior.
