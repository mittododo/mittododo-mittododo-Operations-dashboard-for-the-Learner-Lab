# Kế hoạch tuần 2

Mục tiêu là có luồng thu thập và đọc dữ liệu đầu tiên chạy được trong Learner Lab, kèm kết quả xác minh quyền và bằng chứng kiểm thử.

| Công việc | Dự kiến | Kết quả để kiểm tra |
| --- | ---: | --- |
| Xác minh quyền và phạm vi dữ liệu | 1,5 giờ | Bảng kết quả từng API dưới `LabRole`, có thời điểm, vùng hoặc phạm vi và mã lỗi nếu có. |
| Làm Lambda thu thập, DynamoDB và lịch EventBridge | 3 giờ | Có snapshot chạy theo lịch hoặc ghi rõ phần bị chặn. Chi phí dùng lịch riêng và có log đếm lượt gọi. |
| Làm API và giao diện tối thiểu | 2 giờ | Giao diện hiển thị biểu đồ tài nguyên, chi phí, trạng thái cảnh báo và lần cập nhật cuối. Kiểm thử request validator của REST API Gateway và xác thực bearer token trong Lambda. |
| Kiểm tra cảnh báo, làm mới và lập bảng ước tính | 2 giờ | Log thử vượt ngưỡng và giữ trên ngưỡng. Ghi độ trễ khi refresh nhiều lần. Lập bảng so sánh chi phí theo tải. |
| **Tổng kế hoạch** | **8,5 giờ** | Thời gian dự kiến cho tuần 2. |

## Tiêu chí kiểm thử

- Kiểm thử phân phối một tệp HTML từ S3 riêng tư qua URL ký trước, kiểm tra hết hạn và CORS. Đối chiếu hai đường đọc DynamoDB gồm snapshot mới nhất và lịch sử theo khoảng ngày. [Thiết kế và tiêu chí S3/DynamoDB](thiet-ke-s3-dynamodb.md).

- Ghi kết quả thật của từng API chạy bằng Lambda với `LabRole`. Ghi vùng hoặc phạm vi, thời điểm, mã lỗi và số lượng khi truy vấn thành công. Lưu một lần chạy EventBridge theo lịch và thời điểm snapshot tương ứng trong DynamoDB.
- Thử bốn trường hợp của `GET /summary` gồm thiếu tham số, sai giá trị tham số, thiếu hoặc sai token và yêu cầu hợp lệ. Đối chiếu mã phản hồi và tầng xử lý theo [ma trận nghiệm thu](yeu-cau-va-tieu-chi.md).
- Thử ít nhất 10 yêu cầu làm mới liên tiếp. Ghi mã phản hồi, độ trễ từng lượt và đối chiếu thời điểm với log Lambda để xác minh luồng đọc không phát sinh lượt gọi Cost Explorer.
- Thử chuỗi dưới ngưỡng, vượt ngưỡng, tiếp tục trên ngưỡng, trở về dưới rồi vượt lại. Kiểm tra số thông báo SNS và ghi rõ kết quả thực nghiệm.
- Lập bảng ước tính theo tháng cho Lambda, API Gateway, DynamoDB, S3, EventBridge, SNS và các lượt gọi Cost Explorer. Ghi giả định về lượt đọc, lượt ghi và dung lượng. So sánh DynamoDB theo yêu cầu với dung lượng cấp trước trên cùng mức tải.
