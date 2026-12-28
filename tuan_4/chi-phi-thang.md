# Chi phí vận hành dự kiến — Tuần 4

**Dự toán sau nâng cấp ngày 28/12 là 1,6010 USD/tháng** với bốn alarm tính đủ giá. Ở cùng mức tải, nếu loại riêng máy demo, IPv4 và ổ gp3, phần dashboard còn khoảng **0,8070 USD/tháng**. Mức dùng Academy quan sát ngày 28/12 là **0,20/50 USD** cho toàn tài khoản Lab. [Ảnh Academy](evidence/end28.png)

| Thành phần | USD/tháng |
|---|---:|
| Dashboard cơ sở | 0,3935 |
| Máy demo, IPv4 và ổ gp3 | 0,7940 |
| Thư cảnh báo và dữ liệu bổ sung | 0,0069 |
| Bốn alarm và trạng thái ba dịch vụ bổ sung | 0,4066 |
| **Tổng trước ưu đãi** | **1,6010** |

## Mô hình cơ sở trước nâng cấp

Mô hình 30 ngày tại us-east-1, lấy đơn giá và công thức từ [bảng chi phí Tuần 2](../tuan_2/chi-phi-thang.md). Tải demo giả định 300 lượt làm mới, tải cao 3.000 lượt. Mỗi tháng có 2.880 lượt Inventory và 30 lượt Cost. Giả định 0,02 GB DynamoDB, 0,01 GB S3 và 0,05/0,10 GB log ingest. Mô hình Lambda x86 128 MiB dùng 5,645 giây/lượt Inventory (một mẫu lịch), 0,360 giây/lượt Reader (11 mẫu cùng khoảng refresh) và 2 giây/lượt Cost từ giả định Tuần 2 vì cửa sổ mới thiếu mẫu Cost. Các ước tính đọc, ghi, dung lượng và log giữ theo mô hình Tuần 2. Điểm đo kiểm kê DynamoDB ghi 52.412 byte và 213 mục theo DescribeTable. Mô hình giữ dự phòng 0,02 GB cho cả tháng vì điểm đo tức thời chưa đại diện cho lưu trữ bình quân. [JSON kiểm kê](evidence/week4-inventory.json)

| Dịch vụ | Demo, USD/tháng | Tải cao, USD/tháng |
| --- | ---: | ---: |
| Lambda | 0,034861 | 0,037423 |
| API Gateway REST | 0,002357 | 0,023575 |
| DynamoDB on-demand | 0,029285 | 0,032998 |
| S3 | 0,000427 | 0,002103 |
| EventBridge | 0 | 0 |
| SNS và SQS | 0,000023 | 0,000233 |
| CloudWatch Logs | 0,026500 | 0,053000 |
| Cost Explorer, 30 trang | 0,300000 | 0,300000 |
| **Tổng trước ưu đãi** | **0,3935** | **0,4493** |

## DynamoDB trên cùng tải

- **On-demand** dùng 37.620 WRU và 6.180/35.880 RRU, cộng lưu trữ. Thành tiền khoảng 0,0293/0,0330 USD mỗi tháng.
- **Provisioned** giả định 16 WCU, 24 RCU duy trì 720 giờ, cộng cùng dung lượng. Chi phí 9,7394 USD/tháng cho riêng DynamoDB và khoảng 10,1036/10,1557 USD cho toàn stack. Đây là cấu hình so sánh, cần đo tải đỉnh trước khi chuyển.
- **Chọn on-demand** cho tải Lab thưa. Ca đo mới khớp 10 log Reader có đọc DynamoDB và 0 lần gọi Cost Explorer từ đường refresh. Lịch Cost là mỗi ngày, với giới hạn tối đa 3 trang/ngày theo ứng dụng. Kịch bản 90 trang/tháng làm riêng dòng Cost Explorer tăng từ 0,30 lên 0,90 USD.

## Quan sát chi phí thực tế

Ngày 27/12, AWS Academy hiển thị **0,10/50 USD**. Lambda Cost đọc UnblendedCost lũy kế tháng UTC, tổng thô `-2.4E-9 USD`, xấp xỉ 0 USD. Hai màn hình dùng nguồn và thời điểm khác nhau. Không dùng tổng này để suy ra số dư Lab. Cảnh báo ở mốc **10 USD** chỉ gửi thông báo, không chặn chi tiêu. [Kết quả kiểm tra](evidence/aws-27-12.json)

## Chi phí máy demo và email trước khi bổ sung bốn alarm

Cùng tải demo 300 lượt làm mới trong 30 ngày, giá tham chiếu trước ưu đãi. Cột tăng thêm là kịch bản dự toán. Giả định một t3.micro Linux On-Demand chạy 10 giờ kèm một IPv4 công cộng trong 10 giờ, giữ ổ gp3 cả tháng. Giả định 9 cảnh báo EC2 và một cảnh báo chi phí gửi thành công, mỗi thư một người nhận. Đây là giả định tải, không phải số thư đã quan sát.

