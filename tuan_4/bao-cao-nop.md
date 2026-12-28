# Tuần 4 · Operations dashboard for the Learner Lab

**Đề tài 655 · Trần Hữu Thành Đô · 24110012**  
AWS Academy Learner Lab · us-east-1 · 28/12/2026

## Kết quả nghiệm thu

Dashboard S3 riêng tư hiển thị số lượng, lịch sử và chi phí. Lambda Inventory kiểm kê bốn dịch vụ mỗi 15 phút khi lịch bật. Lambda Cost chạy lúc 12 giờ Việt Nam. Nút Làm mới chỉ đọc dữ liệu đã lưu trong DynamoDB.

| Hạng mục | Kết quả và minh chứng |
|---|---|
| T08 | [Đối chiếu](bien-ban-t08.md) cho thấy 271 lỗi Lambda trùng hàm và phút với 271 lượt SCP từ chối giải mã. [Lịch Cost chính](nghiem-thu-28-12.md) đã chạy trong phiên Lab. |
| Hạ tầng | [Hai stack cập nhật thành công](evidence/live655-deploy.jpg), S3 bật cả bốn chặn truy cập công khai. HTML trên S3 khớp mã triển khai, API trả 200. |
| Ngưỡng | [Dashboard](evidence/live655-dashboard.jpg) ghi nhận 1 EC2, RDS, SageMaker và EKS đều bằng 0. Ba luồng mới đã kiểm thử bằng dữ liệu giả lập ngoại tuyến. Chưa tạo tài nguyên thật để vượt ngưỡng. |
| Lỗi hệ thống | [Bốn alarm](evidence/live655-alarm.jpg) theo dõi Inventory, Cost, Relay và API. Đặt trạng thái thử cho Inventory. [Gmail nhận thư](evidence/live655-inbox.jpg) khớp mốc 16:49:54 giờ Việt Nam. Không tạo lỗi Lambda thật. |
| Truy cập | [Sau khi đổi token](evidence/live655-token.jpg), API trả 401 với token cũ và 200 với token mới. Hạn dùng 24 giờ. |
| Chi phí | [Bảng và biểu đồ](evidence/live655-cost.jpg) hiển thị 0.0000 USD cho các giá trị rất gần 0. Ngưỡng tháng vẫn so trên số gốc. [Dự toán](chi-phi-thang.md) khoảng 1,60 USD/tháng nếu tính đủ giá bốn alarm, chưa tính biến động theo lưu lượng. |

**37 ca ngoại tuyến đạt** gồm 11 ca hồi quy, 6 giao diện, 9 thông báo, 6 quản lý lịch và 5 vận hành. Công cụ tạo bucket đã thử bằng mô phỏng. Đợt triển khai dùng lại bucket hiện hữu.

## Bàn giao

[Bản xem trước](evidence/live655-preview.jpg) liệt kê hai stack, bucket, máy demo và ổ đĩa. Máy demo sau đó đã dừng. Hai vùng kiểm tra đều có 0 EC2 đang chạy. Hai lịch đã tạm dừng trước End Lab. Không xóa tài nguyên trước bảo vệ.

[Hướng dẫn mở lại](van-hanh.md) · [Kiến trúc và lựa chọn thiết kế](bao-cao-tong-ket.md) · [Kiểm thử](evidence/verify-655.txt) · [Nhật ký](worklog.md)

Sinh viên xác nhận 4 giờ cho T08 và quay demo cộng lại. AI hỗ trợ cập nhật mã, chạy kiểm thử, triển khai, đối chiếu email và dựng thêm ba cảnh minh chứng. Video nộp riêng trong tệp AWS-655-demo.mp4.
