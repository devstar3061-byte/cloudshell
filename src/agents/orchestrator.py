from datetime import datetime, timezone
from pathlib import Path
import time
from typing import Any, Callable

from src.agents.schemas import AgentEvent
from src.agents.specialists import (
    ArchitectAgent,
    DeveloperAgent,
    DiscoveryAgent,
    GovernanceAgent,
    TestingAgent,
)
from src.skills.workflow_executor.scripts.executor import execute_approved_workflow


class FlowForgeOrchestrator:
    """Orquestador principal de FLOWFORGE AI (implementa /teamwork, /boost y /run-workflow)."""

    def __init__(self, repo_root: Path, python_bin: Path) -> None:
        self.repo_root = repo_root
        self.skills_dir = repo_root / "src" / "skills"
        self.memory_dir = repo_root / "knowledge" / "memory"
        self.discovery = DiscoveryAgent()
        self.architect = ArchitectAgent()
        self.developer = DeveloperAgent(self.skills_dir, self.memory_dir)
        self.testing = TestingAgent(repo_root, python_bin)
        self.governance = GovernanceAgent()

    def _emit(
        self,
        events: list[AgentEvent],
        on_event: Callable[[AgentEvent], None] | None,
        agent_name: str,
        status: str,
        activity: str,
        result: str | None = None,
        duration_ms: float = 0.0,
    ) -> None:
        ev = AgentEvent(
            agent_name=agent_name,
            status=status,  # type: ignore[arg-type]
            activity=activity,
            result=result,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        events.append(ev)
        if on_event:
            on_event(ev)

    def run_teamwork(
        self,
        prompt: str,
        file_paths: list[Path],
        on_event: Callable[[AgentEvent], None] | None = None,
    ) -> dict[str, Any]:
        """Patrón /teamwork: colaboración secuencial real entre los 5 agentes."""
        events: list[AgentEvent] = []
        t_total = time.perf_counter()

        # 1. Discovery
        self._emit(events, on_event, self.discovery.name, "trabajando", "Interpretando solicitud y archivos de entrada")
        t0 = time.perf_counter()
        disc_res = self.discovery.run(prompt, file_paths)
        self._emit(
            events,
            on_event,
            self.discovery.name,
            "completado",
            "Requisitos estructurados generados",
            f"{len(disc_res.operaciones)} operaciones detectadas",
            round((time.perf_counter() - t0) * 1000, 2),
        )

        # 2. Architect
        self._emit(events, on_event, self.architect.name, "trabajando", "Diseñando grafo de workflow (React Flow)")
        t0 = time.perf_counter()
        wf_plan = self.architect.run(disc_res)
        self._emit(
            events,
            on_event,
            self.architect.name,
            "completado",
            "Workflow diseñado",
            f"{len(wf_plan.nodes)} nodos y {len(wf_plan.edges)} conexiones",
            round((time.perf_counter() - t0) * 1000, 2),
        )

        # 3. Developer (/boost check included)
        self._emit(events, on_event, self.developer.name, "trabajando", "Buscando skills reutilizables y memoria validada")
        t0 = time.perf_counter()
        dev_plan = self.developer.run(disc_res, wf_plan)
        self._emit(
            events,
            on_event,
            self.developer.name,
            "completado",
            "Skills seleccionadas",
            f"{len(dev_plan.skills_reutilizadas)} reutilizadas ({dev_plan.porcentaje_reutilizacion}%)",
            round((time.perf_counter() - t0) * 1000, 2),
        )

        # 4. Testing
        self._emit(events, on_event, self.testing.name, "trabajando", "Ejecutando suite real de pytest en src/skills")
        t0 = time.perf_counter()
        test_report = self.testing.run()
        self._emit(
            events,
            on_event,
            self.testing.name,
            "completado" if test_report.fallidas == 0 else "error",
            "Pruebas ejecutadas",
            f"{test_report.superadas}/{test_report.total_pruebas} superadas",
            round((time.perf_counter() - t0) * 1000, 2),
        )

        # 5. Governance
        self._emit(events, on_event, self.governance.name, "trabajando", "Validando políticas, archivos y permisos")
        t0 = time.perf_counter()
        gov_res = self.governance.run(file_paths, dev_plan, test_report)
        self._emit(
            events,
            on_event,
            self.governance.name,
            "completado" if gov_res.autorizado_para_revision else "bloqueado",
            "Evaluación de gobernanza completada",
            gov_res.motivo,
            round((time.perf_counter() - t0) * 1000, 2),
        )

        return {
            "discovery": disc_res.model_dump(),
            "workflow": wf_plan.model_dump(),
            "developer": dev_plan.model_dump(),
            "testing": test_report.model_dump(),
            "governance": gov_res.model_dump(),
            "events": [e.model_dump() for e in events],
            "metrics": {
                "total_duration_ms": round((time.perf_counter() - t_total) * 1000, 2),
                "model_calls": 0,
                "tokens_input": None,
                "tokens_output": None,
                "estimated_cost_usd": None,
                "skills_reused": len(dev_plan.skills_reutilizadas),
                "skills_generated": len(dev_plan.skills_generadas),
                "tests_passed": test_report.superadas,
                "tests_failed": test_report.fallidas,
            },
        }

    def run_workflow(
        self,
        automation_id: str,
        workflow: dict[str, Any],
        file_paths: list[Path],
        output_dir: Path,
        rules: dict[str, Any],
        approved: bool,
    ) -> dict[str, Any]:
        """Patrón /run-workflow: ejecuta el workflow aprobado y guarda memoria evolutiva."""
        skill_nodes = [n for n in workflow.get("nodes", []) if n.get("type") == "skill"]
        exec_res = execute_approved_workflow(
            nodes=skill_nodes,
            file_paths=file_paths,
            output_dir=output_dir,
            rules=rules,
            run_id=automation_id,
            approved=approved,
        )

        # Guardar ficha de memoria evolutiva en knowledge/memory/
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        mem_file = self.memory_dir / f"workflow_{automation_id}.md"
        consolidation = exec_res.get("consolidation") or {}
        validation = exec_res.get("validation") or {}
        mem_content = "\n".join(
            [
                f"# Memoria Validada: {automation_id}",
                "",
                f"- **Fecha de validación:** {datetime.now(timezone.utc).isoformat()}",
                "- **Responsable:** Usuario FLOWFORGE (aprobación explícita)",
                f"- **Skills utilizadas:** {', '.join(n.get('skill', '') for n in skill_nodes)}",
                f"- **Resultados:** {consolidation.get('total_rows_read', 0)} filas leídas, "
                f"{consolidation.get('duplicates_count', 0)} duplicados eliminados, "
                f"{validation.get('errors_count', 0)} errores detectados.",
                "- **Limitaciones:** Ejecución determinista sobre esquemas tabulares soportados.",
            ]
        )
        mem_file.write_text(mem_content, encoding="utf-8")
        return exec_res
