import json
import os
import re

def extract_thoughts_from_log(log_path):
    """
    Parses the ADK agent logs or stdout recordings to extract the chronological timeline of thoughts.
    """
    if not os.path.exists(log_path):
        return []
    
    thoughts = []
    # Match the printed [THOUGHT LOG] prefix or json-embedded "thought" fields
    thought_pattern = re.compile(r'\[THOUGHT LOG\]:\s*(.*)')
    json_thought_pattern = re.compile(r'"thought":\s*\{\s*"text":\s*"([^"]+)"\}')
    
    with open(log_path, 'r', encoding='utf-8') as f:
        for line in f:
            # Check for direct stdout printouts
            match = thought_pattern.search(line)
            if match:
                thoughts.append(match.group(1).strip())
                continue
            # Check for raw JSON response strings in logs (containing "thought": {"text": "..."})
            json_match = json_thought_pattern.search(line)
            if json_match:
                # Replace escaped newlines with spaces for readability in terminal
                thoughts.append(json_match.group(1).replace("\\n", " ").strip())
    return thoughts


def dream_about_abbey(game_state_path, map_data_path, log_path=None):
    """
    Analyzes the game state, compares it with the map, and processes agent's thought logs.
    """
    if not os.path.exists(game_state_path) or not os.path.exists(map_data_path):
        print("Missing state or map files.")
        return

    with open(game_state_path, 'r') as f:
        state = json.load(f)
    
    with open(map_data_path, 'r') as f:
        abbey_map = json.load(f)

    # If log path is provided, extract cognitive timeline
    if log_path:
        print("\n=== EXTRACTING COGNITIVE TIMELINE FOR THE DREAMER ===")
        thoughts = extract_thoughts_from_log(log_path)
        if thoughts:
            for idx, thought_text in enumerate(thoughts, 1):
                print(f"Step {idx} - Cognitive Intent: {thought_text}")
        else:
            print("No thoughts found in the logs.")
        print("====================================================\n")

    # Example: Check if Guillermo is in a room not previously detailed in goals.md
    characters = state.get('Personajes', [])
    guillermo = next((p for p in characters if p['nombre'] == 'Guillermo'), None)
    
    if guillermo:
        x, y = guillermo['posX'], guillermo['posY']
        print(f"Guillermo is at ({x}, {y}). Dreaming...")
        
        # In a real scenario, we'd check against a 'known_locations' database
        # For now, we simulate finding a 'secret' height
        # Logic: If height > 10, it's a high tower!
        height = guillermo.get('altura', 0)
        if height > 10:
            print(f"DREAM FINDING: Guillermo reached a high point ({height}). Potential for a new 'Viewpoint' skill.")
        else:
            print("Guillermo is in the usual cloisters. No new strategic insights.")

if __name__ == "__main__":
    # Using the storage/sample_game_status.json from the cloned repo
    state_file = "/Users/juantomas/proyectos/AbadIA-MCP/storage/sample_game_status.json"
    map_file = "/Users/juantomas/proyectos/AbadIA-MCP/game_data/map.json"
    
    # Locate execution log
    latest_log = None
    
    # 1. First look for recent task execution logs inside the brain directory
    task_log_dir = "/Users/juantomas/.gemini/antigravity-ide/brain/48272a78-64ec-40c9-a142-aa617f95bb13/.system_generated/tasks"
    if os.path.exists(task_log_dir):
        # We target logs containing the actual test execution output, specifically excluding timer/schedule task logs
        task_logs = []
        for f in os.listdir(task_log_dir):
            if f.endswith(".log"):
                path = os.path.join(task_log_dir, f)
                with open(path, 'r', errors='ignore') as log_file:
                    content = log_file.read()
                    if "RUNNING DILEMMA REASONING TEST" in content:
                        task_logs.append(path)
        if task_logs:
            latest_log = max(task_logs, key=os.path.getmtime)
            
    # 2. Fallback to standard agent log directory
    if not latest_log:
        log_dir = "/var/folders/v0/d0fvrncx5nx5mkdq0tq_y8ww0000gn/T/agents_log"
        if os.path.exists(log_dir):
            logs = [os.path.join(log_dir, f) for f in os.listdir(log_dir) if f.startswith("agent.")]
            if logs:
                latest_log = max(logs, key=os.path.getmtime)
            
    dream_about_abbey(state_file, map_file, latest_log)


