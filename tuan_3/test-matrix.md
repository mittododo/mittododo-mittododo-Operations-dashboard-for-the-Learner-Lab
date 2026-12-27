# Ma trận kiểm thử và minh chứng — Tuần 3

Kết quả ghi đúng môi trường thực hiện; không trộn kết quả local với lần chạy thật trên AWS.

| ID | Điều kiện / mong đợi | Quan sát | Môi trường | Trạng thái |
|---|---|---|---|---|
| T01 | EventBridge 15 phút; 4 nguồn mỗi lượt | 900 giây, 8/8 snapshot khớp | AWS 20/12 | Đạt |
| T02 | S3 riêng tư; ký/không ký/hết hạn = 200/403/403 | 200/403/403, 4 cờ Block Public Access bật | AWS 20/12 | Đạt |
| T03 | Token sai = 401 | 401 | AWS 20/12 | Đạt |
| T04 | 10 lượt gọi API làm mới trả HTTP 200, Reader không gọi Cost Explorer | 10/10, 377–400 ms, 0 call trong cửa sổ 3,879 giây | AWS CloudShell 20/12 | Đạt |
| T05 | SNS vượt ngưỡng 0→1→2→0→1 chỉ 2 thông báo | 2 SQS messages khớp ID | AWS, đầu vào mô phỏng | Đạt |
| T06 | Bộ đếm Cost Explorer ≤3/ngày | 1/3 ngày 20/12 UTC; 1 lần Lambda cost có kiểm soát trả OK | AWS 20/12 | Đạt |
| T07 | Snapshot mới, cũ, thiếu, rỗng; truy vấn lỗi | 9 unittest Python + 3 Node tests đạt | Local, mô phỏng | Đạt |
| T08 | Giám sát Invocations, Errors và Duration | 271 lỗi trùng hàm và phút với 271 lượt SCP chặn `kms:Decrypt`. Inventory phục hồi, Cost thành công với lịch thử 19:28 ngày 27/12. | AWS 19–21/12 · [Đối chiếu 27/12](../tuan_4/bien-ban-t08.md) | Đã xác định lỗi quyền. Chưa xác nhận thành công ở 08:30. |
| T09 | Alarm lỗi và phục hồi OK→ALARM→OK | OK→ALARM→OK, lỗi thật của Lambda riêng, đã dọn đủ 3 tài nguyên | AWS 21/12, test riêng | Đạt |
| T10 | EC2 thật 0→1→0, DynamoDB và API cùng giá trị | 3/3 mốc 0→1→0 khớp EC2, Lambda, DynamoDB và API; đã terminate | AWS 21/12 | Đạt |

[Nguồn AWS](evidence/2026-12-20-week3-aws.json) · [Test local](evidence/local-tests.txt) · [Đối chiếu CloudWatch](monitoring-audit.md) · [Ảnh dashboard](evidence/2026-12-20-dashboard.jpg)



