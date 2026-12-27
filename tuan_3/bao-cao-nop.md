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
| Theo dõi Lambda | Đã đo ba hàm. [Điều tra bổ sung ngày 27/12](../tuan_4/bien-ban-t08.md) xác nhận SCP chặn giải mã trong các phút lỗi của Inventory và Cost. Hai hàm đã có lượt chạy thành công sau đó. |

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

Các mốc **19:52** của Inventory và **08:32** của Cost ngày 20/12 là thời điểm bắt đầu khoảng đo 5 phút cuối có lỗi. Ví dụ, lần Cost bị từ chối lúc 08:33:22 thuộc khoảng bắt đầu 08:32. Vì nhiều phút thiếu mẫu `Invocations`, không thể tính tỷ lệ lỗi bằng cách chia hai tổng. [Định nghĩa chỉ số Lambda](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html)

**Cập nhật 27/12.** CloudTrail ghi 268 lượt Inventory và 3 lượt Cost bị chính sách kiểm soát dịch vụ (SCP) chặn `kms:Decrypt`, khớp từng hàm và phút có lỗi. Inventory đã chạy thành công lúc 20:51 và 21:06 ngày 20/12. Cost tạo snapshot khớp API qua lịch thử 19:28 ngày 27/12. Chưa có snapshot thành công cho lịch chính 08:30 trong đợt đối chiếu. [Bằng chứng và cách phòng ngừa](../tuan_4/bien-ban-t08.md)

## Tệp nộp kèm

- [Danh mục và ảnh minh chứng](evidence/README.md)
- [Dữ liệu gốc AWS](evidence/2026-12-20-week3-aws.json)
- [Kết quả kiểm thử cục bộ](evidence/local-tests.txt)
- [Nhật ký và khai báo AI](worklog.md)

## Phân tích bổ sung 21/12/2026

Ở độ phân giải 5 phút, 178/179 khoảng có lỗi của Inventory và 2/2 khoảng của Cost thiếu mẫu Invocations cùng mốc. [Phân tích chi tiết](monitoring-audit.md) · [Ma trận kiểm thử](test-matrix.md)

Ngày 21/12, số máy EC2 khớp qua cả ba mốc 0 → 1 → 0. Truy vấn lại cửa sổ cũ với độ phân giải một phút vẫn ghi nhận các lỗi trên, Throttles bằng 0. [Biên bản kiểm tra](aws-live-followup.md)

CloudWatch Alarm cô lập đã đạt OK→ALARM→OK (20:52:31, 20:53:31 và 20:54:31 UTC+7). Đã xóa Lambda, alarm và log group thử. [JSON alarm](evidence/week3-alarm-live.json).
