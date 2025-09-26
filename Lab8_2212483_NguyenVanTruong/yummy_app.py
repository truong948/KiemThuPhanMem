# Tap tin: yummy_app.py
# Module chính chứa logic của ứng dụng YummyApp để kiểm thử.
from gps_service import get_current_location, GPSSignalLostError

# Bảng giá menu (đơn vị: VND)
MENU = {
    "pho": 50000,
    "bun": 45000,
    "com": 30000,
}

# Bảng mã khuyến mãi
PROMO_CODES = {
    "GIAM10": {"discount": 0.1, "min_os_version": 0},
    "NEW_OS_ONLY": {"discount": 0.2, "min_os_version": 15},
}

# Vùng phục vụ nhà hàng theo tọa độ
RESTAURANTS_BY_LOCATION = {
    "10.0,105.0": ["Nhà hàng Phở Lý Quốc Sư", "Bún chả Hương Liên"],
}


class YummyApp:
    def __init__(self, network_status="online", os_version=15):
        self.network_status = network_status
        self.os_version = os_version

    # CÂU 1
    def calculate_order_total(self, cart: dict) -> float:
        """
        Tính tổng giá trị giỏ hàng.
        cart: dict { 'ten_mon': so_luong }
        Chỉ tính các món có trong MENU và quantity > 0.
        """
        total = 0.0
        for item, quantity in cart.items():
            if item in MENU and quantity > 0:
                total += MENU[item] * quantity
        return total

    # CÂU 2
    def apply_promo_code(self, total: float, code: str) -> float:
        """Áp dụng mã khuyến mãi vào tổng đơn hàng."""
        if self.network_status == "offline":
            raise ConnectionError("Không có kết nối mạng để xác thực mã.")

        if code not in PROMO_CODES:
            raise ValueError("Mã khuyến mãi không hợp lệ.")

        promo = PROMO_CODES[code]
        if self.os_version < promo["min_os_version"]:
            raise ValueError(f"Mã này yêu cầu HĐH phiên bản {promo['min_os_version']} trở lên.")

        return total * (1 - promo["discount"])

    # CÂU 3
    def get_nearby_restaurants(self):
        """Đề xuất nhà hàng dựa trên vị trí GPS (có mock trong test)."""
        try:
            lat, lon = get_current_location()
            location_key = f"{lat},{lon}"
            return RESTAURANTS_BY_LOCATION.get(location_key, [])
        except GPSSignalLostError:
            return "Không thể xác định vị trí."
