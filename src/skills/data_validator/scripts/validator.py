from typing import Any
import math


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def validate_records(
    records: list[dict[str, Any]],
    required_fields: list[str] | None = None,
    numeric_min: dict[str, float] | None = None,
    allowed_values: dict[str, list[str]] | None = None,
    id_field: str = "record_id",
) -> dict[str, Any]:
    """Valida registros según obligatoriedad, mínimos numéricos y valores permitidos."""
    required_fields = required_fields or []
    numeric_min = numeric_min or {}
    allowed_values = allowed_values or {}

    errors: list[dict[str, Any]] = []
    valid_records: list[dict[str, Any]] = []

    for idx, row in enumerate(records, start=1):
        row_errors: list[dict[str, Any]] = []
        rec_id = row.get(id_field, f"fila_{idx}")
        source = row.get("_archivo_origen", "desconocido")

        for field in required_fields:
            if field not in row or _is_missing(row.get(field)):
                row_errors.append(
                    {
                        "fila": idx,
                        "record_id": str(rec_id),
                        "archivo_origen": str(source),
                        "campo": field,
                        "valor": None,
                        "motivo": f"Campo obligatorio '{field}' ausente o vacío",
                    }
                )

        for field, min_val in numeric_min.items():
            val = row.get(field)
            if not _is_missing(val):
                try:
                    num = float(val)
                    if num < min_val:
                        row_errors.append(
                            {
                                "fila": idx,
                                "record_id": str(rec_id),
                                "archivo_origen": str(source),
                                "campo": field,
                                "valor": val,
                                "motivo": f"Valor {num} inferior al mínimo permitido ({min_val})",
                            }
                        )
                except (TypeError, ValueError):
                    row_errors.append(
                        {
                            "fila": idx,
                            "record_id": str(rec_id),
                            "archivo_origen": str(source),
                            "campo": field,
                            "valor": val,
                            "motivo": f"Valor '{val}' no es numérico válido",
                        }
                    )

        for field, allowed in allowed_values.items():
            val = row.get(field)
            if not _is_missing(val) and str(val).strip() not in allowed:
                row_errors.append(
                    {
                        "fila": idx,
                        "record_id": str(rec_id),
                        "archivo_origen": str(source),
                        "campo": field,
                        "valor": val,
                        "motivo": f"Valor '{val}' no permitido. Esperado: {', '.join(allowed)}",
                    }
                )

        if row_errors:
            errors.extend(row_errors)
        else:
            valid_records.append(row)

    invalid_ids = {e["record_id"] for e in errors}
    return {
        "total_checked": len(records),
        "valid_count": len(valid_records),
        "invalid_count": len(invalid_ids),
        "errors_count": len(errors),
        "errors": errors,
        "valid_records": valid_records,
    }
