# Sơ đồ thiết kế tuần 1

**Sinh viên** — Trần Hữu Thành Đô

Ba sơ đồ mô tả thiết kế dự kiến của dashboard. Trạng thái kiểm tra tài nguyên thật được lưu riêng trong [minh chứng Learner Lab](../evidence/README.md).

## Kiến trúc tổng quan

![Kiến trúc dashboard AWS Learner Lab](kien-truc-tuan-1.svg)

[Mở SVG](kien-truc-tuan-1.svg) · [Nguồn Mermaid](kien-truc-tuan-1.mmd)

## UML Sequence · Làm mới dashboard

![API Gateway kiểm tra tham số bắt buộc. Lambda xác thực token và chỉ đọc DynamoDB khi yêu cầu hợp lệ.](trinh-tu-doc-dashboard.svg)

[Mở SVG](trinh-tu-doc-dashboard.svg) · [Nguồn Mermaid](trinh-tu-doc-dashboard.mmd)

## Flowchart · Cảnh báo SNS

![Lưu đồ đánh giá snapshot và gửi cảnh báo khi vừa vượt ngưỡng](luong-canh-bao-sns.svg)

[Mở SVG](luong-canh-bao-sns.svg) · [Nguồn Mermaid](luong-canh-bao-sns.mmd)
