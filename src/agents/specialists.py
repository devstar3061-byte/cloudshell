from datetime import datetime, timezone
from pathlib import Path
import subprocess
import time
from typing import Any

from src.agents.schemas import (
    DeveloperPlan,
    DiscoveryResult,
    GovernanceDecision,
    TestRecord,
    TestingReport,
    WorkflowEdge,
    WorkflowNode,
    WorkflowPlan,
)
from src.skills.skill_discovery.scripts.discovery import discover_skills


class DiscoveryAgent:
    name = "Discovery Agent"

    def run(self, prompt: str, file_paths: list[Path]) -> DiscoveryResult:
        lower = prompt.lower()
        entradas = [p.name for p in file_paths]
        operaciones: list[str] = []
        if any(k in lower for k in ("consolid", "combin", "unir", "excel")):
            operaciones.append("Consolidar archivos tabulares")
        if any(k in lower for k in ("duplicad", "repetid")):
            operaciones.append("Detectar y eliminar registros duplicados")
        if any(k in lower for k in ("valid", "obligatori", "error", "comprobar")):
            operaciones.append("Validar campos obligatorios y reglas de negocio")
        if any(k in lower for k in ("informe", "reporte", "resumen")):
            operaciones.append("Generar informe de validación y resumen")
        if not operaciones:
            operaciones = ["Procesar archivos de entrada", "Generar informe"]

        pendiente: list[str] = []
        if not entradas:
            pendiente.append("No se adjuntaron archivos de entrada.")

        reglas = {
            "dedup_key": "record_id",
            "required_fields": ["record_id", "departamento", "responsable", "importe_eur", "estado"],
            "numeric_min": {"importe_eur": 0},
            "allowed_values": {"estado": ["COMPLETADO", "PENDIENTE", "EN_PROGRESO", "BLOQUEADO"]},
        }

        return DiscoveryResult(
            objetivo=prompt.strip(),
            entradas=entradas,
            operaciones=operaciones,
            reglas=reglas,
            salidas=["Excel consolidado (.xlsx)", "Informe de validación (.md y .xlsx)"],
            restricciones=["Ejecución solo de skills preaprobadas", "Sin conexión a sistemas corporativos sin autorización"],
            informacion_pendiente=pendiente,
            modo_inferencia="determinista_local",
        )


class ArchitectAgent:
    name = "Architect Agent"

    def run(self, discovery: DiscoveryResult) -> WorkflowPlan:
        nodes = [
            WorkflowNode(
                id="n1_input",
                name="Ingesta de Archivos",
                type="input",
                entradas=discovery.entradas,
                salidas=["archivos_validados"],
                dependencias=[],
                estado="completado",
                position={"x": 40, "y": 140},
            ),
            WorkflowNode(
                id="n2_excel",
                name="Consolidar y Deduplicar",
                type="skill",
                skill="excel_processor",
                entradas=["archivos_validados"],
                salidas=["registros_consolidados", "consolidado.xlsx"],
                dependencias=["n1_input"],
                estado="pendiente",
                position={"x": 280, "y": 140},
            ),
            WorkflowNode(
                id="n3_validate",
                name="Validar Reglas y Campos",
                type="skill",
                skill="data_validator",
                entradas=["registros_consolidados"],
                salidas=["registros_validos", "errores_validacion"],
                dependencias=["n2_excel"],
                estado="pendiente",
                position={"x": 540, "y": 140},
            ),
            WorkflowNode(
                id="n4_report",
                name="Generar Informe de Errores",
                type="skill",
                skill="report_generator",
                entradas=["registros_consolidados", "errores_validacion"],
                salidas=["informe_validacion.md", "informe_errores.xlsx"],
                dependencias=["n3_validate"],
                estado="pendiente",
                position={"x": 800, "y": 140},
            ),
            WorkflowNode(
                id="n5_approval",
                name="Aprobación y Gobernanza",
                type="approval",
                entradas=["workflow_plan", "testing_report"],
                salidas=["autorizacion_ejecucion"],
                dependencias=["n4_report"],
                estado="pendiente",
                requiere_aprobacion=True,
                position={"x": 1060, "y": 140},
            ),
        ]
        edges = [
            WorkflowEdge(id="e1-2", source="n1_input", target="n2_excel"),
            WorkflowEdge(id="e2-3", source="n2_excel", target="n3_validate"),
            WorkflowEdge(id="e3-4", source="n3_validate", target="n4_report"),
            WorkflowEdge(id="e4-5", source="n4_report", target="n5_approval"),
        ]
        return WorkflowPlan(nodes=nodes, edges=edges, requiere_aprobacion_humana=True)


