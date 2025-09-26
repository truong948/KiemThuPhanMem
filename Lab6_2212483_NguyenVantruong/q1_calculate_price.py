
from dataclasses import dataclass
import unittest

# --- BẢN GỐC (có lỗi) để minh họa ---
def calculate_price_buggy(price, discount_percent):
    if discount_percent > 1:
        discount_percent = discount_percent / 100  # normalize
    if price > 0 and 0 <= discount_percent <= 1:
        discount_amount = price * discount_percent
        final_price = price - discount_amount
        # lỗi: luôn áp dụng sale hè
        is_summer_sale = True
        if is_summer_sale:
            final_price = final_price * 0.95
        return final_price
    return price  # thiếu xử lý giá âm/0

# --- BẢN ĐÃ SỬA ---
def calculate_price(price: float, discount_percent: float, is_summer_sale: bool=False) -> float:
    if price <= 0:
        raise ValueError("price must be > 0")
    if discount_percent < 0:
        raise ValueError("discount_percent must be >= 0")
    if discount_percent > 1:
        discount_percent = discount_percent / 100.0
    discount_percent = min(discount_percent, 1.0)

    final_price = price * (1.0 - discount_percent)
    if is_summer_sale:
        final_price *= 0.95
    return round(final_price, 2)

class TestCalculatePrice(unittest.TestCase):
    def test_normalize_and_sale(self):
        self.assertEqual(calculate_price(100, 20, True), 76.0)
    def test_no_sale(self):
        self.assertEqual(calculate_price(200, 0.15, False), 170.0)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            calculate_price(0, 10)
        with self.assertRaises(ValueError):
            calculate_price(100, -1)

if __name__ == "__main__":
    print("✅ Example:", calculate_price(100, 20, True))
    unittest.main(argv=["-v"], exit=False)
