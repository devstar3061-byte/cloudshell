from src.skills.data_validator.scripts.validator import validate_records


def test_validate_records_detects_missing_negative_and_invalid_enum():
    records = [
        {"record_id": "OP-1", "departamento": "Ops", "responsable": "Ana", "importe_eur": 100.0, "estado": "COMPLETADO"},
        {"record_id": "OP-2", "departamento": "Fin", "responsable": None, "importe_eur": -5.0, "estado": "INVALIDO"},
    ]
    res = validate_records(
        records,
        required_fields=["record_id", "departamento", "responsable", "importe_eur", "estado"],
        numeric_min={"importe_eur": 0},
        allowed_values={"estado": ["COMPLETADO", "PENDIENTE"]},
    )
    assert res["total_checked"] == 2
    assert res["valid_count"] == 1
    assert res["invalid_count"] == 1
    assert res["errors_count"] == 3
