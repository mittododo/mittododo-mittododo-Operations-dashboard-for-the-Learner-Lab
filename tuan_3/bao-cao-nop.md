# Báo cáo tuần 3 — Bảng điều khiển vận hành AWS Learner Lab

**Sinh viên** — Trần Hữu Thành Đô  
**Môi trường kiểm thử** — AWS Academy Learner Lab, `us-east-1`, stack `learner-lab-ops-week2`  
**Ngày kiểm thử** — 20/12/2026. Giờ trong báo cáo dùng UTC+07, trừ khi có ghi UTC.

## Kết quả nghiệm thu

| Hạng mục | Kết quả đã xác minh |
| --- | --- |
| Hai lượt EventBridge liên tiếp | **Đạt.** Hai sự kiện cách nhau **900 giây**. Cả **8/8 snapshot** của EC2, RDS, SageMaker và EKS khớp giữa log Lambda, khóa bản ghi DynamoDB và API lịch sử. |
| Dashboard trên S3 riêng tư | **Đạt.** Trình duyệt hiển thị bốn nguồn, giờ cập nhật và bảng chi phí cho ngày 20/12 UTC. Cả bốn nguồn trả về `EMPTY`, nghĩa là truy vấn thành công và không có tài nguyên thuộc bộ lọc. |
| API, S3 và cache chi phí | **Đạt.** **10/10** lượt gọi API làm mới từ CloudShell trả HTTP `200` và khớp request ID trong CloudWatch, từ **377 đến 400 ms** mỗi lượt. Trong cửa sổ **3,879 giây**, ghi nhận **0 lượt gọi Cost Explorer**. Token sai trả `401`. URL S3 ký, không ký và hết hạn lần lượt trả `200 / 403 / 403`. Cả bốn thiết lập Block Public Access đều bật. |
| SNS và giới hạn Cost Explorer | **Đạt.** Chuỗi số đếm kiểm thử mô phỏng `0 → 1 → 2 → 0 → 1` phát hai thông báo SNS và SQS xác minh nhận đúng hai. Bộ đếm ngày 20/12 UTC ghi **1/3** lượt đặt chỗ gọi Cost Explorer. Một lượt gọi Lambda chi phí có kiểm soát trả `OK`. |
| Hồi quy dữ liệu mới, cũ và thiếu | **12/12 ca cục bộ đạt.** Kiểm tra handler và JavaScript với DynamoDB, DOM và HTTP mô phỏng. Các ca gồm snapshot mới, cũ, thiếu, kết quả rỗng, lỗi thu thập sau lần thành công, phân trang lịch sử và token sai. Ca trên trình duyệt thật dùng snapshot mới sẵn có. |
| Theo dõi Lambda | **Đã đo.** CloudWatch có `Invocations`, `Errors` và `Duration` cho cả ba Lambda. Cửa sổ 24 giờ có lỗi lịch sử ở Inventory và Cost. Chi tiết phía dưới. |

## Đối chiếu lịch kiểm kê và snapshot

| Giờ lịch chạy | ID sự kiện | DynamoDB | API lịch sử |
| --- | --- | ---: | ---: |
| 20:51:10 | `9242bef9-22ee-478c-44d7-cccd6b5d22e0` | 4/4 | 4/4 |
| 21:06:10 | `10e50a47-69d4-67ab-43ba-c60f2080a6fa` | 4/4 | 4/4 |

Một yêu cầu lịch sử cho ngày 20/12 UTC trả `200` và chứa cả hai lượt. Số đếm tài nguyên của cả tám snapshot là 0 theo quy ước kiểm kê. [JSON AWS](evidence/2026-12-20-week3-aws.json)

## Giám sát lỗi và thời lượng Lambda

Cửa sổ CloudWatch từ **21:22:11 ngày 19/12 đến 21:22:11 ngày 20/12**, lấy theo từng điểm 5 phút. Thời lượng trung bình được tính theo trọng số số mẫu của từng điểm.

| Lambda | Invocations | Errors | Duration trung bình | Duration lớn nhất |
| --- | ---: | ---: | ---: | ---: |
| Inventory | 12 | 268 | 4.013,7 ms | 5.589,34 ms |
| Cost | 1 | 3 | 1.088,2 ms | 1.088,19 ms |
| Reader | 35 | 0 | 405,3 ms | 829,82 ms |

Điểm lỗi dương cuối cùng của Inventory ở **19:52** và của Cost ở **08:32** ngày 20/12, trước hai lượt kiểm kê đã xác minh. Các chỉ số được ghi riêng theo từng metric. Số `Errors` lịch sử của Inventory lớn hơn số `Invocations` có mẫu trong cửa sổ, nên hồ sơ giữ nguyên bộ đếm và không tính tỷ lệ lỗi từ hai tổng này. Log thu được chưa xác định nguyên nhân các điểm lỗi lịch sử. Tiếp tục đối chiếu thời gian của các điểm đó với lịch phiên Lab và log vận hành trong Tuần 4. [Định nghĩa chỉ số Lambda](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html)

## Tệp nộp kèm

- [Danh mục và ảnh minh chứng](evidence/README.md)
- [Dữ liệu gốc AWS](evidence/2026-12-20-week3-aws.json)
- [Kết quả kiểm thử cục bộ](evidence/local-tests.txt)
- [Nhật ký và khai báo AI](worklog.md)

## Phân tích bổ sung 21/12/2026

Đã căn chỉnh theo Timestamp: 178/179 điểm Errors dương của Inventory và 2/2 điểm của Cost thiếu Invocations cùng mốc; không có trường hợp Errors vượt Invocations tại các mốc có đủ cả hai. Đây là kết quả phân tích JSON đã lưu, chưa xác định nguyên nhân lỗi. [Bảng phân tích và biểu đồ](monitoring-audit.md) · [Ma trận testcase](test-matrix.md).

Đã chạy bổ sung trên AWS 21/12: 3/3 mốc EC2 thật 0→1→0 khớp toàn bộ luồng; truy vấn CloudWatch 60 giây giữ nguyên sai lệch Inventory/Cost, Throttles bằng 0. [Biên bản thử nghiệm bổ sung](aws-live-followup.md).

CloudWatch Alarm cô lập đã đạt OK→ALARM→OK (20:52:31, 20:53:31 và 20:54:31 UTC+7). Đã xóa Lambda, alarm và log group thử. [JSON alarm](evidence/week3-alarm-live.json).
