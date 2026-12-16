# Skill: `skill_discovery`

- **Identificador:** `skill_discovery`
- **Versión:** `1.0.0`
- **Responsable:** Equipo Core FLOWFORGE
- **Estado de validación:** `aprobada`
- **Descripción:** Búsqueda en el catálogo local de skills reutilizables, comparación de capacidades y selección de herramientas aprobadas.

## Contrato de entrada
- `query`: descripción de la necesidad o requisitos.
- `skills_dir`: directorio raíz de skills.

## Contrato de salida
- `matched_skills`: lista ordenada de skills relevantes con su estado de validación y versión.
