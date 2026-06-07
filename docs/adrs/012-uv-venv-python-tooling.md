# ADR-012: Python Tooling — `uv` over a local `.venv`

*   **Status:** Accepted
*   **Date:** 2026-06-07
*   **Context:** Dependency and environment management was being done ad-hoc with `pip` and assorted virtualenvs, which is slow and non-reproducible across the autonomous agents (Claude Code, ralph-loop iterations, etc.). For the Karpathy "deterministic environment" standard, every agent and human must operate on the exact same, fast-to-build environment.

## Decision
All Python environment and dependency operations in AbadIA-MCP use **[`uv`](https://docs.astral.sh/uv/)** over a single local virtual environment named **`.venv`** at the repo root.

1.  **Create/refresh env:** `uv venv .venv` (Python pinned by the project).
2.  **Install deps:** `uv pip install -r requirements.txt` (never bare `pip install` against a global interpreter).
3.  **Run anything:** `uv run pytest`, `uv run python server/main.py`, etc., or activate `.venv` first.
4.  **Enforcement point:** the rule lives in `AGENTS.md` (Toolchain) because that is what every headless ralph-loop iteration reads; this ADR is the decision record, and the deepwiki under `vault/` mirrors it as documentation.

## Consequences
*   **Positive:** Reproducible, fast (uv resolver/cache) environment shared by humans and every autonomous iteration; no "works on my interpreter" drift; dependency-bump plans validate against one canonical `.venv`.
*   **Negative:** `uv` must be installed on each machine/runner (`curl -LsSf https://astral.sh/uv/install.sh | sh`); existing scripts/docs that call `pip` directly must be migrated.

---
*Identity: Decision Traceability | Ref: [[adr-index]] · supersedes ad-hoc pip usage*
