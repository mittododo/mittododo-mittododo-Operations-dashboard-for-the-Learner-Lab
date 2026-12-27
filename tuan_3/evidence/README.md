# Minh chứng Tuần 3

**Lượt kiểm thử** — 20/12/2026, AWS Academy Learner Lab, `us-east-1`. Mốc trong ảnh và JSON dùng UTC. [Báo cáo tổng hợp](../bao-cao-nop.md)

| Minh chứng | Nội dung |
| --- | --- |
| [Ảnh CloudShell](2026-12-20-aws-verification.jpg) | Hai ID EventBridge cách nhau 900 giây, đối chiếu đủ tám snapshot, 10 lượt gọi API làm mới từ CloudShell, S3, SNS và tổng chỉ số Lambda. |
| [Ảnh dashboard S3](2026-12-20-dashboard.jpg) | Trình duyệt đã tải dữ liệu của bốn nguồn và bảng chi phí ngày 20/12 UTC. |
| [Kết quả AWS dạng JSON](2026-12-20-week3-aws.json) | Kết quả theo từng ca kiểm thử, request ID, kiểm tra giới hạn Cost Explorer và các điểm CloudWatch. |
| [Kết quả kiểm thử cục bộ](local-tests.txt) | 9 ca Python và 3 ca JavaScript với dữ liệu mô phỏng, gồm trạng thái mới, cũ, thiếu và kết quả rỗng. |

## Ảnh CloudShell

**Cách đọc cột Errors.** Ảnh ghi số liệu trong 24 giờ ngày 19–20/12. [Đối chiếu ngày 27/12](../../tuan_4/bien-ban-t08.md) cho thấy 271 lỗi khớp các lượt SCP chặn giải mã. Inventory đã chạy lại thành công, Cost ghi snapshot qua lịch thử 19:28. Các số trong ảnh được giữ nguyên.

![Kết quả kiểm thử AWS Learner Lab](2026-12-20-aws-verification.jpg)

## Ảnh dashboard

![Dashboard hiển thị bốn nguồn và bảng chi phí](2026-12-20-dashboard.jpg)



## Phân tích dẫn xuất từ JSON đã lưu ngày 20/12

- [Tệp CSV](cloudwatch-aligned.csv) · [Tổng hợp JSON](cloudwatch-audit.json) · [Biểu đồ HTML](cloudwatch-chart.html). Đây là dữ liệu tái xử lý, không phải ảnh Console hay phép đo AWS mới.

## AWS bổ sung ngày 21/12

- [EC2 thật 0→1→0](week3-ec2-live.json)
- [CloudWatch Alarm OK→ALARM→OK](week3-alarm-live.json)
- [Truy vấn metric 60 giây](week3-monitoring-requery.json)

Ba tệp JSON được tải trực tiếp từ CloudShell, không chỉnh nội dung. Xem [biên bản](../aws-live-followup.md).
