import os
import sys
import time
import streamlit as st
from dotenv import load_dotenv, find_dotenv

# Ensure local imports work cleanly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.groq_client import GroqClientWrapper
from utils.db import init_db, save_project, get_all_projects, get_project_by_id, delete_project
from utils.pdf_generator import generate_pdf_report

from agents.project_manager import ProjectManagerAgent
from agents.backend_agent import BackendAgent
from agents.frontend_agent import FrontendAgent
from agents.tester_agent import TesterAgent
from agents.devops_agent import DevOpsAgent
from agents.documentation_agent import DocumentationAgent

# Load environment variables
load_dotenv(find_dotenv(), override=True)

# Initialize Database
init_db()

# Page Configuration
st.set_page_config(
    page_title="AI Software Development Team",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Glassmorphism & Modern Slate Dark Mode)
CUSTOM_CSS = """
<style>
    /* Global Styles & Background */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
        color: #f8fafc;
        font-family: 'Inter', system-ui, -apple-system, sans-serif;
    }

    /* Main Title Header Banner */
    .main-header {
        background: linear-gradient(135deg, rgba(37, 99, 235, 0.2) 0%, rgba(147, 51, 234, 0.2) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(12px);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    
    .main-title {
        font-size: 2.4rem;
        font-weight: 800;
        background: linear-gradient(90deg, #60a5fa 0%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }

    .main-subtitle {
        color: #94a3b8;
        font-size: 1.05rem;
        margin-bottom: 0;
    }

    /* Workflow Cards */
    .workflow-card {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1rem 1.25rem;
        text-align: center;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .workflow-card:hover {
        border-color: #3b82f6;
        transform: translateY(-2px);
    }
    .workflow-step {
        font-size: 0.75rem;
        font-weight: 700;
        color: #3b82f6;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .workflow-name {
        font-size: 0.95rem;
        font-weight: 600;
        color: #f1f5f9;
        margin-top: 0.25rem;
    }

    /* Input Section Container */
    .input-container {
        background: rgba(30, 41, 59, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 14px;
        padding: 1.5rem;
        margin-bottom: 2rem;
    }

    /* Status Badge */
    .agent-status-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        background: rgba(59, 130, 246, 0.15);
        border: 1px solid rgba(59, 130, 246, 0.3);
        color: #60a5fa;
        padding: 0.5rem 1rem;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }

    /* Sidebar Clean Styling */
    section[data-testid="stSidebar"] {
        background-color: #0f172a !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Tab Headers */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(15, 23, 42, 0.6);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }

    .stTabs [data-baseweb="tab"] {
        height: 44px;
        white-space: pre-wrap;
        border-radius: 8px;
        color: #94a3b8;
        font-weight: 500;
    }

    .stTabs [aria-selected="true"] {
        background-color: #2563eb !important;
        color: #ffffff !important;
        font-weight: 600;
    }
"""

# Preset Software Idea Templates
PRESET_IDEAS = {
    "AI SaaS Platform": "Build an AI-powered SaaS platform for automated code reviews that connects with GitHub pull requests, runs security analysis, and comments inline recommendations.",
    "Health & Fitness Tracker": "Build a mobile-first web app for tracking daily workouts, caloric intake, macro analytics, personal records, and AI workout recommendations.",
    "E-Commerce Microservice": "Design a multi-vendor e-commerce platform with real-time inventory management, Stripe payment processing, order tracking, and recommendation engine."
}

def init_session_state():
    """Initialize session state variables."""
    if "agent_outputs" not in st.session_state:
        st.session_state.agent_outputs = {}
    if "is_executing" not in st.session_state:
        st.session_state.is_executing = False
    if "current_project_id" not in st.session_state:
        st.session_state.current_project_id = None
    if "user_idea_input" not in st.session_state:
        st.session_state.user_idea_input = ""
    if "pdf_bytes" not in st.session_state:
        st.session_state.pdf_bytes = None

