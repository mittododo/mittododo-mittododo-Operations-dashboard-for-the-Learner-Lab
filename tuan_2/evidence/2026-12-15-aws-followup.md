# Kiểm thử bổ sung Tuần 2 trên AWS — 15/12/2026

Stack `learner-lab-ops-week2` tại `us-east-1`. Giờ thực hiện trong tiêu đề theo UTC+07. Bộ lọc ngày của dashboard và API dùng UTC.

## Lịch sử có dữ liệu — 10:18:53

`GET /summary?region=us-east-1&startDate=2026-12-15&endDate=2026-12-16&history=1` trả **HTTP 200** sau 1.539,5 ms. API Gateway request ID `15ffc5a9-681d-4303-ab98-c9c871acd584`. Ngày kết thúc không được tính.

| Nguồn | Số snapshot | Trùng thời điểm ghi snapshot của sự kiện đã lưu (UTC) |
| --- | ---: | --- |
| EC2 | 4 | `2026-12-15T03:04:45.467Z` |
| EKS | 4 | `2026-12-15T03:04:48.509Z` |
| RDS | 4 | `2026-12-15T03:04:46.560Z` |
| SAGEMAKER | 4 | `2026-12-15T03:04:47.968Z` |

Tổng 16 snapshot, cả bốn nguồn đều có bản ghi khớp với lần EventBridge `fa453796-27a5-3ac2-a06b-5d99ef981a65`. Kết quả không bị cắt. [Log AWS ban đầu](2026-12-15-week2-evidence.json)

## Dashboard trên Edge — 10:19:47

Mở dashboard từ S3 riêng tư qua URL ký trước. Nhập token demo, lọc ngày 15/12 UTC và bấm **Làm mới**. Trang báo **Đã tải dữ liệu.**, hiển thị bốn thẻ nguồn EC2, RDS, SageMaker, EKS có thời điểm cập nhật. Cả bốn nguồn hiển thị số tài nguyên bằng 0 qua 5 chỉ số. Bảng chi phí tháng 12 có một dòng trong khoảng ngày đã chọn. Phép thử xác nhận luồng trình duyệt đọc API và hiển thị snapshot/chi phí. Phép thử lịch sử ở trên gọi API riêng.

## Lịch EventBridge và cảnh báo SNS

- Kết quả `aws events describe-rule` lúc 10:18:53 cho thấy lịch kiểm kê `ENABLED`, `rate(15 minutes)`. Lịch chi phí cũng `ENABLED`, `cron(30 1 * * ? *)`, tức 08:30 UTC+07 mỗi ngày.
- Lúc 10:20:07, chạy chuỗi mô phỏng `0 → 1 → 2 → 0 → 1`. SNS gửi hai thông báo và SQS nhận đúng hai thông báo của ID lượt thử `1eaa66416f41497db4c21af1c1c39046`, ở các vị trí `01` và `04` (đánh số từ 0). Trạng thái thật của EC2 khi kiểm tra là 0 tài nguyên, nên ca vượt ngưỡng dùng đầu vào mô phỏng.

[JSON kết quả đọc từ CloudShell và trạng thái quan sát trên trình duyệt](2026-12-15-aws-followup.json)
