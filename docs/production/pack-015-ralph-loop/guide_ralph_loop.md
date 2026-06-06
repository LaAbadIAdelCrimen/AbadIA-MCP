# Guía Técnica: El Bucle Ralph en HE v3.0
## "La Joya de la Simplicidad: Guía de Implementación"

El **Ralph Loop**, diseñado por César Gallego, representa un cambio de paradigma en **Harness Engineering (HE)**. Su tesis es radical: **La continuidad no vive en la mente del agente, sino en el sistema de ficheros.**

### 1. El Requerimiento de Contexto Cero (Statelessness)
En la **abadIA**, cada paso del proceso debe ser puro. Para evitar que el agente "arrastre" prejuicios o alucinaciones de iteraciones previas, Ralph utiliza la técnica de la *Tabula Rasa*:
1.  **Fresh Session**: Cada iteración lanza un proceso nuevo (usando `ant` para lógica o `claude --bare -p` para edición).
2.  **Filesystem SSoT**: El plan (`plan/plan.md`) y las tareas (`plan/task/NN.md`) son la única memoria permitida.

### 2. La Santísima Trinidad del Arnés
Ralph introduce una estructura de tres roles que encaja perfectamente con nuestro HE:
*   **El Ejecutor (El Modelo)**: Realiza el trabajo mecánico. Es sustituible (rotación Codex -> Claude -> Gemini) en caso de agotamiento de tokens o fallo de lógica.
*   **El Juez (El Ratchet Táctico)**: Skill `/juez`. Es el encargado de la **Verificación Binaria**. No acepta "promesas"; exige evidencia (logs, tests pasados). Si el Juez no otorga el **"G"**, el bucle no avanza.
*   **El Maestro (El Ratchet Estratégico)**: Skill `/maestro`. Es el componente de **Capa 8 (Sueño)**. Analiza por qué falló el ejecutor. Su salida son **Reglas de Arnés** (actualización de `AGENTS.md`).

### 3. Flujo en la abadIA (Hetzner Node)
Optimización para nuestro nodo de 4GB RAM:
*   **SLMs (1.5B)** para el rol de **Maestro** (extracción de errores).
*   **Modelos SOTA** para el **Ejecutor**.
*   **Legibilidad Agéntica**: Archivos < 200 líneas para optimizar el TPS.

---
*Relacionado: [[ralph-loop-standard]], [[harness-standard-v3]]*
