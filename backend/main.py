import base64
from io import BytesIO
import os
from pathlib import Path
from uuid import uuid4

import numpy as np
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError
from sqlalchemy import desc, func
from sqlalchemy.orm import Session
import uvicorn

from database import (
    PredictionHistory,
    create_prediction_history,
    get_db,
    init_db,
    serialize_prediction,
)


app = FastAPI(
    title="Coffee Leaf Disease Detector API",
    description="API nhận diện bệnh lá cà phê từ ảnh upload, kèm Grad-CAM và lịch sử dự đoán.",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
MODEL_PATH = ROOT_DIR / "models" / "3.keras"
STORAGE_DIR = Path(os.getenv("STORAGE_DIR", ROOT_DIR / "storage")).resolve()
UPLOAD_DIR = STORAGE_DIR / "uploads"
GRADCAM_DIR = STORAGE_DIR / "gradcam"

CLASS_NAMES = ["Cerscospora", "Healthy", "Leaf rust", "Miner", "Phoma"]
GRADCAM_LAYER_NAME = "conv2d_12"

MODEL = None
MODEL_ERROR = None
DB_ERROR = None

SUGGESTIONS = {
    "Cerscospora": (
        "Bệnh đốm mắt cua (Cerscospora):\n"
        "- Cắt bỏ lá bị bệnh nặng để hạn chế lây lan.\n"
        "- Tăng cường phân hữu cơ, tránh bón dư đạm.\n"
        "- Có thể dùng thuốc gốc đồng hoặc Mancozeb theo hướng dẫn kỹ thuật."
    ),
    "Healthy": (
        "Cây khỏe mạnh:\n"
        "- Duy trì tưới tiêu và bón phân cân đối.\n"
        "- Theo dõi thường xuyên để phát hiện sớm sâu bệnh."
    ),
    "Leaf rust": (
        "Bệnh gỉ sắt (Leaf rust):\n"
        "- Thu gom và tiêu hủy lá rụng dưới gốc.\n"
        "- Có thể dùng thuốc nhóm Triazole hoặc Strobilurin theo khuyến cáo.\n"
        "- Ưu tiên giống kháng bệnh nếu trồng mới."
    ),
    "Miner": (
        "Sâu đục lá (Leaf miner):\n"
        "- Tỉa bớt cành rậm để vườn thông thoáng.\n"
        "- Có thể dùng chế phẩm sinh học chứa Abamectin hoặc Spinosad.\n"
        "- Theo dõi lứa sâu non để xử lý sớm."
    ),
    "Phoma": (
        "Bệnh thán thư/Phoma:\n"
        "- Cắt tỉa cành, lá bệnh và tiêu hủy đúng cách.\n"
        "- Hạn chế tưới phun mưa, tránh duy trì ẩm độ cao.\n"
        "- Có thể dùng thuốc gốc đồng hoặc Carbendazim khi bệnh mới xuất hiện."
    ),
}


def ensure_storage_dirs():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    GRADCAM_DIR.mkdir(parents=True, exist_ok=True)


def load_model():
    global MODEL, MODEL_ERROR

    if not MODEL_PATH.exists():
        MODEL_ERROR = f"Không tìm thấy model tại {MODEL_PATH}."
        print(f"Model not found: {MODEL_PATH}")
        return

    try:
        import tensorflow as tf

        MODEL = tf.keras.models.load_model(MODEL_PATH)
        MODEL_ERROR = None
        print("Model input shape:", MODEL.input_shape)
    except Exception as exc:
        MODEL_ERROR = f"Không thể load model: {exc}"
        print(MODEL_ERROR)


def read_file_as_image(data: bytes) -> np.ndarray:
    try:
        image = Image.open(BytesIO(data)).convert("RGB")
    except UnidentifiedImageError as exc:
        raise HTTPException(status_code=400, detail="File upload không phải ảnh hợp lệ.") from exc

    image = image.resize((128, 128))
    return np.array(image)


def image_to_data_url(image: Image.Image) -> str:
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"


def colorize_heatmap(heatmap: np.ndarray) -> Image.Image:
    heatmap = np.clip(heatmap, 0, 1)
    heatmap = np.power(heatmap, 0.55)

    color_stops = np.array(
        [
            [20, 32, 120],
            [0, 170, 210],
            [255, 220, 70],
            [230, 40, 30],
        ],
        dtype=np.float32,
    )
    positions = np.array([0.0, 0.35, 0.7, 1.0], dtype=np.float32)

    flat = heatmap.reshape(-1)
    red = np.interp(flat, positions, color_stops[:, 0])
    green = np.interp(flat, positions, color_stops[:, 1])
    blue = np.interp(flat, positions, color_stops[:, 2])
    rgb = np.stack([red, green, blue], axis=1).reshape(*heatmap.shape, 3)
    return Image.fromarray(np.uint8(rgb))


def apply_heatmap_overlay(original_image: np.ndarray, heatmap: np.ndarray) -> Image.Image:
    original = Image.fromarray(original_image.astype("uint8")).convert("RGBA")
    heatmap_image = colorize_heatmap(heatmap).resize(
        original.size,
        Image.Resampling.BILINEAR,
    )

    activation = Image.fromarray(np.uint8(np.clip(np.power(heatmap, 0.55), 0, 1) * 255)).resize(
        original.size,
        Image.Resampling.BILINEAR,
    )
    alpha = np.array(activation) / 255.0
    alpha = np.where(alpha > 0.18, 115 + 105 * alpha, 0).astype(np.uint8)

    overlay = heatmap_image.convert("RGBA")
    overlay.putalpha(Image.fromarray(alpha))

    blended = Image.alpha_composite(original, overlay)
    return blended.convert("RGB")


def predict_with_gradcam(img_batch: np.ndarray):
    import tensorflow as tf

    image_tensor = tf.convert_to_tensor(img_batch, dtype=tf.float32)

    with tf.GradientTape() as tape:
        x = image_tensor
        conv_outputs = None

        for layer in MODEL.layers:
            try:
                x = layer(x, training=False)
            except TypeError:
                x = layer(x)

            if layer.name == GRADCAM_LAYER_NAME:
                conv_outputs = x

        predictions = x
        predicted_index = int(tf.argmax(predictions[0]).numpy())
        class_score = predictions[:, predicted_index]

    if conv_outputs is None:
        raise HTTPException(
            status_code=500,
            detail=f"Không tìm thấy layer Grad-CAM: {GRADCAM_LAYER_NAME}.",
        )

    grads = tape.gradient(class_score, conv_outputs)
    if grads is None:
        raise HTTPException(status_code=500, detail="Không tạo được Grad-CAM cho model hiện tại.")

    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    heatmap = conv_outputs[0] @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0)

    max_value = tf.reduce_max(heatmap)
    if float(max_value.numpy()) > 0:
        heatmap = heatmap / max_value

    return predictions.numpy(), heatmap.numpy(), predicted_index


