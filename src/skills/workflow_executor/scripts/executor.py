import time
from pathlib import Path
from typing import Any

from src.skills.excel_processor.scripts.processor import consolidate_excel_files
from src.skills.data_validator.scripts.validator import validate_records
from src.skills.report_generator.scripts.generator import generate_validation_report

APPROVED_SKILLS = {
    "excel_processor",
    "data_validator",
    "report_generator",
    "skill_discovery",
    "workflow_executor",
    "coherence_guardian",
}


def execute_approved_workflow(
    nodes: list[dict[str, Any]],
    file_paths: list[str | Path],
    output_dir: str | Path,
    rules: dict[str, Any] | None = None,
    run_id: str = "run_001",
    approved: bool = False,
) -> dict[str, Any]:
    """Ejecuta únicamente skills preaprobadas en orden topológico tras aprobación explícita."""
    if not approved:
        raise PermissionError("El workflow requiere aprobación explícita antes de ejecutarse.")

    rules = rules or {}
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    state: dict[str, Any] = {}
    steps_executed: list[dict[str, Any]] = []

    for node in nodes:
        skill_id = node.get("skill", "")
        if skill_id not in APPROVED_SKILLS:
            raise PermissionError(
                f"Ejecución bloqueada: la skill '{skill_id}' no está preaprobada."
            )

        t0 = time.perf_counter()
        result_summary: dict[str, Any] = {}

        if skill_id == "excel_processor":
            dedup_key = rules.get("dedup_key", "record_id")
            consolidated_path = out_dir / f"consolidado_{run_id}.xlsx"
            consolidation = consolidate_excel_files(
                file_paths=file_paths,
                dedup_key=dedup_key,
                output_path=consolidated_path,
            )
            state["consolidation"] = consolidation
            result_summary = {
                "total_rows_read": consolidation["total_rows_read"],
                "consolidated_rows": consolidation["consolidated_rows"],
                "duplicates_count": consolidation["duplicates_count"],
                "output_file": consolidation["output_file"],
            }

        elif skill_id == "data_validator":
            consolidation = state.get("consolidation")
            if not consolidation:
                raise ValueError("data_validator requiere la salida previa de excel_processor.")
            validation = validate_records(
                records=consolidation["records"],
                required_fields=rules.get(
                    "required_fields",
                    ["record_id", "departamento", "responsable", "importe_eur", "estado"],
                ),
                numeric_min=rules.get("numeric_min", {"importe_eur": 0}),
                allowed_values=rules.get(
                    "allowed_values",
                    {"estado": ["COMPLETADO", "PENDIENTE", "EN_PROGRESO", "BLOQUEADO"]},
                ),
            )
            state["validation"] = validation
            result_summary = {
                "total_checked": validation["total_checked"],
                "valid_count": validation["valid_count"],
                "invalid_count": validation["invalid_count"],
                "errors_count": validation["errors_count"],
            }

        elif skill_id == "report_generator":
            consolidation = state.get("consolidation", {})
            validation = state.get("validation", {})
            report = generate_validation_report(
                consolidation_result=consolidation,
                validation_result=validation,
                output_dir=out_dir,
                run_id=run_id,
            )
            state["report"] = report
            result_summary = {
                "report_md_path": report["report_md_path"],
                "report_xlsx_path": report["report_xlsx_path"],
            }

        duration_ms = round((time.perf_counter() - t0) * 1000, 2)
        steps_executed.append(
            {
                "node_id": node.get("id"),
                "name": node.get("name"),
                "skill": skill_id,
                "status": "completado",
                "duration_ms": duration_ms,
                "summary": result_summary,
            }
        )

    return {
        "status": "completado",
        "run_id": run_id,
        "steps_executed": steps_executed,
        "consolidation": state.get("consolidation"),
        "validation": state.get("validation"),
        "report": state.get("report"),
    }
