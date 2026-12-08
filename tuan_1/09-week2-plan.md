# Kế hoạch tuần 2

Mục tiêu là có luồng thu thập và đọc dữ liệu đầu tiên chạy được trong Learner Lab, kèm kết quả xác minh quyền và bằng chứng kiểm thử.

| Công việc | Dự kiến | Kết quả để kiểm tra |
| --- | ---: | --- |
| Xác minh quyền và phạm vi dữ liệu | 1,5 giờ | Bảng kết quả từng API dưới `LabRole`, có thời điểm, vùng hoặc phạm vi và mã lỗi nếu có. |
| Làm Lambda thu thập, DynamoDB và lịch EventBridge | 3 giờ | Có snapshot chạy theo lịch hoặc ghi rõ phần bị chặn. Chi phí dùng lịch riêng và có log đếm lượt gọi. |
| Làm API và giao diện tối thiểu | 2 giờ | Giao diện hiển thị số lượng, chi phí và lần cập nhật cuối. Kiểm tra token, tham số và trạng thái nguồn lỗi. |
| Kiểm tra cảnh báo, làm mới và lập bảng ước tính | 2 giờ | Log thử vượt ngưỡng và giữ trên ngưỡng. Ghi độ trễ khi refresh nhiều lần. Lập bảng so sánh chi phí theo tải. |
| **Tổng kế hoạch** | **8,5 giờ** | Thời gian dự kiến cho tuần 2. |

## Tiêu chí kiểm thử

- Thử ít nhất 10 yêu cầu làm mới liên tiếp. Ghi thời gian phản hồi và đối chiếu log để xác minh không phát sinh lượt gọi Cost Explorer từ các yêu cầu này.
- Thử chuỗi dưới ngưỡng, vượt ngưỡng, tiếp tục trên ngưỡng, trở về dưới rồi vượt lại. Kiểm tra số thông báo SNS và ghi rõ kết quả thực nghiệm.
- Lập bảng ước tính theo tháng cho Lambda, API Gateway, DynamoDB, S3, EventBridge, SNS và các lượt gọi Cost Explorer. Ghi giả định về lượt đọc, lượt ghi và dung lượng. So sánh DynamoDB theo yêu cầu với dung lượng cấp trước trên cùng mức tải.
