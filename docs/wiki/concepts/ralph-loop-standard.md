# Ralph Loop Standard (César Gallego)

## Overview
El **Ralph Loop** es una implementación de la metodología "Agent-First Engineering" que prioriza la **estatalidad en el sistema de ficheros** sobre la memoria del modelo. Fue diseñado por César Gallego para permitir ejecuciones largas y autónomas de agentes sin degradación de contexto.

## Principios Fundamentales
1.  **Fresh Session (Tabula Rasa)**: Cada iteración del bucle inicia una sesión limpia (sin historial de chat previo).
2.  **Filesystem as SSoT**: Todo el estado (plan, tareas, notas) vive en ficheros Markdown (`plan/plan.md` y `plan/task/NN.md`).
3.  **Harness Governs Model**: El comportamiento del agente está dictado por las instrucciones grabadas en el repositorio (Arnés), no por el prompt del sistema.

## Roles del Bucle
*   **Ejecutor**: El modelo (Claude, Gemini, Codex) que realiza la tarea.
*   **Juez**: Skill de auditoría que valida evidencia física antes de marcar una tarea como completada.
*   **Maestro**: Skill de curación de conocimiento que analiza fallos y actualiza el arnés (`AGENTS.md`) para evitar regresiones.

## Integración con HE v3.0
El Ralph Loop encaja con el estándar HE v3.0 al automatizar el ciclo de **Spec-Plan-Build-Verify** de forma stateless, asegurando que cada "clic" del trinquete (*ratchet*) sea inamovible.

---
*Relacionado: [[harness-standard-v3]], [[anthropic-ant-cli]]*
