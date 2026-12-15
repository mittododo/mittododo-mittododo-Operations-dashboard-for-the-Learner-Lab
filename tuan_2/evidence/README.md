# Minh chứng Tuần 2

- [Ảnh dashboard sau khi làm mới trên Edge](dashboard-da-tai-2026-12-15.jpg), chụp khoảng 13:41 ngày 15/12/2026 (UTC+07). Ảnh hiển thị bốn thẻ nguồn, thời điểm cập nhật, trạng thái cảnh báo EC2 và một dòng chi phí ước tính của ngày 15/12 UTC. Ô token đã được xóa trước khi chụp.
- [Kiểm thử AWS bổ sung ngày 15/12](2026-12-15-aws-followup.md) gồm lượt làm mới trên Edge, lịch sử có 16 snapshot, đầu ra lịch EventBridge và SNS theo ID lượt thử. [Kết quả JSON](2026-12-15-aws-followup.json)
- [Kết quả AWS và bảng đối chiếu 10 lần làm mới](2026-12-15-aws-10-refresh.md) ghi kết quả EventBridge, DynamoDB, REST API, S3, SNS và số lượt gọi Cost Explorer trong phép thử.
- [JSON kết quả AWS](2026-12-15-week2-evidence.json) lưu request ID, trạng thái HTTP, bản ghi CloudWatch và kết quả từng nhóm kiểm tra do `verify.py` thu thập.
- [Log local](2026-12-15-refresh-offline.txt) ghi 10 lượt gọi hàm đọc với DynamoDB mô phỏng. Tất cả trả HTTP 200 và không khởi tạo client Cost Explorer.
