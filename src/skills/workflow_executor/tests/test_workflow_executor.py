from pathlib import Path
import pytest
from src.skills.workflow_executor.scripts.executor import execute_approved_workflow


def test_workflow_executor_requires_approval(tmp_path: Path):
    with pytest.raises(PermissionError):
        execute_approved_workflow(
            nodes=[{"id": "n1", "name": "Consolidar", "skill": "excel_processor"}],
            file_paths=[],
            output_dir=tmp_path,
            approved=False,
        )


def test_workflow_executor_runs_end_to_end(tmp_path: Path):
    examples = Path("/home/devstar3061/thelook-starter-kit/inputs/flowforge-examples/excel-consolidation")
    files = [
        examples / "operaciones_norte.xlsx",
        examples / "operaciones_centro.xlsx",
        examples / "operaciones_sur.xlsx",
    ]
    nodes = [
        {"id": "n1", "name": "Consolidar Excel", "skill": "excel_processor"},
        {"id": "n2", "name": "Validar Registros", "skill": "data_validator"},
        {"id": "n3", "name": "Generar Informe", "skill": "report_generator"},
    ]
    res = execute_approved_workflow(nodes=nodes, file_paths=files, output_dir=tmp_path, run_id="e2e", approved=True)
    assert res["status"] == "completado"
    assert len(res["steps_executed"]) == 3
    assert res["consolidation"]["consolidated_rows"] == 6
    assert res["validation"]["invalid_count"] == 3
