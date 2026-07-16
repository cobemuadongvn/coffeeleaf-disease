# Dataset

Tài liệu này dùng để mô tả dữ liệu huấn luyện model nhận diện bệnh lá cà phê.

## Nhãn hiện tại

- `Cerscospora`
- `Healthy`
- `Leaf rust`
- `Miner`
- `Phoma`

## Thông tin cần bổ sung

| Nội dung | Mô tả |
| --- | --- |
| Nguồn dữ liệu | Link hoặc mô tả nguồn ảnh |
| Tổng số ảnh | Số lượng ảnh toàn bộ dataset |
| Số ảnh mỗi class | Số ảnh theo từng nhãn |
| Kích thước ảnh | Kích thước gốc hoặc kích thước resize |
| Cách chia dữ liệu | Train/validation/test |
| Augmentation | Các kỹ thuật tăng cường dữ liệu đã dùng |
| Tiêu chí loại ảnh | Ảnh mờ, sai đối tượng, trùng lặp |

## Khuyến nghị

- Kiểm tra dataset có bị mất cân bằng class hay không.
- Tách test set độc lập, không dùng ảnh quá giống train set.
- Lưu vài ảnh mẫu của từng class để phục vụ báo cáo và demo.
- Ghi rõ nếu ảnh được thu thập từ nhiều nguồn khác nhau.

## Tập test tham khảo hiện tại

Một tập ảnh test tham khảo đã được trích từ BRACOL Reviewed, license CC BY 4.0:

```text
test_images/
├─ Cerscospora/ 16 ảnh
├─ Healthy/ 30 ảnh
├─ Leaf rust/ 30 ảnh
├─ Miner/ 30 ảnh
└─ Phoma/ 30 ảnh
```

BRACOL Reviewed là detection dataset, không phải classification dataset gốc của model. Class `Healthy` được bổ sung từ folder Google Drive do người dùng cung cấp. Vì vậy tập này hữu ích để kiểm tra nhanh, nhưng báo cáo cuối cùng vẫn nên dùng test set tách ra từ dataset huấn luyện ban đầu.
