
from typing import Dict, Any

LOGIN_MAX_ATTEMPTS = 5

def process_user_data(data: Dict[str, Any], user_role: str, is_active: bool):
    role = user_role.upper()
    if role == "ADMIN":
        return _process_admin(data, is_active)
    if role == "EDITOR":
        return _process_editor(is_active)
    return _process_guest(data)

def _process_admin(data: Dict[str, Any], is_active: bool):
    if not is_active:
        return {"status": "Inactive admin, no action"}
    if "permissions" in data and "full_access" in data.get("permissions", []):
        return {"status": "Processed", "access": "full"}
    return {"status": "Processed"}

def _process_editor(is_active: bool):
    return {"status": "Processed editor data"} if is_active else {"status": "Inactive editor"}

def _process_guest(data: Dict[str, Any]):
    attempts = int(data.get("login_attempts", 0))
    if attempts < LOGIN_MAX_ATTEMPTS:
        return {"status": "Guest access allowed"}
    return {"status": "Guest locked out"}

if __name__ == "__main__":
    demo = {"permissions": ["full_access"], "login_attempts": 2}
    print("ADMIN:", process_user_data(demo, "ADMIN", True))
    print("GUEST:", process_user_data({"login_attempts": 7}, "guest", False))
