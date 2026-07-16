# Backend

API FastAPI dùng TensorFlow/Keras để dự đoán bệnh lá cà phê từ ảnh upload, tạo Grad-CAM overlay và lưu lịch sử dự đoán vào PostgreSQL.

## Cài đặt

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Chạy server

```bash
python main.py
```

Server chạy tại:

```text
http://127.0.0.1:8000
```

## Endpoint

- `GET /health`: kiểm tra server và trạng thái model.
- `POST /predict/`: upload ảnh qua field `file` để dự đoán bệnh và nhận ảnh Grad-CAM.
- `GET /history/`: lấy lịch sử dự đoán.
- `GET /history/{id}`: lấy chi tiết một bản ghi.
- `DELETE /history/{id}`: xóa một bản ghi và file ảnh liên quan.

## Model

Backend đọc model tại:

```text
../models/3.keras
```

Nếu model chưa tồn tại, `/predict/` sẽ trả `503` và `/health` sẽ báo `model_loaded: false`.

## Database

Chạy PostgreSQL:

```bash
docker compose up -d postgres
```

Backend dùng `DATABASE_URL` trong `.env`:

```text
DATABASE_URL=postgresql+psycopg://coffeeleaf:coffeeleaf_password@localhost:5432/coffeeleaf
```

## Grad-CAM

Backend đang dùng layer `conv2d_12` để tạo heatmap. Response của `/predict/` có thêm:

```json
{
  "explainability": {
    "method": "Grad-CAM",
    "target_layer": "conv2d_12",
    "overlay_image": "data:image/png;base64,..."
  }
}
```
