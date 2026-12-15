# Worklog tuần 2

| Ngày | Công việc | Căn cứ | Thời lượng |
| --- | --- | --- | --- |
| 15/12/2026 | Kiểm tra trạng thái repo và Learner Lab, xây bộ thu thập snapshot, REST API, giao diện S3, SNS và script kiểm thử. | Mã nguồn và bộ kiểm tra trong thư mục này. | Phiên hỗ trợ. |
| 15/12/2026 | Kiểm thử 10 lượt đọc local và chuẩn bị gói CloudShell. | [Đầu ra kiểm thử local](evidence/2026-12-15-refresh-offline.txt). | Phiên hỗ trợ. |
| 15/12/2026, trước lượt triển khai AWS | Tải gói Tuần 2 lên CloudShell để triển khai. | Tệp ZIP hiện diện trong CloudShell và khớp SHA-256. | Sinh viên thực hiện. Chưa xác nhận số phút. |
| 15/12/2026 | Triển khai stack CloudFormation, đưa HTML lên S3 riêng tư và kiểm tra lần chạy EventBridge ghi snapshot vào DynamoDB. | [Kết quả AWS](evidence/2026-12-15-aws-10-refresh.md). | Phiên hỗ trợ. Chưa đo riêng. |
| 15/12/2026 | Thử API nguồn, REST API, quyền truy cập HTML trên S3 và cảnh báo qua SNS/SQS. | [JSON kết quả AWS](evidence/2026-12-15-week2-evidence.json). | Phiên hỗ trợ. Chưa đo riêng. |
| 15/12/2026 | Đo 10 lần làm mới liên tiếp và đối chiếu log CloudWatch. | [Bảng đối chiếu](evidence/2026-12-15-aws-10-refresh.md). | 4.331 giây chạy phép thử tự động. |
| 15/12/2026, sau lượt kiểm thử | Chuyển lịch kiểm kê về 15 phút và lưu kết quả AWS vào hồ sơ Tuần 2. | Quy tắc EventBridge báo `ENABLED` và `rate(15 minutes)`. | Phiên hỗ trợ. Chưa đo riêng. |
| 15/12/2026 | Kiểm tra API lịch sử với ngày có snapshot và xác minh hai lịch EventBridge. | [Kiểm thử AWS bổ sung](evidence/2026-12-15-aws-followup.md). | Phản hồi API 1,5395 giây. |
| 15/12/2026 | Mở dashboard trên Edge và xác minh dữ liệu hiển thị sau khi làm mới. | [Trạng thái trình duyệt](evidence/2026-12-15-aws-followup.json). | Có mốc hoàn tất. |
| 15/12/2026 | Chạy lại ca SNS và lọc hai thông báo theo ID chính xác của lượt thử. | [Kết quả SNS](evidence/2026-12-15-aws-followup.json). | Khoảng 5 giây chạy thử. |
| 15/12/2026 | Rà soát điều kiện đạt của script và lập bảng ước tính chi phí theo hai kịch bản tải. | [Script xác minh](verify.py) và [bảng chi phí](chi-phi-thang.md). | Phiên hỗ trợ. Chưa đo riêng. |

## Thời lượng theo nhóm công việc

| Nhóm việc | Thời lượng kế hoạch | Thời lượng sinh viên xác nhận |
| --- | ---: | --- |
| Xác minh quyền và phạm vi dữ liệu | 1 giờ 30 phút | Chưa xác định |
| Thiết lập Lambda thu thập, DynamoDB và EventBridge | 3 giờ | Chưa xác định |
| REST API và dashboard, gồm kiểm thử trình duyệt và lịch sử | 2 giờ | Chưa xác định |
| Kiểm thử cảnh báo, làm mới và lập bảng ước tính | 2 giờ | Chưa xác định |
| **Tổng** | **8 giờ 30 phút** | **Chưa xác định** |

