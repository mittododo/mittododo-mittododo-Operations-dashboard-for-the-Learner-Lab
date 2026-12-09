# Biên bản kiểm tra Learner Lab tuần 1

**Sinh viên phụ trách đề tài** — Trần Hữu Thành Đô  
**Phiên kiểm tra đã ghi nhận** — Khoảng 19:40 ngày 08/12/2026 (UTC+07), trong AWS Academy Learner Lab  
**Vùng tài nguyên** — `us-east-1`

| Hạng mục | Kết quả ghi nhận |
| --- | --- |
| IAM · `LabRole` | Đã thấy role có sẵn và trust policy cho `lambda.amazonaws.com`. |
| S3 · `learner-lab-ops-dashboard-w1-2b7e1a` | Đã tạo bucket riêng tư tại `us-east-1`. Cả bốn tùy chọn Block Public Access được bật. |
| Tag bucket | Đã kiểm tra `Project=learner-lab-ops-dashboard` và sự hiện diện của tag `Owner`. |

Codex thao tác kiểm tra role và tạo bucket trong phiên đã ghi nhận. Quyền gọi từng API dưới `LabRole` vẫn cần kiểm tra khi chạy Lambda. Việc phân phối giao diện trên S3 thuộc bước triển khai tiếp theo.

## Kiểm tra lại ngày 08/12/2026

Đã vào lại Learner Lab và xác nhận `LabRole` vẫn có `lambda.amazonaws.com` trong trust policy, bucket vẫn ở `us-east-1`, bốn tùy chọn Block Public Access đều bật và có tag `Project`, `Owner`. Giá trị `Project` là `learner-lab-ops-dashboard`.

## Ảnh S3 bổ sung ngày 09/12/2026

Bucket overview xác nhận vùng `us-east-1` và ngày tạo **08/12/2026, 19:40:13 (UTC+07)**. Bảng tag xác nhận `Project=learner-lab-ops-dashboard` và sự hiện diện của `Owner`. Phần cài đặt chi tiết cho thấy bốn tùy chọn Block Public Access đều được chọn. [Xem ảnh S3 và IAM](evidence/README.md).
