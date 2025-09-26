
# recovery_test.py
# Semi-automatic Recovery Testing script.
# It guides you through killing and restarting the server to verify data persistence.
#
# Steps:
#   1) Start the server in one terminal:  python api_server.py
#   2) Run this script in another:        python recovery_test.py
#   3) When prompted, kill the server with Ctrl+C, then start it again and press Enter here.

import time
import requests

BASE_URL = "http://127.0.0.1:5000"

def must_ok(r, code=200):
    if r.status_code != code:
        raise SystemExit(f"HTTP {r.status_code}: {r.text}")

# Clear any old data
try:
    r = requests.post(f"{BASE_URL}/admin/clear_all", headers={"X-Admin-Token": "SECRET_ADMIN_TOKEN"})
    must_ok(r, 200)
except Exception as e:
    print("Server not reachable. Please start api_server.py first.")
    raise

# Create 3 tasks
for i in range(1, 4):
    r = requests.post(f"{BASE_URL}/tasks", json={"title": f"Task {i}"})
    must_ok(r, 201)

print("Created 3 tasks. Now KILL the server (Ctrl+C) and restart it.")
input("After restarting the server, press Enter to continue...")

# Verify the 3 tasks persist
r = requests.get(f"{BASE_URL}/tasks")
must_ok(r, 200)
data = r.json()
assert len(data) >= 3, f"Expected >= 3 tasks after restart, got {len(data)}"
print("✅ Recovery OK: tasks are still present after restart.")
