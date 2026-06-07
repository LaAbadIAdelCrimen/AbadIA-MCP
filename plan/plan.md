# Plan — Deepwiki vault (graph-vault) de AbadIA-MCP, 6 módulos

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
   - **Excepción**: si al inspeccionar la subtarea descubres que el trabajo **ya está hecho** (el código/artefacto/condición existe sin necesidad de cambios), márcala `[x]` y **continúa con la siguiente subtarea en la misma iteración**. Marcar tareas ya completadas no cuenta como la acción única del bucle; solo el trabajo real (implementar, crear tareas, invocar a la juez) consume la iteración.
3. **Propagar hacia arriba**:
   - Tras marcar una subtarea, si **todas** las subtareas del `task/NN.md` están `[x]`, marca también la entrada correspondiente en `plan.md` como `[x]`.
4. **Parar**. No busques la siguiente subtarea, no encadenes iteraciones.

## Objetivo

Construir un deepwiki (vault graph-vault) en `vault/` que documente AbadIA-MCP en 6 módulos funcionales (`server-core`, `server-map`, `agent`, `scripts`, `tests`, `docs`), más dos pasadas de grafo (relations y components), de forma fiel al código y validada con `gv.py validate`.

## Contexto

- Skill graph-vault: `/Users/juantomas/.claude/skills/graph-vault/` (CLI `scripts/gv.py`, prompts fijos en `assets/prompts/`).
- Vault inicializado en `vault/` con los 6 módulos registrados en `.graphvault/config.json` (`phase: pending`).
- `server-core` y `server-map` comparten el directorio `server/`; el alcance de cada uno está acotado por ficheros (core = lógica/runtime; map = `map_*.py` + `api/`).
- Las pasadas de relations y components requieren que los 6 módulos estén documentados primero.
- El vault previo no-graphvault se movió a `docs/vault-legacy/`.

## Tareas

- [x] [00. Documentar módulo server-core](task/00.md)
- [x] [01. Documentar módulo server-map](task/01.md)
- [x] [02. Documentar módulo agent](task/02.md)
- [x] [03. Documentar módulo scripts](task/03.md)
- [x] [04. Documentar módulo tests](task/04.md)
- [x] [05. Documentar módulo docs](task/05.md)
- [x] [06. Generar relations (edges tipados)](task/06.md)
- [x] [07. Promover components compartidos](task/07.md)