def main():
    init_session_state()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # Sidebar Controls & API Configuration
    with st.sidebar:
        st.title("⚙️ Control Panel")
        st.markdown("---")

        # Groq API Key Input
        st.subheader("🔑 Groq API Setup")
        load_dotenv(find_dotenv(), override=True)
        env_key = (os.getenv("GROQ_API_KEY", "") or "").strip().strip("'\"")
        api_key_input = st.text_input(
            "Groq API Key",
            type="password",
            value=st.session_state.get("user_groq_key", "") or env_key,
            help="Get your free key from https://console.groq.com"
        )
        if api_key_input:
            st.session_state.user_groq_key = api_key_input.strip().strip("'\"")

        # Model Selector
        model_choice = st.selectbox(
            "Select AI Model",
            options=["llama-3.3-70b-versatile", "llama3-70b-8192", "mixtral-8x7b-32768"],
            index=0
        )

        st.markdown("---")
        
        # Project History Browser
        st.subheader("📜 Project History")
        saved_projects = get_all_projects()
        
        if saved_projects:
            selected_proj_label = st.selectbox(
                "Select Past Project",
                options=[f"#{p['id']} - {p['title']} ({p['created_at'][:10]})" for p in saved_projects]
            )
            
            col_load, col_del = st.columns(2)
            with col_load:
                if st.button("📥 Load Project", use_container_width=True):
                    proj_id = int(selected_proj_label.split(" - ")[0].replace("#", ""))
                    proj_data = get_project_by_id(proj_id)
                    if proj_data:
                        st.session_state.agent_outputs = {
                            "PM": proj_data["pm_output"],
                            "Backend": proj_data["backend_output"],
                            "Frontend": proj_data["frontend_output"],
                            "Tester": proj_data["tester_output"],
                            "DevOps": proj_data["devops_output"],
                            "Documentation": proj_data["doc_output"],
                            "FullReport": proj_data["full_report"]
                        }
                        st.session_state.user_idea_input = proj_data["user_idea"]
                        st.session_state.current_project_id = proj_id
                        
                        # Generate PDF bytes for loaded project
                        st.session_state.pdf_bytes = generate_pdf_report(
                            proj_data["title"],
                            proj_data["full_report"]
                        )
                        st.toast(f"Loaded project #{proj_id}!", icon="✅")
                        st.rerun()

            with col_del:
                if st.button("🗑️ Delete", use_container_width=True):
                    proj_id = int(selected_proj_label.split(" - ")[0].replace("#", ""))
                    if delete_project(proj_id):
                        st.toast(f"Deleted project #{proj_id}", icon="🗑️")
                        st.rerun()
        else:
            st.caption("No past projects saved yet.")

        st.markdown("---")
        st.markdown("⚡ **Powered by Groq & Streamlit**")

    # Main Screen Header Banner
    st.markdown("""
    <div class="main-header">
        <div class="main-title">🤖 AI Software Development Team</div>
        <p class="main-subtitle">Autonomous multi-agent collaboration converting ideas into complete enterprise-grade project plans, backend & frontend architecture, test suites, DevOps setup, and master documentation.</p>
    </div>
    """, unsafe_allow_html=True)

    # Workflow Visual Representation
    st.markdown("##### 🚀 Agent Collaboration Pipeline")
    cols = st.columns(6)
    agents_info = [
        ("1. PM", "Project Manager"),
        ("2. Backend", "Backend Engineer"),
        ("3. Frontend", "Frontend Designer"),
        ("4. Tester", "QA & Tester"),
        ("5. DevOps", "DevOps Engineer"),
        ("6. Docs", "Tech Writer")
    ]
    for col, (step, name) in zip(cols, agents_info):
        with col:
            st.markdown(f"""
            <div class="workflow-card">
                <div class="workflow-step">{step}</div>
                <div class="workflow-name">{name}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # User Input Section
    with st.container():
        st.subheader("💡 What software product do you want to build?")
        
        # Preset Quick Buttons
        col_t1, col_t2, col_t3 = st.columns(3)
        with col_t1:
            if st.button("✨ Preset: AI SaaS Platform", use_container_width=True):
                st.session_state.user_idea_input = PRESET_IDEAS["AI SaaS Platform"]
        with col_t2:
            if st.button("🏋️ Preset: Fitness Tracker", use_container_width=True):
                st.session_state.user_idea_input = PRESET_IDEAS["Health & Fitness Tracker"]
        with col_t3:
            if st.button("🛒 Preset: E-Commerce", use_container_width=True):
                st.session_state.user_idea_input = PRESET_IDEAS["E-Commerce Microservice"]

        user_idea = st.text_area(
            "Enter your software requirements & feature vision:",
            value=st.session_state.user_idea_input,
            height=130,
            placeholder="e.g. Build a cloud-based invoice management platform with automatic OCR receipt scanning, multi-currency support, and PDF invoice generation..."
        )

        col_start, col_clear = st.columns([4, 1])
        with col_start:
            start_pipeline = st.button("🚀 Launch AI Agent Team", type="primary", use_container_width=True)
        with col_clear:
            if st.button("🧹 Clear", use_container_width=True):
                st.session_state.agent_outputs = {}
                st.session_state.user_idea_input = ""
                st.session_state.pdf_bytes = None
                st.rerun()

    # Execute Multi-Agent Pipeline
    if start_pipeline:
        if not user_idea.strip():
            st.warning("⚠️ Please enter a software project idea first.")
            return

        load_dotenv(find_dotenv(), override=True)
        env_key = (os.getenv("GROQ_API_KEY", "") or "").strip().strip("'\"")
        api_key_to_use = st.session_state.get("user_groq_key", "") or env_key
        if not api_key_to_use:
            st.error("🔑 Groq API Key missing! Please enter your GROQ_API_KEY in the sidebar or set it in your `.env` file.")
            return

        groq_client = GroqClientWrapper(api_key=api_key_to_use, model=model_choice)
        
        st.session_state.is_executing = True
        st.session_state.agent_outputs = {}
        st.session_state.pdf_bytes = None

        progress_bar = st.progress(0)
        status_box = st.empty()

        try:
            # Step 1: Project Manager Agent
            status_box.markdown('<div class="agent-status-badge">📋 Step 1/6: Project Manager Agent analyzing scope...</div>', unsafe_allow_html=True)
            pm_agent = ProjectManagerAgent(groq_client)
            pm_output = pm_agent.execute(user_idea)
            st.session_state.agent_outputs["PM"] = pm_output
            progress_bar.progress(16)

            # Step 2: Backend Agent
            status_box.markdown('<div class="agent-status-badge">⚙️ Step 2/6: Backend Agent designing APIs & Data Schema...</div>', unsafe_allow_html=True)
            backend_agent = BackendAgent(groq_client)
            backend_output = backend_agent.execute(pm_output, user_idea)
            st.session_state.agent_outputs["Backend"] = backend_output
            progress_bar.progress(33)

            # Step 3: Frontend Agent
            status_box.markdown('<div class="agent-status-badge">🎨 Step 3/6: Frontend Agent crafting Wireframes & Components...</div>', unsafe_allow_html=True)
            frontend_agent = FrontendAgent(groq_client)
            frontend_output = frontend_agent.execute(pm_output, backend_output, user_idea)
            st.session_state.agent_outputs["Frontend"] = frontend_output
            progress_bar.progress(50)

            # Step 4: Tester Agent
            status_box.markdown('<div class="agent-status-badge">🧪 Step 4/6: Tester Agent building Test Suite & Security Matrix...</div>', unsafe_allow_html=True)
            tester_agent = TesterAgent(groq_client)
            tester_output = tester_agent.execute(pm_output, backend_output, frontend_output)
            st.session_state.agent_outputs["Tester"] = tester_output
            progress_bar.progress(66)

            # Step 5: DevOps Agent
            status_box.markdown('<div class="agent-status-badge">🚀 Step 5/6: DevOps Agent generating Docker & CI/CD Pipelines...</div>', unsafe_allow_html=True)
            devops_agent = DevOpsAgent(groq_client)
            devops_output = devops_agent.execute(backend_output, frontend_output, user_idea)
            st.session_state.agent_outputs["DevOps"] = devops_output
            progress_bar.progress(83)

            # Step 6: Documentation Agent
            status_box.markdown('<div class="agent-status-badge">📄 Step 6/6: Documentation Agent compiling Master Documentation...</div>', unsafe_allow_html=True)
            doc_agent = DocumentationAgent(groq_client)
            doc_output = doc_agent.execute(
                user_idea=user_idea,
                pm_output=pm_output,
                backend_output=backend_output,
                frontend_output=frontend_output,
                tester_output=tester_output,
                devops_output=devops_output
            )
            st.session_state.agent_outputs["Documentation"] = doc_output
            progress_bar.progress(100)

            # Combine into Master Report
            full_report = f"""# Master Software Engineering Project Report
*Generated by AI Multi-Agent Software Development Team*

---

## 1. Project Management Specification
{pm_output}

---

## 2. Backend Architecture & Data Design
{backend_output}

---

## 3. Frontend & User Interface Blueprint
{frontend_output}

---

## 4. Quality Assurance & Testing Suite
{tester_output}

---

## 5. DevOps, Infrastructure & CI/CD
{devops_output}

---

## 6. Master Technical Documentation
{doc_output}
"""
            st.session_state.agent_outputs["FullReport"] = full_report

            # Save project to SQLite
            proj_title = user_idea.split("\n")[0][:40] or "Software Project"
            proj_id = save_project(
                title=proj_title,
                user_idea=user_idea,
                pm_output=pm_output,
                backend_output=backend_output,
                frontend_output=frontend_output,
                tester_output=tester_output,
                devops_output=devops_output,
                doc_output=doc_output,
                full_report=full_report
            )
            st.session_state.current_project_id = proj_id

            # Compile PDF
            st.session_state.pdf_bytes = generate_pdf_report(proj_title, full_report)

            status_box.success("🎉 All 6 AI Agents completed their deliverables successfully!")
            st.toast("Project generated and saved to history database!", icon="🚀")

        except Exception as e:
            status_box.error(f"❌ Execution failed: {str(e)}")
            st.exception(e)
        finally:
            st.session_state.is_executing = False

    # Display Outputs in Tabs
    if st.session_state.agent_outputs:
        st.markdown("---")
        st.subheader("📊 Agent Deliverables & Project Plan")

        # Header Action Download Buttons
        col_down_pdf, col_down_md, col_info = st.columns([1.5, 1.5, 3])
        
        with col_down_pdf:
            if st.session_state.pdf_bytes:
                st.download_button(
                    label="📥 Download PDF Report",
                    data=st.session_state.pdf_bytes,
                    file_name="AI_Project_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        with col_down_md:
            if "FullReport" in st.session_state.agent_outputs:
                st.download_button(
                    label="📝 Download Markdown Report",
                    data=st.session_state.agent_outputs["FullReport"],
                    file_name="AI_Project_Report.md",
                    mime="text/markdown",
                    use_container_width=True
                )

        # Output Tabs
        tab_pm, tab_be, tab_fe, tab_qa, tab_ops, tab_doc, tab_master = st.tabs([
            "📋 Project Manager",
            "⚙️ Backend",
            "🎨 Frontend",
            "🧪 Tester",
            "🚀 DevOps",
            "📄 Documentation",
            "📊 Master Report"
        ])

        with tab_pm:
            st.markdown(st.session_state.agent_outputs.get("PM", "*No output available*"))

        with tab_be:
            st.markdown(st.session_state.agent_outputs.get("Backend", "*No output available*"))

        with tab_fe:
            st.markdown(st.session_state.agent_outputs.get("Frontend", "*No output available*"))

        with tab_qa:
            st.markdown(st.session_state.agent_outputs.get("Tester", "*No output available*"))

        with tab_ops:
            st.markdown(st.session_state.agent_outputs.get("DevOps", "*No output available*"))

        with tab_doc:
            st.markdown(st.session_state.agent_outputs.get("Documentation", "*No output available*"))

        with tab_master:
            st.markdown(st.session_state.agent_outputs.get("FullReport", "*No report available*"))

if __name__ == "__main__":
    main()
