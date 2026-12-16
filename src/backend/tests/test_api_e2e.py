from fastapi.testclient import TestClient
from app.main import app


def test_full_analyze_approve_execute_flow():
    with TestClient(app) as client:
        # 1. Skills & Examples
        skills_res = client.get("/api/skills")
        assert skills_res.status_code == 200
        assert len(skills_res.json()["skills"]) >= 5

        ex_res = client.get("/api/examples")
        assert ex_res.status_code == 200
        example = ex_res.json()["examples"][0]

        # 2. Analyze (/teamwork)
        analyze_res = client.post(
            "/api/automations/analyze",
            json={"prompt": example["prompt"], "use_example": "excel-consolidation"},
        )
        assert analyze_res.status_code == 200
        data = analyze_res.json()
        auto_id = data["automation_id"]
        assert data["governance"]["autorizado_para_revision"] is True
        assert data["testing"]["superadas"] == 1

        # 3. Cannot execute before approval
        unapproved = client.post(f"/api/automations/{auto_id}/execute")
        assert unapproved.status_code == 403

        # 4. Approve
        app_res = client.post(f"/api/automations/{auto_id}/approve")
        assert app_res.status_code == 200
        assert app_res.json()["status"] == "aprobada"

        # 5. Execute (/run-workflow)
        exec_res = client.post(f"/api/automations/{auto_id}/execute")
        assert exec_res.status_code == 200
        exec_data = exec_res.json()
        assert exec_data["status"] == "completado"
        assert exec_data["consolidation"]["consolidated_rows"] == 6
        assert exec_data["consolidation"]["duplicates_count"] == 2
        assert exec_data["validation"]["invalid_count"] == 3
        assert len(exec_data["artifacts"]) == 3

        # 6. Download artifact
        first_url = exec_data["artifacts"][0]["url"]
        dl = client.get(first_url)
        assert dl.status_code == 200


def test_coherence_guardian_api_run_and_alert_resolution():
    with TestClient(app) as client:
        status_res = client.get("/api/coherence/status")
        assert status_res.status_code == 200
        assert status_res.json()["schedule"]["cron"] == "0 9 * * 1"

        run_res = client.post("/api/coherence/run", json={"apply_safe_fixes": True, "trigger": "manual"})
        assert run_res.status_code == 200
        run_data = run_res.json()
        assert run_data["checked_datasets"] == 3
        assert run_data["alerts_count"] >= 3

        first_alert = run_data["alerts"][0]
        resolve_res = client.post(
            f"/api/coherence/alerts/{first_alert['id']}/resolve",
            json={"decision": "aprobar_correccion"},
        )
        assert resolve_res.status_code == 200
        assert resolve_res.json()["status"] == "resuelta_aprobada"
