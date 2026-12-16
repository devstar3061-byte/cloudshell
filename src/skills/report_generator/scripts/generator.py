from pathlib import Path
from typing import Any
import pandas as pd


def generate_validation_report(
    consolidation_result: dict[str, Any],
    validation_result: dict[str, Any],
    output_dir: str | Path,
    run_id: str = "ejecucion",
) -> dict[str, Any]:
    """Genera un informe Markdown y un Excel de incidencias/duplicados."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    sources = consolidation_result.get("source_files", [])
    total_read = consolidation_result.get("total_rows_read", 0)
    consolidated = consolidation_result.get("consolidated_rows", 0)
    dups = consolidation_result.get("duplicates_removed", [])
    errors = validation_result.get("errors", [])
    valid_count = validation_result.get("valid_count", 0)
    invalid_count = validation_result.get("invalid_count", 0)

    lines = [
        f"# Informe de Consolidación y Validación ({run_id})",
        "",
        "## Resumen Ejecutivo",
        f"- **Archivos procesados:** {', '.join(sources) if sources else 'Ninguno'}",
        f"- **Filas totales leídas:** {total_read}",
        f"- **Duplicados eliminados:** {len(dups)}",
        f"- **Registros tras deduplicación:** {consolidated}",
        f"- **Registros válidos:** {valid_count}",
        f"- **Registros con errores:** {invalid_count} ({len(errors)} incidencias)",
        "",
    ]

    if dups:
        lines.append("## Duplicados Eliminados")
        for d in dups:
            lines.append(
                f"- Clave `{d['clave']}` en `{d['archivo_origen']}` (fila combinada {d['fila_combinada']}): {d['motivo']}"
            )
        lines.append("")

    if errors:
        lines.append("## Errores de Validación Detectados")
        for e in errors:
            lines.append(
                f"- `{e['record_id']}` (`{e['archivo_origen']}`, campo `{e['campo']}`): {e['motivo']}"
            )
        lines.append("")
    else:
        lines.append("## Errores de Validación Detectados\n- No se detectaron errores de validación.\n")

    summary_md = "\n".join(lines)
    md_path = out_dir / f"informe_validacion_{run_id}.md"
    md_path.write_text(summary_md, encoding="utf-8")

    xlsx_path = out_dir / f"informe_errores_{run_id}.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        pd.DataFrame(errors if errors else [{"mensaje": "Sin errores"}]).to_excel(
            writer, sheet_name="Errores", index=False
        )
        pd.DataFrame(dups if dups else [{"mensaje": "Sin duplicados"}]).to_excel(
            writer, sheet_name="Duplicados", index=False
        )

    return {
        "summary_markdown": summary_md,
        "report_md_path": str(md_path),
        "report_xlsx_path": str(xlsx_path),
    }
