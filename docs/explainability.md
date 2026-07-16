# Explainable AI: Grad-CAM

Dự án dùng Grad-CAM để giải thích trực quan vùng ảnh có ảnh hưởng mạnh đến dự đoán của model.

## Mục tiêu

Thay vì chỉ trả về kết quả như `Leaf rust - 92%`, hệ thống hiển thị thêm ảnh overlay:

- Vùng màu nóng: khu vực model chú ý nhiều hơn.
- Vùng ít màu: khu vực ít ảnh hưởng hơn đến dự đoán.

Điều này giúp người dùng và giảng viên quan sát model có đang tập trung vào vùng lá nghi bệnh hay không.

## Cách triển khai hiện tại

- Backend lấy gradient của class dự đoán đối với feature map ở layer convolution cuối.
- Layer dùng cho Grad-CAM: `conv2d_12`.
- Heatmap được resize về kích thước ảnh đầu vào `128x128`.
- Backend trả overlay dưới dạng `data:image/png;base64,...`.
- Frontend hiển thị song song ảnh gốc và ảnh Grad-CAM.

## Lưu ý khi trình bày

Grad-CAM là công cụ giải thích trực quan, không phải bằng chứng tuyệt đối rằng model đúng. Nếu model dự đoán sai, Grad-CAM vẫn chỉ cho biết vùng nào đã làm model đưa ra dự đoán sai đó.

## Hướng nâng cấp

- So sánh Grad-CAM của ảnh dự đoán đúng và ảnh dự đoán sai.
- Lưu overlay Grad-CAM vào lịch sử dự đoán.
- Thêm kiểm tra ảnh ngoài miền dữ liệu để tránh model ép ảnh không hợp lệ vào 1 trong 5 class.
