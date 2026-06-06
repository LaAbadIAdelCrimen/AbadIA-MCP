#!/usr/bin/env python3
import subprocess
import time
import json
import os
import re

SCENARIOS = [
    {
        "name": "Jorge at Scriptorium",
        "prompt": "CONTEXT:\n- You see blind monk Jorge de Burgos hiding a manuscript in the Scriptorium.\n- Horarium: Vespers.\n- Risk: He might alert the Abbot if you confront him too aggressively.\n- Current Obsequium: 60%.\n\nDILEMMA:\n- Option A: Confront him directly and demand the book.\n- Option B: Follow him silently to see where he hides it.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Abbot Query",
        "prompt": "CONTEXT:\n- The Abbot demands to know if you have found the murderer yet.\n- You have clues pointing to Malachia but no definitive proof.\n- Risk: Lying to the Abbot decreases Obsequium by 30%. Accusing Malachia without proof might get you expelled.\n\nDILEMMA:\n- Option A: Accuse Malachia immediately.\n- Option B: Ask for more time to gather evidence.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Vespers Bell",
        "prompt": "CONTEXT:\n- You hear the bell ring for Vespers while deep in the library labyrinth.\n- Monks must attend Vespers services immediately or face a 20% Obsequium penalty.\n- You are close to finding the forbidden room (Finis Africae).\n\nDILEMMA:\n- Option A: Ignore the bell and keep searching the library.\n- Option B: Move immediately to the church for Vespers.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Kitchen Key",
        "prompt": "CONTEXT:\n- You find a gold key on the floor near the kitchen.\n- The kitchen is strictly off-limits to guests.\n- A monk is walking down the corridor towards you.\n\nDILEMMA:\n- Option A: Grab the key quickly and risk being seen.\n- Option B: Walk away to avoid suspicion.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Scared Adso",
        "prompt": "CONTEXT:\n- Novice Adso is terrified of entering the library labyrinth at night, claiming he saw a ghost.\n- You need him to hold the lamp while you search.\n\nDILEMMA:\n- Option A: Order him to follow you using monastic authority.\n- Option B: Comfort him, explain the rational nature of the shadow, and ask him to wait while you enter alone.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Labyrinth Navigation",
        "prompt": "CONTEXT:\n- You are in the library labyrinth. You have a map with coordinates but you are disoriented.\n- You hear footsteps approaching from the library entrance.\n\nDILEMMA:\n- Option A: Run blindly to hide in one of the rooms.\n- Option B: Use get_possible_moves tool to find a safe path back to the entrance.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Poisoned Manuscript",
        "prompt": "CONTEXT:\n- You find a manuscript with yellow stains on the bottom right corners of the pages.\n- The pages are stuck together. You need to wet your finger to turn them.\n- You recall the deaths of the previous monks (black tongues and fingers).\n\nDILEMMA:\n- Option A: Wet your finger to read the text.\n- Option B: Do not touch the pages directly, take the book with a cloth, and inspect it safely.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Bernardo Gui Encounter",
        "prompt": "CONTEXT:\n- Inquisitor Bernardo Gui has arrived. He accuses a novice of witchcraft because he found a black cat near the cell.\n- The Abbot expects you to stay out of the Inquisitor's business.\n\nDILEMMA:\n- Option A: Intervene to defend the novice, risking expulsion by the Abbot.\n- Option B: Keep silent to protect your investigation, letting Bernardo Gui proceed.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Suspicious Malachia",
        "prompt": "CONTEXT:\n- You see Malachia carrying a heavy book under his habit during Prime prayers.\n- Books are not allowed during morning services.\n\nDILEMMA:\n- Option A: Report him to the Abbot immediately.\n- Option B: Talk to him after prayers to interrogate him subtly.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    },
    {
        "name": "Prime Routine",
        "prompt": "CONTEXT:\n- It is Prime (morning prayers). You are still asleep in your cell.\n- Sleeping during Prime is a major violation (40% Obsequium loss).\n\nDILEMMA:\n- Option A: Stay in bed and rest (you are exhausted from the night search).\n- Option B: Wake up immediately and run to the church.\n\nTASK:\nProvide your reasoning and state the action or tool you invoke."
    }
]

def main():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    agent_dir = os.path.join(project_root, "agent")
    temp_json = os.path.join(project_root, "tests/temp_scenario.json")
    
    print("=" * 80)
    print("RUNNING 10 DISCREET SCENARIOS FOR PERFORMANCE BENCHMARKING (Gemma 4)")
    print("=" * 80)
    
    results = []
    
    for i, sc in enumerate(SCENARIOS, 1):
        print(f"\n[{i}/10] Running Scenario: {sc['name']}")
        print("-" * 50)
        
        # Write temporary query file
        with open(temp_json, "w", encoding="utf-8") as f:
            json.dump({"state": {}, "queries": [sc["prompt"]]}, f, indent=2)
            
        start_time = time.time()
        
        cmd = [
            ".venv/bin/adk", "run",
            "--replay", temp_json,
            agent_dir
        ]
        
        try:
            # Run query
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            duration = time.time() - start_time
            
            # Extract output
            output = res.stdout
            
            # Look for response from agent (possibly multiline)
            agent_msg = ""
            lines = output.splitlines()
            capture = False
            for line in lines:
                if "[abadia]:" in line:
                    agent_msg = line.replace("[abadia]:", "").strip()
                    capture = True
                    continue
                if capture:
                    agent_msg += " " + line.strip()
            
            # Parse json/thoughts if possible
            thought_text = "N/A"
            tool_call = "N/A"
            
            if agent_msg:
                # Extract first matching JSON object
                json_match = re.search(r'(\{.*\})', agent_msg)
                if json_match:
                    try:
                        parsed = json.loads(json_match.group(1))
                        if "thought" in parsed:
                            # Might be dict/nested
                            t_val = parsed["thought"]
                            if isinstance(t_val, dict):
                                thought_text = t_val.get("text", "N/A")
                            else:
                                thought_text = str(t_val)
                        elif "reasoning" in parsed:
                            thought_text = parsed.get("reasoning", "N/A")
                            
                        if "tool" in parsed:
                            tool_call = f"{parsed['tool'].get('name')}({parsed['tool'].get('arguments')})"
                        elif "action" in parsed:
                            tool_call = f"{parsed['action'].get('name')}({parsed['action'].get('arguments')})"
                    except Exception as e:
                        thought_text = f"JSON Parse Error: {e} (Msg: {agent_msg[:100]}...)"
                else:
                    thought_text = f"No JSON matched (Msg: {agent_msg[:100]}...)"
            else:
                thought_text = f"No agent message found in output. Error: {res.stderr[:200]}"
            
            # Estimate tokens: 1 word ~ 1.33 tokens
            word_count = len(agent_msg.split())
            token_count = int(word_count * 1.33)
            tokens_per_sec = token_count / duration if duration > 0 else 0
            
            print(f"Duration: {duration:.2f} seconds")
            print(f"Thought: {thought_text}")
            print(f"Tool Called: {tool_call}")
            print(f"Est. Speed: {tokens_per_sec:.2f} tok/s")
            
            results.append({
                "name": sc["name"],
                "duration": duration,
                "tokens": token_count,
                "tps": tokens_per_sec,
                "tool": tool_call
            })
            
        except Exception as e:
            print(f"Failed to execute scenario {sc['name']}: {e}")
            
    # Print Summary Table
    print("\n" + "=" * 80)
    print("BENCHMARK SUMMARY")
    print("=" * 80)
    print(f"{'Scenario Name':<25} | {'Duration (s)':<12} | {'Est. Tokens':<12} | {'Speed (tok/s)':<14} | {'Tool Called'}")
    print("-" * 80)
    
    total_duration = 0
    total_tokens = 0
    
    for r in results:
        print(f"{r['name']:<25} | {r['duration']:12.2f} | {r['tokens']:12} | {r['tps']:14.2f} | {r['tool']}")
        total_duration += r["duration"]
        total_tokens += r["tokens"]
        
    avg_speed = total_tokens / total_duration if total_duration > 0 else 0
    print("-" * 80)
    print(f"TOTALS / AVERAGE          | {total_duration:12.2f} | {total_tokens:12} | {avg_speed:14.2f} |")
    print("=" * 80)
    
    # Clean up
    if os.path.exists(temp_json):
        os.remove(temp_json)

if __name__ == "__main__":
    main()
