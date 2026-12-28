# Tuần 4 · Operations dashboard for the Learner Lab

**Đề tài 655 · Trần Hữu Thành Đô · MSSV 24110012**

AWS Academy Learner Lab · us-east-1 · 28/12/2026

Em đã kiểm tra luồng từ lịch EventBridge đến dashboard S3, xử lý sự cố T08 và thử cảnh báo qua email. Bản demo **AWS-24110012.mp4** dài **09:39,63**, nộp riêng. [Mục lục video](demo.md) · [Sơ đồ kiến trúc](bao-cao-tong-ket.md#kiến-trúc)

## Kết quả theo năm đầu việc

1. **Điều tra T08.** Em đối chiếu [178 mốc Inventory và 2 mốc Cost](evidence/Tuan_4_T08_ket_qua.csv). Trong cửa sổ 19–20/12, 271 lỗi Lambda trùng hàm và phút với 271 lượt SCP từ chối `kms:Decrypt`. Không có Request ID chung để ghép từng sự kiện. [Lịch Cost mới lúc 12:00](evidence/cost-noon-28-12.png) chạy tự động thành công trong phiên Lab. [Biên bản](bien-ban-t08.md)
2. **Kiểm thử.** Hai lượt Inventory cách nhau 900 giây, [8/8 snapshot](evidence/week4-cadence.json) khớp giữa Lambda, DynamoDB và API. Ngày 27/12, [10/10 lần làm mới](evidence/final-aws-27-12.json) trả 200 trong 430–461 ms, bộ đếm Cost Explorer giữ ở 2. [Bộ kiểm thử ngoại tuyến](evidence/verify-655.txt) đạt 37/37 ca gồm 11 hồi quy, 6 giao diện, 9 thông báo, 6 quản lý lịch và 5 vận hành.
3. **Chi phí.** Em chọn DynamoDB on-demand do tải thưa. Với 300 lượt làm mới, 10 giờ chạy máy demo, ổ gp3 8 GiB và bốn alarm tính đủ giá, dự toán là **1,60 USD/tháng**. [Academy ngày 28/12](evidence/end28.png) hiển thị **0,20/50 USD** cho toàn Lab. [So sánh hai chế độ DynamoDB](chi-phi-thang.md)
4. **Báo cáo và demo.** Em quay và thuyết minh luồng EC2 **0 → 1 → 0**. Dashboard có biểu đồ chi phí và [lịch sử EC2 qua hai trang](evidence/page143.png). [Ảnh và kết quả đối chiếu](nghiem-thu-28-12.md)
5. **Bàn giao.** Phiên chiều 28/12 ghi nhận máy demo dừng, hai vùng có 0 EC2 chạy, bốn alarm OK và hai lịch DISABLED trước End Lab. Giữ hai stack, bucket và ổ đĩa để bảo vệ. Buổi tối, dashboard ghi nhận 0 EC2 tại us-east-1 lúc 19:29:21 giờ Việt Nam. Sau buổi quay, Academy hiển thị Terminated và đồng hồ 00:00. [Kiểm kê và phạm vi xác nhận](ban-giao.md)

## Phạm vi kiểm chứng

| Hạng mục | Kết quả |
|---|---|
| Cảnh báo tài nguyên | [EC2 thật](Tuan-4-Canh-bao-email-EC2.md) có thư khi đạt 1 máy. Chuỗi mô phỏng 0 → 1 → 2 → 0 → 1 tạo hai tin SQS. Ngưỡng RDS, SageMaker và EKS đã thử ngoại tuyến. |
| Cảnh báo chi phí | Dữ liệu thử 9,99 → 10 → 11 USD trên AWS tạo [một thư tại 10 USD](evidence/email-cost-10usd.jpg). |
| CloudWatch | [Bốn alarm](evidence/live655-alarm.jpg) theo dõi Inventory, Cost, Relay và API 5XX. Đặt trạng thái thử cho Inventory đã tạo [thư báo lỗi](evidence/live655-inbox.jpg). |
| Truy cập | [API thiếu tham số](evidence/week4-snapshot.json) trả 400. [Token cũ và mới](evidence/live655-token.jpg) lần lượt trả 401 và 200. Token thử có hạn 24 giờ. S3 bật cả bốn tùy chọn chặn công khai. |
| Triển khai | [Hai stack hiện hữu](evidence/live655-deploy.jpg) cập nhật thành công. Chức năng tạo bucket mới được thử bằng mô phỏng. |

## Phân công và AI hỗ trợ

Em chọn tình huống và ngưỡng cảnh báo, tham gia đối chiếu T08, xác nhận đăng ký SNS, quay và thuyết minh video, rà soát kết quả và quản lý phiên bản. ChatGPT/Codex hỗ trợ sửa mã, triển khai, chạy kiểm thử, phân tích log, kiểm tra email, tổng hợp báo cáo, làm phụ đề và xử lý âm thanh. Claude hỗ trợ rà soát theo tiêu chí. Em dùng JSON, CSV, ảnh AWS và thư nhận được để kiểm chứng kết quả.

[Nhật ký cá nhân](worklog.md) · [Báo cáo tổng kết](bao-cao-tong-ket.md) · [Hướng dẫn mở lại Lab](van-hanh.md) · [Mã nguồn](../tuan_2/)
