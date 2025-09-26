import unittest
from unittest.mock import patch
from forum_service import create_new_post

VALID_TITLE_10 = """Tiêu đề 10k"""  # 10+ chars in Vietnamese
if len(VALID_TITLE_10) < 10:
    VALID_TITLE_10 = "Tieu de hop le"

VALID_TITLE_100 = "T" * 100
TITLE_TOO_LONG_101 = "T" * 101

VALID_CONTENT_20 = "C" * 20
CONTENT_TOO_SHORT_19 = "C" * 19

class TestForumService(unittest.TestCase):

    @patch('forum_service.contains_forbidden_words', return_value=False)
    def test_create_post_successfully(self, mock_forbid):
        title = "Đây là một tiêu đề hoàn toàn hợp lệ"
        content = "Đây là nội dung bài viết đủ dài (>=20) và không có vấn đề."
        result = create_new_post(1, title, content)
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['title'], title)
        self.assertIn('post_id', result)
        self.assertEqual(mock_forbid.call_count, 2)

    def test_invalid_user_id_zero(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(0, VALID_TITLE_10, "Nội dung đủ dài cho test...")
        self.assertIn("User ID không hợp lệ", str(ctx.exception))

    def test_invalid_user_id_negative(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(-5, VALID_TITLE_10, "Nội dung đủ dài cho test...")
        self.assertIn("User ID không hợp lệ", str(ctx.exception))

    def test_invalid_user_id_not_int(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post("1", VALID_TITLE_10, "Nội dung đủ dài cho test...")
        self.assertIn("User ID không hợp lệ", str(ctx.exception))

    def test_title_empty(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, "", "Nội dung đủ dài cho test...")
        self.assertIn("Tiêu đề phải có từ 10 đến 100 ký tự", str(ctx.exception))

    def test_title_too_short(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, "Ngắn", "Nội dung đủ dài cho test...")
        self.assertIn("Tiêu đề phải có từ 10 đến 100 ký tự", str(ctx.exception))

    def test_title_boundary_10_ok(self):
        @patch('forum_service.contains_forbidden_words', return_value=False)
        def run(_mock):
            res = create_new_post(1, VALID_TITLE_10, "Nội dung đủ dài cho test........")
            self.assertEqual(res['status'], 'success')
        run()

    def test_title_too_long(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, TITLE_TOO_LONG_101, "Nội dung đủ dài cho test........")
        self.assertIn("Tiêu đề phải có từ 10 đến 100 ký tự", str(ctx.exception))

    def test_title_boundary_100_ok(self):
        @patch('forum_service.contains_forbidden_words', return_value=False)
        def run(_mock):
            res = create_new_post(1, VALID_TITLE_100, "Nội dung đủ dài cho test........")
            self.assertEqual(res['status'], 'success')
        run()

    def test_content_too_short_19(self):
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, VALID_TITLE_10, CONTENT_TOO_SHORT_19)
        self.assertIn("Nội dung phải có", str(ctx.exception))

    @patch('forum_service.contains_forbidden_words', return_value=False)
    def test_content_boundary_20_ok_expected_by_spec(self, _mock):
        """Theo đặc tả, content có đúng 20 ký tự phải HỢP LỆ.
        Test này SẼ THẤT BẠI với forum_service.py hiện tại (điều kiện <=20).
        Sau khi dùng forum_service_fixed.py thì sẽ PASSED.
        """
        try:
            res = create_new_post(1, VALID_TITLE_10, VALID_CONTENT_20)
            self.assertEqual(res['status'], 'success')
        except ValueError as e:
            self.fail("Code hiện tại từ chối content=20 ký tự (không đúng đặc tả): %s" % e)

    @patch('forum_service.contains_forbidden_words')
    def test_forbidden_in_title(self, mock_forbid):
        mock_forbid.side_effect = [True]
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, "Tiêu đề có từ cấm", "Nội dung bình thường đủ dài........")
        self.assertIn("Tiêu đề chứa từ ngữ bị cấm", str(ctx.exception))
        mock_forbid.assert_called_once()

    @patch('forum_service.contains_forbidden_words')
    def test_forbidden_in_content(self, mock_forbid):
        mock_forbid.side_effect = [False, True]
        with self.assertRaises(ValueError) as ctx:
            create_new_post(1, "Tiêu đề hợp lệ đủ dài", "Nội dung có từ cấm nào đó........")
        self.assertIn("Nội dung chứa từ ngữ bị cấm", str(ctx.exception))
        self.assertEqual(mock_forbid.call_count, 2)

    @patch('forum_service.contains_forbidden_words', return_value=False)
    def test_no_forbidden_words_success(self, mock_forbid):
        res = create_new_post(1, "Tiêu đề hợp lệ cho bài viết", "Nội dung hợp lệ tối thiểu 20 ký tự........")
        self.assertEqual(res['status'], 'success')
        self.assertEqual(mock_forbid.call_count, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)