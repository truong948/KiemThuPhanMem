# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify, Response
import sqlite3, os, json

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False  # không escape Unicode

DB_FILE = "tasks.db"
ADMIN_TOKEN = "SECRET_ADMIN_TOKEN"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DB_FILE):
        conn = get_db_connection()
        conn.execute("""CREATE TABLE tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed BOOLEAN NOT NULL CHECK (completed IN (0,1)) DEFAULT 0
        )""")
        conn.commit()
        conn.close()

# Trang chủ: JSON có định dạng đẹp
@app.route('/', methods=['GET'])
def root():
    data = {
        "message": "API server đang chạy",
        "endpoints": {
            "GET /tasks": "Danh sách công việc",
            "POST /tasks": "Tạo công việc mới",
            "GET /tasks/<id>": "Xem công việc",
            "PUT /tasks/<id>": "Cập nhật công việc",
            "DELETE /tasks/<id>": "Xóa công việc",
            "POST /admin/clear_all": "Xóa tất cả (cần X-Admin-Token)"
        }
    }
    return Response(
        json.dumps(data, ensure_ascii=False, indent=4),
        mimetype="application/json; charset=utf-8"
    )

@app.route('/tasks', methods=['GET'])
def get_tasks():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM tasks ORDER BY id').fetchall()
    conn.close()
    data = [dict(r) for r in rows]
    for t in data:
        t['completed'] = bool(t['completed'])
    return jsonify(data), 200

@app.route('/tasks', methods=['POST'])
def add_task():
    if not request.is_json:
        return jsonify({'error': 'Thiếu JSON body'}), 400
    title = (request.get_json() or {}).get('title', '').strip()
    if not title:
        return jsonify({'error': 'Thiếu tiêu đề'}), 400

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO tasks(title,completed) VALUES (?,?)', (title, 0))
    tid = cur.lastrowid
    conn.commit()
    row = cur.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone()
    conn.close()

    obj = dict(row); obj['completed'] = bool(obj['completed'])
    return jsonify(obj), 201

@app.route('/tasks/<int:tid>', methods=['GET'])
def get_task(tid):
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'Không tìm thấy'}), 404
    obj = dict(row); obj['completed'] = bool(obj['completed'])
    return jsonify(obj), 200

@app.route('/tasks/<int:tid>', methods=['PUT'])
def update_task(tid):
    if not request.is_json:
        return jsonify({'error': 'Thiếu JSON body'}), 400
    data = request.get_json() or {}

    conn = get_db_connection()
    cur = conn.cursor()
    row = cur.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'Không tìm thấy'}), 404

    new_title = row['title'] if 'title' not in data else str(data['title']).strip()
    new_completed = row['completed'] if 'completed' not in data else (1 if bool(data['completed']) else 0)

    cur.execute('UPDATE tasks SET title=?, completed=? WHERE id=?',
                (new_title, new_completed, tid))
    conn.commit()
    row = cur.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone()
    conn.close()

    obj = dict(row); obj['completed'] = bool(obj['completed'])
    return jsonify(obj), 200

@app.route('/tasks/<int:tid>', methods=['DELETE'])
def delete_task(tid):
    conn = get_db_connection()
    cur = conn.cursor()
    row = cur.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'Không tìm thấy'}), 404
    cur.execute('DELETE FROM tasks WHERE id=?', (tid,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Đã xóa'}), 200

@app.route('/admin/clear_all', methods=['POST'])
def clear_all():
    if request.headers.get('X-Admin-Token') != ADMIN_TOKEN:
        return jsonify({'error': 'Không có quyền'}), 401
    conn = get_db_connection()
    conn.execute('DELETE FROM tasks')
    conn.commit()
    conn.close()
    return jsonify({'message': 'Đã xóa tất cả công việc'}), 200

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
