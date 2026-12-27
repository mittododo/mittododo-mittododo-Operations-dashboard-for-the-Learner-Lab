# Worklog Tuần 3

## Thời lượng sinh viên xác nhận

| Ngày            | Đầu việc sinh viên trực tiếp làm                                                                                                 | Thời lượng | Tài liệu đối chiếu                                                                                                      |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------- | ---------: | ----------------------------------------------------------------------------------------------------------------------- |
| 20/12/2026      | Đọc nhận xét của giảng viên, đối chiếu yêu cầu và lên kế hoạch Tuần 3                                                            |      1 giờ | [Kế hoạch Tuần 3](../tuan_2/09-week3-plan.md)                                                                           |
| 20/12/2026      | Đối chiếu kết quả hai lượt EventBridge với snapshot DynamoDB và API lịch sử. Rà chỉ số lỗi và thời lượng Lambda trong CloudWatch |      3 giờ | [Kết quả AWS](evidence/2026-12-20-week3-aws.json) · [Bảng CloudWatch](bao-cao-nop.md#giám-sát-lỗi-và-thời-lượng-lambda) |
| 20/12/2026      | Rà kết quả hiển thị dashboard, kiểm tra minh chứng truy cập S3 và đối chiếu số thông báo SNS                                     |      2 giờ | [Ảnh dashboard](evidence/2026-12-20-dashboard.jpg) · [Ảnh CloudShell](evidence/2026-12-20-aws-verification.jpg)         |
| 21/12/2026      | Tự kiểm tra lại kết quả nghiệm thu bằng cách đối chiếu báo cáo với log kiểm thử và dữ liệu AWS đã lưu                            |      1 giờ | [Kết quả kiểm thử local](evidence/local-tests.txt) · [Kết quả AWS](evidence/2026-12-20-week3-aws.json)                  |
| 21/12/2026      | Rà nội dung báo cáo và kiểm tra ảnh minh chứng trước khi nộp                                                                     |      1 giờ | [Báo cáo Tuần 3](bao-cao-nop.md) · [Danh mục minh chứng](evidence/README.md)                                            |
| **Tổng Tuần 3** | **20/12 làm 6 giờ và 21/12 làm 2 giờ**                                                                                           |  **8 giờ** | **Tổng giờ thực tế đã xác nhận**                                                                                       |

## Phần sinh viên tự kiểm tra

- Đối chiếu giờ chạy của hai sự kiện EventBridge và kết quả ghép snapshot theo nguồn. Kết quả ghi trong minh chứng là hai lượt cách nhau 15 phút và đủ 8 snapshot khớp giữa log Lambda, DynamoDB và API lịch sử. [Kết quả AWS](evidence/2026-12-20-week3-aws.json)
- Đọc lại số lượt gọi, lỗi và thời lượng của ba Lambda. Kiểm tra cách báo cáo ghi nhận các lỗi lịch sử ở Inventory và Cost. [Bảng CloudWatch](bao-cao-nop.md#giám-sát-lỗi-và-thời-lượng-lambda) [Kết luận bổ sung ngày 27/12](../tuan_4/bien-ban-t08.md) xác định SCP chặn giải mã và ghi nhận các lần chạy thành công sau đó.
- Rà ảnh dashboard và kết quả S3/SNS. Đối chiếu phần tổng hợp với log 12 ca kiểm thử local, rồi rà lại báo cáo và ảnh minh chứng. [Log kiểm thử](evidence/local-tests.txt) · [Danh mục ảnh](evidence/README.md)

## Khai báo hỗ trợ AI

- **Công cụ** — ChatGPT
- **AI hỗ trợ** — Đối chiếu nhận xét với hồ sơ Tuần 2, lên kế hoạch tuần 3, ChatGPT hỗ trợ đọc mã nguồn và kiểm thử hồi quy, đối chiếu metric CloudWatch theo mốc thời gian, viết script phân tích
- **Ghi nhận thời lượng** — Tổng 8 giờ là thời gian sinh viên trực tiếp thực hiện các đầu việc đã xác nhận.
