# Kế hoạch Tuần 4 — Nghiệm thu, chi phí và bàn giao

Mục tiêu là chốt kết quả kiểm thử trên AWS Learner Lab tại `us-east-1`, cập nhật chi phí vận hành, hoàn thiện báo cáo và video demo, rồi dọn tài nguyên của đề tài. Dùng [kết quả Tuần 3](bao-cao-nop.md) làm mốc đối chiếu.

**Kết quả đối chiếu ngày 27/12.** [T08](../tuan_4/bien-ban-t08.md) xác nhận SCP chặn giải mã. Inventory đã phục hồi, lịch thử Cost tạo snapshot lúc 19:28. Bảng dưới giữ nguyên kế hoạch ban đầu.

| Thứ tự | Đầu việc | Giờ dự kiến | Kết quả cần lưu |
| --- | --- | ---: | --- |
| 1 | Rà lỗi lịch sử Inventory và Cost. Đối chiếu từng mốc `Errors` với log Lambda, lịch EventBridge và giờ mở hoặc kết thúc Lab. Dùng [kết quả thử CloudWatch Alarm cô lập Tuần 3](aws-live-followup.md#cloudwatch-alarm--lỗi-thật-trên-lambda-cô-lập) làm minh chứng giám sát. | 1,5 | Bảng thời điểm, metric và log để đối chiếu. Ghi rõ nguyên nhân đã xác minh hoặc bằng chứng còn thiếu. |
| 2 | Kiểm thử toàn hệ thống. Đối chiếu snapshot mới với DynamoDB và API lịch sử. Thử trạng thái cũ, thiếu và rỗng bằng ca cô lập hoặc dữ liệu kiểm thử. Kiểm tra API thiếu tham số, sai token, URL S3 hết hạn, 10 lượt làm mới và chuỗi vượt ngưỡng SNS. | 2 | Bảng kỳ vọng và kết quả thực tế, ghi môi trường từng ca. Lưu request ID, mã HTTP, số lượt gọi Cost Explorer trong cửa sổ làm mới và số thông báo SQS nhận được. |
| 3 | Chốt bảng chi phí tháng của dashboard. Cập nhật giả định đọc, ghi, dung lượng, log và số lượt gọi Cost Explorer từ kết quả đo. So sánh DynamoDB on-demand và provisioned trên cùng tải. Đối chiếu chi phí thực tế trong phạm vi tài khoản Lab có thể xem. | 1 | Bảng ước tính tháng, giả định, đơn giá, phương án DynamoDB đề xuất và chi phí thực tế quan sát được. Ghi rõ phạm vi chi phí hoặc giới hạn quyền đọc số liệu. |
| 4 | Hoàn thiện báo cáo, sơ đồ cập nhật và quay demo trước khi dọn tài nguyên. Rà soát ảnh minh chứng, điền worklog theo giờ thực tế của từng đầu việc và ghi rõ phần sinh viên tự kiểm tra cùng phần AI hỗ trợ. | 2,5 | Báo cáo tổng kết có liên kết tới mã nguồn và minh chứng, sơ đồ luồng đang chạy, video demo **tối đa 10 phút** và worklog Tuần 4. Ảnh chụp không có con trỏ chuột. Lưu ảnh có Account ID qua kênh nộp riêng. |
| 5 | Kiểm kê tài nguyên của đề tài theo tag `Project` và `Owner`. Sau khi thu đủ minh chứng, dọn tài nguyên thử và tài nguyên không còn cần. Kiểm tra lại các tài nguyên và lịch chạy được giữ để bàn giao. | 1 | Bảng tài nguyên trước và sau khi dọn, lý do giữ từng tài nguyên còn dùng, giờ kết thúc phiên Lab và chi phí tại mốc chốt. |
| **Tổng dự kiến** | | **8 giờ** | Ghi giờ thực tế trong worklog Tuần 4 sau khi làm. |

## Trình tự demo

1. Trình bày sơ đồ và mở dashboard S3 bằng liên kết ký trước của phiên demo.
2. Cho xem số lượng tài nguyên, chi phí, thời điểm cập nhật và một ví dụ snapshot cũ hoặc thiếu. Ghi rõ nếu ví dụ dùng dữ liệu kiểm thử.
3. Đối chiếu một cặp sự kiện EventBridge với snapshot và log. Trình bày kết quả làm mới, xác thực API và cảnh báo SNS.
4. Tóm tắt chi phí, giới hạn đã ghi nhận và kế hoạch dọn hoặc bàn giao tài nguyên.

[Báo cáo Tuần 3](bao-cao-nop.md) · [Bảng chi phí làm mốc](../tuan_2/chi-phi-thang.md) · [Minh chứng kiểm thử gần nhất](evidence/README.md)
