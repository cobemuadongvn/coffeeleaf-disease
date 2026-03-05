import React, { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";

const API_BASE = "http://127.0.0.1:8000";

const App = () => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(""); // hiển thị trạng thái ONLINE / OFFLINE

  const handleFileChange = (e) => {
    const selected = e.target.files[0];
    if (selected) {
      setFile(selected);
      setPreview(URL.createObjectURL(selected));
      setResult(null);
      setStatus("");
    }
  };

  const checkResult = async (requestId) => {
    try {
      const res = await axios.get(`${API_BASE}/results/${requestId}`);
      if (res.data.status === "processing") {
        setStatus("⏳ Ảnh đang được xử lý...");
        setTimeout(() => checkResult(requestId), 2000); // kiểm tra lại sau 2s
      } else {
        setResult(res.data);
        setStatus("✅ HOÀN TẤT DỰ ĐOÁN!");
      }
    } catch (err) {
      console.error("Lỗi lấy kết quả:", err);
      setStatus("❌ KHÔNG THỂ TRUY CẬP KẾT QUẢ.");
    }
  };

  const handleUpload = async () => {
    if (!file) return alert("⚠️ Vui lòng chọn ảnh lá cà phê!");

    const formData = new FormData();
    formData.append("file", file);

    try {
      setLoading(true);
      setResult(null);
      setStatus("🚀 Đang gửi ảnh đến hệ thống...");

      const res = await axios.post(`${API_BASE}/predict/`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      // Nếu hệ thống ở chế độ ONLINE
      if (res.data.mode === "ONLINE") {
        setStatus("📡 Ảnh đã gửi đến Kafka, đang chờ xử lý...");
        const requestId = res.data.request_id;
        checkResult(requestId); // bắt đầu kiểm tra kết quả
      }
      // Nếu hệ thống ở chế độ OFFLINE
      else if (res.data.mode === "OFFLINE") {
        setResult(res.data);
        setStatus("✅ Dự đoán hoàn tất (chế độ offline)");
      } else {
        setStatus("⚠️ Không xác định chế độ hệ thống.");
      }
    } catch (err) {
      console.error("Lỗi:", err);
      alert("❌ Lỗi kết nối! Kiểm tra server FastAPI hoặc Kafka.");
    } finally {
      setLoading(false);
    }
  };

  const clearImage = () => {
    setFile(null);
    setPreview(null);
    setResult(null);
    setStatus("");
  };

  return (
    <div className="container">
      <header className="header">
        <h1>🌿 COFFEE LEAF DISEASE DETECTOR</h1>
        <p>Nhận diện sâu bệnh lá cà phê bằng Deep Learning (CNN + FastAPI + Kafka)</p>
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

      {/* Trạng thái xử lý */}
      {status && (
        <div className="status">
          <p>{status}</p>
        </div>
      )}

      {/* Kết quả dự đoán */}
      {result && (
        <div className="result-box">
          <h2>🧩 KẾT QUẢ CHẨN ĐOÁN</h2>
          <p>
            <strong>Bệnh:</strong> {result.predicted_class}
          </p>
          <p>
            <strong>Độ chính xác:</strong> {result.confidence?.toFixed(2)}%
          </p>
          <p>
            <strong>Gợi ý xử lý:</strong>
            <br />
            <pre>{result.suggestion}</pre>
          </p>
        </div>
      )}

      <footer className="footer">
        © 2025 <b>CoffeeLeaf AI</b> · Ứng dụng học sâu phát hiện bệnh lá cà phê realtime.
      </footer>
    </div>
  );
};

export default App;
