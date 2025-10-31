from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import numpy as np
from io import BytesIO
from PIL import Image
import tensorflow as tf
import os

# Khởi tạo FastAPI
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model đã huấn luyện
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "../models/3.keras")

MODEL = tf.keras.models.load_model(MODEL_PATH)
CLASS_NAMES = ['Cerscospora', 'Healthy', 'Leaf rust', 'Miner', 'Phoma']

# Kiểm tra input shape model (để đảm bảo đúng 128x128)
print("✅ Model input shape:", MODEL.input_shape)

# Gợi ý 
SUGGESTIONS = {
    "Cerscospora": (
        "➡ Bệnh đốm mắt cua (Cerscospora):\n"
        "- Cắt bỏ lá bị bệnh nặng để tránh lây lan.\n"
        "- Tăng cường bón phân hữu cơ, tránh dư đạm.\n"
        "- Phun thuốc gốc đồng hoặc Mancozeb định kỳ 10–14 ngày/lần."
    ),
    "Healthy": (
        "🌿 Cây khỏe mạnh:\n"
        "- Duy trì tưới tiêu và bón phân cân đối.\n"
        "- Theo dõi thường xuyên để phát hiện sớm sâu bệnh."
    ),
    "Leaf rust": (
        "🍂 Bệnh gỉ sắt (Leaf Rust):\n"
        "- Thu gom và tiêu hủy lá rụng dưới gốc.\n"
        "- Phun thuốc chứa gốc Triazole hoặc Strobilurin (như Tilt, Amistar).\n"
        "- Chọn giống kháng bệnh nếu trồng mới."
    ),
    "Miner": (
        "🐛 Bệnh sâu đục lá (Leaf Miner):\n"
        "- Tỉa bớt cành rậm, tạo độ thông thoáng.\n"
        "- Phun thuốc trừ sâu sinh học chứa Abamectin hoặc Spinosad.\n"
        "- Theo dõi lứa sâu non để xử lý sớm."
    ),
    "Phoma": (
        "⚠️ Bệnh thán thư (Phoma):\n"
        "- Cắt tỉa cành bệnh và tiêu hủy.\n"
        "- Hạn chế tưới phun mưa, tránh ẩm độ cao.\n"
        "- Phun thuốc gốc đồng hoặc Carbendazim khi mới xuất hiện bệnh."
    )
}

# Hàm đọc và xử lý ảnh
def read_file_as_image(data) -> np.ndarray:
    """Đọc file ảnh từ frontend và chuyển thành mảng numpy phù hợp model."""
    image = Image.open(BytesIO(data)).convert("RGB")
    image = image.resize((128, 128))  # đúng kích thước huấn luyện
    img = np.array(image)  # KHÔNG chia /255 — model đã có Rescaling
    return img

# API Dự đoán
@app.post("/predict/")
async def predict(file: UploadFile = File(...)):
    try:
        # Đọc và xử lý ảnh
        image = read_file_as_image(await file.read())
        img_batch = np.expand_dims(image, 0)

        # Dự đoán
        predictions = MODEL.predict(img_batch)
        predicted_class = CLASS_NAMES[np.argmax(predictions[0])]
        confidence = float(np.max(predictions[0]))

        suggestion = SUGGESTIONS.get(predicted_class, "Chưa có gợi ý cụ thể cho bệnh này.")

        # Trả kết quả
        return {
            "predicted_class": predicted_class,
            "confidence": round(confidence * 100, 2),
            "suggestion": suggestion
        }

    except Exception as e:
        return {"error": str(e)}

# Chạy server
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
