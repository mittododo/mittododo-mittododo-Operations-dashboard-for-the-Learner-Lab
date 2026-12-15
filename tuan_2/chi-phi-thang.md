# Ước tính chi phí tháng — Tuần 2

Đơn giá USD theo `us-east-1`, tham chiếu ngày 15/12/2026. Tháng giả định 30 ngày (720 giờ), chưa khấu trừ Free Tier hoặc tín dụng Learner Lab. Chi phí thuế, tác vụ ngoài bảng, truy vấn lịch sử hàng loạt và tài nguyên được dashboard theo dõi nằm ngoài mô hình.

## Giả định tải

| Biến | Demo | Tải cao hơn |
| --- | ---: | ---: |
| Collector kiểm kê mỗi 15 phút | 2.880 | 2.880 |
| Collector chi phí mỗi ngày | 30 | 30 |
| Lượt làm mới `R` | 300 | 3.000 |
| GET HTML từ S3 | 100 | 1.000 |
| PUT lên S3, tính cả ZIP Lambda và HTML | 4 | 20 |
| Cảnh báo FIFO đến một hàng đợi | 10 | 100 |

- Lambda x86, 128 MiB. Thời lượng tính phí giả định 6 giây/lượt kiểm kê, 2 giây/lượt chi phí và 0,6 giây/lượt đọc. Một preflight cho mỗi GET là giả định bảo thủ. Preflight được API Gateway xử lý trực tiếp.
- Mỗi lượt kiểm kê thành công dùng khoảng 13 WRU (12 ghi cho 4 nguồn và 1 ghi trạng thái EC2) và 1 RRU (đọc trạng thái EC2). Ước tính mỗi lượt chi phí dùng 6 WRU, gồm hai bản ghi dữ liệu giả định 2 KiB, một ghi kết quả gần nhất và một cập nhật giới hạn API. Mỗi lần làm mới giả định 11 RRU, gồm 9 lượt đọc nhất quán dữ liệu kiểm kê/cảnh báo và 2 lượt cho cache một tháng, mọi item đọc tối đa 4 KiB.
- Dung lượng tính phí giả định 0,02 GB DynamoDB và 0,01 GB S3. Dùng 1 GB ≈ 1.048.576 KiB khi đổi dung lượng truyền. S3 và API cùng dùng giá truyền dữ liệu ra gộp trước ưu đãi.
- Cost Explorer giả định một trang mỗi lần chạy theo lịch. Bộ thu thập giới hạn 3 trang/ngày, tương ứng tối đa **0,90 USD** tiền API trong tháng 30 ngày. 10 lượt làm mới đã đo 0 lần gọi Cost Explorer. [Minh chứng](evidence/2026-12-15-aws-10-refresh.md)

| Dịch vụ | Cách tính | Demo (USD) | Tải cao hơn (USD) | Giá tham chiếu |
| --- | --- | ---: | ---: | --- |
| Lambda | (2.910 + R) lần × 0,20/triệu + (2.880 × 6 + 30 × 2 + R × 0,6) giây × 0,125 GB × 0,0000166667 USD/GB-giây | 0,037142 | 0,041057 | [Đơn giá](https://aws.amazon.com/lambda/pricing/) |
| API Gateway REST | 2 × R lượt × 3,50/triệu + R × 10 KiB × 0,09 USD/GB (quy đổi từ KiB sang GB) | 0,002357 | 0,023575 | [Đơn giá](https://aws.amazon.com/api-gateway/pricing/) |
| DynamoDB Standard on-demand | (2.880 + 11 × R) RRU × 0,125/triệu + 37.620 WRU × 0,625/triệu + 0,02 GB × 0,25 USD/GB-tháng | 0,029285 | 0,032998 | [Đơn giá](https://aws.amazon.com/dynamodb/pricing/) |
| S3 Standard | 0,01 GB × 0,023 USD/GB-tháng + 4/20 PUT × 0,005/nghìn + 100/1.000 GET × 0,0004/nghìn + mỗi GET 16 KiB × 0,09 USD/GB | 0,000427 | 0,002103 | [Đơn giá](https://aws.amazon.com/s3/pricing/) |
| EventBridge | 2.910 sự kiện AWS do quy tắc định kỳ phát đến Lambda cùng tài khoản. Chi phí chạy Lambda tính ở dòng riêng | 0,000000 | 0,000000 | [Đơn giá](https://aws.amazon.com/eventbridge/pricing/) |
| SNS FIFO | 10/100 tin, một subscription. (0,30 + 0,01) USD/triệu tin + (0,017 + 0,001) USD/GB payload, tối thiểu 1 KiB/tin trong mô hình | 0,000003 | 0,000033 | [Đơn giá](https://www.cloudroutehq.com/aws/sns-pricing) |
| SQS FIFO | 40/400 yêu cầu gửi, nhận, xóa và poll rỗng, đơn giá 0,50 USD/triệu | 0,000020 | 0,000200 | [Đơn giá](https://aws.amazon.com/sqs/pricing/) |
| CloudWatch Logs | 0,05/0,10 GB ingest × 0,50 USD/GB + 0,05/0,10 GB lưu trữ bình quân × 0,03 USD/GB-tháng | 0,026500 | 0,053000 | [Đơn giá](https://aws.amazon.com/cloudwatch/pricing/) |
| Cost Explorer | 30 trang API/tháng × 0,01 USD/trang | 0,300000 | 0,300000 | [Đơn giá](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) |
| **Tổng với DynamoDB on-demand** | Tổng trước ưu đãi | **0,3957** | **0,4530** | |

Mức SNS FIFO gồm giá publish, subscription và payload tại N. Virginia. [Cơ chế tính phí SNS của AWS](https://aws.amazon.com/sns/pricing/)

## So sánh DynamoDB trên cùng tải

Tổng lượt ghi mỗi tháng: `2.880 × 13 + 30 × 6 = 37.620 WRU` cho cả hai kịch bản.

| Phương án | Cách tính | Demo (USD) | Tải cao hơn (USD) |
| --- | --- | ---: | ---: |
| On-demand | Trả theo 37.620 WRU và 6.180/35.880 RRU, cộng lưu trữ | 0,0293 | 0,0330 |
| Provisioned cố định | (16 WCU × 0,00065 + 24 RCU × 0,00013) × 720 giờ + 0,02 GB × 0,25 | 9,7394 | 9,7394 |
| **Tổng stack với provisioned** | Thay dòng DynamoDB trong bảng trên | **10,1059** | **10,1594** |

16 WCU và 24 RCU là cấu hình so sánh có chỗ cho đợt ghi định kỳ và hai lượt đọc đồng thời theo giả định. Cần đo tải đỉnh thật trước khi dùng mức cấp trước. Với tải lab thưa, bảng on-demand đang triển khai cho chi phí niêm yết thấp hơn. Ưu đãi của tài khoản có thể làm thay đổi kết quả so sánh. [Đơn giá và điều kiện ưu đãi DynamoDB](https://aws.amazon.com/dynamodb/pricing/)
