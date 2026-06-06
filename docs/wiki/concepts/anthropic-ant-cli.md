# Anthropic ant CLI

## Overview
El `ant` CLI (Claude Platform CLI) es la herramienta oficial de bajo nivel para interactuar con la **Claude Developer Platform**. Es fundamental para los **Ralph Loops** debido a su naturaleza **stateless**.

## Funcionalidades Clave
- **Messages API**: Llamadas directas para generar respuestas.
- **Sintaxis `@file`**: Inyección de contexto desde el sistema de ficheros.
- **Transformaciones GJSON**: Filtrado de respuestas JSON vía `--transform`.
- **Managed Agents**: Orquestación de agentes del lado del servidor.

## Uso en la abadIA
Para cumplir con el requerimiento de **Contexto Cero**, usamos `ant` en lugar del CLI estándar de Claude cuando no requerimos que el agente edite archivos, sino que realice análisis puro o toma de decisiones.

### Ejemplo
```bash
ant messages create --model claude-sonnet-4-5 --message "Analiza este log: @session.log"
```

---
*Relacionado: [[ralph-loop-standard]]*
