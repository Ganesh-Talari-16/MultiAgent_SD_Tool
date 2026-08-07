import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "projects.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize SQLite database schema."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        user_idea TEXT NOT NULL,
        created_at TEXT NOT NULL,
        pm_output TEXT,
        backend_output TEXT,
        frontend_output TEXT,
        tester_output TEXT,
        devops_output TEXT,
        doc_output TEXT,
        full_report TEXT
    );
    """)
    
    conn.commit()
    conn.close()

def save_project(
    title: str,
    user_idea: str,
    pm_output: str,
    backend_output: str,
    frontend_output: str,
    tester_output: str,
    devops_output: str,
    doc_output: str,
    full_report: str
) -> int:
    """Save a generated project to SQLite database."""
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
    INSERT INTO projects (
        title, user_idea, created_at, pm_output, backend_output, 
        frontend_output, tester_output, devops_output, doc_output, full_report
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        title, user_idea, created_at, pm_output, backend_output,
        frontend_output, tester_output, devops_output, doc_output, full_report
    ))
    
    project_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return project_id

def get_all_projects() -> List[Dict]:
    """Retrieve list of all saved projects."""
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, title, user_idea, created_at FROM projects ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_project_by_id(project_id: int) -> Optional[Dict]:
    """Retrieve complete project by ID."""
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None

def delete_project(project_id: int) -> bool:
    """Delete a project by ID."""
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted
