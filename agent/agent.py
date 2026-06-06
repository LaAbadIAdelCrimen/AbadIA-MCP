import os
import httpx
import litellm
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# Disable LiteLLM telemetry and remote model cost mapping for offline/local execution
litellm.telemetry = False
litellm.local_model_cost_map = True


# --- Configuration ---
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
mcp_client = httpx.Client(base_url=MCP_SERVER_URL)

# --- File Paths & Loading ---
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN_PROMPT_PATH = os.path.join(project_root, "agent/prompts/main.txt")
GOALS_PATH = os.path.join(project_root, "game_data/goals.md")
STRATEGIES_PATH = os.path.join(project_root, "game_data/strategies.md")
PERSONA_PATH = os.path.join(project_root, "docs/specs/agent-persona.md")
JOURNEYS_PATH = os.path.join(project_root, "docs/specs/agent-journeys.md")

def load_file_content(path):
    """A helper function to load the content of a file."""
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# --- Static ADK-Compliant Tools ---

def toggle_adso() -> dict:
    """Toggles Adso between 'Follow' and 'Wait' states using the 'S' command."""
    try:
        response = mcp_client.post("/tools/toggle_adso")
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as e:
        return {"error": str(e)}

def move_to_location(location: str) -> dict:
    """Moves Guillermo to a named location in the abbey (e.g., 'library', 'church')."""
    try:
        response = mcp_client.post("/tools/move_to_location", params={"location": location})
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as e:
        return {"error": str(e)}

def investigate_location(location: str) -> dict:
    """Moves to and investigates a named location in the abbey (e.g., 'library', 'church')."""
    try:
        response = mcp_client.post("/tools/investigate_location", params={"location": location})
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as e:
        return {"error": str(e)}

def talk_to_character(character: str) -> dict:
    """Moves to a character and initiates a conversation (e.g., 'abbot', 'jorge')."""
    try:
        response = mcp_client.post("/tools/talk_to_character", params={"character": character})
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as e:
        return {"error": str(e)}

def get_full_game_state() -> dict:
    """Retrieves the complete current game state JSON from the MCP server."""
    try:
        response = mcp_client.get("/tools/get_full_game_state")
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as e:
        return {"error": str(e)}

def send_game_command(command: str) -> dict:
    """Sends a single, low-level command to the game (e.g., 'UP', 'DOWN', 'SPACE')."""
    try:
        response = mcp_client.post("/tools/send_game_command", params={"command": command})
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as e:
        return {"error": str(e)}

def find_path(dest_x: int, dest_y: int, floor: int = 0) -> dict:
    """Calculates a path of commands to reaching specific coordinates."""
    try:
        response = mcp_client.post("/tools/find_path_to_location", params={"dest_x": dest_x, "dest_y": dest_y, "floor": floor})
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as e:
        return {"error": str(e)}

def get_possible_moves() -> dict:
    """Calculates all possible moves for Guillermo's current state."""
    try:
        response = mcp_client.get("/tools/get_possible_moves")
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as e:
        return {"error": str(e)}

def thought(text: str) -> dict:
    """Records an internal thought or reasoning step during the decision-making process.

    Args:
        text: The detailed text content representing the agent's internal thought.
    """
    print(f"\n[THOUGHT LOG]: {text}\n")
    return {"status": "Thought logged successfully"}

# --- Prompt Loading & Construction ---
main_prompt = load_file_content(MAIN_PROMPT_PATH)
goals = load_file_content(GOALS_PATH)
strategies = load_file_content(STRATEGIES_PATH)
persona = load_file_content(PERSONA_PATH)
journeys = load_file_content(JOURNEYS_PATH)

system_prompt = f"""
# YOUR IDENTITY (Agent Persona)
{persona if persona else main_prompt}

# YOUR MISSION GOALS
{goals}

# EXPLORATION PROTOCOLS (Agent Journeys)
{journeys}

# AVAILABLE STRATEGIES
{strategies}

# EXECUTION HARNESS
You must play the game to achieve your goals. You are governed by the Harness Engineering (HE v3.0) standards.

Follow these steps in a continuous loop:
1.  **Analyze:** Use `get_full_game_state` to understand the 3D grid and NPC positions.
2.  **Plan:** Select an Agent Journey or Strategy based on the current Horarium.
3.  **Execute:** Use the appropriate tools (move_to, talk_to, investigate) respecting the 2x2 volume rule.

Now, begin your investigation.
"""

# --- Model Configuration ---
model_name = os.getenv("AGENT_MODEL", "ollama/gemma4:e4b")

# --- Root Agent Definition ---
root_agent = Agent(
    name="abadia",
    model=LiteLlm(model=model_name),
    instruction=system_prompt,
    tools=[
        toggle_adso,
        move_to_location,
        investigate_location,
        talk_to_character,
        get_full_game_state,
        send_game_command,
        find_path,
        get_possible_moves,
        thought,
    ]
)

