# Video demo · Operations dashboard for the Learner Lab

**Trần Hữu Thành Đô · 24110012 · Đề tài 655**

Bản nộp riêng ngày 28/12/2026 là **AWS-24110012.mp4**. Video dài 09:39,63, dưới giới hạn 10 phút khoảng 20 giây. Phụ đề tiếng Việt đã gắn trực tiếp vào hình.

## Mục lục video

| Mốc bắt đầu | Nội dung trình bày | Điểm cần quan sát |
|---|---|---|
| 00:00 | Mục tiêu | Tài nguyên đang chạy, chi phí và cảnh báo ngân sách. |
| 00:36 | CloudFormation | Hai stack phục vụ thu thập, cung cấp dữ liệu và gửi email. |
| 00:59 | EventBridge | Lịch kiểm kê 15 phút gọi Lambda Inventory. |
| 01:33 | [Kiến trúc](bao-cao-tong-ket.md#kiến-trúc) | Luồng thu thập tách khỏi luồng đọc qua API Gateway và Lambda Reader. |
| 02:13 | [Hai chu kỳ tự động](evidence/week4-cadence.json) | Hai lượt 03:21:10 và 03:36:10 UTC cách nhau 900 giây. |
| 02:43 | Mốc ban đầu | EC2 đã dừng. Chạy Test để kiểm kê ngay, không chờ lịch. |
| 03:56 | Dashboard | [Thẻ EC2 lúc 04:05](evidence/demo-0405.png) hiển thị 0 máy. |
| 04:27 | Bật EC2 | Kiểm kê lần hai sau khi máy chuyển sang Running. |
| 05:06 | DynamoDB | Truy vấn `INV#us-east-1#EC2` và `LATEST` để đọc bản ghi mới nhất. |
| 05:44 | Làm mới | [Thẻ lúc 06:00](evidence/demo-0600.png) hiển thị 1 máy và trạng thái chạm ngưỡng. |
| 06:21 | [Email EC2](Tuan-4-Canh-bao-email-EC2.md) | Đối chiếu số máy, ngưỡng và thời điểm trong thư. |
| 06:38 | Kiểm thử chống trùng | Đầu vào mô phỏng 0 → 1 → 2 → 0 → 1 tạo hai tin SQS. |
| 07:11 | CloudWatch | Bốn alarm. Dùng trạng thái thử của Inventory để kiểm tra đường gửi thư. |
| 08:00 | Chi phí | Bảng và biểu đồ theo ngày. Tổng chi phí tháng được so với ngưỡng trên giá trị gốc. |
| 08:24 | Bảo mật | S3 riêng tư, URL ký có hạn và xác thực token tại API. |
| 08:45 | Dừng máy | Khoảng 08:51–09:13 không có lời thuyết minh. Sau khi kiểm kê lại, [thẻ lúc 09:16](evidence/demo-0916.png) về 0 máy. |
| 09:21 | Kết luận | Tóm tắt kiểm kê, chi phí, cảnh báo và kiểm soát truy cập. |

## Minh chứng bổ sung khi phản biện

- **Vì sao làm mới liên tục không làm tăng số lượt gọi Cost Explorer?** Reader lấy snapshot từ DynamoDB. [Mười lần làm mới](evidence/final-aws-27-12.json) đều trả 200, bộ đếm trước và sau bằng 2.
- **Kiểm tra quyền truy cập thế nào?** [Thiếu tham số](evidence/week4-snapshot.json) trả 400. Sau [đổi token](evidence/live655-token.jpg), token cũ trả 401, token mới trả 200.
- **Vì sao đổi lịch Cost?** [T08](bien-ban-t08.md) cho thấy SCP từng chặn giải mã. [Lượt 12:00](evidence/cost-noon-28-12.png) thành công trong phiên Lab. Đổi giờ không làm thay đổi chính sách quyền.
- **Đã chi thật 10 USD chưa?** Ngưỡng 10 USD dùng dữ liệu mô phỏng. [Bảng chi phí](chi-phi-thang.md) tách mức dùng Academy, giá trị Cost Explorer và dự toán vận hành.
