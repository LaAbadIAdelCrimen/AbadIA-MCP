# Plan — Remediar las 36 vulnerabilidades de Dependabot (requirements.txt)

## Instrucciones de bucle (ralph)

Cada iteración ejecuta **una sola** acción y termina. No encadenes tareas.

1. **Localizar la siguiente subtarea**:
   - Recorre `plan.md` de arriba a abajo y encuentra el primer `[ ]`.
   - Si la línea enlaza a un fichero `task/NN.md`, abre el fichero y repite la búsqueda recursivamente dentro de él hasta llegar a una subtarea `[ ]` hoja (sin enlace).
   - Si no encuentras ningún `[ ]` en ninguna parte → **crea `plan/stop.md`** con una nota breve ("plan completo, sin subtareas pendientes") y **para**. El fichero `stop.md` es la señal que `ralph-loop.sh` usa para detenerse; sin él el bucle sigue iterando aunque no haya trabajo.
2. **Ejecutar esa única subtarea**:
   - Subtarea normal: realízala y márcala `[x]`.
   - Subtarea `[juez]`: invoca la skill `juez` sobre el repositorio pasándole las instrucciones del fichero `task/NN.md` correspondiente. La skill juzgará la evidencia y actualizará el fichero.
   - Si la subtarea consiste en **añadir** nuevas subtareas o crear un nuevo `task/NN.md`: añádelas y **no las ejecutes**; crear tareas cuenta como la acción única de la iteración.
   - **Excepción**: si al inspeccionar la subtarea descubres que el trabajo **ya está hecho** (la condición existe sin necesidad de cambios), márcala `[x]` y **continúa con la siguiente subtarea en la misma iteración**. Marcar tareas ya completadas no cuenta como la acción única del bucle; solo el trabajo real consume la iteración.
3. **Propagar hacia arriba**:
   - Tras marcar una subtarea, si **todas** las subtareas del `task/NN.md` están `[x]`, marca también la entrada correspondiente en `plan.md` como `[x]`.
4. **Parar**. No busques la siguiente subtarea, no encadenes iteraciones.

## Objetivo

Llevar a **0 alertas abiertas** de Dependabot en `requirements.txt` subiendo cada paquete vulnerable a su versión parcheada, **sin romper la suite de tests** (`pytest`, `testpaths=["tests"]`) ni el arranque del servidor MCP ni del agente. Los 36 advisories abiertos colapsan en **17 subidas de versión** (varios paquetes acumulan varios advisories).

## Contexto

- Todas las vulnerabilidades están en `requirements.txt` (ecosistema pip), paquetes pineados con `==`.
- **Entorno (OBLIGATORIO, ver ADR-012 / AGENTS.md):** toda gestión de entorno y dependencias se hace con **`uv`** sobre un `.venv` en la raíz: `uv venv .venv`, `uv pip install -r requirements.txt`, `uv run pytest`, `uv run python server/main.py`. **Nunca** `pip`/`python -m venv` pelados ni intérprete global.
- Verificación de regresión: `uv run pytest` desde la raíz (config en `pyproject.toml`). Tests en `tests/`.
- Smoke del servidor: `uv run python server/main.py`. Smoke del agente: `uv run pytest tests/test_agent.py`. Flujos de auth: ver `AUTH_CHECK.md`.
- Consulta de alertas: `gh api "/repos/LaAbadIAdelCrimen/AbadIA-MCP/dependabot/alerts?state=open&per_page=100"`.
- **Objetivos de versión consolidados** (actual → mínimo parcheado que cierra TODOS sus advisories):

  | Paquete | Actual | Objetivo ≥ | Riesgo de bump | Sev. máx |
  |---|---|---|---|---|
  | Authlib | 1.6.3 | 1.6.12 | medio (auth) | critical |
  | google-adk | 1.14.0 | 1.28.1 | **alto** (framework agente) | critical |
  | starlette | 0.47.3 | 1.0.1 | **alto** (major 0.x→1.0) | high |
  | mcp | 1.14.0 | 1.23.0 | **alto** (protocolo core) | high |
  | cryptography | 45.0.7 | 46.0.7 | medio (major) | high |
  | urllib3 | 2.5.0 | 2.7.0 | bajo | high |
  | python-multipart | 0.0.20 | 0.0.27 | bajo | high |
  | pyasn1 | 0.6.1 | 0.6.3 | bajo | high |
  | protobuf | 6.32.1 | 6.33.5 | medio | high |
  | google-cloud-aiplatform | 1.113.0 | 1.133.0 | medio | high |
  | Mako | 1.3.10 | 1.3.12 | bajo | high |
  | requests | 2.32.5 | 2.33.0 | bajo | medium |
  | sqlparse | 0.5.3 | 0.5.4 | bajo | medium |
  | python-dotenv | 1.1.1 | 1.2.2 | bajo | medium |
  | idna | 3.10 | 3.15 | bajo | medium |
  | pytest | 8.4.2 | 9.0.3 | **alto** (major framework test) | medium |
  | Pygments | 2.19.2 | 2.20.0 | bajo | low |

- Estrategia: primero línea base verde, luego los bumps de bajo riesgo en lote, luego cada major arriesgado **aislado y con su verificación** para localizar regresiones sin ambigüedad.

## Tareas

- [ ] [00. Línea base de regresión](task/00.md)
- [ ] [01. Bumps de bajo riesgo en lote](task/01.md)
- [ ] [02. cryptography + urllib3](task/02.md)
- [ ] [03. Authlib](task/03.md)
- [ ] [04. mcp](task/04.md)
- [ ] [05. google-adk (crítico)](task/05.md)
- [ ] [06. google-cloud-aiplatform](task/06.md)
- [ ] [07. starlette (major 0.x→1.0)](task/07.md)
- [ ] [08. pytest (major framework de test)](task/08.md)
- [ ] [09. Verificación final y cierre](task/09.md)
