"""
Module: text_validator.py
Mô phỏng dịch vụ bên ngoài dùng để kiểm tra từ ngữ bị cấm.
Trong kiểm thử đơn vị, module này nên được mock/patch.
"""
import time

FORBIDDEN_WORDS = ["cấm", "xấu", "vi phạm"]

def contains_forbidden_words(text: str) -> bool:
    """Kiểm tra xem một đoạn văn bản có chứa từ cấm hay không.
    Có độ trễ giả lập để mô phỏng việc gọi API bên ngoài.
    """
    print("\n--- Đang gọi dịch vụ kiểm tra từ ngữ bên ngoài... ---")
    time.sleep(1)
    text_lower = text.lower()
    for word in FORBIDDEN_WORDS:
        if word in text_lower:
            print("--- Phát hiện từ cấm! ---")
            return True
    print("--- Nội dung hợp lệ. ---")
    return False