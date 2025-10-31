import React, { useState } from "react";
import axios from "axios";
import "./App.css";

const App = () => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const selected = e.target.files[0];
    if (selected) {
      setFile(selected);
      setPreview(URL.createObjectURL(selected));
      setResult(null);
    }
  };

  const handleUpload = async () => {
    if (!file) return alert("⚠️ Vui lòng chọn ảnh lá cà phê!");

    const formData = new FormData();
    formData.append("file", file);

    try {
      setLoading(true);
      setResult(null);
      const res = await axios.post("http://127.0.0.1:8000/predict/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(res.data);
    } catch (err) {
      alert("❌ Lỗi kết nối! Kiểm tra server FastAPI và thử lại.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const clearImage = () => {
    setFile(null);
    setPreview(null);
    setResult(null);
  };

  return (
    <div className="container">
      <header className="header">
        <h1>🌿 COFFEE LEAF DISEASE</h1>
        <p>Nhận diện sâu bệnh lá cà phê bằng Deep Learning</p>
      </header>

      <div className="upload-section">
        <label htmlFor="file-upload" className="upload-box">
          {preview ? (
            <img src={preview} alt="preview" className="preview" />
          ) : (
            <span className="upload-text">
              Kéo hoặc chọn ảnh lá cà phê tại đây
            </span>
          )}
          <input
            id="file-upload"
            type="file"
            accept="image/*"
            onChange={handleFileChange}
            hidden
          />
        </label>

        <div className="buttons">
          <button
            className="predict-btn"
            onClick={handleUpload}
            disabled={loading || !file}
          >
            {loading ? "🔍 Đang phân tích..." : "🚀 Dự đoán"}
          </button>
          {file && (
            <button className="clear-btn" onClick={clearImage}>
              ❌ Xóa ảnh
            </button>
          )}
        </div>
      </div>

      {result && (
        <div className="result-box">
          <h2>🧩 KẾT QUẢ CHẨN ĐOÁN</h2>
          <p>
            <strong>Bệnh:</strong> {result.predicted_class}
          </p>
          <p>
            <strong>Độ chính xác:</strong> {result.confidence.toFixed(2)}%
          </p>
          <p>
            <strong>Gợi ý:</strong> {result.suggestion}
          </p>
        </div>
      )}

      <footer className="footer">
        © 2025 <b>CoffeeLeaf AI</b> · <b>Lưu ý:</b> Gợi ý đưa ra không thay thế các giải pháp của chuyên gia nông nghiệp
      </footer>
    </div>
  );
};

export default App;
