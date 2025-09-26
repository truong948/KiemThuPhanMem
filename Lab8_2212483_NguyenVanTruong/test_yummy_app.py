# Tap tin: test_yummy_app.py (đã sửa patch target)
import unittest
from unittest.mock import patch
from yummy_app import YummyApp, GPSSignalLostError

# =====================
# # PHẦN III - Easy Level
# # =====================
# class TestEasyLevel(unittest.TestCase):
#     def setUp(self):
#         self.app = YummyApp()

#     def test_calculate_total_for_single_item(self):
#         cart = {"pho": 2}
#         self.assertEqual(self.app.calculate_order_total(cart), 100000)

#     def test_calculate_total_for_multiple_items(self):
#         cart = {"pho": 1, "bun": 2}
#         expected = 50000 + 45000 * 2
#         self.assertEqual(self.app.calculate_order_total(cart), expected)

#     def test_calculate_total_for_empty_cart(self):
#         cart = {}
#         self.assertEqual(self.app.calculate_order_total(cart), 0)

#     def test_calculate_total_with_zero_quantity_item(self):
#         cart = {"pho": 0, "com": 2}
#         expected = 30000 * 2
#         self.assertEqual(self.app.calculate_order_total(cart), expected)


# # ========================
# # PHẦN IV - Medium Level
# # ========================
# class TestMediumLevel(unittest.TestCase):
#     def test_apply_promo_successfully(self):
#         app = YummyApp(network_status="online", os_version=15)
#         self.assertAlmostEqual(app.apply_promo_code(100000, "GIAM10"), 90000)

#     def test_apply_promo_fails_when_offline(self):
#         app = YummyApp(network_status="offline", os_version=15)
#         with self.assertRaises(ConnectionError):
#             app.apply_promo_code(100000, "GIAM10")

#     def test_apply_invalid_promo_code(self):
#         app = YummyApp(network_status="online", os_version=15)
#         with self.assertRaises(ValueError):
#             app.apply_promo_code(100000, "INVALID")

#     def test_apply_special_promo_on_new_os_succeeds(self):
#         app = YummyApp(network_status="online", os_version=15)
#         self.assertAlmostEqual(app.apply_promo_code(100000, "NEW_OS_ONLY"), 80000)

#     def test_apply_special_promo_on_old_os_fails(self):
#         app = YummyApp(network_status="online", os_version=14)
#         with self.assertRaises(ValueError):
#             app.apply_promo_code(100000, "NEW_OS_ONLY")


# # =====================
# PHẦN V - Hard Level
# =====================
class TestHardLevel(unittest.TestCase):
    def setUp(self):
        self.app = YummyApp()

    # Vì trong yummy_app ta import trực tiếp: from gps_service import get_current_location
    # => tên được sử dụng bên trong module là "yummy_app.get_current_location"
    @patch('yummy_app.get_current_location')
    def test_get_restaurants_when_in_service_area(self, mock_get_location):
        mock_get_location.return_value = (10.0, 105.0)
        restaurants = self.app.get_nearby_restaurants()
        self.assertIn("Nhà hàng Phở Lý Quốc Sư", restaurants)

    @patch('yummy_app.get_current_location')
    def test_get_restaurants_when_out_of_service_area(self, mock_get_location):
        mock_get_location.return_value = (20.0, 110.0)
        restaurants = self.app.get_nearby_restaurants()
        self.assertEqual(restaurants, [])

    @patch('yummy_app.get_current_location')
    def test_get_restaurants_when_gps_fails(self, mock_get_location):
        mock_get_location.side_effect = GPSSignalLostError("Mất tín hiệu")
        result = self.app.get_nearby_restaurants()
        self.assertEqual(result, "Không thể xác định vị trí.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
