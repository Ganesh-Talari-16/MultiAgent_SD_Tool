# 🤖 AI Tech Team - Multi-Agent AI Software Development Team

An enterprise-grade **Multi-Agent AI Software Development Team** application powered by **Python**, **Streamlit**, **Groq API (Llama 3.3 70B)**, and **SQLite**.

The system simulates an autonomous software agency where 6 specialized AI agents collaborate sequentially to transform a high-level user software idea into a complete, deployment-ready project blueprint, complete with architecture diagrams, database schemas, REST APIs, UI wireframes, test cases, Docker setup, CI/CD pipelines, and master documentation.

---

## 🌟 Workflow Architecture

```
                       User Requirement / Project Idea
                                      │
                                      ▼
                          Project Manager Agent
                                      │
         ┌──────────────────┬─────────┴────────┬──────────────────┐
         ▼                  ▼                  ▼                  ▼
   Backend Agent     Frontend Agent      Tester Agent       DevOps Agent
         │                  │                  │                  │
         └──────────────────┴─────────┬────────┴──────────────────┘
                                      │
                                      ▼
                            Documentation Agent
                                      │
                                      ▼
                        Final Master Project Report 
                          (PDF & Markdown Export)
```

---

## 🤖 Specialized AI Agents & Deliverables

1. **📋 Project Manager Agent**
   - Requirements analysis & scope definition
   - Functional (FR) & Non-Functional (NFR) requirements
   - Mermaid.js System Architecture Diagram
   - Feature breakdown & development roadmap

2. **⚙️ Backend Agent**
   - Database schema & ORM models (SQL / Pydantic)
   - RESTful API specification table & payloads
   - Production backend folder structure
   - Authentication (JWT / OAuth2) & security strategy
   - Executable Python sample backend code

3. **🎨 Frontend Agent**
   - Textual & ASCII UI Wireframes
   - Design tokens (colors, typography, breakpoints)
   - Component hierarchy & state management strategy
   - Step-by-step navigation flow
   - Runnable frontend code (Streamlit / React)

4. **🧪 Tester Agent**
   - QA strategy & test environment specs
   - Unit, integration, functional, and edge test matrix
   - Security & vulnerability checklist (OWASP Top 10)
   - Automated test suite code (pytest)

5. **🚀 DevOps Agent**
   - Optimized `Dockerfile` & `docker-compose.yml`
   - CI/CD pipeline configuration (`.github/workflows/deploy.yml`)
   - Cloud deployment blueprint (AWS, GCP, Render, Docker Host)
   - Monitoring & logging infrastructure setup

6. **📄 Documentation Agent**
   - Consolidated Master `README.md`
   - Local setup & installation quickstart
   - User & Administrator operational guide
   - API reference summary

---

## 📁 Project Structure

```
AI-Tech-Team/
│
├── agents/
│   ├── __init__.py
│   ├── base_agent.py          # Abstract base agent class
│   ├── project_manager.py     # PM Agent
│   ├── backend_agent.py       # Backend Agent
│   ├── frontend_agent.py      # Frontend Agent
│   ├── tester_agent.py        # Tester Agent
│   ├── devops_agent.py        # DevOps Agent
│   └── documentation_agent.py # Documentation Agent
│
├── utils/
│   ├── __init__.py
│   ├── groq_client.py         # Groq API Wrapper (Llama 3.3 70B)
│   ├── prompts.py             # Structured Agent Prompt Templates
│   ├── db.py                  # SQLite database manager for history
│   └── pdf_generator.py       # ReportLab PDF Report compiler
│
├── app.py                     # Streamlit Main Dashboard UI
├── requirements.txt           # Python dependencies
├── .env.example               # Environment template
├── .env                       # Local secrets (API keys)
└── README.md                  # Project documentation
```

---

## ⚡ Quickstart Guide

### Prerequisites
- Python 3.9 or higher
- A free **Groq API Key** from [console.groq.com](https://console.groq.com)

### 1. Clone & Navigate
```bash
git clone https://github.com/your-username/AI-Tech-Team.git
cd AI-Tech-Team
```

### 2. Set Up Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and set your Groq API key:
```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```
*Note: You can also enter or override your Groq API key directly inside the Streamlit UI sidebar.*

### 5. Launch Application
```bash
streamlit run app.py
```

The application will open automatically in your browser at `http://localhost:8501`.

---

## 🛠️ Features

- 🎨 **Glassmorphism Dark UI**: Modern slate dark-themed interface built with custom CSS.
- ⚡ **Superfast Inference**: Powered by Groq LPUs running Llama 3.3 70B versatile model.
- 🔄 **Sequential Multi-Agent Execution**: Step-by-step progress tracking with real-time status indicators.
- 📥 **Instant PDF Export**: Beautifully formatted PDF downloads generated with ReportLab.
- 📜 **SQLite History Persistence**: Auto-saves every generated software project for easy reloading and management.
- 💡 **Preset Project Templates**: Instant access to predefined SaaS, Fitness, and E-Commerce ideas for quick testing.

---

## 📄 License
MIT License - feel free to use and expand for personal or enterprise projects!
