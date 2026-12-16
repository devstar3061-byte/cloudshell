from pathlib import Path
from src.skills.report_generator.scripts.generator import generate_validation_report


def test_generate_validation_report(tmp_path: Path):
    consolidation = {
        "source_files": ["a.xlsx", "b.xlsx"],
        "total_rows_read": 5,
        "consolidated_rows": 4,
        "duplicates_removed": [{"clave": "OP-1", "archivo_origen": "b.xlsx", "fila_combinada": 4, "motivo": "Duplicado"}],
    }
    validation = {
        "valid_count": 3,
        "invalid_count": 1,
        "errors": [{"record_id": "OP-2", "archivo_origen": "a.xlsx", "campo": "responsable", "motivo": "Vacío"}],
    }
    res = generate_validation_report(consolidation, validation, tmp_path, run_id="test")
    assert Path(res["report_md_path"]).exists()
    assert Path(res["report_xlsx_path"]).exists()
    assert "Informe de Consolidación y Validación" in res["summary_markdown"]
