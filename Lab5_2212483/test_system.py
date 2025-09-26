
# test_system.py
# Unittests for Functional, Load, and Security testing
# Usage:
#   1) Open a terminal and start the server:    python api_server.py
#   2) In another terminal, run tests:          python -m unittest -v test_system.py

import os
import time
import unittest
import requests

BASE_URL = "http://127.0.0.1:5000"
DB_FILE = "tasks.db"


class TestSystem(unittest.TestCase):
    def setUp(self):
        # Start each test from a clean DB state when possible.
        # If the server already has the file open, this simply clears via admin API.
        if os.path.exists(DB_FILE):
            try:
                # Try to use the secure admin endpoint to clear all data (preferred)
                r = requests.post(f"{BASE_URL}/admin/clear_all", headers={"X-Admin-Token": "SECRET_ADMIN_TOKEN"})
                # If server isn't up yet, ignore errors here; tests that need the server will fail fast.
            except Exception:
                pass

    # ---------------- Functional: main user workflow ----------------
    def test_full_user_workflow(self):
        # 1) Create a new task
        payload = {"title": "Học bài Kiểm thử"}
        r = requests.post(f"{BASE_URL}/tasks", json=payload)
        self.assertEqual(r.status_code, 201)
        task = r.json()
        self.assertIn("id", task)
        new_id = task["id"]
        self.assertEqual(task["title"], payload["title"])
        self.assertFalse(task["completed"])

        # 2) List tasks and verify the task appears
        r = requests.get(f"{BASE_URL}/tasks")
        self.assertEqual(r.status_code, 200)
        items = r.json()
        self.assertTrue(any(t["id"] == new_id for t in items))

        # 3) Update the task's title + mark completed
        r = requests.put(f"{BASE_URL}/tasks/{new_id}", json={"title": "Đã học xong", "completed": True})
        self.assertEqual(r.status_code, 200)
        updated = r.json()
        self.assertEqual(updated["title"], "Đã học xong")
        self.assertTrue(updated["completed"])

        # 4) Get single task
        r = requests.get(f"{BASE_URL}/tasks/{new_id}")
        self.assertEqual(r.status_code, 200)
        one = r.json()
        self.assertEqual(one["id"], new_id)
        self.assertTrue(one["completed"])

        # 5) Delete the task
        r = requests.delete(f"{BASE_URL}/tasks/{new_id}")
        self.assertEqual(r.status_code, 200)

        # 6) Ensure list is empty again
        r = requests.get(f"{BASE_URL}/tasks")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(any(t["id"] == new_id for t in r.json()))

    # ---------------- Load: handle many parallel GETs ----------------
    def test_load_handling(self):
        import threading
        thread_count = 50
        results = []

        def worker():
            try:
                resp = requests.get(f"{BASE_URL}/tasks")
                results.append(resp.status_code)
            except requests.exceptions.RequestException as e:
                results.append(str(e))

        threads = [threading.Thread(target=worker) for _ in range(thread_count)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All should succeed with HTTP 200
        self.assertEqual(len(results), thread_count, "Missing results from some threads")
        for status in results:
            self.assertEqual(status, 200, f"Concurrent request failed with: {status}")

    # ---------------- Security: admin endpoint ----------------
    def test_security_admin_endpoint(self):
        # 1) No token
        r = requests.post(f"{BASE_URL}/admin/clear_all")
        self.assertEqual(r.status_code, 401)

        # 2) Wrong token
        r = requests.post(f"{BASE_URL}/admin/clear_all", headers={"X-Admin-Token": "wrong.token"})
        self.assertEqual(r.status_code, 401)

        # 3) Correct token
        r = requests.post(f"{BASE_URL}/admin/clear_all", headers={"X-Admin-Token": "SECRET_ADMIN_TOKEN"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("message", r.json())


if __name__ == "__main__":
    unittest.main(verbosity=2)
