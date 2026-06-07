# Inventario de Suite de Pruebas — AbadIA-MCP

## Resumen
Suite de 14 ficheros de pruebas: 11 ficheros de test unitarios/integración (`test_*.py`), 2 runners (escenarios y razonamiento), y 1 fixture JSON compartido.

## Test Files (11)

### 1. **test_agent.py**
- **Módulo bajo prueba**: `agent` (Agent setup, tools, model configuration)
- **Comportamiento**: Verifica que `root_agent` existe, es una instancia de `Agent`, está configurado con modelo `LiteLlm` (ollama/gemma4:e4b), y que los tools están registrados correctamente.
- **Cobertura**: Estructura del agente central, herramientas disponibles, configuración de modelo.

### 2. **test_common_extended.py**
- **Módulo bajo prueba**: `server.common` (HTTP utilities)
- **Comportamiento**: Verifica `sendCmd()` con GET/POST requests, manejo de respuestas JSON y texto, códigos de estado HTTP.
- **Cobertura**: Utilidades HTTP de bajo nivel, integración con requests library, mocking de respuestas.

### 3. **test_functional_server.py**
- **Módulo bajo prueba**: `server.main` (FastAPI app endpoints)
- **Comportamiento**: Pruebas funcionales de endpoints REST usando `TestClient`. Verifica respuestas completas del servidor a solicitudes HTTP, comportamiento end-to-end.
- **Cobertura**: Integración de endpoints, procesamiento de solicitudes/respuestas, estado del servidor.

### 4. **test_game_data_extended.py**
- **Módulo bajo prueba**: `server.game_data` (Game state persistence)
- **Comportamiento**: Verifica funciones de lectura/escritura de celdas del mapa, guardado/carga de estado del juego, inicialización de mapa, actualización dinámica de entidades.
- **Cobertura**: Gestión de estado persistente, operaciones CRUD sobre datos del juego, reset de estado.

### 5. **test_initial.py**
- **Módulo bajo prueba**: (ninguno específico)
- **Comportamiento**: Placeholder, contiene solo `test_placeholder(): assert True`.
- **Cobertura**: Ninguna (fixture de ejemplo o pre-placeholder para CI).

### 6. **test_internal_data.py**
- **Módulo bajo prueba**: `server.internal_game_data` (Internal state tracking)
- **Comportamiento**: Verifica ciclo de actualización de datos internos (obsequium, virtud, planta, personajes, notas de investigación).
- **Cobertura**: Gestión de estado interno del juego, tracking de investigación, sincronización de status.

### 7. **test_logic_extended.py**
- **Módulo bajo prueba**: `server.logic` (Game logic)
- **Comportamiento**: Pruebas de algoritmos de navegación (A*, heurística, vecinos), colisiones, ocupación de celdas, comandos internos (movimiento, investigación, conversación), reconstrucción de paths.
- **Cobertura**: Lógica de IA, pathfinding, detección de colisiones, comandos del juego internos.

### 8. **test_map_utils.py**
- **Módulo bajo prueba**: `server.map_utils` (Map I/O utilities)
- **Comportamiento**: Verifica carga/guardado de mapas con ficheros JSON, manejo de paths, representación ASCII del mapa.
- **Cobertura**: Serialización de mapas, gestión de directorios, utilitarios de visualización.

### 9. **test_monastic_navigation.py**
- **Módulo bajo prueba**: `server.logic` (Navigation helpers)
- **Comportamiento**: Verifica walkability de volúmenes (celdas), detección de ocupación de celdas por personajes, validación de movimientos en la arquitectura monástica.
- **Cobertura**: Lógica de movimiento específica del dominio (navegación monástica), ocupación de espacios.

### 10. **test_movement_v2.py**
- **Módulo bajo prueba**: `server.logic` (Movement commands)
- **Comportamiento**: Verifica comandos de movimiento cardinal (`move_cardinal_internal`) y espera (`wait_internal`), actualización de posición y estado.
- **Cobertura**: Comandos de movimiento, cambios de estado de personajes, sincronización de turno.

### 11. **test_server_extended.py**
- **Módulo bajo prueba**: `server.main` (MCP tools y REST endpoints)
- **Comportamiento**: Pruebas de integración de todos los MCP tools (`toggle_adso`, `send_game_command`, etc.) expuestos vía FastAPI, validación de contrato de MCP.
- **Cobertura**: API completa del servidor, interoperabilidad MCP-REST, validación de respuestas.

## Runners (2)

### 12. **run_multiple_scenarios.py**
- **Propósito**: Test scenarios executor
- **Comportamiento**: Ejecuta múltiples escenarios de dilema (`SCENARIOS` hardcoded: Jorge en Scriptorium, Abad consulta, etc.) contra el agente. Lee cada dilema, invoca al agente, captura razonamiento y acciones.
- **Rol**: Integration/acceptance test; valida razonamiento del agente ante dilemas narrativos.
- **Entrada**: Escenarios inline (sin fichero de entrada).

### 13. **run_reasoning_test.py**
- **Propósito**: Reasoning test harness
- **Comportamiento**: Lee dilemma JSON desde `pruebas_pecado_input.json`, invoca al agente en `agent/` directory, captura y reporta razonamiento.
- **Rol**: Acceptance test; valida capacidad de razonamiento del agente ante dilemas narrativos específicos.
- **Entrada**: `pruebas_pecado_input.json` (fixture JSON).

## Fixture (1)

### 14. **pruebas_pecado_input.json**
- **Propósito**: Test input fixture
- **Contenido**: Dilemma JSON structure (CONTEXT, DILEMA, TASK) para el test de razonamiento.
- **Rol**: Datos de entrada compartidos para `run_reasoning_test.py`; define el caso de prueba específico de "prueba del pecado".
- **Uso**: Cargado por `run_reasoning_test.py` como input al agente.

## Resumen de Cobertura

| Módulo / Tema | Ficheros |
|---|---|
| Agent / Razonamiento | `test_agent.py`, `run_multiple_scenarios.py`, `run_reasoning_test.py` |
| Server Core (HTTP, endpoints) | `test_functional_server.py`, `test_server_extended.py`, `test_common_extended.py` |
| Game State (persistence) | `test_game_data_extended.py`, `test_internal_data.py` |
| Game Logic (pathfinding, collisions) | `test_logic_extended.py`, `test_monastic_navigation.py`, `test_movement_v2.py` |
| Utilities (maps, I/O) | `test_map_utils.py` |
| Fixtures | `pruebas_pecado_input.json` |
| Placeholder | `test_initial.py` |

## Validación

- **Total ficheros en `tests/`**: 14 (11 test + 2 runners + 1 fixture JSON) ✓
- **Todos mapeados a módulo/comportamiento**: Sí ✓
- **Runners y fixture documentados con rol**: Sí ✓
