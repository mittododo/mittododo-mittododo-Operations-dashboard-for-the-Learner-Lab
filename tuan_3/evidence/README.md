# Minh chứng Tuần 3

**Lượt kiểm thử** — 20/12/2026, AWS Academy Learner Lab, `us-east-1`. Mốc trong ảnh và JSON dùng UTC. [Báo cáo tổng hợp](../bao-cao-nop.md)

| Minh chứng | Nội dung |
| --- | --- |
| [Ảnh CloudShell](2026-12-20-aws-verification.jpg) | Hai ID EventBridge cách nhau 900 giây, đối chiếu đủ tám snapshot, 10 lượt làm mới, S3, SNS và tổng chỉ số Lambda. |
| [Ảnh dashboard S3](2026-12-20-dashboard.jpg) | Trình duyệt đã tải dữ liệu của bốn nguồn và bảng chi phí ngày 20/12 UTC. |
| [Kết quả AWS dạng JSON](2026-12-20-week3-aws.json) | Kết quả theo từng ca kiểm thử, request ID, kiểm tra giới hạn Cost Explorer và các điểm CloudWatch. |
| [Kết quả kiểm thử cục bộ](local-tests.txt) | 9 ca Python và 3 ca JavaScript với dữ liệu mô phỏng, gồm trạng thái mới, cũ, thiếu và kết quả rỗng. |

## Ảnh CloudShell

![Kết quả kiểm thử AWS Learner Lab](2026-12-20-aws-verification.jpg)

## Ảnh dashboard

![Dashboard hiển thị bốn nguồn và bảng chi phí](2026-12-20-dashboard.jpg)

Ảnh được chụp từ viewport trình duyệt, với con trỏ ở ngoài vùng cắt. Vùng ảnh loại bỏ thông tin đăng nhập và URL ký. Số lỗi Lambda trong ảnh thuộc cửa sổ CloudWatch 24 giờ. [Diễn giải](../bao-cao-nop.md#giám-sát-lỗi-và-thời-lượng-lambda)

Ảnh có Account ID, Region và thời gian được lưu riêng trong thư mục local evidence/private để nộp qua kênh của môn học. Git bỏ qua thư mục này.
