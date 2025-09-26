# file: test_product_page.py
import unittest
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

PAGE_URL = Path(__file__).with_name("product_page.html").as_uri()

class TestProductPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")   # bỏ nếu muốn thấy trình duyệt
        service = Service(ChromeDriverManager().install())
        cls.driver = webdriver.Chrome(service=service, options=options)
        cls.wait = WebDriverWait(cls.driver, 10)

    def setUp(self):
        self.driver.get(PAGE_URL)

    # ---- Câu 2: Chức năng form & add-to-cart ----
    def test_submit_review_success(self):
        """Điền form hợp lệ -> hiển thị thông báo 'Cảm ơn bạn đã đánh giá'"""
        d = self.driver
        d.find_element(By.ID, "reviewer-name").send_keys("Nguyễn Văn A")
        d.find_element(By.ID, "reviewer-email").send_keys("nva@example.com")
        d.find_element(By.ID, "rating").send_keys("5")
        d.find_element(By.CSS_SELECTOR, "#review-form button[type='submit']").click()

        alert = self.wait.until(EC.visibility_of_element_located((By.ID, "review-alert")))
        self.assertIn("Cảm ơn bạn đã đánh giá", alert.text)

    def test_submit_review_invalid_email(self):
        """Email không hợp lệ -> trình duyệt chặn submit (HTML5 validation)"""
        d = self.driver
        d.find_element(By.ID, "reviewer-name").send_keys("User")
        d.find_element(By.ID, "reviewer-email").send_keys("invalid-email")  # không có @
        d.find_element(By.ID, "rating").send_keys("4")
        d.find_element(By.CSS_SELECTOR, "#review-form button[type='submit']").click()
        # Nếu vẫn submit được thì sẽ xuất hiện #review-alert. Ngược lại, form bị chặn.
        time.sleep(0.8)
        alerts = d.find_elements(By.ID, "review-alert")
        # Alert chỉ có display sau khi submitReview() chạy
        self.assertTrue(len(alerts) == 0 or alerts[0].value_of_css_property("display") == "none",
                        "Email sai định dạng nhưng form vẫn submit!")

    def test_add_to_cart_message(self):
        """Nhấn 'Thêm vào giỏ hàng' -> hiện thông báo thành công"""
        d = self.driver
        d.find_element(By.ID, "addToCartBtn").click()
        alert = self.wait.until(EC.visibility_of_element_located((By.ID, "cart-alert")))
        self.assertIn("Đã thêm vào giỏ hàng thành công", alert.text)

    # ---- Câu 3: Tương thích & Bảo mật cơ bản ----
    def test_responsive_layout_mobile(self):
        """Chuyển sang kích thước mobile và kiểm tra bố cục/ảnh vẫn hiển thị"""
        d = self.driver
        d.set_window_size(414, 896)  # iPhone 11 Pro Max gần tương đương
        time.sleep(0.6)
        # Ảnh sản phẩm còn hiển thị
        product_image = d.find_element(By.CSS_SELECTOR, ".product-image img")
        self.assertTrue(product_image.is_displayed())

        # Khối chi tiết phải xếp dọc ở mobile theo CSS @media (max-width: 600px)
        details = d.find_element(By.CLASS_NAME, "product-details")
        self.assertEqual(details.value_of_css_property("flex-direction"), "column")

    def test_xss_vulnerability_in_review_form(self):
        """Thử payload XSS -> nếu document.title bị đổi, xem như có lỗ hổng (fail)"""
        d = self.driver
        payload = '\'><script>document.title="XSS";</script>'
        d.find_element(By.ID, "reviewer-name").send_keys(payload)
        d.find_element(By.ID, "reviewer-email").send_keys("safe@example.com")
        d.find_element(By.ID, "rating").send_keys("5")
        d.find_element(By.CSS_SELECTOR, "#review-form button[type='submit']").click()
        time.sleep(1.0)

        self.assertNotEqual(d.title, "XSS", "⚠️ LỖ HỔNG: XSS đã thực thi (title bị đổi)!")

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

if __name__ == "__main__":
    unittest.main(verbosity=2)
