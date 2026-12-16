import json
from pathlib import Path
import sys
import uuid
from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.config import settings
from app.db import get_connection
from src.agents.orchestrator import FlowForgeOrchestrator
from src.skills.coherence_guardian.scripts.guardian import (
    SCHEDULE_CRON,
    SCHEDULE_HUMAN,
    SCHEDULE_TIMEZONE,
    audit_and_heal_coherence,
)
from src.skills.skill_discovery.scripts.discovery import list_available_skills
from src.skills.workflow_executor.scripts.executor import APPROVED_SKILLS

router = APIRouter(prefix="/api")

REPO_ROOT = Path(__file__).resolve().parents[3]
SKILLS_DIR = REPO_ROOT / "src" / "skills"
EXAMPLES_DIR = REPO_ROOT / "inputs" / "flowforge-examples"


def _get_orchestrator() -> FlowForgeOrchestrator:
    return FlowForgeOrchestrator(repo_root=REPO_ROOT, python_bin=Path(sys.executable))


class AnalyzeRequest(BaseModel):
    prompt: str
    file_paths: list[str] = []
    use_example: str | None = None


@router.get("/skills")
def get_skills():
    return {"skills": list_available_skills(SKILLS_DIR)}


@router.get("/examples")
def get_examples():
    excel_dir = EXAMPLES_DIR / "excel-consolidation"
    excel_files = sorted(str(p) for p in excel_dir.glob("*.xlsx")) if excel_dir.exists() else []
    return {
        "examples": [
            {
                "id": "excel-consolidation",
                "title": "Consolidación y validación de Excel",
                "prompt": (
                    "Necesito combinar varios Excel, eliminar registros duplicados usando record_id, "
                    "comprobar que los campos obligatorios están completos y generar un informe con los errores encontrados."
                ),
                "files": excel_files,
            }
        ]
    }


@router.get("/dashboard")
def get_dashboard():
    conn = get_connection()
    try:
        automations = conn.execute(
            "SELECT id, name, description, status, created_at FROM automations ORDER BY created_at DESC LIMIT 20"
        ).fetchall()
        executions = conn.execute(
            "SELECT id, automation_id, status, started_at, finished_at, metrics_json FROM executions ORDER BY started_at DESC LIMIT 20"
        ).fetchall()
    finally:
        conn.close()

    skills = list_available_skills(SKILLS_DIR)
    return {
        "metrics": {
            "total_automations": len(automations),
            "total_executions": len(executions),
            "total_skills": len(skills),
            "approved_skills": sum(1 for s in skills if s["status"] == "aprobada"),
        },
        "automations": [dict(r) for r in automations],
        "executions": [dict(r) for r in executions],
    }


@router.post("/upload")
async def upload_files(files: list[UploadFile] = File(...)):
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    saved: list[dict[str, str]] = []

    for file in files:
        filename = Path(file.filename or "archivo").name
        ext = Path(filename).suffix.lower()
        if ext not in settings.allowed_extensions:
            raise HTTPException(status_code=400, detail=f"Extensión no permitida: {ext}")

        content = await file.read()
        if len(content) > settings.max_upload_size_bytes:
            raise HTTPException(status_code=400, detail=f"Archivo demasiado grande: {filename}")

        target = (settings.uploads_dir / f"{uuid.uuid4().hex[:8]}_{filename}").resolve()
        if not str(target).startswith(str(settings.uploads_dir.resolve())):
            raise HTTPException(status_code=400, detail="Ruta de archivo inválida.")

        target.write_bytes(content)
        saved.append({"name": filename, "path": str(target)})

    return {"uploaded": saved}