class DeveloperAgent:
    name = "Developer Agent"

    def __init__(self, skills_dir: Path, memory_dir: Path) -> None:
        self.skills_dir = skills_dir
        self.memory_dir = memory_dir

    def run(self, discovery: DiscoveryResult, workflow: WorkflowPlan) -> DeveloperPlan:
        matched = discover_skills(discovery.objetivo, self.skills_dir)
        matched_ids = {s["id"] for s in matched if s["status"] == "aprobada"}

        needed = [n.skill for n in workflow.nodes if n.skill]
        reused = [s for s in needed if s in matched_ids]
        generated = [s for s in needed if s not in matched_ids]

        reuse_pct = round((len(reused) / len(needed)) * 100, 1) if needed else 100.0
        memory_match = None
        if self.memory_dir.exists():
            mem_files = sorted(self.memory_dir.glob("*.md"))
            if mem_files:
                memory_match = mem_files[0].name

        return DeveloperPlan(
            skills_reutilizadas=reused,
            skills_generadas=generated,
            porcentaje_reutilizacion=reuse_pct,
            boost_memoria_aplicada=memory_match,
        )


class TestingAgent:
    name = "Testing Agent"

    def __init__(self, repo_root: Path, python_bin: Path) -> None:
        self.repo_root = repo_root
        self.python_bin = python_bin

    def run(self) -> TestingReport:
        t0 = time.perf_counter()
        proc = subprocess.run(
            [str(self.python_bin), "-m", "pytest", "src/skills", "-q"],
            cwd=str(self.repo_root),
            env={"PYTHONPATH": str(self.repo_root)},
            capture_output=True,
            text=True,
            timeout=30,
        )
        duration_ms = round((time.perf_counter() - t0) * 1000, 2)
        now = datetime.now(timezone.utc).isoformat()
        passed = proc.returncode == 0
        record = TestRecord(
            prueba="pytest src/skills (unitarias e integración)",
            resultado="superada" if passed else "fallida",
            duracion_ms=duration_ms,
            error=None if passed else (proc.stderr or proc.stdout),
            evidencia=proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "Sin salida",
            fecha=now,
        )
        return TestingReport(
            total_pruebas=1,
            superadas=1 if passed else 0,
            fallidas=0 if passed else 1,
            registros=[record],
        )


class GovernanceAgent:
    name = "Governance Agent"

    ALLOWED_EXTENSIONS = {".xlsx", ".xls", ".csv", ".md", ".txt", ".json"}
    MAX_FILE_BYTES = 10 * 1024 * 1024

    def run(self, file_paths: list[Path], dev_plan: DeveloperPlan, testing: TestingReport) -> GovernanceDecision:
        bloqueos: list[str] = []
        acciones_sensibles = ["Escritura de archivos consolidados en artifacts/"]

        for p in file_paths:
            if p.suffix.lower() not in self.ALLOWED_EXTENSIONS:
                bloqueos.append(f"Extensión no permitida: {p.name}")
            if p.exists() and p.stat().st_size > self.MAX_FILE_BYTES:
                bloqueos.append(f"Archivo excede el límite de 10 MB: {p.name}")

        if dev_plan.skills_generadas:
            bloqueos.append(
                f"Skills no preaprobadas detectadas: {', '.join(dev_plan.skills_generadas)}"
            )
        if testing.fallidas > 0:
            bloqueos.append("Las pruebas automatizadas no se superaron.")

        autorizado = len(bloqueos) == 0
        return GovernanceDecision(
            autorizado_para_revision=autorizado,
            nivel_riesgo="bajo" if autorizado else "alto",
            acciones_sensibles=acciones_sensibles,
            bloqueos=bloqueos,
            motivo="Todas las validaciones de seguridad, skills preaprobadas y pruebas superadas. Listo para aprobación humana."
            if autorizado
            else "Se detectaron bloqueos de seguridad o pruebas fallidas.",
        )
