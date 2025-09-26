
import random
from text_validator import contains_forbidden_words

def create_new_post(user_id: int, title: str, content: str) -> dict:
    """Tạo một bài viết mới sau khi xác thực các quy tắc nghiệp vụ."""
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("User ID không hợp lệ.")

    if not title or len(title) < 10 or len(title) > 100:
        raise ValueError("Tiêu đề phải có từ 10 đến 100 ký tự.")

    if not content or len(content) <= 20:
        raise ValueError("Nội dung phải có hơn 20 ký tự.")

    if contains_forbidden_words(title):
        raise ValueError("Tiêu đề chứa từ ngữ bị cấm.")

    if contains_forbidden_words(content):
        raise ValueError("Nội dung chứa từ ngữ bị cấm.")

    post_id = random.randint(100, 999)
    return {
        'status': 'success',
        'post_id': post_id,
        'title': title
    }