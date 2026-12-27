# Nhật ký Tuần 2

## Triển khai và kiểm thử ngày 15/12/2026

| Công việc | Minh chứng và kết quả |
| --- | --- |
| Kiểm tra trạng thái repo và Learner Lab, xây bộ thu thập snapshot, REST API, giao diện S3, SNS và script kiểm thử. | Mã nguồn và bộ kiểm tra trong thư mục này. |
| Kiểm thử 10 lượt đọc local và chuẩn bị gói CloudShell. | [Đầu ra kiểm thử local](evidence/2026-12-15-refresh-offline.txt). |
| Sinh viên tải gói triển khai Tuần 2 lên CloudShell. | Tệp ZIP hiện diện trong CloudShell và khớp SHA-256. |
| Triển khai stack CloudFormation, đưa HTML lên S3 riêng tư và kiểm tra lần chạy EventBridge ghi snapshot vào DynamoDB. | [Kết quả AWS](evidence/2026-12-15-aws-10-refresh.md). |
| Thử API nguồn, REST API, quyền truy cập HTML trên S3 và cảnh báo qua SNS/SQS. | [JSON kết quả AWS](evidence/2026-12-15-week2-evidence.json). |
| Đo 10 lần làm mới liên tiếp và đối chiếu log CloudWatch. | [Bảng đối chiếu](evidence/2026-12-15-aws-10-refresh.md). Thời gian đo cho 10 lượt là 4,331 giây. |
| Chuyển lịch kiểm kê về 15 phút và lưu kết quả AWS vào hồ sơ Tuần 2. | Quy tắc EventBridge báo `ENABLED` và `rate(15 minutes)`. |
| Kiểm tra API lịch sử với ngày có snapshot và xác minh hai lịch EventBridge. | [Kiểm thử AWS bổ sung](evidence/2026-12-15-aws-followup.md). API phản hồi sau 1,5395 giây. |
| Mở dashboard trên Edge và xác minh dữ liệu hiển thị sau khi làm mới. | [Trạng thái trình duyệt](evidence/2026-12-15-aws-followup.json). |
| Chạy lại ca SNS và lọc hai thông báo theo ID chính xác của lượt thử. | [Kết quả SNS](evidence/2026-12-15-aws-followup.json). Ca thử kéo dài khoảng 5 giây. |
| Rà soát điều kiện đạt của script và lập bảng ước tính chi phí theo hai kịch bản tải. | [Script xác minh](verify.py) và [bảng chi phí](chi-phi-thang.md). |

AI hỗ trợ xây dựng bộ thu thập, triển khai hạ tầng, kiểm thử và lập bảng ước tính chi phí.

## Thời lượng kế hoạch

Các mốc tính bằng giây trong bảng trên là thời gian chạy kiểm thử. Nhật ký không có số liệu riêng về thời gian làm việc thực tế của sinh viên.

| Nhóm việc | Thời lượng kế hoạch |
| --- | ---: |
| Xác minh quyền và phạm vi dữ liệu | 1 giờ 30 phút |
| Thiết lập Lambda thu thập, DynamoDB và EventBridge | 3 giờ |
| REST API và dashboard, gồm kiểm thử trình duyệt và lịch sử | 2 giờ |
| Kiểm thử cảnh báo, làm mới và lập bảng ước tính | 2 giờ |
| **Tổng** | **8 giờ 30 phút** |
