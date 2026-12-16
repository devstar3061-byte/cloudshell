from pathlib import Path
from src.skills.excel_processor.scripts.processor import consolidate_excel_files


def test_consolidate_synthetic_excels(tmp_path: Path):
    examples = Path("/home/devstar3061/thelook-starter-kit/inputs/flowforge-examples/excel-consolidation")
    files = [
        examples / "operaciones_norte.xlsx",
        examples / "operaciones_centro.xlsx",
        examples / "operaciones_sur.xlsx",
    ]
    out_file = tmp_path / "consolidado.xlsx"
    res = consolidate_excel_files(files, dedup_key="record_id", output_path=out_file)

    assert res["total_rows_read"] == 8
    assert res["duplicates_count"] == 2
    assert res["consolidated_rows"] == 6
    assert out_file.exists()
