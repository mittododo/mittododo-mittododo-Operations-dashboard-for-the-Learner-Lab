# Bảng điều khiển vận hành AWS Learner Lab

**28/12 · Bản sau nghiệm thu chiều** · [Báo cáo nộp](tuan_4/bao-cao-nop.md) · [Mở lại Lab và đổi token](tuan_4/van-hanh.md). Hai lịch tạm dừng trước End Lab. Các mốc dưới đây thuộc các lần kiểm tra trước.


**Sinh viên** — Trần Hữu Thành Đô  
**Nhóm đề tài** — Monitoring & Operations

**Đề tài 655 · Operations dashboard for the Learner Lab**

Dashboard hiển thị EC2, RDS, SageMaker, EKS và chi phí tài khoản. Tại `us-east-1`, người dùng có thể xem tên, ID, loại EC2 đang chạy và nhận email khi số máy chạm ngưỡng hoặc chi phí lũy kế tháng đạt 10 USD.

**[Nghiệm thu 28/12](tuan_4/nghiem-thu-28-12.md)** · Dashboard S3 có ba biểu đồ, đã đọc 143 lượt EC2 qua hai trang. Email khớp snapshot, máy demo đã dừng. [Lịch Cost chính lúc 12:00](tuan_4/evidence/cost-noon-28-12.png) tự chạy thành công sau khi chuyển từ 08:30 sang 12:00 giờ Việt Nam.

