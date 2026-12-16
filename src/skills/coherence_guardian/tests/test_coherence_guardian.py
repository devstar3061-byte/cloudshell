from pathlib import Path
import pandas as pd
from src.skills.coherence_guardian.scripts.guardian import (
    SCHEDULE_CRON,
    audit_and_heal_coherence,
)


def test_coherence_guardian_auto_fixes_safe_issues_and_alerts_uncertain(tmp_path: Path):
    # Crear un Excel sintético con un duplicado exacto (auto-fix seguro) y un error de negocio (alerta)
    sample_xlsx = tmp_path / "datos_test.xlsx"
    pd.DataFrame(
        [
            {" record_id ": "OP-1", "departamento": "Ops", "responsable": "Ana", "importe_eur": 100.0, "estado": "COMPLETADO"},
            {" record_id ": "OP-1", "departamento": "Ops", "responsable": "Ana", "importe_eur": 100.0, "estado": "COMPLETADO"},
            {" record_id ": "OP-2", "departamento": "Fin", "responsable": None, "importe_eur": -50.0, "estado": "RARO"},
        ]
    ).to_excel(sample_xlsx, index=False)

    workflows = [
        {
            "id": "wf_demo",
            "nodes": [
                {"id": "n1", "name": "Excel", "skill": "excel_processor"},
                {"id": "n2", "name": "Rara", "skill": "skill_no_aprobada"},
            ],
            "edges": [
                {"id": "e_ok", "source": "n1", "target": "n2"},
                {"id": "e_roto", "source": "n2", "target": "n999"},
            ],
        }
    ]

    res = audit_and_heal_coherence(
        workflows=workflows,
        dataset_paths=[sample_xlsx],
        approved_skills={"excel_processor", "data_validator", "report_generator", "coherence_guardian"},
        apply_safe_fixes=True,
    )

    assert res["schedule"]["cron"] == SCHEDULE_CRON == "0 9 * * 1"
    # Auto-fixes seguros: edge huérfano + espacios en columnas + duplicado exacto
    assert res["auto_fixed_count"] == 3
    assert len(res["healed_workflows"][0]["edges"]) == 1
    # Alertas que preguntan primero: skill no aprobada + responsable vacío + importe negativo + estado raro
    assert res["alerts_count"] == 4
    assert all(a["status"] == "pendiente" for a in res["alerts"])
