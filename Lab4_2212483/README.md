# Bài thực hành 4 – Kiểm thử đơn vị với Python

## Cấu trúc
- `text_validator.py`: Mô phỏng dịch vụ kiểm tra từ cấm (nên được mock khi test).
- `forum_service.py`: Bản gốc theo đề (giữ lỗi tiềm ẩn về điều kiện độ dài nội dung).
- `forum_service_fixed.py`: Bản đã sửa (content phải >= 20 ký tự).
- `test_forum_service.py`: Bộ kiểm thử đơn vị đầy đủ (có dùng `unittest.mock.patch`).

## Cách chạy
```bash
# Cách 1: chạy toàn bộ test
python -m unittest -v

# Cách 2: chạy file cụ thể
python test_forum_service.py -v
```

> Lưu ý: Test `test_content_boundary_20_ok_expected_by_spec` sẽ **thất bại** với `forum_service.py` gốc
do điều kiện `<= 20`. Khi thay import sang `forum_service_fixed.py` hoặc sửa code gốc (điều kiện `< 20`),
test sẽ **PASS** như kỳ vọng đặc tả.
