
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
