import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "./bengkel.db")

def get_conn():
    """Get database connection with row factory for dict-like access"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with schema"""
    with open("schema.sql", "r", encoding="utf-8") as f:
        schema = f.read()
    
    with get_conn() as conn:
        conn.executescript(schema)
        conn.commit()
