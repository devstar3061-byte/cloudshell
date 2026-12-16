# Skill: `workflow_executor`

- **Identificador:** `workflow_executor`
- **Versión:** `1.0.0`
- **Responsable:** Equipo Core FLOWFORGE
- **Estado de validación:** `aprobada`
- **Descripción:** Resolución de dependencias y ejecución controlada y determinista de skills preaprobadas dentro de un workflow autorizado.

## Contrato de entrada
- `workflow_nodes`: lista de nodos aprobados con su `skill` y dependencias.
- `context`: diccionario de entrada (archivos, reglas, directorio de salida).

## Contrato de salida
- `status`: `completado` o `error`.
- `steps_executed`: traza real de cada nodo ejecutado con duración y resultados.
- `outputs`: rutas de artefactos generados y métricas reales.
