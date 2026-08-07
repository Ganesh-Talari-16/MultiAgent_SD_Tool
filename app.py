import os
import sys
import time
import json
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
    page_title="AI Software Development Team | Autonomous Enterprise Suite",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# White + Gold Luxury Imperial Edition Styling
CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800;900&family=Fira+Code:wght@400;500;600&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Outfit:wght@400;500;600;700;800;900&display=swap');

    /* Global Imperial Canvas */
    .stApp {
        background: radial-gradient(circle at 50% 0%, #FFFFFF 0%, #FAF8F5 45%, #F4EFE6 100%) !important;
        color: #1E1C1A !important;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Custom Scrollbar - Warm Gold & Ivory */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #F4EFE6;
    }
    ::-webkit-scrollbar-thumb {
        background: #C5A059;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #996515;
    }

    /* Progress Bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #996515 0%, #D4AF37 50%, #F3E5AB 100%) !important;
    }

    /* Main Hero Header - Porcelain Marble & Metallic Gold Foil */
    .hero-banner {
        position: relative;
        background: linear-gradient(135deg, #FFFFFF 0%, #FAF6EE 50%, #F4ECE0 100%);
        border: 1px solid rgba(212, 175, 55, 0.45);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        padding: 2.5rem 3rem;
        margin-bottom: 2rem;
        box-shadow: 0 20px 40px -15px rgba(184, 134, 11, 0.12), inset 0 1px 1px rgba(255, 255, 255, 0.9);
        overflow: hidden;
    }
    
    .hero-banner::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle at 30% 30%, rgba(212, 175, 55, 0.12), transparent 45%);
        pointer-events: none;
    }

    .hero-title {
        font-family: 'Cinzel', 'Outfit', serif;
        font-size: 3.2rem;
        font-weight: 800;
        letter-spacing: -0.01em;
        background: linear-gradient(135deg, #795210 0%, #B8860B 30%, #D4AF37 60%, #996515 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.75rem;
        line-height: 1.15;
    }

    .hero-subtitle {
        color: #4A4337;
        font-size: 1.125rem;
        font-weight: 400;
        max-width: 920px;
        line-height: 1.65;
    }

    /* Live Pulse Status Pill - Metallic Gold Badge */
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.6rem;
        background: rgba(212, 175, 55, 0.12);
        border: 1px solid rgba(212, 175, 55, 0.4);
        color: #855B14;
        font-family: 'Fira Code', monospace;
        font-size: 0.825rem;
        font-weight: 700;
        padding: 0.4rem 1.1rem;
        border-radius: 9999px;
        margin-bottom: 1.25rem;
        letter-spacing: 0.04em;
    }

    .pulse-dot {
        width: 9px;
        height: 9px;
        background-color: #D4AF37;
        border-radius: 50%;
        box-shadow: 0 0 10px #D4AF37;
        animation: pulseAnimation 1.8s infinite;
    }

    @keyframes pulseAnimation {
        0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(212, 175, 55, 0.7); }
        70% { transform: scale(1.15); box-shadow: 0 0 0 10px rgba(212, 175, 55, 0); }
        100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(212, 175, 55, 0); }
    }

    /* Agent Pipeline Grid */
    .agent-pipeline-grid {
        display: grid;
        grid-template-columns: repeat(6, 1fr);
        gap: 12px;
        margin-bottom: 2.2rem;
    }

    .agent-card {
        background: #FFFFFF;
        border: 1px solid rgba(212, 175, 55, 0.28);
        border-radius: 18px;
        padding: 1.25rem 1rem;
        text-align: center;
        transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        box-shadow: 0 10px 25px -5px rgba(184, 134, 11, 0.08);
    }

    .agent-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 18px 35px -5px rgba(212, 175, 55, 0.3);
        border-color: #D4AF37;
        background: #FFFDF9;
    }

    .agent-icon-box {
        width: 46px;
        height: 46px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.45rem;
        margin: 0 auto 0.75rem auto;
        box-shadow: 0 6px 15px rgba(180, 142, 60, 0.25);
    }

    .agent-role-title {
        font-family: 'Outfit', sans-serif;
        font-size: 0.95rem;
        font-weight: 700;
        color: #2D271E;
        margin-bottom: 0.25rem;
    }

    .agent-role-desc {
        font-size: 0.75rem;
        color: #786C5A;
        line-height: 1.35;
    }

    /* Color Accents per Agent - Gold Metallic Palette */
    .card-pm .agent-icon-box { background: linear-gradient(135deg, #D4AF37, #AA771C); color: white; }
    .card-backend .agent-icon-box { background: linear-gradient(135deg, #C5A059, #8B6508); color: white; }
    .card-frontend .agent-icon-box { background: linear-gradient(135deg, #E5C158, #996515); color: white; }
    .card-tester .agent-icon-box { background: linear-gradient(135deg, #BF953F, #795210); color: white; }
    .card-devops .agent-icon-box { background: linear-gradient(135deg, #D4AF37, #B8860B); color: white; }
    .card-docs .agent-icon-box { background: linear-gradient(135deg, #C5A059, #AA771C); color: white; }

    /* Live Console Box */
    .terminal-box {
        background: #14120E;
        border: 1px solid rgba(212, 175, 55, 0.45);
        border-radius: 16px;
        padding: 1.35rem 1.6rem;
        font-family: 'Fira Code', monospace;
        font-size: 0.875rem;
        color: #F3E5AB;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.3), inset 0 0 15px rgba(212, 175, 55, 0.05);
        margin-bottom: 1.5rem;
    }

    .terminal-header {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 0.75rem;
        padding-bottom: 0.6rem;
        border-bottom: 1px solid rgba(212, 175, 55, 0.2);
    }

    .term-dot { width: 12px; height: 12px; border-radius: 50%; }
    .term-red { background: #D4AF37; }
    .term-yellow { background: #F3E5AB; }
    .term-green { background: #10b981; }

    /* Metric Cards */
    .metric-card {
        background: #FFFFFF;
        border: 1px solid rgba(212, 175, 55, 0.35);
        border-radius: 18px;
        padding: 1.3rem 1rem;
        text-align: center;
        box-shadow: 0 10px 30px -5px rgba(184, 134, 11, 0.1);
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 15px 35px -5px rgba(212, 175, 55, 0.25);
        border-color: #D4AF37;
    }

    .metric-value {
        font-family: 'Cinzel', 'Outfit', serif;
        font-size: 1.9rem;
        font-weight: 800;
        background: linear-gradient(135deg, #795210 0%, #D4AF37 50%, #855B14 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .metric-label {
        font-size: 0.8rem;
        color: #6E6352;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-top: 0.3rem;
    }

    /* Custom Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #FAF7F2 !important;
        border-right: 1px solid rgba(212, 175, 55, 0.25) !important;
        box-shadow: 5px 0 25px rgba(180, 142, 60, 0.05);
    }

    section[data-testid="stSidebar"] * {
        color: #2D271E;
    }

    /* Streamlit Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #FAF6F0;
        padding: 8px;
        border-radius: 16px;
        border: 1px solid rgba(212, 175, 55, 0.3);
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);
    }

    .stTabs [data-baseweb="tab"] {
        height: 48px;
        border-radius: 10px;
        color: #6E6352;
        font-weight: 700;
        font-family: 'Outfit', sans-serif;
        transition: all 0.25s ease;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #D4AF37 0%, #B8860B 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 18px rgba(184, 134, 11, 0.35) !important;
    }

    /* Buttons (Standard & Primary) */
    div.stButton > button {
        background: #FFFFFF !important;
        color: #2D271E !important;
        border: 1px solid rgba(212, 175, 55, 0.4) !important;
        border-radius: 12px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(180, 142, 60, 0.08) !important;
    }

    div.stButton > button:hover {
        border-color: #D4AF37 !important;
        background: #FFFDF9 !important;
        color: #996515 !important;
        box-shadow: 0 6px 18px rgba(212, 175, 55, 0.25) !important;
        transform: translateY(-2px) !important;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #D4AF37 0%, #F3E5AB 30%, #C5A059 70%, #996515 100%) !important;
        border: none !important;
        color: #0F0D0A !important;
        font-family: 'Outfit', 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 800 !important;
        font-size: 1.1rem !important;
        letter-spacing: 0.04em !important;
        padding: 0.8rem 2.2rem !important;
        border-radius: 14px !important;
        box-shadow: 0 10px 25px -5px rgba(212, 175, 55, 0.4) !important;
        transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }

    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-3px) scale(1.01) !important;
        box-shadow: 0 15px 35px -5px rgba(212, 175, 55, 0.6) !important;
        background: linear-gradient(135deg, #E5C158 0%, #FFF5CD 30%, #D4AF37 70%, #AA771C 100%) !important;
    }

    /* Download Buttons */
    div.stDownloadButton > button {
        background: linear-gradient(135deg, #FAF7F2 0%, #FFFFFF 100%) !important;
        border: 1px solid #D4AF37 !important;
        color: #855B14 !important;
        font-weight: 700 !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 15px rgba(212, 175, 55, 0.12) !important;
        transition: all 0.3s ease !important;
    }

    div.stDownloadButton > button:hover {
        background: linear-gradient(135deg, #D4AF37 0%, #C5A059 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 8px 25px rgba(212, 175, 55, 0.35) !important;
        transform: translateY(-2px) !important;
    }

    /* Textarea & Text Inputs */
    .stTextArea textarea, .stTextInput input {
        background-color: #FFFFFF !important;
        border: 1px solid rgba(212, 175, 55, 0.35) !important;
        border-radius: 12px !important;
        color: #1A1714 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.95rem !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.02) !important;
    }

    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #D4AF37 !important;
        box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.25) !important;
    }

    /* Headings in markdown */
    h1, h2, h3, h4, h5, h6 {
        color: #2D271E !important;
        font-family: 'Outfit', sans-serif !important;
    }
"""

# Preset Templates Dictionary
PRESET_TEMPLATES = {
    "AI Code Reviewer": {
        "title": "⚡ AI Code Reviewer SaaS",
        "icon": "🤖",
        "desc": "Automated PR security scanner & code quality analyzer connected to GitHub.",
        "prompt": "Build an AI-powered SaaS platform for automated code reviews that connects with GitHub pull requests, performs static code analysis, detects security vulnerabilities (OWASP Top 10), and posts inline review comments."
    },
    "Fitness Tracker": {
        "title": "🏋️ AI Fitness & Calorie Tracker",
        "icon": "🏋️",
        "desc": "Mobile-first workout logger, macro analyzer & personalized AI coaching engine.",
        "prompt": "Build a mobile-first web app for tracking daily workouts, caloric intake, macro analytics, personal records, and AI-driven personalized workout & diet recommendations."
    },
    "E-Commerce Platform": {
        "title": "🛒 Multi-Vendor E-Commerce",
        "icon": "🛒",
        "desc": "Microservice shopping engine with real-time inventory, Stripe & recommendation system.",
        "prompt": "Design a scalable multi-vendor e-commerce microservices platform with real-time inventory management, Stripe payment processing, order tracking, vendor analytics dashboard, and personalized recommendations."
    }
}

def init_session_state():
    """Initialize persistent session state variables."""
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
    if "metrics" not in st.session_state:
        st.session_state.metrics = {"duration": 0, "tokens": 0, "model": "llama-3.3-70b-versatile"}

def main():
    init_session_state()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # ==========================================
    # SIDEBAR CONTROLS & CONFIGURATION
    # ==========================================
    with st.sidebar:
        st.markdown("<h2 style='font-family: Cinzel, Outfit, sans-serif; font-weight: 800; color: #795210; letter-spacing: 0.04em;'>⚡ CONTROL CENTER</h2>", unsafe_allow_html=True)
        st.markdown("---")

        # Groq API Key Setup & Live Connection Badge
        st.subheader("🔑 Groq API Authentication")
        load_dotenv(find_dotenv(), override=True)
        env_key = (os.getenv("GROQ_API_KEY", "") or "").strip().strip("'\"")
        
        user_key = st.text_input(
            "Groq API Key",
            type="password",
            value=st.session_state.get("user_groq_key", "") or env_key,
            help="Get your free API key at https://console.groq.com"
        )
        if user_key:
            st.session_state.user_groq_key = user_key.strip().strip("'\"")

        active_key = st.session_state.get("user_groq_key", "") or env_key
        if active_key:
            st.markdown("<div style='color: #15803d; font-size: 0.85rem; font-weight: 700;'>🟢 API Key Connected</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='color: #b91c1c; font-size: 0.85rem; font-weight: 700;'>🔴 API Key Missing</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # AI Model Selector
        st.subheader("🧠 Model Tuning")
        model_choice = st.selectbox(
            "Select LPU Acceleration Model",
            options=["llama-3.3-70b-versatile", "llama3-70b-8192", "mixtral-8x7b-32768"],
            index=0
        )
        
        temperature = st.slider(
            "Creativity (Temperature)",
            min_value=0.0,
            max_value=1.0,
            value=0.6,
            step=0.1,
            help="Lower values produce structured precise output; higher values increase architectural innovation."
        )

        st.markdown("---")
        
        # Saved Projects History Drawer with Filter Search
        st.subheader("📜 Project History Database")
        saved_projects = get_all_projects()
        
        if saved_projects:
            search_query = st.text_input("🔍 Search History", placeholder="Search project name...", label_visibility="collapsed")
            filtered_projects = [
                p for p in saved_projects 
                if search_query.lower() in p["title"].lower() or search_query.lower() in p["user_idea"].lower()
            ] if search_query else saved_projects

            if filtered_projects:
                proj_options = [f"#{p['id']} - {p['title'][:28]}... ({p['created_at'][:10]})" for p in filtered_projects]
                selected_proj_label = st.selectbox("Saved Projects", options=proj_options, label_visibility="collapsed")
                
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
                            st.session_state.pdf_bytes = generate_pdf_report(
                                proj_data["title"],
                                proj_data["full_report"]
                            )
                            st.toast(f"Loaded Project #{proj_id} successfully!", icon="✅")
                            st.rerun()

                with col_del:
                    if st.button("🗑️ Delete", use_container_width=True):
                        proj_id = int(selected_proj_label.split(" - ")[0].replace("#", ""))
                        if delete_project(proj_id):
                            st.toast(f"Deleted project #{proj_id}", icon="🗑️")
                            st.rerun()
            else:
                st.caption("No matching projects found.")
        else:
            st.caption("No saved projects yet.")

        st.markdown("---")
        st.caption("🚀 **AI Tech Team v2.0 • Ultra Edition**")

    # ==========================================
    # MAIN HERO BANNER
    # ==========================================
    st.markdown("""
    <div class="hero-banner">
        <div class="status-pill">
            <span class="pulse-dot"></span>
            AUTONOMOUS AGENT MATRIX • GROQ LLAMA 3.3 70B READY
        </div>
        <div class="hero-title">AI Software Development Team</div>
        <p class="hero-subtitle">Convert your raw application ideas into full-stack enterprise blueprints. Multiple specialized AI agents collaborate autonomously to generate requirements, system architecture, database models, REST APIs, UI wireframes, test suites, Docker CI/CD pipelines, and master documentation.</p>
    </div>
    """, unsafe_allow_html=True)

    # ==========================================
    # VISUAL AGENT PIPELINE CARDS
    # ==========================================
    st.markdown("""
    <div class="agent-pipeline-grid">
        <div class="agent-card card-pm">
            <div class="agent-icon-box">📋</div>
            <div class="agent-role-title">Project Manager</div>
            <div class="agent-role-desc">Scope, Requirements & Mermaid Diagrams</div>
        </div>
        <div class="agent-card card-backend">
            <div class="agent-icon-box">⚙️</div>
            <div class="agent-role-title">Backend Architect</div>
            <div class="agent-role-desc">Database Models, REST APIs & Auth</div>
        </div>
        <div class="agent-card card-frontend">
            <div class="agent-icon-box">🎨</div>
            <div class="agent-role-title">Frontend Designer</div>
            <div class="agent-role-desc">UI Wireframes, Tokens & Components</div>
        </div>
        <div class="agent-card card-tester">
            <div class="agent-icon-box">🧪</div>
            <div class="agent-role-title">QA & Tester</div>
            <div class="agent-role-desc">Test Suites, Edge Cases & Security</div>
        </div>
        <div class="agent-card card-devops">
            <div class="agent-icon-box">🚀</div>
            <div class="agent-role-title">DevOps Engineer</div>
            <div class="agent-role-desc">Docker, CI/CD & Cloud Infrastructure</div>
        </div>
        <div class="agent-card card-docs">
            <div class="agent-icon-box">📄</div>
            <div class="agent-role-title">Tech Writer</div>
            <div class="agent-role-desc">Master Documentation Suite</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ==========================================
    # PRESET PROJECT TEMPLATES GRID
    # ==========================================
    st.markdown("##### 💡 Quick Start Preset Blueprints")
    pcol1, pcol2, pcol3 = st.columns(3)
    
    with pcol1:
        if st.button(PRESET_TEMPLATES["AI Code Reviewer"]["title"], use_container_width=True):
            st.session_state.user_idea_input = PRESET_TEMPLATES["AI Code Reviewer"]["prompt"]
            st.rerun()
            
    with pcol2:
        if st.button(PRESET_TEMPLATES["Fitness Tracker"]["title"], use_container_width=True):
            st.session_state.user_idea_input = PRESET_TEMPLATES["Fitness Tracker"]["prompt"]
            st.rerun()

    with pcol3:
        if st.button(PRESET_TEMPLATES["E-Commerce Platform"]["title"], use_container_width=True):
            st.session_state.user_idea_input = PRESET_TEMPLATES["E-Commerce Platform"]["prompt"]
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ==========================================
    # USER INPUT SECTION
    # ==========================================
    user_idea = st.text_area(
        "Describe your software vision & features in detail:",
        value=st.session_state.user_idea_input,
        height=140,
        placeholder="e.g. Build an AI-driven invoice management platform with OCR receipt scanning, automated expense categorization, multi-currency support, and PDF invoice generation..."
    )

    col_btn_start, col_btn_clear = st.columns([4, 1])
    with col_btn_start:
        start_pipeline = st.button("🚀 Launch AI Agent Team", type="primary", use_container_width=True)
    with col_btn_clear:
        if st.button("🧹 Clear All", use_container_width=True):
            st.session_state.agent_outputs = {}
            st.session_state.user_idea_input = ""
            st.session_state.pdf_bytes = None
            st.session_state.metrics = {"duration": 0, "tokens": 0, "model": model_choice}
            st.rerun()

    # ==========================================
    # PIPELINE EXECUTION ENGINE
    # ==========================================
    if start_pipeline:
        if not user_idea.strip():
            st.warning("⚠️ Please enter your software requirements before launching.")
            return

        api_key_to_use = active_key
        if not api_key_to_use:
            st.error("🔑 Groq API Key missing! Please set your key in `.env` or in the sidebar.")
            return

        groq_client = GroqClientWrapper(api_key=api_key_to_use, model=model_choice)
        
        st.session_state.is_executing = True
        st.session_state.agent_outputs = {}
        st.session_state.pdf_bytes = None

        progress_bar = st.progress(0)
        
        # Retro Terminal Stream Window
        terminal_placeholder = st.empty()
        start_timestamp = time.time()

        def update_terminal_log(step_num: int, agent_title: str, status_msg: str):
            elapsed = round(time.time() - start_timestamp, 1)
            terminal_html = f"""
            <div class="terminal-box">
                <div class="terminal-header">
                    <span class="term-dot term-red"></span>
                    <span class="term-dot term-yellow"></span>
                    <span class="term-dot term-green"></span>
                    <span style="color: #64748b; font-size: 0.8rem; margin-left: 10px;">live_agent_execution_console.log — {elapsed}s elapsed</span>
                </div>
                <div><span style="color: #10b981;">[SYSTEM]</span> Initializing Agent Execution Pipeline...</div>
                <div><span style="color: #38bdf8;">[EXECUTE]</span> Step {step_num}/6 — <strong style="color: #f1f5f9;">{agent_title}</strong></div>
                <div><span style="color: #f59e0b;">[STATUS]</span> {status_msg}</div>
            </div>
            """
            terminal_placeholder.markdown(terminal_html, unsafe_allow_html=True)

        try:
            # 1. Project Manager Agent
            update_terminal_log(1, "Project Manager Agent", "Analyzing requirements, generating scope & Mermaid architecture...")
            pm_agent = ProjectManagerAgent(groq_client)
            pm_output = pm_agent.execute(user_idea)
            st.session_state.agent_outputs["PM"] = pm_output
            progress_bar.progress(16)

            # 2. Backend Agent
            update_terminal_log(2, "Backend Agent", "Designing SQL schemas, REST API specs & authentication architecture...")
            backend_agent = BackendAgent(groq_client)
            backend_output = backend_agent.execute(pm_output, user_idea)
            st.session_state.agent_outputs["Backend"] = backend_output
            progress_bar.progress(33)

            # 3. Frontend Agent
            update_terminal_log(3, "Frontend Agent", "Building ASCII wireframes, design tokens & UI components...")
            frontend_agent = FrontendAgent(groq_client)
            frontend_output = frontend_agent.execute(pm_output, backend_output, user_idea)
            st.session_state.agent_outputs["Frontend"] = frontend_output
            progress_bar.progress(50)

            # 4. Tester Agent
            update_terminal_log(4, "Tester Agent", "Designing QA strategy, pytest automated suite & security checklist...")
            tester_agent = TesterAgent(groq_client)
            tester_output = tester_agent.execute(pm_output, backend_output, frontend_output)
            st.session_state.agent_outputs["Tester"] = tester_output
            progress_bar.progress(66)

            # 5. DevOps Agent
            update_terminal_log(5, "DevOps Agent", "Configuring Docker, docker-compose, CI/CD & cloud deployment...")
            devops_agent = DevOpsAgent(groq_client)
            devops_output = devops_agent.execute(backend_output, frontend_output, user_idea)
            st.session_state.agent_outputs["DevOps"] = devops_output
            progress_bar.progress(83)

            # 6. Documentation Agent
            update_terminal_log(6, "Documentation Agent", "Consolidating master project documentation & API guides...")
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

            # Master Consolidated Report
            full_report = f"""# Master Software Engineering Project Blueprint
*Generated by AI Multi-Agent Software Development Suite*

---

## 1. Project Management & Solution Architecture
{pm_output}

---

## 2. Backend Infrastructure & Data Models
{backend_output}

---

## 3. Frontend UI/UX & Component Architecture
{frontend_output}

---

## 4. Quality Assurance & Testing Suite
{tester_output}

---

## 5. DevOps, Infrastructure & CI/CD Pipeline
{devops_output}

---

## 6. Master Technical Documentation Suite
{doc_output}
"""
            st.session_state.agent_outputs["FullReport"] = full_report

            total_duration = round(time.time() - start_timestamp, 1)
            estimated_tokens = len(full_report.split()) * 4

            st.session_state.metrics = {
                "duration": total_duration,
                "tokens": estimated_tokens,
                "model": model_choice
            }

            # Save to SQLite Database
            proj_title = user_idea.split("\n")[0][:45] or "Software Project"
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

            # Compile PDF Document
            st.session_state.pdf_bytes = generate_pdf_report(proj_title, full_report)

            # Terminal Completion Banner
            terminal_placeholder.markdown(f"""
            <div class="terminal-box" style="border-color: #10b981;">
                <div class="terminal-header">
                    <span class="term-dot term-green"></span>
                    <span class="term-dot term-green"></span>
                    <span class="term-dot term-green"></span>
                    <span style="color: #34d399; font-size: 0.8rem; margin-left: 10px;">SUCCESS — Execution Completed in {total_duration}s</span>
                </div>
                <div style="color: #34d399; font-weight: 700;">🎉 All 6 AI Agents completed deliverables successfully! Project saved as #{proj_id}.</div>
            </div>
            """, unsafe_allow_html=True)

            st.toast(f"Project Blueprint #{proj_id} created!", icon="🚀")

        except Exception as e:
            terminal_placeholder.error(f"❌ Execution Error: {str(e)}")
            st.exception(e)
        finally:
            st.session_state.is_executing = False

    # ==========================================
    # DELIVERABLES & METRICS DISPLAY
    # ==========================================
    if st.session_state.agent_outputs:
        st.markdown("---")

        # Performance Metric Analytics Bar
        st.markdown("##### 📊 Execution Analytics & Metrics")
        mcol1, mcol2, mcol3, mcol4 = st.columns(4)
        
        dur = st.session_state.metrics.get("duration", 0)
        tok = st.session_state.metrics.get("tokens", 0)
        mdl = st.session_state.metrics.get("model", model_choice)

        with mcol1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{dur}s</div>
                <div class="metric-label">⏱️ Total Execution Time</div>
            </div>
            """, unsafe_allow_html=True)
            
        with mcol2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">~{tok:,}</div>
                <div class="metric-label">🧠 Tokens Processed</div>
            </div>
            """, unsafe_allow_html=True)

        with mcol3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">Llama 3.3</div>
                <div class="metric-label">⚡ {mdl}</div>
            </div>
            """, unsafe_allow_html=True)

        with mcol4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">$0.00</div>
                <div class="metric-label">💎 API Cost (Groq Free)</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Multi-Format Export Action Suite
        st.subheader("📦 Export Project Blueprint")
        exp_col1, exp_col2, exp_col3 = st.columns(3)

        with exp_col1:
            if st.session_state.pdf_bytes:
                st.download_button(
                    label="📥 Download PDF Document",
                    data=st.session_state.pdf_bytes,
                    file_name="AI_Software_Project_Blueprint.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        with exp_col2:
            if "FullReport" in st.session_state.agent_outputs:
                st.download_button(
                    label="📝 Download Markdown (README.md)",
                    data=st.session_state.agent_outputs["FullReport"],
                    file_name="README.md",
                    mime="text/markdown",
                    use_container_width=True
                )

        with exp_col3:
            if st.session_state.agent_outputs:
                json_data = json.dumps(st.session_state.agent_outputs, indent=2)
                st.download_button(
                    label="📦 Download JSON Blueprint",
                    data=json_data,
                    file_name="project_blueprint.json",
                    mime="application/json",
                    use_container_width=True
                )

        st.markdown("<br>", unsafe_allow_html=True)

        # Deliverables Tabs
        tab_pm, tab_be, tab_fe, tab_qa, tab_ops, tab_doc, tab_master = st.tabs([
            "📋 Project Manager",
            "⚙️ Backend Architect",
            "🎨 Frontend Designer",
            "🧪 QA & Tester",
            "🚀 DevOps Engineer",
            "📄 Technical Writer",
            "📊 Master Blueprint"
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
            st.markdown(st.session_state.agent_outputs.get("FullReport", "*No master report available*"))

if __name__ == "__main__":
    main()
