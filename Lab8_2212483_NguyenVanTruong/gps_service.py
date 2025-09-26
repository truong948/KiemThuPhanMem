# Tap tin: gps_service.py
# Mô-đun mô phỏng một dịch vụ phần cứng bên ngoài (GPS).
# Trong bài lab, ta sẽ "mock" các hàm ở đây trong unit test.

class GPSSignalLostError(Exception):
    """Ngoại lệ xảy ra khi mất tín hiệu GPS."""
    pass


def get_current_location():
    """
    Hàm này đại diện cho việc truy cập phần cứng GPS của điện thoại.
    Trong ứng dụng thực tế đây là I/O ngoài, nhưng ở lab ta để sẵn giá trị cố định
    (nhằm cho thấy cách mock trong test).

    Có thể:
    - Trả ra tuple (lat, lon) kiểu float, hoặc
    - raise GPSSignalLostError để mô phỏng mất tín hiệu.
    """
    # Mặc định trả về tọa độ trong vùng phục vụ
    return (10.0, 105.0)
