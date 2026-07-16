import React, { useEffect, useMemo, useState } from "react";
import axios from "axios";
import "./App.css";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

const confidenceText = {
  high: "Độ tin cậy cao",
  medium: "Nên kiểm tra thêm",
  low: "Chưa đủ chắc chắn",
};

const App = () => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [historyTotal, setHistoryTotal] = useState(0);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState("");
  const [apiHealth, setApiHealth] = useState({
    loading: true,
    online: false,
    modelLoaded: false,
    message: "Đang kiểm tra backend...",
  });

  const fetchHistory = async () => {
    try {
      setHistoryLoading(true);
      const res = await axios.get(`${API_BASE}/history/?limit=8`);
      setHistory(res.data.items || []);
      setHistoryTotal(res.data.total || 0);
    } catch {
      setHistory([]);
      setHistoryTotal(0);
    } finally {
      setHistoryLoading(false);
    }
  };

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await axios.get(`${API_BASE}/health`);
        setApiHealth({
          loading: false,
          online: true,
          modelLoaded: Boolean(res.data.model_loaded),
          message:
            res.data.model_loaded && res.data.database_connected
              ? "Backend và database sẵn sàng"
              : "Backend online nhưng chưa sẵn sàng đầy đủ",
        });
      } catch {
        setApiHealth({
          loading: false,
          online: false,
          modelLoaded: false,
          message: "Chưa kết nối được backend",
        });
      }
    };

    checkHealth();
    fetchHistory();
  }, []);

  const selectedFileName = useMemo(() => {
    if (!file) return "Chưa chọn ảnh";
    return file.name.length > 34 ? `${file.name.slice(0, 31)}...` : file.name;
  }, [file]);

  const handleFileChange = (event) => {
    const selected = event.target.files?.[0];
    if (!selected) return;

    if (!selected.type.startsWith("image/")) {
      alert("Vui lòng chọn một file ảnh hợp lệ.");
      return;
    }

    if (preview) URL.revokeObjectURL(preview);
    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setResult(null);
    setStatus("");
  };

  const handleUpload = async () => {
    if (!file) {
      alert("Vui lòng chọn ảnh lá cà phê trước khi dự đoán.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      setLoading(true);
      setResult(null);
      setStatus("Đang phân tích ảnh và tạo Grad-CAM...");

      const res = await axios.post(`${API_BASE}/predict/`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      setResult(res.data);
      setStatus("Dự đoán hoàn tất");
      fetchHistory();
    } catch (err) {
      const message =
        err.response?.data?.detail ||
        "Không thể kết nối backend. Hãy kiểm tra FastAPI và file model.";
      setStatus(message);
    } finally {
      setLoading(false);
    }
  };

  const clearImage = () => {
    if (preview) URL.revokeObjectURL(preview);
    setFile(null);
    setPreview(null);
    setResult(null);
    setStatus("");
  };

  const averageConfidence = useMemo(() => {
    if (!history.length) return 0;
    const total = history.reduce((sum, item) => sum + Number(item.confidence || 0), 0);
    return total / history.length;
  }, [history]);

  const mostCommonClass = useMemo(() => {
    if (!history.length) return "Chưa có";
    const counts = history.reduce((acc, item) => {
      acc[item.predicted_class] = (acc[item.predicted_class] || 0) + 1;
      return acc;
    }, {});
    return Object.entries(counts).sort((a, b) => b[1] - a[1])[0][0];
  }, [history]);

  return (
    <main className="app-shell">
      <section className="workspace">
        <header className="header">
          <div>
            <p className="eyebrow">CoffeeLeaf AI</p>
            <h1>Nhận diện bệnh lá cà phê</h1>
            <p className="subtitle">
              Hệ thống CNN phân loại bệnh, ước lượng độ tin cậy và dùng Grad-CAM để
              giải thích vùng ảnh ảnh hưởng đến dự đoán.
            </p>
          </div>

          <div
            className={`health-pill ${
              apiHealth.online && apiHealth.modelLoaded ? "ready" : "warning"
            }`}
          >
            <span className="dot" />
            {apiHealth.message}
          </div>
        </header>

        <div className="content-grid">
          <section className="upload-panel" aria-label="Tải ảnh lá cà phê">
            <label htmlFor="file-upload" className="upload-box">
              {preview ? (
                <img src={preview} alt="Ảnh lá cà phê đã chọn" className="preview" />
              ) : (
                <span className="upload-placeholder">
                  Chọn ảnh lá cà phê rõ nét, đủ sáng, thấy phần lá bị nghi bệnh.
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

            <div className="file-row">
              <span>{selectedFileName}</span>
              {file && <button onClick={clearImage}>Xóa ảnh</button>}
            </div>

            <button
              className="predict-btn"
              onClick={handleUpload}
              disabled={loading || !file}
            >
              {loading ? "Đang phân tích..." : "Dự đoán và giải thích"}
            </button>

            {status && <p className="status">{status}</p>}
          </section>

          <section className="result-panel" aria-label="Kết quả chẩn đoán">
            {!result ? (
              <div className="empty-result">
                <h2>Kết quả sẽ hiển thị tại đây</h2>
                <p>
                  Sau khi dự đoán, hệ thống sẽ hiển thị class, độ tin cậy và ảnh
                  Grad-CAM để bạn xem model đang chú ý vào vùng nào.
                </p>
              </div>
            ) : (
              <>
                <div className="result-heading">
                  <div>
                    <p className="eyebrow">Kết quả chẩn đoán</p>
                    <h2>{result.predicted_class}</h2>
                  </div>
                  <span className={`confidence-badge ${result.confidence_level}`}>
                    {confidenceText[result.confidence_level] || "Đã phân tích"}
                  </span>
                </div>

                <div className="confidence-meter">
                  <div className="meter-label">
                    <span>Độ tin cậy</span>
                    <strong>{Number(result.confidence).toFixed(2)}%</strong>
                  </div>
                  <div className="meter-track">
                    <span style={{ width: `${Math.min(result.confidence, 100)}%` }} />
                  </div>
                </div>

                {!result.is_reliable && (
                  <p className="reliability-note">
                    Kết quả có độ tin cậy thấp. Hãy thử ảnh khác hoặc hỏi chuyên gia
                    nông nghiệp trước khi kết luận.
                  </p>
                )}

                {result.explainability?.overlay_image && (
                  <div className="explainability-box">
                    <div className="section-title">
                      <div>
                        <p className="eyebrow">Explainable AI</p>
                        <h3>Vùng model chú ý</h3>
                      </div>
                      <span>{result.explainability.method}</span>
                    </div>

                    <div className="explainability-grid">
                      <figure>
                        <img src={preview} alt="Ảnh gốc" />
                        <figcaption>Ảnh gốc</figcaption>
                      </figure>
                      {result.explainability.heatmap_image && (
                        <figure>
                          <img
                            src={result.explainability.heatmap_image}
                            alt="Heatmap Grad-CAM"
                          />
                          <figcaption>Heatmap Grad-CAM</figcaption>
                        </figure>
                      )}
                      <figure>
                        <img
                          src={result.explainability.overlay_image}
                          alt="Ảnh Grad-CAM"
                        />
                        <figcaption>
                          Overlay từ layer {result.explainability.target_layer}
                        </figcaption>
                      </figure>
                    </div>

                    <p className="explainability-note">
                      Vùng màu nóng cho biết khu vực có ảnh hưởng mạnh hơn đến dự đoán.
                      Đây là công cụ giải thích, không phải bằng chứng tuyệt đối.
                    </p>
                  </div>
                )}

                <div className="suggestion-box">
                  <h3>Gợi ý xử lý</h3>
                  <pre>{result.suggestion}</pre>
                </div>
              </>
            )}
          </section>
        </div>

        <section className="history-panel" aria-label="Lịch sử dự đoán">
          <div className="section-title">
            <div>
              <p className="eyebrow">Prediction History</p>
              <h3>Lịch sử chẩn đoán</h3>
            </div>
            <button onClick={fetchHistory} disabled={historyLoading}>
              {historyLoading ? "Đang tải..." : "Làm mới"}
            </button>
          </div>

          <div className="stats-grid">
            <div>
              <span>Tổng lượt</span>
              <strong>{historyTotal}</strong>
            </div>
            <div>
              <span>Confidence TB</span>
              <strong>{averageConfidence.toFixed(2)}%</strong>
            </div>
            <div>
              <span>Class phổ biến</span>
              <strong>{mostCommonClass}</strong>
            </div>
          </div>

          {history.length === 0 ? (
            <p className="history-empty">
              Chưa có lịch sử. Sau khi dự đoán, bản ghi sẽ được lưu vào PostgreSQL.
            </p>
          ) : (
            <div className="history-list">
              {history.map((item) => (
                <article className="history-item" key={item.id}>
                  <img
                    src={`${API_BASE}${item.gradcam_image_url}`}
                    alt={`Grad-CAM ${item.predicted_class}`}
                  />
                  <div>
                    <h4>{item.predicted_class}</h4>
                    <p>{Number(item.confidence).toFixed(2)}% · {item.confidence_level}</p>
                    <time>{new Date(item.created_at).toLocaleString("vi-VN")}</time>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </section>
    </main>
  );
};

export default App;