def confidence_level(confidence_percent: float) -> str:
    if confidence_percent >= 80:
        return "high"
    if confidence_percent >= 60:
        return "medium"
    return "low"


def save_prediction_images(image: np.ndarray, gradcam_image: Image.Image):
    request_id = uuid4().hex
    original_path = UPLOAD_DIR / f"{request_id}.png"
    gradcam_path = GRADCAM_DIR / f"{request_id}.png"

    Image.fromarray(image.astype("uint8")).save(original_path)
    gradcam_image.save(gradcam_path)

    return original_path, gradcam_path


def file_url(path: Path):
    relative = path.resolve().relative_to(STORAGE_DIR)
    return f"/files/{relative.as_posix()}"


@app.on_event("startup")
async def startup_event():
    global DB_ERROR

    ensure_storage_dirs()
    load_model()

    try:
        init_db()
        DB_ERROR = None
    except Exception as exc:
        DB_ERROR = str(exc)
        print(f"Database unavailable: {exc}")


@app.get("/health")
async def health():
    return {
        "status": "ok" if MODEL is not None and DB_ERROR is None else "degraded",
        "model_loaded": MODEL is not None,
        "model_path": str(MODEL_PATH),
        "model_error": MODEL_ERROR,
        "database_connected": DB_ERROR is None,
        "database_error": DB_ERROR,
        "storage_dir": str(STORAGE_DIR),
    }


