from pathlib import Path
from src.skills.skill_discovery.scripts.discovery import discover_skills, list_available_skills


def test_skill_discovery_finds_core_skills():
    skills_dir = Path("/home/devstar3061/thelook-starter-kit/src/skills")
    all_skills = list_available_skills(skills_dir)
    ids = {s["id"] for s in all_skills}
    assert {"excel_processor", "data_validator", "report_generator", "workflow_executor", "skill_discovery"}.issubset(ids)

    matched = discover_skills("Necesito consolidar varios Excel, eliminar duplicados y generar informe", skills_dir)
    assert matched[0]["id"] in {"excel_processor", "data_validator", "report_generator"}
