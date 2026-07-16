# BRACOL Reviewed Test Images

Một phần ảnh trong thư mục này được trích từ dataset:

- Name: BRACOL for YOLOv8 Detection
- Dataset: https://www.kaggle.com/datasets/jonatanfragoso/bracol-for-yolov8-detection
- Source project: BRACOL Reviewed Annotations
- License: CC BY 4.0
- Related paper: Fragoso et al., "Coffee-Leaf Diseases and Pests Detection Based on YOLO Models", Applied Sciences, 2025.

## Mapping nhãn

Dataset gốc dùng nhãn detection:

| BRACOL label | Project class |
| --- | --- |
| Cercospora | Cerscospora |
| Miner | Miner |
| Phoma | Phoma |
| Rust | Leaf rust |

## Giới hạn

- Dataset này là detection dataset, không phải classification dataset gốc của model.
- Chỉ copy ảnh có đúng một class trong annotation để giảm rủi ro gán sai nhãn.
- Không có class `Healthy`; class này hiện được bổ sung từ folder Google Drive người dùng cung cấp.
- Các metric sinh ra từ tập này nên được xem là kiểm tra tham khảo, chưa phải đánh giá cuối cùng của đồ án.

Metadata chi tiết nằm trong `bracol_reviewed_metadata.csv`.
