# Capítulo técnico — Ralph loop + Graph Vault: del código al deepwiki autónomo

Este capítulo describe el harness que usamos para construir y mantener la
documentación viva (deepwiki) de AbadIA-MCP de forma desatendida. Encaja con el
**Karpathy Standard** de `AGENTS.md` («Harness Over Prompt»): en lugar de
afinar prompts sueltos, montamos un entorno determinista que un agente recorre
iteración a iteración hasta terminar el trabajo.

Tres piezas, tres responsabilidades:

| Pieza | Qué es | Rol |
|---|---|---|
| **`ralph-loop.sh`** (`/ralph`) | Wrapper Bash que lanza una CLI de IA en bucle, sesión nueva cada vuelta | El **motor**: ejecuta el plan |
| **Skills `ralph` / `juez` / `maestro`** | Skills de Claude Code que preparan y gobiernan el bucle | El **gobierno**: estructuran y verifican el trabajo |
| **`graph-vault`** (lo llamamos `/ralph-vault`) | Skill + CLI `gv.py` que define y valida el deepwiki | El **destino**: qué documentar y cómo validarlo |

El principio común: **toda la continuidad vive en el repositorio** (el plan, los
checkboxes, el vault, las notas), nunca en la memoria de la sesión. Cada
iteración arranca en limpio, lee el estado del disco y avanza un paso.

---

## 1. Instalación de `/ralph` (ralph-loop + skills)

El repositorio fuente vive en `~/proyectos/ralph`. Trae el script, las skills y
un `justfile` con las recetas de instalación.

### 1.1. El motor: `ralph-loop.sh`

```sh
cd ~/proyectos/ralph
just install          # copia ralph-loop.sh a ~/.local/bin y lo hace ejecutable
```

`just install` avisa si `~/.local/bin` no está en el `PATH`; en ese caso, añade a
`~/.zshrc`:

```sh
export PATH="$HOME/.local/bin:$PATH"
```

Comprobación:

```sh
which ralph-loop.sh   # → /Users/<user>/.local/bin/ralph-loop.sh
```

> Alternativa sin `just`: copiar `ralph-loop.sh` a cualquier sitio del `PATH` y
> darle permisos de ejecución. No tiene dependencias más allá de Bash.

### 1.2. El gobierno: las skills

Las skills `ralph`, `juez` y `maestro` viven en `~/proyectos/ralph/skills/` y se
sincronizan a las tres CLIs que las consumen (Claude Code, Codex, Antigravity):

```sh
cd ~/proyectos/ralph
just skills-sync      # copia skills/<name> a ~/.claude/skills, ~/.codex/skills, ~/.gemini/antigravity-cli/skills
just skills-status    # verifica que cada skill está instalada y al día
```

Qué aporta cada una:

- **`ralph`** — prepara el plan para el bucle: `/ralph set-up` (inserta la
  cabecera canónica de instrucciones del bucle) y `/ralph fase0` (expande el
  plan en tareas accionables; ver §4).
- **`juez`** — revisor independiente: planea checkpoints `[juez]` y juzga
  evidencia reproducible tras cada subtarea.
- **`maestro`** — curador del conocimiento local del proyecto; su acción
  `review` cierra cada tarea y ajusta las skills locales del repo.

### 1.3. La skill `graph-vault` (`/ralph-vault`)

`graph-vault` se instala como skill de Claude Code en
`~/.claude/skills/graph-vault/` y expone su CLI determinista en
`~/.claude/skills/graph-vault/scripts/gv.py`. Comprobación:

```sh
ls ~/.claude/skills/graph-vault/scripts/gv.py
ls ~/.claude/skills | grep -E 'ralph|graph-vault|juez|maestro'
```

---

## 2. Qué es el Graph Vault y por qué lo usamos

Un **vault** es un deepwiki por niveles (tiered, *progressive disclosure*) que
documenta **intención, interfaces y estructura** de uno o varios módulos de
código — nunca copia el código fuente. Está pensado como **fuente de
conocimiento fiable para agentes** (especialmente bucles ralph): cuando una
iteración necesita entender un módulo, lee la tarjeta tier-1 del vault en vez de
releer todo el código.

Por qué nos interesa en AbadIA-MCP:

- **Fidelidad verificable.** Cada documento lleva *frontmatter* con `commit` y
  `last_sync`, y `gv.py validate` actúa de puerta de calidad (frontmatter,
  wikilinks, presupuesto de tamaño). La doc no puede divergir en silencio del
  código.
