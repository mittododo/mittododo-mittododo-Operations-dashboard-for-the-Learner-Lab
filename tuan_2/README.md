# Tuần 2 — Triển khai dashboard AWS Learner Lab

## Kết quả nghiệm thu Tuần 2

| Tiêu chí | Kết quả | Minh chứng |
| --- | --- | --- |
| Kiểm kê bằng `LabRole` | EC2, RDS, SageMaker và EKS trả `EMPTY` theo bộ lọc tại `us-east-1`. Lượt kiểm tra Cost Explorer trả `OK`. | [JSON kiểm thử AWS](evidence/2026-12-15-week2-evidence.json) |
| EventBridge và DynamoDB | Đối chiếu đủ 4 snapshot DynamoDB từ cùng một sự kiện EventBridge. Sau đợt thử nhanh, AWS CLI xác nhận lịch kiểm kê bật ở chu kỳ 15 phút. | [Snapshot và lịch chạy](evidence/2026-12-15-aws-followup.md) |
| REST API và lịch sử | Kiểm tra các mã `200`, `400`, `401` và CORS preflight `204`. Truy vấn lịch sử ngày 15/12 UTC trả 16 snapshot, gồm 4 bản ghi khớp với sự kiện đã lưu. | [Kết quả REST API](evidence/2026-12-15-week2-evidence.json) · [Đối chiếu lịch sử](evidence/2026-12-15-aws-followup.md) |
| S3 riêng tư và dashboard | URL ký trước trả `200`. URL không ký và URL hết hạn trả `403`. Sau khi bấm **Làm mới** trên Edge, giao diện hiển thị đủ 4 nguồn và bảng chi phí. | [Kết quả HTTP trên S3](evidence/2026-12-15-aws-10-refresh.md) · [Ảnh dashboard](evidence/dashboard-da-tai-2026-12-15.jpg) |
| Cảnh báo SNS | Chuỗi ngưỡng mô phỏng tạo đúng 2 thông báo qua SNS. SQS nhận cả hai thông báo khớp ID lượt thử. | [Kết quả theo ID lượt thử](evidence/2026-12-15-aws-followup.json) |
| 10 lượt làm mới | 10/10 trả `200` và khớp từng request ID với CloudWatch. Có 0 lượt gọi Cost Explorer trong cửa sổ đo 4,331 giây. | [Bảng đối chiếu 10 lượt](evidence/2026-12-15-aws-10-refresh.md) |
| Ước tính chi phí | Hai kịch bản dùng 37.620 WRU/tháng. Đã so sánh DynamoDB on-demand và provisioned trên cùng tải, trước ưu đãi Learner Lab. | [Bảng giá và giả định](chi-phi-thang.md) |
| Worklog | Đã ghi mốc thực nghiệm và thời lượng dự kiến theo đầu việc. Giờ cá nhân còn chưa xác định. | [Worklog Tuần 2](worklog.md) |

[Kế hoạch Tuần 3](09-week3-plan.md)

## Thứ tự và điều kiện

- Dùng vùng `us-east-1`, bucket hiện có `learner-lab-ops-dashboard-w1-2b7e1a` và role có sẵn `LabRole`. Giữ cả bốn cờ S3 Block Public Access. Stack dùng tag `Project` và `Owner` từ bucket và không tạo IAM role.
- Chạy `bash deploy.sh --quick` trong CloudShell từ thư mục chứa các tệp này. Gói tạo DynamoDB có TTL, Lambda đọc và thu thập, REST API có request validator, lịch EventBridge kiểm kê nhanh để xác nhận thực nghiệm, lịch chi phí riêng, SNS FIFO và hàng đợi SQS riêng để xác nhận thông báo thật. Chạy lại `bash deploy.sh` sau khi hoàn tất thử nghiệm để chuyển lịch kiểm kê về 15 phút.
- Chạy `python3 verify.py`. Script gọi kiểm kê và chi phí bằng các Lambda đã triển khai, kiểm tra REST và S3, chạy chuỗi ngưỡng SNS qua số liệu mô phỏng, đối chiếu 10 request ID với CloudWatch rồi tìm lần chạy EventBridge. Kiểm tra trường lỗi và `pass` trong `week2-evidence.json` trước khi lưu minh chứng. Nếu quyền Cost Explorer bị hạn chế, ghi đúng mã lỗi và giữ trạng thái nguồn rõ ràng.
- Tạo liên kết demo bằng `aws s3 presign s3://learner-lab-ops-dashboard-w1-2b7e1a/dashboard/index.html --region us-east-1 --expires-in 900` trong phiên riêng. Token demo nằm trong tệp cục bộ `.demo-token` trong CloudShell. Giữ cả token và URL ký trước ngoài Git. Chỉ hàm đọc snapshot nhận giá trị hash khi triển khai.
- Gói local có thể kiểm tra bằng `python test_local.py`. Log này chỉ xác nhận hành vi của mã với DynamoDB mô phỏng.

## Minh chứng

Lưu đầu ra đã bỏ mã tài khoản, secret, URL ký trước và dữ liệu cá nhân vào [evidence](evidence/). Đối chiếu các bản ghi `dashboard_read` bằng gateway request ID, kiểm tra `costExplorerCalls=0` và tách các log `cost_explorer_call` của bộ thu thập theo lịch. Kết quả thử ngưỡng SNS dùng đầu vào mô phỏng để tránh tạo tài nguyên EC2 chỉ để sinh cảnh báo.

- [Kiểm thử AWS bổ sung: dashboard, lịch sử, lịch EventBridge và SNS](evidence/2026-12-15-aws-followup.md)
- [Ước tính chi phí tháng](chi-phi-thang.md)
- [Tiêu chí Tuần 2](../tuan_1/09-week2-plan.md)
- [AWS về sự kiện định kỳ và quyền gọi Lambda](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-events-rule.html)
- [AWS Cost Explorer và số lần gọi](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)
