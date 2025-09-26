# Tập tin: text_validator.py 
# Module này giả định là một dịch vụ bên ngoài, có thể phức tạp và chậm. 
# Chúng ta không muốn gọi trực tiếp vào nó khi kiểm thử đơn vị.
import time

FORBIDDEN_WORDS = ["cấm", "xấu", "vi phạm"]

def contains_forbidden_words(text: str) -> bool:
    """
    Kiểm tra xem một đoạn văn bản có chứa từ cấm hay không.
    Giả lập một sự chậm trễ để mô phỏng việc gọi API bên ngoài.
    """
    print("\n--- Đang gọi dịch vụ kiểm tra từ ngữ bên ngoài... ---")
    time.sleep(1)  # Giả lập độ trễ
    text_lower = text.lower()
    for word in FORBIDDEN_WORDS:
        if word in text_lower:
            print("--- Phát hiện từ cấm! ---")
            return True
    print("--- Nội dung hợp lệ. ---")
    return False
