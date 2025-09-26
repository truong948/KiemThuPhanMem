# Tập tin: test_forum_service.py
import unittest
from unittest.mock import patch
from forum_service import create_new_post

class TestForumService(unittest.TestCase):
    # ==== CÁC TEST CƠ BẢN ====
    def test_create_post_successfully(self):
        title = "Đây là một tiêu đề hợp lệ 123"
        content = "Nội dung này có độ dài đủ lớn (trên 20 ký tự) để vượt qua kiểm tra."
        result = create_new_post(1, title, content)
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['title'], title)
        self.assertIn('post_id', result)
        self.assertIsInstance(result['post_id'], int)
        self.assertGreaterEqual(result['post_id'], 100)
        self.assertLessEqual(result['post_id'], 999)

    def test_invalid_user_id_zero(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(0, "Tiêu đề hợp lệ 123", "Nội dung hợp lệ dài trên 20 ký tự!!!")
        self.assertIn("User ID không hợp lệ", str(ctx.exception))

    def test_invalid_user_id_negative(self):
        with self.assertRaises(ValueError):
            create_new_post(-5, "Tiêu đề hợp lệ 123", "Nội dung hợp lệ dài trên 20 ký tự!!!")

    def test_invalid_user_id_not_int(self):
        with self.assertRaises(ValueError):
            create_new_post("1", "Tiêu đề hợp lệ 123", "Nội dung hợp lệ dài trên 20 ký tự!!!")

    def test_title_empty(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, "", "Nội dung hợp lệ dài trên 20 ký tự!!!")
        self.assertIn("Tiêu đề phải có từ 10 đến 100 ký tự", str(ctx.exception))

    def test_title_too_short(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, "Ngắn", "Nội dung hợp lệ dài trên 20 ký tự!!!")
        self.assertIn("Tiêu đề phải có từ 10 đến 100 ký tự", str(ctx.exception))

    def test_title_too_long(self):
        long_title = "A" * 101
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, long_title, "Nội dung hợp lệ dài trên 20 ký tự!!!")
        self.assertIn("Tiêu đề phải có từ 10 đến 100 ký tự", str(ctx.exception))

    def test_content_too_short(self):
        # < 20 ký tự
        with self.assertRaises(ValueError):
            create_new_post(1, "Tiêu đề hợp lệ 123", "Nội dung ngắn")

    def test_content_exact_20_should_be_allowed_per_spec_but_currently_fails(self):
        # Theo đặc tả: content >= 20 là hợp lệ
        # Nhưng code hiện tại yêu cầu > 20 -> sẽ raise lỗi (test thể hiện bug)
        content = "X" * 20
        with self.assertRaises(ValueError):
            create_new_post(1, "Tiêu đề hợp lệ 123", content)

    # ==== CÁC TEST VỚI MOCK (STUB) ====
    @patch('forum_service.contains_forbidden_words', return_value=True)
    def test_forbidden_word_in_title_raises(self, mock_func):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, "Tiêu đề có từ cấm", "Nội dung bình thường dài đủ yêu cầu!!!")
        self.assertIn("Tiêu đề chứa từ ngữ bị cấm", str(ctx.exception))
        mock_func.assert_called_once()

    @patch('forum_service.contains_forbidden_words', side_effect=[False, True])
    def test_forbidden_word_in_content_raises(self, mock_func):
        # side_effect: lần 1 check title -> False, lần 2 check content -> True
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, "Tiêu đề hợp lệ 123", "Nội dung có từ cấm nè")
        self.assertIn("Nội dung chứa từ ngữ bị cấm", str(ctx.exception))
        self.assertEqual(mock_func.call_count, 2)

    @patch('forum_service.contains_forbidden_words', return_value=False)
    def test_no_forbidden_words_allows_success(self, mock_func):
        title = "Tiêu đề hợp lệ để đăng bài"
        content = "Nội dung hợp lệ này dài hơn 20 ký tự để vượt qua kiểm tra."
        result = create_new_post(2, title, content)
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['title'], title)
        self.assertIn('post_id', result)
        self.assertEqual(mock_func.call_count, 2)  # kiểm tra được gọi cho cả title và content

if __name__ == '__main__':
    unittest.main()
