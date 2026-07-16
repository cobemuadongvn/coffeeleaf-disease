# Model Evaluation

Tài liệu này ghi lại kết quả đánh giá model `models/3.keras`.

## Kết quả hiện tại

Kết quả dưới đây được tạo từ tập test tham khảo gồm:

- BRACOL Reviewed cho 4 class bệnh: `Cerscospora`, `Leaf rust`, `Miner`, `Phoma`.
- Folder Google Drive người dùng cung cấp cho class `Healthy`.

Đây vẫn là external/mixed-domain test set, chưa phải test set gốc của model.

| Metric | Giá trị |
| --- | ---: |
| Total images | 136 |
| Correct | 61 |
| Accuracy | 0.4485 |
| Macro Precision | 0.2862 |
| Macro Recall | 0.4125 |
| Macro F1-score | 0.3104 |

## Kết quả theo từng class

| Class | Precision | Recall | F1-score | Support |
| --- | ---: | ---: | ---: | ---: |
| Cerscospora | 0.1250 | 0.0625 | 0.0833 | 16 |
| Healthy | 1.0000 | 1.0000 | 1.0000 | 30 |
| Leaf rust | 0.0000 | 0.0000 | 0.0000 | 30 |
| Miner | 0.0000 | 0.0000 | 0.0000 | 30 |
| Phoma | 0.3061 | 1.0000 | 0.4687 | 30 |

## Confusion matrix

Kết quả chi tiết được sinh tự động tại:

```text
reports/evaluation/
```

Các file đáng chú ý:

- `classification_report.md`
- `confusion_matrix.png`
- `confusion_matrix.csv`
- `misclassified.csv`

## Nhận xét ban đầu

- Model nhận diện tốt class `Healthy` trong folder Drive được cung cấp.
- Model dự đoán tốt nhất trong nhóm bệnh là `Phoma`.
- Model gần như không nhận ra `Leaf rust` và `Miner` trên tập ngoài nguồn này.
- Nhiều ảnh bệnh bị đẩy sang class `Phoma`, cho thấy model có khả năng bị lệch domain hoặc lệch phân bố dữ liệu.
- Cần test set tách từ dataset gốc đã train model để có đánh giá cuối cùng công bằng hơn.
