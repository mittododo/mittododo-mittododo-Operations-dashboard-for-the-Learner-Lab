# Đối chiếu giám sát bổ sung — Tuần 3

**Nguồn:** JSON AWS ngày 20/12/2026, cửa sổ 21:22:11 19/12 – 21:22:11 20/12 (UTC+7), period 300 giây. Phân tích lại ngày 21/12. Không phải phép đo AWS mới.

**Kết luận bổ sung ngày 27/12.** CloudTrail ghi nhận chính sách kiểm soát dịch vụ (SCP) từ chối `kms:Decrypt` của LabRole. 268 lỗi Inventory và 3 lỗi Cost khớp theo hàm và phút với các lần từ chối. Hai lượt Inventory sau đó thành công. Ngày 27/12, lịch thử Cost lúc 19:28 tạo snapshot khớp API. Lượt 08:30 ngày 20/12 không ghi nhận snapshot thành công. [Biên bản T08](../tuan_4/bien-ban-t08.md)

## Kết quả căn chỉnh theo Timestamp

| Lambda | Tổng Invocations | Tổng Errors | Điểm Invocations | Điểm Errors | Điểm Errors > 0 nhưng thiếu Invocations | Mốc lỗi dương cuối |
|---|---:|---:|---:|---:|---:|---|
| Inventory | 12 | 268 | 10 | 188 | 178/179 | 20/12 19:52 |
| Cost | 1 | 3 | 1 | 3 | 2/2 | 20/12 08:32 |
| Reader | 35 | 0 | 4 | 4 | 0/0 | Không có |

- Inventory: 178 trong 179 mốc Errors dương thiếu điểm Invocations cùng Timestamp. Tại các mốc có cả hai điểm, không phát hiện Errors > Invocations.
- Cost: hai mốc Errors dương đều thiếu điểm Invocations.
- Reader: 37 mẫu Duration trong khi 35 Invocations. Giữ riêng từng metric; không coi số mẫu Duration là số lượt gọi.
- Hai danh sách `handledInventoryIssues` và `costErrorCodes` chỉ ghi lỗi mã ứng dụng xử lý được. Cần xem thêm CloudTrail để phát hiện lỗi giải mã khi Lambda khởi tạo.
- Hai lượt EventBridge được nghiệm thu lúc 20:51:10 và 21:06:10 nằm sau mốc lỗi dương cuối của Inventory. Đây là minh chứng phục hồi của luồng nghiệp vụ trong hai lượt, không phải xác nhận tất cả lỗi lịch sử đã được giải quyết.

AWS định nghĩa Invocations bao gồm cả những lượt thực thi kết thúc bằng lỗi hàm; Errors là số lượt kết thúc bằng lỗi hàm. Không được thay điểm thiếu bằng 0 hoặc tính phần trăm lỗi từ hai tổng không tương thích. Nguồn: [AWS Lambda metric types](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html).

**Cách đọc thời gian.** Mỗi mốc là đầu khoảng 5 phút. Mốc 08:32 của Cost chứa lần từ chối lúc 08:33:22. Mốc 19:52 của Inventory chứa lần từ chối lúc 19:54:32. [Thời điểm chi tiết](../tuan_4/evidence/t08-kms.json)

## Tệp tái lập

- [CSV căn chỉnh dữ liệu](evidence/cloudwatch-aligned.csv)
- [JSON tổng hợp](evidence/cloudwatch-audit.json)
- [Biểu đồ tương tác từ dữ liệu đã lưu](evidence/cloudwatch-chart.html)
- [Script phân tích](audit_cloudwatch.py)

Chạy từ thư mục gốc repo:

```bash
python tuan_3/audit_cloudwatch.py tuan_3/evidence/2026-12-20-week3-aws.json --output-dir tuan_3/evidence
```

## Tiêu chí bổ sung trên AWS

1. So sánh các metric của cùng tên hàm, region, cửa sổ thời gian, statistic Sum và period 60/300 giây; không tự gán điểm thiếu.
2. Kiểm thử CloudWatch Alarm trên hàm riêng có tag Project/Owner, dùng LabRole, không thay đổi hàm đang chạy. Chờ nhận đủ OK → ALARM → OK; lưu lịch sử và xóa tài nguyên thử sau khi đo.
3. Kiểm thử EC2 thật bằng một instance nhỏ, không public IP, không mở cổng SSH; đối chiếu số đếm đang chạy trên EC2, snapshot DynamoDB và API. Hủy riêng instance thử sau khi đo và kiểm tra snapshot quay về mốc ban đầu.
## Truy vấn lại trực tiếp trên AWS ngày 21/12/2026

Cùng tên Lambda, region, khoảng thời gian lịch sử; chu kỳ 60 giây, Sum. AWS GetMetricData trả Complete cho cả ba metric, không bị phân trang.

| Lambda | Invocations | Errors | Throttles | Điểm Errors dương thiếu Invocations | Điểm khớp nhưng Errors > Invocations | Log events |
|---|---:|---:|---:|---:|---:|---:|
| Inventory | 12 | 268 | 0 | 268 | 0 | 86 |
| Cost | 1 | 3 | 0 | 3 | 0 | 5 |
| Reader | 37 | 0 | 0 | 0 | 0 | 152 |

Lần đọc 60 giây ghi 37 lượt Reader, so với 35 ở lần đọc 300 giây. Giữ riêng hai kết quả. Không ghi nhận Throttles. Ngày 21/12, log ứng dụng chưa giải thích được lỗi. [Đối chiếu CloudTrail ngày 27/12](../tuan_4/bien-ban-t08.md) xác định SCP chặn giải mã. Chưa có dữ liệu về giờ kết thúc phiên Academy để khẳng định nguyên nhân thay đổi quyền.

Dữ liệu truy vấn nguyên vẹn: [AWS JSON 60 giây](evidence/week3-monitoring-requery.json).