@router.post("/automations/analyze")
def analyze_automation(req: AnalyzeRequest):
    resolved_files: list[Path] = []
    if req.use_example == "excel-consolidation":
        excel_dir = EXAMPLES_DIR / "excel-consolidation"
        resolved_files = sorted(excel_dir.glob("*.xlsx"))
    else:
        for fp in req.file_paths:
            p = Path(fp).resolve()
            if p.exists():
                resolved_files.append(p)

    orchestrator = _get_orchestrator()
    analysis = orchestrator.run_teamwork(prompt=req.prompt, file_paths=resolved_files)

    automation_id = f"auto_{uuid.uuid4().hex[:8]}"
    execution_id = f"exec_{uuid.uuid4().hex[:8]}"

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO automations (id, name, description, workflow_json, status) VALUES (?, ?, ?, ?, ?)",
            (
                automation_id,
                req.prompt[:80],
                req.prompt,
                json.dumps(
                    {
                        "workflow": analysis["workflow"],
                        "discovery": analysis["discovery"],
                        "file_paths": [str(p) for p in resolved_files],
                    }
                ),
                "pendiente_aprobacion" if analysis["governance"]["autorizado_para_revision"] else "bloqueado",
            ),
        )
        conn.execute(
            "INSERT INTO executions (id, automation_id, status, metrics_json) VALUES (?, ?, ?, ?)",
            (execution_id, automation_id, "analizado", json.dumps(analysis["metrics"])),
        )
        for ev in analysis["events"]:
            conn.execute(
                "INSERT INTO agent_events (execution_id, agent_name, status, message, duration_ms) VALUES (?, ?, ?, ?, ?)",
                (execution_id, ev["agent_name"], ev["status"], ev["activity"], int(ev["duration_ms"])),
            )
        conn.commit()
    finally:
        conn.close()

    return {
        "automation_id": automation_id,
        "execution_id": execution_id,
        **analysis,
    }


