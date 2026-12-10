# Yêu cầu và tiêu chí nghiệm thu

**Sinh viên** — Trần Hữu Thành Đô  
**Phạm vi thử nghiệm** — AWS Academy Learner Lab, ưu tiên `us-east-1`

## Phạm vi dashboard

Người dùng cần biết tài nguyên nào đang hoạt động, chi phí ước tính gần nhất và cảnh báo nào đã được kích hoạt. Đợt thử đầu tiên giới hạn kiểm kê theo một vùng. Chi phí hiển thị theo phạm vi mà Cost Explorer cho phép đọc, kèm đơn vị tiền, kỳ dữ liệu và thời điểm cập nhật.

| Hạng mục | Tiêu chí kiểm tra khi triển khai |
| --- | --- |
| Kiểm kê tài nguyên | EC2, RDS, SageMaker và EKS hiển thị số lượng theo quy ước trong [tài liệu nguồn dữ liệu](../docs/data-sources.md). Kiểm tra riêng kết quả rỗng, lỗi quyền và dữ liệu cũ. |
| Chi phí ước tính | Hiển thị giá trị, đơn vị tiền, thời điểm cập nhật và trạng thái ước tính. Kết quả lỗi hoặc chưa có dữ liệu được hiển thị rõ. |
| Làm mới dashboard | Dùng dữ liệu đã lưu trong DynamoDB. Thử 10 lần làm mới liên tiếp, ghi độ trễ và kiểm tra log để xác nhận chuỗi thao tác này không gọi Cost Explorer. |
| Kiểm tra tại REST API Gateway | `GET /summary` bật request validator cho `region`, `startDate` và `endDate`. Thử thiếu hoặc để trống một tham số. Gateway trả `400` và Lambda đọc không được gọi. |
| Xác thực và kiểm tra giá trị tại Lambda | Nếu các tham số bắt buộc đã có, Lambda xác thực bearer token và kiểm tra vùng hỗ trợ, định dạng ngày và thứ tự ngày. Thử token thiếu hoặc sai (`401`), giá trị tham số sai với token hợp lệ (`400`) và yêu cầu hợp lệ (`200`). Đối chiếu log để xác nhận yêu cầu bị từ chối không đọc DynamoDB. |
| Cảnh báo SNS | Gửi khi trạng thái chuyển từ dưới ngưỡng sang chạm hoặc vượt ngưỡng. Thử giữ trên ngưỡng để kiểm tra thông báo không lặp. |
| Cấu hình Learner Lab | Dùng `LabRole` có sẵn cho Lambda. Gắn tag `Project` và `Owner` trên tài nguyên hỗ trợ tag. Kiểm tra quyền thực tế theo từng API. |
| Ước tính chi phí vận hành | Dùng cùng giả định về lượt đọc, lượt ghi và dung lượng khi so sánh DynamoDB theo yêu cầu với dung lượng cấp trước. |

Với tham số query, validator kiểm tra tham số có mặt và không rỗng. Lambda kiểm tra định dạng và ý nghĩa của giá trị. [Request validation cho REST API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-method-request-validation.html).

Các tiêu chí trên dùng cho bước triển khai và kiểm thử. [Biên bản tuần 1](kiem-tra-learner-lab.md) ghi riêng những quan sát đã có trên AWS.
