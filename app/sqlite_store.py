import os
import sqlite3
from datetime import datetime
DB_PATH = os.getenv("DB_PATH", "./medprompt.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT,
        query TEXT,
        patient_json TEXT,
        report_json TEXT
    )
    """)
    conn.commit()
    conn.close()

def save_case(query, patient_json, report_json):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO cases (created_at, query, patient_json, report_json) VALUES (?, ?, ?, ?)",
              (datetime.utcnow().isoformat(), query, patient_json, report_json))
    conn.commit()
    conn.close()
