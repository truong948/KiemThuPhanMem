# -*- coding: utf-8 -*-
"""
Tạo sẵn dữ liệu để kiểm thử hồi phục.
Chạy file này khi server đang chạy:  python prepare_recovery_data.py
Sau đó dừng server đột ngột và khởi động lại để kiểm tra dữ liệu còn trong DB.
"""
import requests

BASE_URL = "http://127.0.0.1:5000"

def create(title):
    r = requests.post(f"{BASE_URL}/tasks", json={"title": title})
    print("POST", title, "->", r.status_code, r.text)

if __name__ == "__main__":
    for i in range(1, 4):
        create(f"recovery-{i}")
    print("Đã tạo 3 task recovery-*")
