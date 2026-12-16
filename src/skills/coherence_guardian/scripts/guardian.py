from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import math
import uuid
import pandas as pd

SCHEDULE_CRON = "0 9 * * 1"
SCHEDULE_TIMEZONE = "Europe/Madrid"
SCHEDULE_HUMAN = "Todos los lunes a las 09:00 (Europe/Madrid)"

ALLOWED_STATES = {"COMPLETADO", "PENDIENTE", "EN_PROGRESO", "BLOQUEADO"}
REQUIRED_FIELDS = ("record_id", "departamento", "responsable", "importe_eur", "estado")


def _is_missing(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, float) and math.isnan(val):
        return True
    if isinstance(val, str) and val.strip() == "":
        return True
    return False


def audit_and_heal_coherence(
    workflows: list[dict[str, Any]],
    dataset_paths: list[str | Path],
    approved_skills: set[str],
    apply_safe_fixes: bool = True,
) -> dict[str, Any]:
    """
    Audita coherencia de workflows y datasets automatizados:
    - Aplica correcciones automáticas SOLO cuando son deterministas y seguras.
    - Cuando existe ambigüedad o riesgo de negocio, NO modifica y crea una alerta
      solicitando confirmación humana.
    """
    run_timestamp = datetime.now(timezone.utc).isoformat()
    auto_fixed: list[dict[str, Any]] = []
    alerts: list[dict[str, Any]] = []
    healed_workflows: list[dict[str, Any]] = []

    # 1. Auditoría de coherencia de workflows
    for wf in workflows:
        wf_id = wf.get("id", "workflow_sin_id")
        nodes = wf.get("nodes", [])
        edges = list(wf.get("edges", []))
        node_ids = {n.get("id") for n in nodes}

        # Arreglo seguro: eliminar edges huérfanos que apunten a nodos inexistentes
        valid_edges = []
        for edge in edges:
            if edge.get("source") in node_ids and edge.get("target") in node_ids:
                valid_edges.append(edge)
            else:
                if apply_safe_fixes:
                    auto_fixed.append(
                        {
                            "scope": "workflow",
                            "target": wf_id,
                            "action": f"Eliminada conexión huérfana '{edge.get('id', 'sin_id')}' ({edge.get('source')} -> {edge.get('target')})",
                            "confidence": "alta",
                        }
                    )
                else:
                    valid_edges.append(edge)

        # Caso dudoso/riesgoso: skill inexistente o no aprobada -> ALERTA (no tocar automáticamente)
        for node in nodes:
            skill_id = node.get("skill")
            if skill_id and skill_id not in approved_skills:
                alerts.append(
                    {
                        "id": f"alert_{uuid.uuid4().hex[:8]}",
                        "severity": "alta",
                        "scope": "workflow",
                        "target": wf_id,
                        "title": f"Skill no aprobada o inexistente: '{skill_id}'",
                        "question": f"El nodo '{node.get('name', node.get('id'))}' referencia la skill '{skill_id}'. ¿Deseas bloquear el workflow o sustituirla manualmente?",
                        "proposed_action": "Bloquear workflow hasta revisión de Gobernanza",
                        "status": "pendiente",
                    }
                )

        healed_workflows.append({**wf, "edges": valid_edges})

    # 2. Auditoría de coherencia de datos automatizados
    checked_files: list[str] = []
    for raw_path in dataset_paths:
        path = Path(raw_path)
        if not path.exists():
            alerts.append(
                {
                    "id": f"alert_{uuid.uuid4().hex[:8]}",
                    "severity": "alta",
                    "scope": "datos",
                    "target": str(path.name),
                    "title": f"Archivo de datos ausente: {path.name}",
                    "question": f"No se encuentra '{path.name}'. ¿Deseas pausar las automatizaciones dependientes hasta restaurarlo?",
                    "proposed_action": "Pausar automatizaciones vinculadas",
                    "status": "pendiente",
                }
            )
            continue

        checked_files.append(path.name)
        suffix = path.suffix.lower()
        if suffix in {".xlsx", ".xls"}:
            df = pd.read_excel(path)
        elif suffix == ".csv":
            df = pd.read_csv(path)
        else:
            continue

        # Arreglo seguro 1: normalizar espacios en nombres de columnas
        original_cols = list(df.columns)
        cleaned_cols = [str(c).strip() for c in original_cols]
        if original_cols != cleaned_cols and apply_safe_fixes:
            df.columns = cleaned_cols
            auto_fixed.append(
                {
                    "scope": "datos",
                    "target": path.name,
                    "action": "Normalizados espacios en blanco en nombres de columnas",
                    "confidence": "alta",
                }
            )

        # Arreglo seguro 2: detectar filas 100% idénticas (sin ambigüedad)
        exact_dups = int(df.duplicated(keep="first").sum())
        if exact_dups > 0 and apply_safe_fixes:
            df = df.drop_duplicates(keep="first")
            auto_fixed.append(
                {
                    "scope": "datos",
                    "target": path.name,
                    "action": f"Eliminadas {exact_dups} fila(s) 100% idénticas sin conflicto de valores",
                    "confidence": "alta",
                }
            )

        # Casos ambiguos / de negocio -> ALERTA solicitando confirmación humana
        if "record_id" in df.columns:
            # Duplicados con el mismo record_id pero valores distintos
            dup_ids = df[df.duplicated(subset=["record_id"], keep=False)]["record_id"].unique().tolist()
            for dup_id in dup_ids:
                alerts.append(
                    {
                        "id": f"alert_{uuid.uuid4().hex[:8]}",
                        "severity": "media",
                        "scope": "datos",
                        "target": path.name,
                        "title": f"Conflicto de duplicado en '{dup_id}'",
                        "question": f"El registro '{dup_id}' en '{path.name}' aparece con valores distintos. ¿Conservamos el más reciente o revisamos manualmente?",
                        "proposed_action": f"Conservar el registro más reciente para {dup_id}",
                        "status": "pendiente",
                    }
                )

            for _, row in df.iterrows():
                rec_id = str(row.get("record_id", "sin_id"))
                for field in REQUIRED_FIELDS:
                    if field in df.columns and _is_missing(row.get(field)):
                        alerts.append(
                            {
                                "id": f"alert_{uuid.uuid4().hex[:8]}",
                                "severity": "media",
                                "scope": "datos",
                                "target": path.name,
                                "title": f"Campo obligatorio vacío en '{rec_id}' ({field})",
                                "question": f"En '{path.name}', el registro '{rec_id}' no tiene '{field}'. ¿Deseas moverlo a cuarentena o asignar un valor manual?",
                                "proposed_action": f"Mover registro '{rec_id}' a cuarentena de revisión",
                                "status": "pendiente",
                            }
                        )
                if "importe_eur" in df.columns and not _is_missing(row.get("importe_eur")):
                    try:
                        if float(row.get("importe_eur")) < 0:
                            alerts.append(
                                {
                                    "id": f"alert_{uuid.uuid4().hex[:8]}",
                                    "severity": "alta",
                                    "scope": "datos",
                                    "target": path.name,
                                    "title": f"Importe negativo en '{rec_id}' ({row.get('importe_eur')} €)",
                                    "question": f"El importe de '{rec_id}' es negativo ({row.get('importe_eur')} €). ¿Es una devolución válida o un error de signo?",
                                    "proposed_action": f"Marcar '{rec_id}' para revisión financiera antes de consolidar",
                                    "status": "pendiente",
                                }
                            )
                    except (TypeError, ValueError):
                        pass
                if "estado" in df.columns and not _is_missing(row.get("estado")):
                    st = str(row.get("estado")).strip()
                    if st not in ALLOWED_STATES:
                        alerts.append(
                            {
                                "id": f"alert_{uuid.uuid4().hex[:8]}",
                                "severity": "media",
                                "scope": "datos",
                                "target": path.name,
                                "title": f"Estado no reconocido en '{rec_id}': '{st}'",
                                "question": f"El estado '{st}' de '{rec_id}' no está en el catálogo ({', '.join(sorted(ALLOWED_STATES))}). ¿Deseas pasarlo a 'PENDIENTE'?",
                                "proposed_action": f"Normalizar estado de '{rec_id}' a 'PENDIENTE'",
                                "status": "pendiente",
                            }
                        )

    lines = [
        "# Informe Semanal de Coherencia (`coherence_guardian`)",
        f"- **Fecha de ejecución:** {run_timestamp}",
        f"- **Programación:** {SCHEDULE_HUMAN} (`{SCHEDULE_CRON}`)",
        f"- **Workflows auditados:** {len(workflows)}",
        f"- **Archivos de datos auditados:** {len(checked_files)}",
        f"- **Correcciones automáticas seguras aplicadas:** {len(auto_fixed)}",
        f"- **Alertas pendientes de confirmación humana:** {len(alerts)}",
        "",
    ]
    if auto_fixed:
        lines.append("## Reparaciones Automáticas Aplicadas")
        for fx in auto_fixed:
            lines.append(f"- [{fx['scope']}] `{fx['target']}`: {fx['action']}")
        lines.append("")
    if alerts:
        lines.append("## Alertas que Requieren Confirmación Humana")
        for al in alerts:
            lines.append(f"- **[{al['severity'].upper()}] {al['title']}** (`{al['target']}`): {al['question']}")

    return {
        "run_at": run_timestamp,
        "schedule": {
            "cron": SCHEDULE_CRON,
            "timezone": SCHEDULE_TIMEZONE,
            "description": SCHEDULE_HUMAN,
        },
        "checked_workflows": len(workflows),
        "checked_datasets": len(checked_files),
        "auto_fixed_count": len(auto_fixed),
        "alerts_count": len(alerts),
        "auto_fixed": auto_fixed,
        "alerts": alerts,
        "healed_workflows": healed_workflows,
        "summary_markdown": "\n".join(lines),
    }
