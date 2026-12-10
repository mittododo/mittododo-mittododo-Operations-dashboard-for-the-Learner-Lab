# Thiết kế phân phối giao diện S3 và lưu dữ liệu DynamoDB

Thiết kế chốt cho bản demo đầu tiên ở `us-east-1`. Phần kiểm thử triển khai thuộc tuần 2. [Biên bản hiện trạng AWS](kiem-tra-learner-lab.md).

## Phân phối giao diện từ bucket S3 riêng tư

1. Dùng bucket S3 hiện có và giữ cả bốn thiết lập **Block Public Access**. Đóng gói giao diện thành một tệp `dashboard/index.html` chứa HTML, CSS và JavaScript. Khi tải lên trong tuần 2, đặt `Content-Type: text/html; charset=utf-8`, `Content-Disposition: inline` và `Cache-Control: no-store`.
2. Trong phiên demo, người vận hành tạo một URL ký trước cho `GetObject` của đúng tệp, qua điểm cuối S3 HTTPS theo vùng. Đặt hạn tối đa 15 phút. Lệnh dự kiến trong phiên demo là `aws s3 presign s3://learner-lab-ops-dashboard-w1-2b7e1a/dashboard/index.html --expires-in 900 --region us-east-1`. URL có thể hết hiệu lực sớm hơn nếu thông tin xác thực tạm của Learner Lab hết hạn. Giữ URL trong phiên demo và định cấu hình trang với `Referrer-Policy: no-referrer` qua thẻ `meta name="referrer"` có nội dung `no-referrer`. Gói giao diện không gọi tài nguyên bên thứ ba.
3. Trình duyệt dùng URL ký trước để mở giao diện. Người dùng nhập bearer token cho API trong phiên demo. JavaScript giữ token trong bộ nhớ và gửi qua header `Authorization` đến `GET /summary`. Tệp HTML chỉ chứa giao diện và địa chỉ API, còn dữ liệu trả về theo xác thực của API.
4. Cho phép đúng origin của URL S3 đã tạo trong cấu hình CORS của REST API Gateway. Cho phép preflight `OPTIONS` và header `Authorization`. Áp dụng `Access-Control-Allow-Origin` cho phản hồi Lambda proxy và các lỗi do Gateway sinh ra, gồm lỗi thiếu tham số `400`. Giữ mã phản hồi `401` khi token thiếu hoặc sai.

**Tiêu chí kiểm thử tuần 2.** Mở URL ký trước trong cửa sổ riêng tư để kiểm tra HTML hiển thị đúng MIME type. Thử URL object bỏ query ký và URL đã hết hạn để xác nhận truy cập bị từ chối. Sau đó kiểm tra preflight, lỗi `400` khi thiếu tham số, lỗi `401` khi token sai và `200` với yêu cầu hợp lệ. Dùng origin khác để xác nhận trình duyệt không được phép đọc phản hồi. Hoàn tất đối chiếu quyền `s3:PutObject` và `s3:GetObject` của phiên demo trước khi kết luận phương án chạy được.

