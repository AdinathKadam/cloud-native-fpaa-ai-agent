import streamlit as st
from services.orchestrator import run_mvp_workflow

st.set_page_config(
    page_title="Cloud-Native FP&A AI Agent",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}
.main-title {
    font-size: 2.8rem;
    font-weight: 800;
    margin-bottom: 0.2rem;
}
.sub-title {
    color: #6b7280;
    font-size: 1rem;
    margin-bottom: 1.5rem;
}
.section-card {
    background-color: #f8fafc;
    border: 1px solid #e5e7eb;
    border-radius: 16px;
    padding: 1.2rem;
    margin-bottom: 1rem;
}
.metric-card {
    background-color: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    padding: 1rem;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

AGENTS = [
    "Financial Reporting Agent",
    "Variance Analysis Agent",
    "KPI / Business Rules Agent",
    "Management Commentary Agent"
]

USE_CASES = [
    "Summarize this month’s financial performance",
    "What drove the biggest variance this month?",
    "Explain KPI movement and why it matters",
    "Generate management-ready commentary"
]

AGENT_DESCRIPTIONS = {
    "Financial Reporting Agent": "Produces structured summaries of monthly or periodic financial performance.",
    "Variance Analysis Agent": "Explains meaningful drivers behind actual versus prior-period movement using database-backed context.",
    "KPI / Business Rules Agent": "Interprets KPI movement using governed metric context and source-backed logic.",
    "Management Commentary Agent": "Generates management-ready narrative commentary from structured financial context."
}

USE_CASE_GUIDANCE = {
    "Summarize this month’s financial performance": "Use this to generate a high-level FP&A performance summary grounded in the database.",
    "What drove the biggest variance this month?": "Use this to identify major revenue or expense movement drivers.",
    "Explain KPI movement and why it matters": "Use this when leadership wants business interpretation, not just raw numbers.",
    "Generate management-ready commentary": "Use this to draft business-review commentary suitable for reporting packs."
}

st.markdown('<div class="main-title">Cloud-Native FP&A AI Agent</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Enterprise-style FP&A website powered by Streamlit, Python, Amazon Bedrock, and Neon/PostgreSQL.</div>',
    unsafe_allow_html=True
)

with st.sidebar:
    st.header("Control Panel")

    selected_agent = st.selectbox("Select Agent", AGENTS, index=0)
    selected_use_case = st.selectbox("Select Demo Use Case", USE_CASES, index=0)
    period = st.text_input("Reporting Period", value="September 2024")
    entity = st.text_input("Business Unit / Entity", value="Enterprise FP&A Demo")
    scenario = st.selectbox(
        "Scenario Basis",
        ["Actuals", "Actual vs Plan", "Month over Month", "Quarter to Date", "Year to Date"],
        index=0
    )
    show_debug = st.checkbox("Show Debug / Context Panel", value=True)

top1, top2, top3, top4 = st.columns(4)

with top1:
    st.markdown('<div class="metric-card"><b>Agent</b><br>' + selected_agent + '</div>', unsafe_allow_html=True)
with top2:
    st.markdown('<div class="metric-card"><b>Use Case</b><br>' + selected_use_case + '</div>', unsafe_allow_html=True)
with top3:
    st.markdown('<div class="metric-card"><b>Period</b><br>' + period + '</div>', unsafe_allow_html=True)
with top4:
    st.markdown('<div class="metric-card"><b>Scenario</b><br>' + scenario + '</div>', unsafe_allow_html=True)

st.markdown("###")

left_col, right_col = st.columns([1.25, 0.95])

with left_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Agent Overview")
    st.info(AGENT_DESCRIPTIONS[selected_agent])

    st.subheader("Use Case Guidance")
    st.write(USE_CASE_GUIDANCE[selected_use_case])

    st.subheader("User Request")
    user_prompt = st.text_area(
        "Enter the business question or reporting request",
        value=selected_use_case,
        height=120
    )

    st.subheader("Structured Context Input")
    structured_context = st.text_area(
        "Add optional analyst notes or leave database-driven instruction",
        value="Use database context only.",
        height=160
    )

    run_button = st.button("Run FP&A Workflow", type="primary", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with right_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Current Website Scope")
    st.markdown("""
- Revenue performance analysis  
- Expense context by department  
- Revenue MoM interpretation  
- Management-ready commentary  
- Bedrock-powered AI output grounded in Neon/PostgreSQL  
""")
    st.subheader("What This MVP Demonstrates")
    st.markdown("""
- Cloud-native FP&A workflow design  
- Real database-backed context retrieval  
- Finance-first AI prompting  
- Structured management commentary generation  
- Honest handling of missing forecast/P&L elements  
""")
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")
st.subheader("Generated Output")

if run_button:
    try:
        result = run_mvp_workflow(
            selected_agent=selected_agent,
            selected_use_case=selected_use_case,
            period=period,
            entity=entity,
            scenario=scenario,
            user_prompt=user_prompt,
            structured_context=structured_context,
        )

        st.success("FP&A workflow executed successfully.")

        summary_col1, summary_col2 = st.columns([1.1, 1])

        with summary_col1:
            st.markdown(f"### {result['selected_agent']} Output")
            st.markdown(f"**Use Case:** {result['selected_use_case']}")
            st.markdown(f"**Period:** {result['period']}")
            st.markdown(f"**Entity:** {result['entity']}")
            st.markdown(f"**Scenario:** {result['scenario']}")

        with summary_col2:
            st.markdown("### Technical Status")
            st.markdown("""
- ✅ Streamlit frontend  
- ✅ Python orchestration  
- ✅ Amazon Bedrock response generation  
- ✅ Neon/PostgreSQL context retrieval  
- ✅ Finance-focused prompting  
""")

        st.markdown("### Management-Ready Response")
        st.markdown(result["model_response"])

        if show_debug:
            st.markdown("### Database Context")
            st.code(result["db_context"], language="text")

            st.markdown("### Final Prompt Context Sent to Model")
            st.code(result["final_context"], language="text")

    except Exception as e:
        st.error(f"Workflow failed: {str(e)}")

else:
    st.info("Run the workflow to generate a database-backed FP&A output.")

if show_debug:
    st.markdown("---")
    st.subheader("Debug / Trace Panel")

    d1, d2 = st.columns(2)

    with d1:
        st.code(
            f"""selected_agent = "{selected_agent}"
selected_use_case = "{selected_use_case}"
period = "{period}"
entity = "{entity}"
scenario = "{scenario}" """,
            language="python"
        )

    with d2:
        st.code(
            """planned_backend_flow = [
    "capture_ui_inputs",
    "retrieve_revenue_and_expense_context_from_neon",
    "inject_finance_prompt_logic",
    "invoke_bedrock_model",
    "render_management_ready_response"
]""",
            language="python"
        )