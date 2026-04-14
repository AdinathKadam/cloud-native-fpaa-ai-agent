from services.bedrock_client import invoke_bedrock
from data_access.db import get_financial_context


def run_mvp_workflow(
    selected_agent: str,
    selected_use_case: str,
    period: str,
    entity: str,
    scenario: str,
    user_prompt: str,
    structured_context: str,
) -> dict:
    """
    Main orchestration layer for the MVP.
    This function will later become the single controlled backend path
    from the Streamlit UI into data retrieval + prompt building + model invocation.
    """

    db_context = get_financial_context(
        period=period,
        entity=entity,
        scenario=scenario,
    )

    final_context = f"""
Selected Agent: {selected_agent}
Selected Use Case: {selected_use_case}
Period: {period}
Entity: {entity}
Scenario: {scenario}

User Prompt:
{user_prompt}

User Structured Context:
{structured_context}

Database Context:
{db_context}
""".strip()

    model_response = invoke_bedrock(
        agent_name=selected_agent,
        prompt_text=final_context,
    )

    return {
        "status": "success",
        "selected_agent": selected_agent,
        "selected_use_case": selected_use_case,
        "period": period,
        "entity": entity,
        "scenario": scenario,
        "db_context": db_context,
        "final_context": final_context,
        "model_response": model_response,
    }