import os
import sqlite3
from fastapi import FastAPI

# Locate the database in the same folder as this Python file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "acc.db")

# Create the FastAPI application
app = FastAPI(title="ACC Reality Check API")


# Function for running SQL queries against the database
def query(sql, params=()):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


# Basic homepage to confirm the API is running
@app.get("/")
def home():
    return {"message": "ACC Reality Check API is running"}

@app.get("/teams")
def get_teams():
    return query("""
        SELECT team_id, espn_name, torvik_name, is_acc
        FROM teams
        WHERE is_acc = 1
        ORDER BY espn_name
    """)

@app.get("/ratings")
def get_ratings():
    return query("""
        SELECT team, snapshot_date, conf, record,
               adjoe, adjde, barthag, adjt, sos
        FROM ratings
        WHERE snapshot_date = (
            SELECT MAX(snapshot_date)
            FROM ratings
        )
        ORDER BY barthag DESC
    """)

@app.get("/database-check")
def database_check():
    tables = query(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )

    database_structure = {}

    for table in tables:
        table_name = table["name"]
        columns = query(f"PRAGMA table_info('{table_name}')")
        database_structure[table_name] = [
            column["name"] for column in columns
        ]

    return database_structure
