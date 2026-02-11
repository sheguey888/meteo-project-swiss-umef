from flask import Flask, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

DATABASE_URL = "postgresql://gent402_user:KLSKnJfpEmAok8wLWQGSLFL01WUnssUh@dpg-d5og4eu3jp1c73frecrg-a.frankfurt-postgres.render.com/gent402"

def get_conn():
    return psycopg2.connect(DATABASE_URL, sslmode="require")



def init_db():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL
                );
            """)
            conn.commit()
    finally:
        conn.close()

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.get("/items")
def list_items():
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, name FROM items ORDER BY id;")
            return jsonify(cur.fetchall())
    finally:
        conn.close()

@app.post("/items")
def add_item():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400

    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "INSERT INTO items (name) VALUES (%s) RETURNING id, name;",
                (name,)
            )
            row = cur.fetchone()
            conn.commit()
            return jsonify(row), 201
    finally:
        conn.close()

init_db()