[Chạy và kiểm tra dự án](tuan_4/van-hanh.md) · [Minh chứng demo](tuan_4/README.md#video-demo) · [Sơ đồ kiến trúc](tuan_4/bao-cao-tong-ket.md#kiến-trúc)

| Tài liệu | Nội dung |
| --- | --- |
| [Nghiệm thu Tuần 4](tuan_4/README.md) | Dashboard, email, minh chứng kiểm thử và bàn giao. |
| [Hồ sơ tuần 1](tuan_1/README.md) | Kết quả đã ghi nhận, kiến trúc dự kiến và các mốc Git. |
| [Hồ sơ Tuần 2](tuan_2/README.md) | Bảng nghiệm thu, hướng dẫn triển khai và kết quả kiểm thử AWS. |
| [Hồ sơ Tuần 3](tuan_3/README.md) | Kiểm thử hồi quy, giám sát Lambda và đối chiếu hai lượt EventBridge. |
| [Kế hoạch Tuần 3](tuan_2/09-week3-plan.md) | Xác minh lịch chạy, giám sát CloudWatch và kiểm thử hồi quy. |
| [Nguồn dữ liệu](docs/data-sources.md) | API AWS, cách đếm tài nguyên và cách xử lý lỗi quyền hoặc dữ liệu cũ. |
| [Yêu cầu và tiêu chí nghiệm thu](tuan_1/yeu-cau-va-tieu-chi.md) | Phạm vi dashboard và cách kiểm tra từng chức năng. |
| [Hướng dẫn kiểm tra nền tảng](tuan_1/huong-dan-kiem-tra-nen-tang.md) | Cách đối chiếu Learner Lab và mẫu S3 có thể tái sử dụng. |
| [Kiểm tra Learner Lab](tuan_1/kiem-tra-learner-lab.md) | Kết quả kiểm tra `LabRole` và S3 tại `us-east-1` ngày 08/12/2026. |
| [Sơ đồ kiến trúc](tuan_1/diagrams/kien-truc-tuan-1.svg) | Luồng thu thập, cảnh báo và phục vụ dashboard. |
| [Ảnh minh chứng](tuan_1/evidence/README.md) | Kết quả đối chiếu IAM và S3 trực tiếp trên AWS Console. |
| [Kế hoạch tuần 2](tuan_1/09-week2-plan.md) | Trình tự triển khai, thời lượng dự kiến và tiêu chí kiểm thử. |
| [Nhật ký tuần 1](tuan_1/10-week1-assignment-and-time.md) | Công việc sinh viên trực tiếp thực hiện và minh chứng. |

## Kết quả Tuần 2

- Đã đối chiếu bốn snapshot trong DynamoDB từ cùng một sự kiện EventBridge. AWS CLI xác nhận lịch kiểm kê được bật ở chu kỳ 15 phút. API lịch sử trả 16 snapshot cho ngày kiểm thử. [Minh chứng AWS](tuan_2/evidence/2026-12-15-aws-followup.md)
- Dashboard trên S3 riêng tư gọi REST API và hiển thị đủ bốn nhóm tài nguyên cùng bảng chi phí. Hai thông báo SNS từ ca thử ngưỡng mô phỏng được nhận qua SQS và khớp ID lượt thử. [Ảnh dashboard](tuan_2/evidence/dashboard-da-tai-2026-12-15.jpg) · [Kết quả SNS](tuan_2/evidence/2026-12-15-aws-followup.json)
- Cả 10 lần làm mới trả HTTP `200` và khớp request ID với CloudWatch. Ghi nhận 0 lượt gọi Cost Explorer trong 4,331 giây. [Bảng đối chiếu](tuan_2/evidence/2026-12-15-aws-10-refresh.md)

[Xem commit Tuần 2](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/commit/e7a953bc543e3b9c0fc722ab01e31e3bf303bd66) · [Bảng chi phí tháng](tuan_2/chi-phi-thang.md) · [Worklog](tuan_2/worklog.md)

## Kết quả Tuần 3

- Đối chiếu hai lượt EventBridge cách nhau 15 phút với DynamoDB và API lịch sử. Cả tám snapshot khớp theo nguồn và thời điểm.
- Dashboard S3 hiển thị dữ liệu thật. 10/10 lượt làm mới trả 200 và ghi nhận 0 lượt gọi Cost Explorer trong cửa sổ đo. SQS nhận đúng hai thông báo SNS của ca thử.
- Đã ghi số lượt gọi, lỗi và thời lượng ba Lambda trong CloudWatch. 12/12 kiểm thử cục bộ đạt.

[Báo cáo Tuần 3](tuan_3/bao-cao-nop.md) · [Ảnh và dữ liệu AWS](tuan_3/evidence/README.md) · [Worklog Tuần 3](tuan_3/worklog.md)

## Kết quả Tuần 4

- Dashboard hiển thị tên, ID và loại máy EC2 đang chạy. Ngày 27/12, API và DynamoDB cùng ghi nhận số máy giảm từ 1 về 0 sau khi dừng máy demo.
- Gmail nhận cảnh báo khi EC2 thật chạm ngưỡng 1 máy. Với ngưỡng chi phí 10 USD, hai lần gọi gửi thử cùng khóa tạo một thư. Chi phí thực tế vẫn dưới ngưỡng.
- [Điều tra T08](tuan_4/bien-ban-t08.md) ngày 27/12 xác nhận chính sách kiểm soát dịch vụ (SCP) chặn `kms:Decrypt` trong các mốc lỗi ngày 19–20/12. Inventory đã thu lại dữ liệu. Lịch thử Cost lúc 19:28 ngày 27/12 tạo snapshot khớp API. Lịch cũ 08:30 gặp giới hạn SCP. Từ 28/12, lịch chính chạy lúc 12:00 trong phiên Lab đã được kiểm chứng.
- [25/25 ca kiểm thử cục bộ](tuan_4/evidence/local-tests-27-12.txt) đạt. [Cả hai lịch đã được tạm dừng rồi bật lại](tuan_4/evidence/final-aws-27-12.json). Hai vùng đã kiểm kê đều có 0 EC2 đang chạy khi kết thúc phiên Lab.

[Báo cáo Tuần 4](tuan_4/bao-cao-tong-ket.md) · [Kết quả AWS ngày 27/12](tuan_4/evidence/aws-27-12.json) · [Chi phí và bàn giao](tuan_4/ban-giao.md)
