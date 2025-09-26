import sqlite3
from typing import Optional, Dict

class AccountManager:
    def __init__(self, db_path: str):
        self._db_path = db_path

    def _conn(self):
        return sqlite3.connect(self._db_path)

    def validate_password(self, username: str, password: str) -> bool:
        if len(password) < 8:
            return False
        with self._conn() as conn:
            cur = conn.execute(
                "SELECT 1 FROM users WHERE username = ? AND password = ?",
                (username, password),
            )
            return cur.fetchone() is not None

    def get_user_profile(self, user_id: int) -> Optional[Dict]:
        with self._conn() as conn:
            cur = conn.execute("SELECT name, email, last_login FROM users WHERE id = ?", (user_id,))
            row = cur.fetchone()
            if not row:
                return None
            name, email, last_login = row
            profile = {"name": name, "email": email, "last_login": last_login}
            return profile

def _seed_demo_db(db_path: str):
    with sqlite3.connect(db_path) as conn:
        c = conn.cursor()
        c.execute("DROP TABLE IF EXISTS users")
        c.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, name TEXT, email TEXT, last_login TEXT)")
        c.execute("INSERT INTO users(username, password, name, email, last_login) VALUES (?,?,?,?,?)",
                  ("alice", "p@ssw0rd", "Alice", "alice@example.com", "2025-09-12 10:00"))
        conn.commit()

if __name__ == "__main__":
    db = "demo_users.db"
    _seed_demo_db(db)
    am = AccountManager(db)
    print("validate_password:", am.validate_password("alice", "p@ssw0rd"))
    print("profile:", am.get_user_profile(1))
