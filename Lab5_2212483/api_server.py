
# api_server.py
# Simple To-Do API with Flask + SQLite for System Testing Lab
# Run: python api_server.py    (server: http://127.0.0.1:5000)

from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DB_FILE = "tasks.db"
SECRET_ADMIN_TOKEN = "SECRET_ADMIN_TOKEN"


# --------------------------- DB helpers ---------------------------
def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create DB + table if not exists. Safe to call multiple times."""
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed BOOLEAN NOT NULL CHECK (completed IN (0, 1)) DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()


# Initialize DB once when module is imported
init_db()


# ----------------------------- Routes -----------------------------
@app.route("/tasks", methods=["GET"])
def list_tasks():
    conn = get_db_connection()
    rows = conn.execute("SELECT id, title, completed FROM tasks ORDER BY id").fetchall()
    conn.close()
    tasks = [dict(r) for r in rows]
    # Normalize SQLite booleans to Python bools
    for t in tasks:
        t["completed"] = bool(t["completed"])
    return jsonify(tasks), 200


@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    conn = get_db_connection()
    row = conn.execute("SELECT id, title, completed FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "Not found"}), 404
    task = dict(row)
    task["completed"] = bool(task["completed"])
    return jsonify(task), 200


@app.route("/tasks", methods=["POST"])
def add_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "Missing title"}), 400

    conn = get_db_connection()
    cur = conn.execute("INSERT INTO tasks (title, completed) VALUES (?, 0)", (title,))
    new_id = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT id, title, completed FROM tasks WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    task = dict(row)
    task["completed"] = bool(task["completed"])
    return jsonify(task), 201


@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    # Allow partial update of "title" and/or "completed"
    fields = []
    values = []

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return jsonify({"error": "Invalid title"}), 400
        fields.append("title = ?")
        values.append(data["title"].strip())

    if "completed" in data:
        if isinstance(data["completed"], bool):
            comp = 1 if data["completed"] else 0
        elif data["completed"] in (0, 1):
            comp = int(data["completed"])
        else:
            return jsonify({"error": "Invalid completed (bool)"}), 400
        fields.append("completed = ?")
        values.append(comp)

    if not fields:
        return jsonify({"error": "No fields to update"}), 400

    conn = get_db_connection()
    cur = conn.execute(f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?", (*values, task_id))
    if cur.rowcount == 0:
        conn.close()
        return jsonify({"error": "Not found"}), 404
    conn.commit()
    row = conn.execute("SELECT id, title, completed FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    task = dict(row)
    task["completed"] = bool(task["completed"])
    return jsonify(task), 200


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db_connection()
    cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"message": "Deleted"}), 200


@app.route("/admin/clear_all", methods=["POST"])
def clear_all():
    token = request.headers.get("X-Admin-Token", None)
    if token != SECRET_ADMIN_TOKEN:
        return jsonify({"error": "Unauthorized"}), 401

    conn = get_db_connection()
    conn.execute("DELETE FROM tasks")
    conn.commit()
    # Vacuum is optional, keeps file small after deletions
    try:
        conn.execute("VACUUM")
        conn.commit()
    except Exception:
        pass
    conn.close()
    return jsonify({"message": "All tasks cleared successfully"}), 200


if __name__ == "__main__":
    # For lab simplicity; run with default dev server
    print(">>> Starting API server at http://127.0.0.1:5000")
    print(">>> Admin token header: X-Admin-Token: SECRET_ADMIN_TOKEN")
    app.run(debug=True)
