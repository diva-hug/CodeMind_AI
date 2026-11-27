
import re
import streamlit as st

from graph import app as code_mind_graph


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CodeMind AI | AI Development Workspace",
    page_icon="🤖",
    layout="wide",
)


# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(
            135deg,
            #e8f7ec 0%,
            #fff0f5 55%,
            #fff8d9 100%
        );
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    .hero-card {
        background: rgba(255, 255, 255, 0.85);
        padding: 35px;
        border-radius: 22px;
        border: 1px solid #d7eadb;
        margin-bottom: 25px;
        box-shadow: 0 5px 20px rgba(40, 80, 50, 0.06);
    }

    .hero-title {
        color: #245b3a;
        font-size: 38px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .hero-subtitle {
        color: #587461;
        font-size: 16px;
    }

    .section-title {
        color: #245b3a;
        font-size: 22px;
        font-weight: 700;
    }

    .agent-card {
        background: rgba(255,255,255,0.85);
        padding: 18px;
        border-radius: 15px;
        border: 1px solid #e2e9df;
        text-align: center;
        min-height: 110px;
    }

    .agent-name {
        color: #315d42;
        font-weight: 700;
        font-size: 15px;
    }

    .agent-description {
        color: #718074;
        font-size: 13px;
    }

    div.stButton > button {
        background: #2e8b57;
        color: white;
        border: none;
        border-radius: 12px;
        padding: 12px 25px;
        font-weight: 700;
        width: 100%;
        transition: 0.2s ease;
    }

    div.stButton > button:hover {
        background: #236b43;
        color: white;
        border: none;
    }

    div[data-testid="stTextArea"] textarea {
        border-radius: 12px;
        border: 1px solid #c9dfce;
        background: #ffffff;
    }

    div[data-testid="stExpander"] {
        background: rgba(255,255,255,0.85);
        border-radius: 12px;
        border: 1px solid #e0e9df;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# HELPER FUNCTION
# --------------------------------------------------

def get_test_status(test_result):
    """
    Identify PASS or FAIL from the Testing Agent report.
    """

    if not test_result:
        return "UNKNOWN"

    text = str(test_result).upper()

    if re.search(r"^\s*(TEST RESULT|STATUS)\s*:\s*PASS\b", text, re.MULTILINE):
        return "PASS"

    if re.search(r"^\s*(TEST RESULT|STATUS)\s*:\s*FAIL\b", text, re.MULTILINE):
        return "FAIL"

    return "UNKNOWN"


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">🤖 CodeMind AI</div>
        <div class="hero-subtitle">
            Your intelligent multi-agent software development workspace.
            Plan, research, generate, test and review code with AI.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# AGENT TEAM
# --------------------------------------------------

st.markdown(
    '<div class="section-title">Meet Your AI Development Team</div>',
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="agent-card">
            <div style="font-size:28px;">🧠</div>
            <div class="agent-name">Manager Agent</div>
            <div class="agent-description">Planning and coordination</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
        <div class="agent-card">
            <div style="font-size:28px;">🔍</div>
            <div class="agent-name">Research Agent</div>
            <div class="agent-description">Research and analysis</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        """
        <div class="agent-card">
            <div style="font-size:28px;">💻</div>
            <div class="agent-name">Coding Agent</div>
            <div class="agent-description">Code generation</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

col4, col5 = st.columns(2)

with col4:
    st.markdown(
        """
        <div class="agent-card">
            <div style="font-size:28px;">🧪</div>
            <div class="agent-name">Testing Agent</div>
            <div class="agent-description">Execution and validation</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col5:
    st.markdown(
        """
        <div class="agent-card">
            <div style="font-size:28px;">⭐</div>
            <div class="agent-name">Reviewer Agent</div>
            <div class="agent-description">Code quality review</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# REQUIREMENT INPUT
# --------------------------------------------------

st.divider()

st.markdown(
    '<div class="section-title">What Would You Like to Build?</div>',
    unsafe_allow_html=True,
)

st.caption(
    "Describe your software idea clearly. "
    "CodeMind AI will process it through its multi-agent workflow."
)

requirement = st.text_area(
    "Software Requirement",
    placeholder=(
        "Example: Build a Python calculator application "
        "with addition, subtraction, multiplication and division."
    ),
    height=160,
    key="software_requirement",
)


# --------------------------------------------------
# BUILD PROJECT
# --------------------------------------------------

if st.button("🚀 Build My Project", type="primary"):

    if not requirement.strip():
        st.warning("Please enter your software requirement.")

    else:
        try:
            with st.spinner(
                "CodeMind AI is working with your AI development team..."
            ):

                result = code_mind_graph.invoke(
                    {
                        "requirement": requirement.strip(),
                        "manager_plan": "",
                        "research_plan": "",
                        "generated_code": "",
                        "test_result": "",
                        "review_result": "",
                        "retry_count": 0,
                    }
                )

            # ------------------------------------------
            # GET WORKFLOW RESULTS
            # ------------------------------------------

            manager_plan = result.get("manager_plan", "")
            research_plan = result.get("research_plan", "")
            generated_code = result.get("generated_code", "")
            test_result = result.get("test_result", "")
            review_result = result.get("review_result", "")
            retry_count = result.get("retry_count", 0)

            test_status = get_test_status(test_result)

            st.success("CodeMind AI workflow finished!")

            # ------------------------------------------
            # TEST STATUS
            # ------------------------------------------

            st.subheader("Project Testing Status")

            if test_status == "PASS":
                st.success("All reported checks passed.")

            elif test_status == "FAIL":
                st.error(
                    "Testing failed. Check the testing report "
                    "and code review below."
                )

            else:
                st.warning(
                    "Testing status could not be identified automatically. "
                    "Please inspect the full testing report."
                )

            # ------------------------------------------
            # WORKFLOW METRICS
            # ------------------------------------------

            metric1, metric2 = st.columns(2)

            with metric1:
                st.metric(
                    label="Testing Attempts",
                    value=retry_count,
                )

            with metric2:
                st.metric(
                    label="Generated Code Characters",
                    value=len(generated_code),
                )

            # ------------------------------------------
            # MANAGER PLAN
            # ------------------------------------------

            with st.expander("🧠 Manager Plan", expanded=True):
                st.write(manager_plan or "No manager plan returned.")

            # ------------------------------------------
            # RESEARCH PLAN
            # ------------------------------------------

            with st.expander("🔍 Research Plan"):
                st.write(research_plan or "No research plan returned.")

            # ------------------------------------------
            # GENERATED CODE
            # ------------------------------------------

            with st.expander("💻 Generated Python Code", expanded=True):

                if generated_code:
                    st.code(
                        generated_code,
                        language="python",
                    )

                    st.download_button(
                        label="⬇️ Download Generated Code",
                        data=generated_code,
                        file_name="generated_project.py",
                        mime="text/x-python",
                    )

                else:
                    st.warning("No generated code was returned.")

            # ------------------------------------------
            # TEST RESULTS
            # ------------------------------------------

            with st.expander("🧪 Testing Results", expanded=True):
                st.text(test_result or "No testing report returned.")

            # ------------------------------------------
            # REVIEW RESULTS
            # ------------------------------------------

            with st.expander("⭐ Code Review"):
                st.text(review_result or "No review report returned.")

        except Exception as error:

            st.error(
                "CodeMind AI encountered an error "
                "while processing your requirement."
            )

            with st.expander("Technical Error Details"):
                st.exception(error)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#718074; padding:15px;">
        Built with Python, Streamlit, LangGraph and Groq
        <br>
        <b>CodeMind AI | Intelligent Software Development</b>
    </div>
    """,
    unsafe_allow_html=True,
)
