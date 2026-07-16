# Model

Đặt file model đã huấn luyện tại:

```text
models/3.keras
```

Backend sẽ load file này khi khởi động. Nếu thiếu file model, endpoint `/health` vẫn hoạt động nhưng `/predict/` sẽ trả lỗi `503`.

## Gợi ý quản lý model

- Không commit trực tiếp file `.keras` nếu dung lượng lớn.
- Lưu model trên Google Drive, Kaggle, Hugging Face hoặc nơi lưu trữ nội bộ.
- Ghi lại phiên bản model, ngày train, dataset sử dụng và metric chính.

## Thông tin nên bổ sung

```text
Tên model:
Kiến trúc:
Input shape: 128x128x3
Số class: 5
Class names: Cerscospora, Healthy, Leaf rust, Miner, Phoma
Ngày huấn luyện:
Nguồn dataset:
Accuracy test:
```