- **Carga mínima de contexto.** El agente arranca por las tarjetas tier-1
  (`agent-context/repo-cards/*`) y solo baja a tiers más profundos o al código
  cuando la tarea lo exige. Esto encaja con el «Agent Legibility Gate» de
  `AGENTS.md` (ficheros pequeños, contexto eficiente).
- **Project-agnostic.** Qué módulos se documentan vive en el registro
  `vault/.graphvault/config.json`, no hardcodeado en la skill.

### Reparto del trabajo dentro de graph-vault

- **Trabajo determinista → `gv.py`** (CLI stdlib): andamiaje, registro de
  módulos, `status`, `validate` y emisión de los ficheros del plan ralph. No
  necesita IA.
- **Generación de contenido → prompts FIJOS** (`assets/prompts/`) ejecutados por
  el agente en el bucle: redactar la documentación a partir del código.

---

## 3. Generar el vault y el plan (primer paso)

Todo `gv.py` se ejecuta desde la raíz del repo que posee el vault. En este
proyecto el vault vive en `vault/`.

```sh
gv=~/.claude/skills/graph-vault/scripts/gv.py

# 3.1. Inicializar la estructura del vault (8 tiers + config)
python3 $gv --vault vault init --project AbadIA-MCP

# 3.2. Registrar los módulos funcionales que queremos documentar
python3 $gv --vault vault add --name server-core --path server  --stack python  --subdir
python3 $gv --vault vault add --name server-map  --path server  --stack python  --subdir
python3 $gv --vault vault add --name agent       --path agent   --stack python  --subdir
python3 $gv --vault vault add --name scripts     --path scripts --stack python  --subdir
python3 $gv --vault vault add --name tests       --path tests   --stack python  --subdir
python3 $gv --vault vault add --name docs        --path docs    --stack generic --subdir

# 3.3. Emitir el plan ralph (solo módulos pendientes)
python3 $gv --vault vault plan --pending
```

Esto produce:

- `plan/plan.md` — instrucciones del bucle + una checklist, una línea por
  módulo, cada una enlazando a su `plan/task/NN.md`.
- `plan/task/NN.md` — tarea por módulo: fuente, stack, el **prompt fijo** a
  seguir y subtareas atómicas que terminan en una puerta `gv.py validate` y un
  checkpoint `[juez]`.

> **Por qué partimos `server/` en dos módulos** (`server-core` y `server-map`):
> dan dos vistas funcionales del mismo directorio (lógica/runtime vs. mapa+API).
> Comparten `--path server`, así que su alcance se acota por ficheros en la tarea
> correspondiente para que no se solapen.

A las tareas de documentación les añadimos a mano dos **pasadas de grafo** que se
ejecutan cuando los 6 módulos ya están documentados:

- **relations** (`assets/prompts/relations.md`) — edges tipados entre módulos
  (p. ej. `agent → server-*` vía MCP/HTTP).
- **components** (`assets/prompts/components.md`) — piezas reutilizadas por ≥2
  módulos (utilidades comunes, contratos de mapa).

En este punto el plan **ya es ejecutable** por `ralph-loop.sh`: es Markdown plano
con la cabecera del bucle. Pero antes lo afinamos.

---

## 4. Tunear el plan con `/ralph fase0` (y por qué lo hacemos)

El plan que emite `gv.py` es correcto pero **genérico**: subtareas uniformes, sin
ajuste de modelo ni verificación graduada. `/ralph fase0` lo transforma en un
plan **óptimo para un bucle desatendido**. Se invoca desde Claude Code:

```
/ralph fase0
```

La fase 0 orquesta subagentes en paralelo y reescribe cada `plan/task/NN.md` con:

1. **Estructura accionable** — `Objetivo`, `Contexto enlazado`, `Restricciones`,
   `Happy path` y `Subtareas`. La **primera** subtarea siempre revalida que el
   contexto enlazado sigue vigente contra el repo de hoy; la **última** invoca
   `/maestro review` para cerrar la tarea.
   - *Por qué:* cada iteración arranca sin memoria. Si el contexto del fichero ha
     quedado obsoleto (un fichero se movió, una fase anterior cambió un supuesto),
     la primera subtarea lo detecta y corrige antes de trabajar sobre datos
     falsos.

