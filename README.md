# Coffee Leaf Disease Detector

Ứng dụng nhận diện bệnh lá cà phê từ ảnh upload. Người dùng chọn ảnh trên giao diện React, backend FastAPI xử lý bằng model TensorFlow/Keras, trả về loại bệnh, độ tin cậy, gợi ý xử lý, ảnh giải thích Grad-CAM và lưu lịch sử dự đoán vào PostgreSQL.

## Chức Năng Chính

- Upload và xem trước ảnh lá cà phê.
- Dự đoán 5 nhóm: `Cerscospora`, `Healthy`, `Leaf rust`, `Miner`, `Phoma`.
- Hiển thị độ tin cậy và cảnh báo khi kết quả chưa đủ chắc chắn.
- Tạo Grad-CAM overlay để giải thích vùng ảnh ảnh hưởng mạnh đến dự đoán.
- Lưu lịch sử dự đoán vào PostgreSQL chạy bằng Docker.
- Dashboard lịch sử trên frontend.
- Evaluation pipeline tạo accuracy, precision, recall, F1-score và confusion matrix.

## Cấu Trúc Dự Án

```text
coffeeleaf-disease/
├─ backend/
│  ├─ main.py
│  ├─ database.py
│  ├─ evaluate_model.py
│  └─ requirements.txt
├─ frontend/
│  ├─ src/
│  └─ package.json
├─ models/
│  └─ 3.keras
├─ test_images/
├─ docs/
├─ docker-compose.yml
└─ README.md
```

## Chạy PostgreSQL Bằng Docker

```bash
docker compose up -d postgres
```

Database mặc định:

```text
Host: localhost
Port: 5432
Database: coffeeleaf
User: coffeeleaf
Password: coffeeleaf_password
```

Backend đọc kết nối từ `backend/.env`. Có thể copy từ file mẫu:

```bash
copy backend\.env.example backend\.env
```

## Chuẩn Bị Model

Backend mặc định đọc model tại:

```text
models/3.keras
```

Nếu thiếu file model, `/health` vẫn hoạt động nhưng `/predict/` sẽ trả lỗi `503`.

## Chạy Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Backend chạy tại:

```text
http://127.0.0.1:8000
```

Kiểm tra trạng thái:

```text
http://127.0.0.1:8000/health
```

## Chạy Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend chạy tại:

```text
http://127.0.0.1:5173
```

Nếu backend chạy ở địa chỉ khác, tạo `frontend/.env`:

```text
VITE_API_BASE=http://127.0.0.1:8000
```

## API Chính

### `GET /health`

Trả về trạng thái backend, model, database và storage.

### `POST /predict/`

Nhận `multipart/form-data` với field `file`.

Response mẫu:

```json
{
  "id": 1,
  "predicted_class": "Leaf rust",
  "confidence": 92.35,
  "confidence_level": "high",
  "is_reliable": true,
  "suggestion": "...",
  "original_image_url": "/files/uploads/...",
  "gradcam_image_url": "/files/gradcam/...",
  "explainability": {
    "method": "Grad-CAM",
    "target_layer": "conv2d_12",
    "overlay_image": "data:image/png;base64,...",
    "description": "..."
  }
}
```

### `GET /history/`

Lấy danh sách lịch sử dự đoán gần đây.

### `GET /history/{id}`

Lấy chi tiết một lần dự đoán.

### `DELETE /history/{id}`

Xóa một bản ghi lịch sử và file ảnh liên quan.

## Đánh Giá Model

Đặt ảnh test độc lập vào:

```text
test_images/
├─ Cerscospora/
├─ Healthy/
├─ Leaf rust/
├─ Miner/
└─ Phoma/
```

Chạy:

```bash
cd backend
python evaluate_model.py
```

Kết quả được ghi vào `reports/evaluation/`, gồm accuracy, precision, recall, F1-score, confusion matrix và danh sách ảnh dự đoán sai.

Tập test tham khảo hiện tại gồm 136 ảnh: 4 class bệnh từ BRACOL Reviewed và 30 ảnh `Healthy` từ folder Google Drive người dùng cung cấp. Kết quả hiện tại được ghi trong `docs/model_evaluation.md`.

## Ghi Chú Thiết Kế

- PostgreSQL chỉ lưu metadata và đường dẫn ảnh.
- Ảnh gốc và Grad-CAM được lưu trong `storage/`.
- `storage/` và `reports/` không commit vào Git.
- PostgREST chưa cần dùng vì FastAPI đang xử lý upload, AI inference, Grad-CAM và API lịch sử.
