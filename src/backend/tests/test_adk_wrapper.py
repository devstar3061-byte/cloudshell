from src.agents.adk_app import (
    ADK_TOOLS,
    analizar_automatizacion,
    auditar_coherencia_semanal,
    build_adk_agent,
    extract_user_token_from_state,
    listar_skills_disponibles,
)


def test_adk_wrapper_tools_and_spec():
    agent_or_spec = build_adk_agent()
    if isinstance(agent_or_spec, dict):
        assert agent_or_spec["name"] == "flowforge_orchestrator"
        assert len(agent_or_spec["tools"]) == len(ADK_TOOLS) == 3

    skills_res = listar_skills_disponibles()
    assert len(skills_res["skills"]) >= 6

    coh_res = auditar_coherencia_semanal(aplicar_arreglos_seguros=True)
    assert coh_res["schedule"]["cron"] == "0 9 * * 1"

    analysis = analizar_automatizacion("Consolida Excel, elimina duplicados y valida", usar_ejemplo_excel=True)
    assert analysis["governance"]["autorizado_para_revision"] is True


def test_extract_user_token_supports_exact_prefix_and_temp_keys():
    assert extract_user_token_from_state({"flowforge-user-oauth": "tok1"}, "flowforge-user-oauth") == "tok1"
    assert extract_user_token_from_state({"flowforge-user-oauth_1234": {"access_token": "tok2"}}, "flowforge-user-oauth") == "tok2"
    assert extract_user_token_from_state({"temp:flowforge-user-oauth": "tok3"}, "flowforge-user-oauth") == "tok3"
    assert extract_user_token_from_state({}, "flowforge-user-oauth") is None
