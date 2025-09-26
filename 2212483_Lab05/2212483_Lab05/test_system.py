# -*- coding: utf-8 -*-
"""
Bộ kiểm thử tự động cho Lab05.
Chạy server trước ở 1 terminal:  python api_server.py
Sau đó chạy test:                python -m unittest test_system.py -v
"""
import unittest
import requests
import threading
import os

BASE_URL = "http://127.0.0.1:5000"
ADMIN_TOKEN = "SECRET_ADMIN_TOKEN"

def create_task(title):
    return requests.post(f"{BASE_URL}/tasks", json={"title": title})

def list_tasks():
    return requests.get(f"{BASE_URL}/tasks")

def get_task(task_id):
    return requests.get(f"{BASE_URL}/tasks/{task_id}")

def update_task(task_id, **kwargs):
    return requests.put(f"{BASE_URL}/tasks/{task_id}", json=kwargs)

def delete_task(task_id):
    return requests.delete(f"{BASE_URL}/tasks/{task_id}")

def clear_all():
    return requests.post(f"{BASE_URL}/admin/clear_all",
                         headers={"X-Admin-Token": ADMIN_TOKEN})

class TestSystem(unittest.TestCase):
    def setUp(self):
        # Không dọn DB khi chạy test hồi phục
        if os.environ.get("RUN_RECOVERY") == "1":
            return
        try:
            clear_all()
        except Exception:
            pass

    # IV. Functional
    def test_full_user_workflow(self):
        r = create_task("Học bài Kiểm thử")
        self.assertEqual(r.status_code, 201)
        tid = r.json()["id"]

        r = list_tasks(); self.assertEqual(r.status_code, 200)
        self.assertIn("Học bài Kiểm thử", [t["title"] for t in r.json()])

        r = update_task(tid, title="Đã học kiểm thử", completed=True)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["completed"])

        r = delete_task(tid); self.assertEqual(r.status_code, 200)

        r = list_tasks(); self.assertEqual(len(r.json()), 0)

    # V. Load
    def test_load_handling(self):
        n = 50; results = []
        def worker():
            try: results.append(list_tasks().status_code)
            except requests.exceptions.RequestException as e: results.append(str(e))
        threads = [threading.Thread(target=worker) for _ in range(n)]
        [t.start() for t in threads]; [t.join() for t in threads]
        self.assertEqual(len(results), n)
        for code in results: self.assertEqual(code, 200)

    # VI. Security
    def test_security_admin_endpoint(self):
        create_task("A"); create_task("B")
        self.assertEqual(requests.post(f"{BASE_URL}/admin/clear_all").status_code, 401)
        self.assertEqual(requests.post(f"{BASE_URL}/admin/clear_all",
                         headers={"X-Admin-Token": "wrong"}).status_code, 401)
        self.assertEqual(clear_all().status_code, 200)
        self.assertEqual(len(list_tasks().json()), 0)

    # III. Recovery (chỉ chạy khi đặt RUN_RECOVERY=1)
    def test_recovery_persistence_check(self):
        if os.environ.get("RUN_RECOVERY") != "1":
            self.skipTest("Bỏ qua: chỉ chạy khi đặt RUN_RECOVERY=1")
        r = list_tasks(); self.assertEqual(r.status_code, 200)
        titles = {t["title"] for t in r.json() if isinstance(t.get("title"), str)}
        expected = {"recovery-1", "recovery-2", "recovery-3"}
        self.assertTrue(expected.issubset(titles), f"Thiếu task: {expected - titles}")

if __name__ == "__main__":
    unittest.main(verbosity=2)