@router.post("/automations/{automation_id}/approve")
def approve_automation(automation_id: str):
    conn = get_connection()
    try:
        row = conn.execute("SELECT id, status FROM automations WHERE id = ?", (automation_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Automatización no encontrada.")
        if row["status"] == "bloqueado":
            raise HTTPException(status_code=400, detail="No se puede aprobar una automatización bloqueada por gobernanza.")
        conn.execute("UPDATE automations SET status = 'aprobada' WHERE id = ?", (automation_id,))
        conn.commit()
    finally:
        conn.close()
    return {"automation_id": automation_id, "status": "aprobada"}


@router.post("/automations/{automation_id}/execute")
def execute_automation(automation_id: str):
    conn = get_connection()
    try:
        row = conn.execute("SELECT id, status, workflow_json FROM automations WHERE id = ?", (automation_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Automatización no encontrada.")
        if row["status"] != "aprobada":
            raise HTTPException(status_code=403, detail="La automatización requiere aprobación explícita antes de ejecutarse.")
        payload = json.loads(row["workflow_json"])
    finally:
        conn.close()

    file_paths = [Path(p) for p in payload.get("file_paths", [])]
    rules = payload.get("discovery", {}).get("reglas", {})
    orchestrator = _get_orchestrator()
    exec_res = orchestrator.run_workflow(
        automation_id=automation_id,
        workflow=payload["workflow"],
        file_paths=file_paths,
        output_dir=settings.artifacts_dir / automation_id,
        rules=rules,
        approved=True,
    )

    artifacts: list[dict[str, str]] = []
    out_dir = settings.artifacts_dir / automation_id
    if out_dir.exists():
        for f in sorted(out_dir.iterdir()):
            if f.is_file():
                artifacts.append({"name": f.name, "url": f"/api/artifacts/{automation_id}/{f.name}"})

    return {
        "automation_id": automation_id,
        "status": exec_res["status"],
        "steps_executed": exec_res["steps_executed"],
        "consolidation": {
            "total_rows_read": exec_res["consolidation"]["total_rows_read"],
            "consolidated_rows": exec_res["consolidation"]["consolidated_rows"],
            "duplicates_count": exec_res["consolidation"]["duplicates_count"],
            "duplicates_removed": exec_res["consolidation"]["duplicates_removed"],
        },
        "validation": {
            "total_checked": exec_res["validation"]["total_checked"],
            "valid_count": exec_res["validation"]["valid_count"],
            "invalid_count": exec_res["validation"]["invalid_count"],
            "errors_count": exec_res["validation"]["errors_count"],
            "errors": exec_res["validation"]["errors"],
        },
        "summary_markdown": exec_res["report"]["summary_markdown"],
        "artifacts": artifacts,
    }


@router.get("/artifacts/{automation_id}/{filename}")
def download_artifact(automation_id: str, filename: str):
    base = settings.artifacts_dir.resolve()
    target = (base / Path(automation_id).name / Path(filename).name).resolve()
    if not str(target).startswith(str(base)) or not target.exists():
        raise HTTPException(status_code=404, detail="Artefacto no encontrado.")
    return FileResponse(path=str(target), filename=target.name)


class CoherenceRunRequest(BaseModel):
    apply_safe_fixes: bool = True
    trigger: str = "manual"


class ResolveAlertRequest(BaseModel):
    decision: str  # "aprobar_correccion" | "descartar"


@router.get("/coherence/status")
def get_coherence_status():
    conn = get_connection()
    try:
        runs = conn.execute(
            "SELECT * FROM coherence_runs ORDER BY created_at DESC LIMIT 10"
        ).fetchall()
        alerts = conn.execute(
            "SELECT * FROM coherence_alerts ORDER BY created_at DESC LIMIT 30"
        ).fetchall()
    finally:
        conn.close()

    parsed_runs = []
    for r in runs:
        d = dict(r)
        d["auto_fixed"] = json.loads(d.get("auto_fixed_json") or "[]")
        parsed_runs.append(d)

    alert_list = [dict(a) for a in alerts]
    return {
        "schedule": {
            "cron": SCHEDULE_CRON,
            "timezone": SCHEDULE_TIMEZONE,
            "description": SCHEDULE_HUMAN,
            "active": True,
        },
        "pending_alerts_count": sum(1 for a in alert_list if a["status"] == "pendiente"),
        "runs": parsed_runs,
        "alerts": alert_list,
    }


@router.post("/coherence/run")
def run_coherence_audit(req: CoherenceRunRequest | None = None):
    req = req or CoherenceRunRequest()
    conn = get_connection()
    try:
        rows = conn.execute("SELECT id, workflow_json FROM automations").fetchall()
    finally:
        conn.close()

    workflows = []
    for r in rows:
        payload = json.loads(r["workflow_json"])
        wf = payload.get("workflow", {})
        workflows.append({"id": r["id"], "nodes": wf.get("nodes", []), "edges": wf.get("edges", [])})

    excel_dir = EXAMPLES_DIR / "excel-consolidation"
    dataset_paths = sorted(excel_dir.glob("*.xlsx")) if excel_dir.exists() else []

    audit = audit_and_heal_coherence(
        workflows=workflows,
        dataset_paths=dataset_paths,
        approved_skills=APPROVED_SKILLS,
        apply_safe_fixes=req.apply_safe_fixes,
    )

    run_id = f"coh_{uuid.uuid4().hex[:8]}"
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO coherence_runs
                (id, trigger_type, schedule_cron, checked_workflows, checked_datasets,
                 auto_fixed_count, alerts_count, auto_fixed_json, summary_markdown)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                req.trigger,
                SCHEDULE_CRON,
                audit["checked_workflows"],
                audit["checked_datasets"],
                audit["auto_fixed_count"],
                audit["alerts_count"],
                json.dumps(audit["auto_fixed"]),
                audit["summary_markdown"],
            ),
        )
        for al in audit["alerts"]:
            conn.execute(
                """
                INSERT INTO coherence_alerts
                    (id, run_id, severity, scope, target, title, question, proposed_action, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    al["id"],
                    run_id,
                    al["severity"],
                    al["scope"],
                    al["target"],
                    al["title"],
                    al["question"],
                    al["proposed_action"],
                    "pendiente",
                ),
            )
        conn.commit()
    finally:
        conn.close()

    return {"run_id": run_id, **audit}


@router.post("/coherence/alerts/{alert_id}/resolve")
def resolve_coherence_alert(alert_id: str, req: ResolveAlertRequest):
    if req.decision not in {"aprobar_correccion", "descartar"}:
        raise HTTPException(status_code=400, detail="Decisión inválida. Usa 'aprobar_correccion' o 'descartar'.")

    new_status = "resuelta_aprobada" if req.decision == "aprobar_correccion" else "descartada"
    note = (
        "Corrección aplicada tras confirmación humana."
        if req.decision == "aprobar_correccion"
        else "Alerta descartada por el usuario."
    )
    conn = get_connection()
    try:
        row = conn.execute("SELECT id FROM coherence_alerts WHERE id = ?", (alert_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Alerta no encontrada.")
        conn.execute(
            "UPDATE coherence_alerts SET status = ?, resolution_note = ? WHERE id = ?",
            (new_status, note, alert_id),
        )
        conn.commit()
    finally:
        conn.close()

    return {"alert_id": alert_id, "status": new_status, "resolution_note": note}
