# Đối chiếu giám sát bổ sung — Tuần 3

**Nguồn:** JSON AWS ngày 20/12/2026, cửa sổ 21:22:11 19/12 – 21:22:11 20/12 (UTC+7), period 300 giây. Phân tích lại ngày 21/12. Không phải phép đo AWS mới.

## Kết quả căn chỉnh theo Timestamp

| Lambda | Tổng Invocations | Tổng Errors | Điểm Invocations | Điểm Errors | Điểm Errors > 0 nhưng thiếu Invocations | Mốc lỗi dương cuối |
|---|---:|---:|---:|---:|---:|---|
| Inventory | 12 | 268 | 10 | 188 | 178/179 | 20/12 19:52 |
| Cost | 1 | 3 | 1 | 3 | 2/2 | 20/12 08:32 |
| Reader | 35 | 0 | 4 | 4 | 0/0 | Không có |

- Inventory: 178 trong 179 mốc Errors dương thiếu điểm Invocations cùng Timestamp. Tại các mốc có cả hai điểm, không phát hiện Errors > Invocations.
- Cost: hai mốc Errors dương đều thiếu điểm Invocations.
- Reader: 37 mẫu Duration trong khi 35 Invocations. Giữ riêng từng metric; không coi số mẫu Duration là số lượt gọi.
- JSON đã lưu không có mã lỗi thu thập trong hai danh sách handledInventoryIssues và costErrorCodes; điều này không đủ chứng minh lỗi lịch sử chưa từng xảy ra.
- Hai lượt EventBridge được nghiệm thu lúc 20:51:10 và 21:06:10 nằm sau mốc lỗi dương cuối của Inventory. Đây là minh chứng phục hồi của luồng nghiệp vụ trong hai lượt, không phải xác nhận tất cả lỗi lịch sử đã được giải quyết.

AWS định nghĩa Invocations bao gồm cả những lượt thực thi kết thúc bằng lỗi hàm; Errors là số lượt kết thúc bằng lỗi hàm. Không được thay điểm thiếu bằng 0 hoặc tính phần trăm lỗi từ hai tổng không tương thích. Nguồn: [AWS Lambda metric types](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html).

**Kết luận có bằng chứng:** Sai lệch tập trung ở mốc dữ liệu không ghép được, không phải ở những mốc cùng có hai metric. Chưa xác định nguyên nhân các điểm bị thiếu hoặc lỗi lịch sử; cần đối chiếu log runtime, Throttles, cấu hình và thời gian phiên Lab. Không suy diễn rằng Learner Lab dừng gây ra lỗi.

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

Lần truy vấn 60 giây cho thấy sai lệch không biến mất khi thay đổi độ phân giải. Reader trả 37 lượt thay vì 35 trong JSON cũ; ghi rõ đây là hai phép đo khác nhau. Không có Throttles được ghi trong các điểm trả về. Dò các từ khóa lỗi phổ biến trong log đã thu không cho kết quả; chưa kết luận nguyên nhân lỗi lịch sử. Không quy kết hết phiên Lab là nguyên nhân nếu không có log tương ứng.

Dữ liệu truy vấn nguyên vẹn: [AWS JSON 60 giây](evidence/week3-monitoring-requery.json).
