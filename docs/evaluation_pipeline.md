# Evaluation Pipeline

Pipeline này dùng để đánh giá model trên tập ảnh test độc lập.

## Cấu trúc dữ liệu

Đặt ảnh test vào:

```text
test_images/
├─ Cerscospora/
├─ Healthy/
├─ Leaf rust/
├─ Miner/
└─ Phoma/
```

Tên thư mục phải khớp với class name trong model.

## Chạy đánh giá

```bash
cd backend
python evaluate_model.py
```

Có thể truyền tham số tùy chỉnh:

```bash
python evaluate_model.py --data-dir ../test_images --model-path ../models/3.keras --output-dir ../reports/evaluation
```

## Kết quả sinh ra

Script ghi kết quả vào:

```text
reports/evaluation/
```

Các file chính:

- `metrics.json`: accuracy, macro precision, macro recall, macro F1-score.
- `classification_report.md`: báo cáo dạng Markdown để đưa vào tài liệu.
- `predictions.csv`: toàn bộ ảnh và kết quả dự đoán.
- `misclassified.csv`: các ảnh bị dự đoán sai.
- `confusion_matrix.csv`: confusion matrix dạng bảng.
- `confusion_matrix.png`: ảnh confusion matrix nếu đã cài `matplotlib`.

## Cách đọc kết quả

- Accuracy cao nhưng F1 thấp có thể nghĩa là dataset bị lệch class.
- Recall thấp ở class nào thì model bỏ sót class đó nhiều.
- Precision thấp ở class nào thì model hay dự đoán nhầm sang class đó.
- Confusion matrix giúp thấy cặp bệnh nào model dễ nhầm với nhau.

## Tải lại ảnh test BRACOL

Nếu cần tái tạo tập ảnh test tham khảo từ Kaggle:

```bash
cd backend
python prepare_bracol_test_images.py
```

Script này tải dataset `jonatanfragoso/bracol-for-yolov8-detection`, chọn ảnh từ BRACOL Reviewed có đúng một class trong annotation, rồi copy vào `test_images/`.

Lưu ý: BRACOL Reviewed không có class `Healthy`.

## Tải lại ảnh Healthy từ Google Drive

Nếu cần tái tạo 30 ảnh `Healthy` từ folder Drive người dùng cung cấp:

```bash
cd backend
python prepare_drive_healthy_images.py
```

## Nguyên tắc chọn ảnh test

- Ảnh test không được trùng với ảnh train/validation.
- Nên có tối thiểu 20-30 ảnh mỗi class cho kiểm tra ban đầu.
- Nếu làm báo cáo nghiêm túc, nên cố gắng có 50-100 ảnh mỗi class.
- Nên giữ nguyên điều kiện thực tế: ánh sáng khác nhau, góc chụp khác nhau, nền khác nhau.
- Không nên chỉ chọn ảnh quá đẹp, vì metric sẽ lạc quan hơn thực tế.
