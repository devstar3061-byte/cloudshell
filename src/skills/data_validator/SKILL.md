# Skill: `data_validator`

- **Identificador:** `data_validator`
- **Versión:** `1.0.0`
- **Responsable:** Equipo Core FLOWFORGE
- **Estado de validación:** `aprobada`
- **Descripción:** Validación de esquemas, comprobación de campos obligatorios (nulos/vacíos), validación de rangos numéricos y listas de valores permitidos.

## Contrato de entrada
- `records`: lista de registros (diccionarios) a validar.
- `required_fields`: campos obligatorios que no pueden ser nulos o vacíos.
- `numeric_min`: diccionario `{campo: minimo}` para validar rangos numéricos.
- `allowed_values`: diccionario `{campo: [valores_permitidos]}` para validar catálogos.

## Contrato de salida
- `total_checked`: total de registros evaluados.
- `valid_count`: registros sin errores.
- `invalid_count`: registros con al menos un error.
- `errors`: lista detallada de errores por registro (`record_id`, `archivo_origen`, `campo`, `valor`, `motivo`).
- `valid_records`: registros que superaron todas las reglas.