@app.post("/predict/")
async def predict(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if MODEL is None:
        raise HTTPException(
            status_code=503,
            detail=MODEL_ERROR or "Model chưa sẵn sàng. Vui lòng kiểm tra file models/3.keras.",
        )

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Vui lòng upload một file ảnh.")

    image = read_file_as_image(await file.read())
    img_batch = np.expand_dims(image, 0)

    predictions, heatmap, predicted_index = predict_with_gradcam(img_batch)
    predicted_class = CLASS_NAMES[predicted_index]
    confidence = round(float(np.max(predictions[0])) * 100, 2)
    level = confidence_level(confidence)
    is_reliable = level != "low"
    gradcam_image = apply_heatmap_overlay(image, heatmap)
    heatmap_image = colorize_heatmap(heatmap).resize((128, 128), Image.Resampling.BILINEAR)
    gradcam_overlay = image_to_data_url(gradcam_image)
    heatmap_data_url = image_to_data_url(heatmap_image)

    suggestion = SUGGESTIONS.get(
        predicted_class,
        "Chưa có gợi ý cụ thể cho bệnh này. Hãy kiểm tra lại với chuyên gia nông nghiệp.",
    )

    original_path, gradcam_path = save_prediction_images(image, gradcam_image)
    history = create_prediction_history(
        db,
        original_filename=file.filename or "upload.png",
        predicted_class=predicted_class,
        confidence=confidence,
        confidence_level=level,
        is_reliable=is_reliable,
        suggestion=suggestion,
        original_image_path=str(original_path),
        gradcam_image_path=str(gradcam_path),
    )

    return {
        "id": history.id,
        "predicted_class": predicted_class,
        "confidence": confidence,
        "confidence_level": level,
        "is_reliable": is_reliable,
        "suggestion": suggestion,
        "original_image_url": file_url(original_path),
        "gradcam_image_url": file_url(gradcam_path),
        "explainability": {
            "method": "Grad-CAM",
            "target_layer": GRADCAM_LAYER_NAME,
            "heatmap_image": heatmap_data_url,
            "overlay_image": gradcam_overlay,
            "description": "Vùng màu nóng cho biết khu vực ảnh có ảnh hưởng mạnh đến dự đoán của model.",
        },
    }


@app.get("/history/")
async def list_history(limit: int = 20, db: Session = Depends(get_db)):
    limit = min(max(limit, 1), 100)
    rows = (
        db.query(PredictionHistory)
        .order_by(desc(PredictionHistory.created_at))
        .limit(limit)
        .all()
    )

    items = []
    for row in rows:
        item = serialize_prediction(row)
        item["original_image_url"] = file_url(Path(row.original_image_path))
        item["gradcam_image_url"] = file_url(Path(row.gradcam_image_path))
        items.append(item)

    total = db.query(func.count(PredictionHistory.id)).scalar() or 0
    return {"total": total, "items": items}


@app.get("/history/{history_id}")
async def get_history_item(history_id: int, db: Session = Depends(get_db)):
    row = db.get(PredictionHistory, history_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy lịch sử dự đoán.")

    item = serialize_prediction(row)
    item["original_image_url"] = file_url(Path(row.original_image_path))
    item["gradcam_image_url"] = file_url(Path(row.gradcam_image_path))
    return item


@app.delete("/history/{history_id}")
async def delete_history_item(history_id: int, db: Session = Depends(get_db)):
    row = db.get(PredictionHistory, history_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy lịch sử dự đoán.")

    for path_value in [row.original_image_path, row.gradcam_image_path]:
        path = Path(path_value)
        if path.exists():
            path.unlink()

    db.delete(row)
    db.commit()
    return {"deleted": True, "id": history_id}


@app.get("/files/{file_path:path}")
async def get_file(file_path: str):
    target = (STORAGE_DIR / file_path).resolve()

    try:
        target.relative_to(STORAGE_DIR)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Đường dẫn file không hợp lệ.") from exc

    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy file.")

    return FileResponse(target)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
