from pathlib import Path
from typing import Any
import re


def list_available_skills(skills_dir: str | Path) -> list[dict[str, Any]]:
    """Lee las fichas SKILL.md del directorio de skills y devuelve sus metadatos."""
    root = Path(skills_dir)
    if not root.exists():
        return []

    skills: list[dict[str, Any]] = []
    for skill_md in sorted(root.glob("*/SKILL.md")):
        content = skill_md.read_text(encoding="utf-8")
        skill_id = skill_md.parent.name
        version_match = re.search(r"\*\*Versión:\*\*\s*`([^`]+)`", content)
        owner_match = re.search(r"\*\*Responsable:\*\*\s*(.+)", content)
        status_match = re.search(r"\*\*Estado de validación:\*\*\s*`([^`]+)`", content)
        desc_match = re.search(r"\*\*Descripción:\*\*\s*(.+)", content)

        has_tests = any((skill_md.parent / "tests").glob("test_*.py"))
        skills.append(
            {
                "id": skill_id,
                "version": version_match.group(1).strip() if version_match else "1.0.0",
                "owner": owner_match.group(1).strip() if owner_match else "FLOWFORGE",
                "status": status_match.group(1).strip() if status_match else "pendiente",
                "description": desc_match.group(1).strip() if desc_match else "",
                "has_tests": has_tests,
                "path": str(skill_md.parent),
            }
        )
    return skills


def discover_skills(query: str, skills_dir: str | Path) -> list[dict[str, Any]]:
    """Busca y puntúa skills reutilizables relevantes para una consulta."""
    tokens = {t.lower() for t in re.findall(r"[a-zA-ZáéíóúñÁÉÍÓÚÑ0-9_]+", query) if len(t) > 2}
    all_skills = list_available_skills(skills_dir)
    scored: list[tuple[int, dict[str, Any]]] = []

    for skill in all_skills:
        haystack = f"{skill['id']} {skill['description']}".lower()
        score = sum(1 for tok in tokens if tok in haystack)
        if any(k in query.lower() for k in ("excel", "consolid", "duplicad")) and skill["id"] == "excel_processor":
            score += 3
        if any(k in query.lower() for k in ("valid", "campo", "error", "regla", "nulo")) and skill["id"] == "data_validator":
            score += 3
        if any(k in query.lower() for k in ("informe", "reporte", "resumen")) and skill["id"] == "report_generator":
            score += 3
        if skill["id"] in {"workflow_executor", "skill_discovery"}:
            score += 1
        scored.append((score, skill))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored if item[0] > 0] or all_skills