- [S3 URL ký trước và thời hạn xác thực tạm](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)
- [CORS cho REST API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/how-to-cors.html)
- [Gateway responses cho lỗi kiểm tra yêu cầu](https://docs.aws.amazon.com/apigateway/latest/developerguide/supported-gateway-response-types.html)

## Mô hình DynamoDB

Dùng một bảng với `PK` và `SK` kiểu chuỗi. Bắt đầu bằng chế độ on-demand và ghi số lượt đọc, ghi để so sánh với provisioned ở bước ước tính. Bản đầu truy vấn trực tiếp bảng chính.

| Phạm vi | `PK` | `SK` | Dữ liệu |
| --- | --- | --- | --- |
| Kiểm kê một nguồn theo vùng | `INV#us-east-1#EC2`, tương tự cho RDS, SageMaker và EKS | `LATEST` | Snapshot thành công mới nhất, có `versionKey`, `observedAt` và số đếm theo dịch vụ. |
| Lịch sử kiểm kê | Cùng khóa theo vùng và nguồn | `SNAP#<scheduledAt UTC>#<eventId>` | Snapshot thành công theo lần chạy. |
| Chi phí theo tháng | `COST#<scope>#2026-12` | `LATEST` hoặc `SNAP#<scheduledAt UTC>#<eventId>` | Bản cache theo kỳ, có số tiền theo ngày, đơn vị tiền và thời điểm lấy. `scope` là nhãn phạm vi được xác minh, ví dụ `LAB_ACCOUNT`. |
| Lần thử gần nhất | Cùng `PK` của nguồn kiểm kê hoặc chi phí | `LAST_ATTEMPT` | Trạng thái `OK`, `EMPTY`, `PARTIAL` hoặc `ERROR`, mã lỗi và thời điểm. |
| Trạng thái ngưỡng | Cùng `PK` của nguồn áp dụng | `ALERT#<metric>` | Trạng thái ngưỡng và phiên bản đã đánh giá cho luồng SNS. |

### Các đường đọc

- **Bản mới nhất.** `GetItem(PK="INV#us-east-1#EC2", SK="LATEST")` lấy số đếm EC2. Đọc thêm `LAST_ATTEMPT` để phân biệt dữ liệu thành công mới nhất với lần thử gần nhất. `GET /summary` có thể dùng `BatchGetItem` cho các nguồn và kỳ chi phí cần đọc. Xử lý `UnprocessedKeys` bằng thử lại có giới hạn và báo rõ nguồn thiếu dữ liệu. Mỗi tháng giao với khoảng ngày dùng cache `COST#<scope>#<yyyy-mm>/LATEST`; bỏ những ngày nằm ngoài khoảng yêu cầu.
- **Lịch sử.** Với EC2, lấy `PK = INV#us-east-1#EC2` và `SK BETWEEN "SNAP#2026-12-10T00:00:00.000Z" AND "SNAP#2026-12-11T00:00:00.000Z"`. Mọi khóa snapshot có hậu tố `#<eventId>`, nên snapshot đúng mốc cuối lớn hơn giới hạn trên và bị loại. Duyệt các trang bằng `LastEvaluatedKey` và lọc bản đã quá `expiresAt` nếu DynamoDB chưa xóa. Cặp `startDate` và `endDate` dùng ngày UTC theo khoảng nửa mở `[startDate, endDate)`; giao diện ghi rõ UTC ở bộ lọc ngày.

### Ghi, thử lại và làm mới

- Tạo `versionKey` từ thời điểm lịch chạy theo UTC với độ chính xác mili giây và ID của sự kiện. `PutItem` có điều kiện giữ duy nhất một snapshot thành công cho cùng sự kiện và nguồn. Nếu chạy lại sau khi snapshot đã ghi, đọc lại snapshot đó để tiếp tục cập nhật `LATEST`. `LATEST` chỉ tiến lên phiên bản mới hơn. `LAST_ATTEMPT` nhận phiên bản mới hơn hoặc, với cùng phiên bản, chỉ cho phép trạng thái `PARTIAL`/`ERROR` chuyển sang `OK`/`EMPTY` khi thử lại thành công. Khi đọc, ưu tiên kết quả thành công nếu snapshot đã lưu và trạng thái lần thử cùng phiên bản vẫn đang chờ cập nhật.
- Chỉ thay `LATEST` khi thu thập đầy đủ. Lần gọi thành công với danh sách rỗng ghi số 0 và trạng thái `EMPTY`. Khi lỗi hoặc thiếu trang kết quả, ghi trạng thái vào `LAST_ATTEMPT` và giữ dữ liệu thành công gần nhất cùng giờ cập nhật. Giao diện hiển thị riêng trường hợp chưa có bản thành công.
- Lịch sử snapshot có TTL 30 ngày tính từ thời điểm quan sát. `LATEST`, `LAST_ATTEMPT` và `ALERT#<metric>` không dùng TTL. Chỉ lưu số đếm, metadata cần đối chiếu và chuỗi chi phí theo ngày để mỗi item nằm trong giới hạn 400 KiB. Lịch làm mới Cost Explorer chạy riêng và luồng đọc giao diện chỉ dùng dữ liệu đã lưu.

**Tiêu chí kiểm thử tuần 2.** Thử sự kiện lặp, sự kiện cũ đến sau, một lần thử cùng sự kiện từ lỗi sang thành công, bản rỗng và lỗi nguồn. Dùng các snapshot đúng mốc đầu, đúng mốc cuối và dữ liệu qua ít nhất hai trang để xác nhận truy vấn lịch sử. Kiểm tra dashboard giữ số liệu thành công gần nhất khi lần thu thập sau lỗi và 10 lần làm mới không làm tăng bộ đếm gọi Cost Explorer.

- [DynamoDB Query và điều kiện khóa](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.KeyConditionExpressions.html)
- [Phân trang DynamoDB Query](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.Pagination.html)
- [DynamoDB TTL và item đã hết hạn](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ttl-expired-items.html)
- [Giới hạn kích thước item](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Constraints.html#limits-items)
