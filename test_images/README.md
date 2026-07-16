# Test Images

Đặt ảnh test độc lập vào thư mục này theo đúng tên class:

```text
test_images/
├─ Cerscospora/
├─ Healthy/
├─ Leaf rust/
├─ Miner/
└─ Phoma/
```

Sau đó chạy:

```bash
cd backend
python evaluate_model.py
```

Lưu ý: ảnh test nên là ảnh model chưa từng thấy trong lúc train hoặc validation.

## Ảnh mẫu hiện có

Một tập ảnh test tham khảo đã được trích từ BRACOL Reviewed. Xem `SOURCE_BRACOL.md` và `bracol_reviewed_metadata.csv` để biết nguồn, license và mapping nhãn.

Class `Healthy` được bổ sung từ folder Google Drive người dùng cung cấp. Xem `SOURCE_HEALTHY_DRIVE.md` và `healthy_drive_metadata.csv`.