2. **Marcas de esfuerzo** `[esfuerzo low|med|high]` — bullets independientes cuya
   única acción es editar `RALPH_MODEL_CAPABILITY` en `.ralph/.env`. El bucle
   recarga `.ralph/.env` al inicio de la siguiente iteración, así que la subtarea
   que se beneficia es la inmediatamente posterior.
   - *Por qué:* cada bloque usa el modelo más pequeño que basta. Trabajo mecánico
     (inventariar, andamiaje) en `low`/haiku; redacción normal en `med`/sonnet;
     razonamiento difícil y checkpoints en `high`/opus. Se ahorra coste y latencia
     sin perder calidad donde importa.

3. **Checkpoints `[juez]`** (vía la skill `juez`) y, cuando hace falta, una
   subtarea `[crear evidencia]` previa.
   - *Por qué:* aplica la «Beyoncé Rule» de `AGENTS.md`. Cada bloque de trabajo
     termina con evidencia reproducible (salida de `gv.py validate` con 0
     errores, frontmatter presente, alcance respetado) que un revisor
     independiente juzga. Sin evidencia verificable, una tarea no se da por hecha.

En resumen: **graph-vault dice *qué* documentar y cómo validarlo; la fase 0
convierte ese plan en un guion que un agente sin memoria puede ejecutar bien,
barato y con verificación en cada paso.**

> Precondición: la fase 0 necesita la cabecera `## Instrucciones de bucle
> (ralph)` en `plan/plan.md`. Si falta, la propia fase 0 la inserta primero
> (equivale a `/ralph set-up`).

---

## 5. Ejecutar el plan con `ralph-loop.sh`

Antes de lanzar, la configuración del bucle vive en `.ralph/.env` (se crea con
valores por defecto en el primer arranque, o se copia de otro proyecto). Para
AbadIA-MCP usamos la variante **customizada para Claude**:

```sh
# .ralph/.env (extracto)
RALPH_TOOL=claude
RALPH_MODEL_CAPABILITY=med        # las marcas [esfuerzo] reescriben esta línea
RALPH_CLAUDE_MODEL_LOW=haiku
RALPH_CLAUDE_MODEL_MED=sonnet
RALPH_CLAUDE_MODEL_HIGH=opus
RALPH_CLAUDE_FLAGS="--permission-mode bypassPermissions"
```

Lanzamiento (desde la raíz del repo, que es el workspace):

```sh
cd ~/proyectos/AbadIA-MCP
ralph-loop.sh 40 plan/plan.md
```

- `40` — máximo de iteraciones.
- `plan/plan.md` — el prompt/plan que se envía a la CLI cada vuelta.

Qué hace cada iteración:

1. Comprueba si existe un `stop.md` (en la raíz o dentro de `plan/`) y, si lo
   hay, termina limpiamente.
2. Recarga `.ralph/.env` (live reload: se puede reconfigurar el modelo a mitad
   de ejecución sin reiniciar).
3. Lanza Claude en sesión nueva, que localiza el **primer `[ ]`** del plan,
   ejecuta **esa única subtarea**, la marca `[x]` y para.
4. Escribe un log con timestamp en `.ralph/logs/`.

Cuando no quedan `[ ]` en ninguna parte, el agente crea `plan/stop.md` («plan
completo») y el bucle se detiene en la siguiente comprobación.

### Cierre y validación

Tras (o durante) el bucle, la puerta de calidad del vault:

```sh
gv=~/.claude/skills/graph-vault/scripts/gv.py
python3 $gv --vault vault validate   # debe reportar 0 errores antes de commitear
python3 $gv --vault vault check      # estado general del vault
```

---

## Diagrama del flujo completo

```
[1] just install + just skills-sync        →  motor + skills disponibles
                 │
[2] gv.py init / add / plan  (/ralph-vault) →  vault/ + plan/plan.md + plan/task/NN.md (genérico)
                 │
[3] /ralph fase0                            →  plan/task/NN.md afinado (esfuerzo + juez + maestro + contexto)
                 │
[4] ralph-loop.sh 40 plan/plan.md           →  el agente documenta un módulo por iteración
                 │                              (low→med→high según el bloque, [juez] verifica cada paso)
                 ▼
        plan/stop.md  +  vault validado  →  deepwiki listo
```

---
*Harness: Ralph loop + Graph Vault | Estándar: HE v3.0 (Harness Over Prompt)*