| Khoản mục | Cách tính | USD/tháng |
| --- | --- | ---: |
| Dashboard gốc | Bảng trên, chưa tính máy demo | 0,393500 |
| [Ổ gp3](https://aws.amazon.com/ebs/pricing/) | 8 GiB × 0,08, kể cả khi dừng máy | 0,640000 |
| [EC2 t3.micro](https://aws.amazon.com/ec2/instance-types/t3/) | 10 giờ × 0,0104 | 0,104000 |
| [IPv4](https://aws.amazon.com/vpc/pricing/) | 10 giờ × 0,005 | 0,050000 |
| **Trước nâng cấp, gồm máy demo** | Cùng thời lượng và ổ đĩa | **1,187500** |
| [SNS Standard](https://aws.amazon.com/sns/faqs/) | 10 yêu cầu × 0,50/triệu + 10 thư × 2/100.000 | 0,000205 |
| [Lambda relay](https://aws.amazon.com/lambda/pricing/) | 10 lượt × (0,20/triệu + 0,125 GB × 0,5 giây × 0,0000166667) | 0,000012 |
| [DynamoDB](https://aws.amazon.com/dynamodb/pricing/) | Dự phòng thêm 1 WRU cho mỗi bản ghi SNAP# và LATEST ở 2.880 lượt EC2, 20 WRU và 30 RRU cho relay, 0,01 GB lưu trữ | 0,006116 |
| [CloudWatch Logs](https://aws.amazon.com/cloudwatch/pricing/) | Thêm 0,001 GB tiếp nhận và lưu trữ × (0,50 + 0,03) | 0,000530 |
| **Tạm tính với máy demo và email** | Tăng khoảng 0,0069 USD với cùng giả định | **1,1944** |

**Kết luận.** Với các giả định trên, phần lớn chi phí đến từ ổ đĩa và truy vấn Cost Explorer. Nếu giữ máy ở trạng thái dừng cả tháng và không giữ IPv4, trừ 0,154 USD cho hai dòng theo giờ. Mỗi trang Cost Explorer ngoài dự toán tăng 0,01 USD. Mô hình không tính tín dụng Lab, thuế, CPU credit vượt mức, truyền dữ liệu phát sinh ngoài tải gốc hoặc thử lại do lỗi. Mức dùng Academy được theo dõi riêng. [Minh chứng kiểm tra bộ đếm](evidence/final-aws-27-12.json)

Bộ lọc Cost sử dụng lần thu thập hiện có. Không có truy vấn Cost Explorer bổ sung trên đường gửi thư. Nếu tháng 30 ngày chạm ngưỡng từ ngày đầu và mỗi ngày có một kết quả đạt ngưỡng, relay có thể nhận 30 sự kiện chi phí, dự kiến một lần publish thành công và 29 lần phát hiện trùng. Tính thêm hai thao tác ghi cho lượt giữ khóa và lưu Message ID thành công, cùng thao tác đọc snapshot trên mỗi sự kiện và đọc khóa khi phát hiện trùng.

Ngày 22/12/2026, giao diện Learner Lab hiển thị Used $0 of $50. Đây là giá trị toàn tài khoản theo giao diện có độ trễ. Chưa có hóa đơn tách riêng theo Project/Owner. Bộ đếm Cost trong lần đọc trả trống cho hai ngày UTC, vì vậy sử dụng một trang/ngày làm giả định dự toán. [JSON nghiệm thu](evidence/week4-acceptance.json)

## Đối chiếu ngày 28/12/2026

Trong phiên kiểm tra ngày 28/12, Academy hiển thị 0,20/50 USD cho toàn Lab. Cost trong phiên trả −3,9 × 10⁻⁹ USD, xấp xỉ 0 USD. Đây là hai nguồn có thời điểm và phạm vi ghi nhận riêng. Dự toán ban đầu chưa gồm thao tác xem lịch sử tùy chọn. Mỗi trang bổ sung một yêu cầu API, một lượt Reader và truy vấn DynamoDB theo một nguồn, tối đa 100 snapshot còn hạn. Số lượt đọc tính phí phụ thuộc kích thước và cả các mục hết hạn đã đọc. Không gọi thêm Cost Explorer khi tải trang. [Minh chứng AWS](nghiem-thu-28-12.md)


## Phần tăng thêm sau triển khai chiều 28/12

Ước tính cho 30 ngày nếu bật lịch liên tục, 2.880 lượt kiểm kê và 300 lượt làm mới. Giả định mỗi trạng thái không quá 1 KiB, mỗi lần đọc nhất quán không quá 4 KiB.

| Khoản | Phép tính | USD/tháng |
|---|---|---:|
| [CloudWatch](https://aws.amazon.com/cloudwatch/pricing/) | 4 alarm tiêu chuẩn × 1 metric × 0,10 USD | 0,400000 |
| [DynamoDB](https://aws.amazon.com/dynamodb/pricing/on-demand/) ghi | 3 × 2.880 × 0,625 / 1.000.000 | 0,005400 |
| DynamoDB đọc | 3 × (2.880 + 300) × 0,125 / 1.000.000 | 0,001193 |

**Tăng khoảng 0,4066 USD/tháng**. Cộng với 1,1944 USD của mô hình gồm máy demo thành khoảng **1,6010 USD/tháng** trước ưu đãi. Nếu cả bốn alarm được miễn phí thì khoảng 1,2010 USD. Không giả định Lab chắc chắn được miễn phí. Chưa cộng các đợt phát sinh thêm email, log, lần gọi Relay hoặc lần thử lại vì chưa có tần suất dài hạn. Kịch bản này không phải hóa đơn thực tế.
