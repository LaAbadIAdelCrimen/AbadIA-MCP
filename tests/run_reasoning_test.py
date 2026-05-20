#!/usr/bin/env python3
import subprocess
import sys
import os

def main():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_file = os.path.join(project_root, "tests/pruebas_pecado_input.json")
    agent_dir = os.path.join(project_root, "agent")
    
    print("=" * 80)
    print("RUNNING DILEMMA REASONING TEST FOR ABADIA AGENT (Gemma 4)")
    print("=" * 80)
    print(f"Agent Directory: {agent_dir}")
    print(f"Input Dilemma JSON: {input_file}")
    print("-" * 80)
    
    # Check if Ollama is running
    # Ollama is running on port 11434 by default.
    import httpx
    try:
        response = httpx.get("http://localhost:11434/")
        print("[Ollama] Local Ollama server is running and accessible.")
    except Exception:
        print("[Ollama ERROR] Local Ollama server is NOT running. Make sure 'ollama serve' is running.")
        sys.exit(1)

    cmd = [
        ".venv/bin/adk", "run",
        "--replay", input_file,
        agent_dir
    ]
    
    print(f"Command: {' '.join(cmd)}")
    print("-" * 80)
    
    try:
        # Run command and print output line by line as it is executed
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        for line in process.stdout:
            sys.stdout.write(line)
        process.wait()
        sys.exit(process.returncode)
    except KeyboardInterrupt:
        print("\nTest cancelled by user.")
        sys.exit(1)

if __name__ == "__main__":
    main()
