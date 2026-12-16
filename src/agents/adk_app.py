"""
Wrapper de Google ADK para desplegar FLOWFORGE AI en Vertex AI Agent Engine
y registrarlo como agente personalizado en Gemini Enterprise.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from src.agents.orchestrator import FlowForgeOrchestrator
from src.skills.coherence_guardian.scripts.guardian import audit_and_heal_coherence
from src.skills.skill_discovery.scripts.discovery import list_available_skills
from src.skills.workflow_executor.scripts.executor import APPROVED_SKILLS

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = REPO_ROOT / "src" / "skills"
EXAMPLES_DIR = REPO_ROOT / "inputs" / "flowforge-examples"
DEFAULT_CONFIG_PATH = REPO_ROOT / "agent-config.json"
EXAMPLE_CONFIG_PATH = REPO_ROOT / "agent-config.example.json"


def load_agent_config(config_path: Path | None = None) -> dict[str, Any]:
    """Carga agent-config.json (o fallback a agent-config.example.json) sin hardcodear secretos."""
    target = config_path or (DEFAULT_CONFIG_PATH if DEFAULT_CONFIG_PATH.exists() else EXAMPLE_CONFIG_PATH)
    return json.loads(target.read_text(encoding="utf-8"))


def extract_user_token_from_state(state: dict[str, Any], authorization_id: str) -> str | None:
    """
    Lee el token OAuth delegado del usuario desde tool_context.state siguiendo
    la política de seguridad (.agents/rules/security_standards.md):
    acepta clave exacta, prefijo `<id>_` y variante `temp:<id>`, nunca registra el valor.
    """
    if not state or not authorization_id:
        return None
    prefixes = (authorization_id, f"temp:{authorization_id}")
    for key, val in state.items():
        matched = any(key == p or key.startswith(f"{p}_") for p in prefixes)
        if not matched or not val:
            continue
        if isinstance(val, str):
            return val
        if isinstance(val, dict) and isinstance(val.get("access_token"), str):
            return val["access_token"]
    return None


# ---------------------------------------------------------------------------
# Herramientas deterministas expuestas al LlmAgent de Google ADK
# ---------------------------------------------------------------------------

def listar_skills_disponibles() -> dict[str, Any]:
    """Lista las skills Python certificadas disponibles en el catálogo de FLOWFORGE AI."""
    return {"skills": list_available_skills(SKILLS_DIR)}


def analizar_automatizacion(instruccion: str, usar_ejemplo_excel: bool = True) -> dict[str, Any]:
    """
    Ejecuta el patrón /teamwork (Discovery -> Architect -> Developer -> Testing -> Governance)
    para diseñar y validar un workflow a partir de una solicitud en español.
    """
    file_paths: list[Path] = []
    if usar_ejemplo_excel:
        excel_dir = EXAMPLES_DIR / "excel-consolidation"
        file_paths = sorted(excel_dir.glob("*.xlsx"))
    orchestrator = FlowForgeOrchestrator(repo_root=REPO_ROOT, python_bin=Path(sys.executable))
    return orchestrator.run_teamwork(prompt=instruccion, file_paths=file_paths)


def auditar_coherencia_semanal(aplicar_arreglos_seguros: bool = True) -> dict[str, Any]:
    """
    Ejecuta la skill coherence_guardian (programada los lunes a las 09:00, cron 0 9 * * 1):
    repara automáticamente inconsistencias seguras y devuelve alertas cuando requiere confirmación humana.
    """
    excel_dir = EXAMPLES_DIR / "excel-consolidation"
    datasets = sorted(excel_dir.glob("*.xlsx")) if excel_dir.exists() else []
    return audit_and_heal_coherence(
        workflows=[],
        dataset_paths=datasets,
        approved_skills=APPROVED_SKILLS,
        apply_safe_fixes=aplicar_arreglos_seguros,
    )


ADK_TOOLS = [
    listar_skills_disponibles,
    analizar_automatizacion,
    auditar_coherencia_semanal,
]


def build_adk_agent(config_path: Path | None = None) -> Any:
    """
    Construye el `root_agent` de Google ADK (`LlmAgent`) listo para desplegar en
    Vertex AI Agent Engine y registrar en Gemini Enterprise.
    """
    cfg = load_agent_config(config_path)
    adk_cfg = cfg.get("adk_agent", {})
    agent_name = adk_cfg.get("name", "flowforge_orchestrator")
    model_name = adk_cfg.get("model", "gemini-2.5-flash")

    instruction = (
        "Eres FLOWFORGE Orchestrator, el coordinador multiagente de FLOWFORGE AI para Telefónica. "
        "Responde siempre en español. Usa tus herramientas deterministas para listar skills, "
        "analizar automatizaciones (/teamwork) y ejecutar auditorías de coherencia (coherence_guardian). "
        "Nunca inventes métricas ni ejecutes acciones sensibles sin confirmación explícita del usuario."
    )

    try:
        from google.adk.agents import LlmAgent  # type: ignore
    except ImportError:
        return {
            "adk_installed": False,
            "name": agent_name,
            "model": model_name,
            "instruction": instruction,
            "tools": [fn.__name__ for fn in ADK_TOOLS],
            "note": "Instala 'google-adk' en el entorno de despliegue para instanciar LlmAgent en Vertex AI Agent Engine.",
        }

    return LlmAgent(
        name=agent_name,
        model=model_name,
        description=(
            "Orquestador multiagente de FLOWFORGE AI: convierte procedimientos manuales y archivos "
            "Excel/CSV en workflows validados, gobernados y auditados semanalmente."
        ),
        instruction=instruction,
        tools=ADK_TOOLS,
    )
