# Operations dashboard for the Learner Lab — Báo cáo Tuần 4

**Đề tài 655 · AWS Learner Lab · us-east-1 · Cập nhật 28/12/2026**

**Trần Hữu Thành Đô · MSSV 24110012**

Dashboard hiển thị tài nguyên đang hoạt động, lịch sử kiểm kê và chi phí theo ngày. Lambda Inventory kiểm kê EC2, RDS, SageMaker và EKS mỗi 15 phút khi lịch bật. Lambda Cost cập nhật lúc 12:00 giờ Việt Nam. Người dùng có thể làm mới mà không gọi trực tiếp Cost Explorer. [Mã nguồn](../tuan_2/) · [Nhật ký](worklog.md)

**Kết quả ngày 28/12.** Hai stack hiện hữu cập nhật thành công. [Dashboard S3](nghiem-thu-28-12.md) có ba biểu đồ và trả 143 bản ghi EC2 qua hai trang. [Lịch Cost mới](evidence/cost-noon-28-12.png) tự tạo snapshot khớp API trong phiên Lab. [37/37 ca ngoại tuyến](evidence/verify-655.txt) đạt. Các đợt 12, 25 và 29 ca bên dưới là các phiên bản trước của bộ kiểm thử.

## Kiến trúc

```mermaid
flowchart TD
    A["EventBridge · 15 phút"] --> I["Lambda Inventory"]
    B["EventBridge · 12:00 UTC+7"] --> C["Lambda Cost · ngưỡng tháng 10 USD"]
    V["EC2 · RDS · SageMaker · EKS"] --> I
    CE["Cost Explorer"] --> C
    I --> D["DynamoDB · snapshot và cache"]
    C --> D
    I --> N["SNS FIFO"] --> Q["SQS xác minh"]
    S["S3 riêng tư · URL ký trước"] --> U["Dashboard · số lượng, lịch sử và chi phí theo ngày"]
    U --> G["API Gateway · kiểm tra tham số"] --> R["Lambda Reader · token và phân trang"] --> D
    I -. log .-> W["CloudWatch Logs"]
    W -->|alert_publish hoặc cost_threshold| L["Lambda chuyển tiếp"]
    L -->|Đọc snapshot và ghi khóa chống lặp| D
    L -->|Gửi khi đủ điều kiện| T["SNS Standard"] --> M["Email đã xác nhận"]
    C -. log .-> W
    R -. log .-> W
    I -. Errors .-> A1["CloudWatch Alarm · Inventory"]
    C -. Errors .-> A2["CloudWatch Alarm · Cost"]
    L -. Errors .-> A3["CloudWatch Alarm · Relay"]
    G -. 5XXError .-> A4["CloudWatch Alarm · API"]
    A1 --> T
    A2 --> T
    A3 --> T
    A4 --> T
```

### Lựa chọn thiết kế

| Quyết định | Lý do và giới hạn |
|---|---|
| Tách Reader khỏi bộ thu thập | Giảm lượt gọi Cost Explorer khi làm mới. Người xem cần kiểm tra thời gian snapshot. |
| Lưu trạng thái riêng theo vùng và dịch vụ | Chỉ phát khi chuyển từ dưới ngưỡng sang đạt hoặc vượt ngưỡng. Lần đầu tạo mốc so sánh. Mỗi dịch vụ mặc định ngưỡng 1. |
| SNS FIFO cho SQS, SNS Standard cho email | Hàng đợi hỗ trợ kiểm chứng sự kiện. Relay đọc đúng phiên bản trong DynamoDB để hạn chế thư trùng. |
| Bốn alarm gửi thẳng vào SNS Standard | Relay gặp lỗi vẫn có đường báo riêng. Mỗi alarm xét tổng lỗi trong 60 giây, ngưỡng 1. Thiếu dữ liệu không tính là lỗi nên cần kiểm tra lịch riêng. |
| Token chung hết hạn | Phù hợp phạm vi demo. Không phân biệt từng người dùng. Đổi token sẽ ngắt quyền truy cập của mọi người đang dùng token cũ. |

**[Đợt nghiệm thu chiều 28/12](bao-cao-nop.md)** đã bổ sung ngưỡng RDS available, EKS active và tổng endpoint cùng notebook SageMaker InService. Xem [quy trình vận hành](van-hanh.md) trước khi mở lại Lab.

## Demo và đối chiếu

Video **AWS-24110012.mp4** dài **09:39,63**. Ngày 28/12, thẻ EC2 tại us-east-1 hiển thị 0 máy lúc 11:27:53.237 UTC, 1 máy lúc 12:13:08.771 và 0 máy lúc 12:29:21.406. Thư ở phút 06:26 ghi 12:13:01.471 UTC. Mốc trong thư sớm hơn lần đọc trên dashboard 7,3 giây. [Mục lục và ảnh trích](demo.md)

Trong lần kiểm thử EC2 độc lập ngày 26/12, dashboard ghi nhận 0 → 1 → 0 EC2 đang chạy tại các mốc 16:37:27, 16:42:20 và 16:52:50 UTC. Lượt giữa hiển thị cảnh báo. Khi dừng máy và kiểm kê lại, dashboard trở về dưới ngưỡng. [Trước](evidence/ec2-truoc.png) · [Chạm ngưỡng](evidence/ec2-cham-nguong.png) · [Sau](evidence/ec2-sau.png)

Ngày 27/12, truy vấn DynamoDB với `PK = INV#us-east-1#EC2` và `SK = LATEST` cho kết quả khớp với API cả về thời điểm và số máy đang chạy. Lúc 11:39:15 UTC có 1 máy. Sau khi dừng máy, lúc 11:40:44 UTC số máy về 0. [Kết quả đối chiếu](evidence/aws-27-12.json)

## Nghiệm thu

| Ca | Môi trường | Kết quả |
| --- | --- | --- |
| Hồi quy sau nâng cấp | Cục bộ, 28/12 | 11 hồi quy + 6 giao diện + 9 thông báo + 6 quản lý lịch + 5 vận hành = 37 ca. [Nhật ký chạy](evidence/verify-655.txt) |
| Thu hồi token | AWS, 28/12 | [Token cũ trả 401 và token mới trả 200](evidence/live655-token.jpg). Thời hạn thử 24 giờ. |
| Cảnh báo vận hành | AWS, 28/12 | Đặt trạng thái thử cho Inventory trong [bốn alarm](evidence/live655-alarm.jpg). [Hộp thư nhận cảnh báo](evidence/live655-inbox.jpg). Không gây lỗi Lambda thật. |
| Cảnh báo đa dịch vụ | Cục bộ và AWS, 28/12 | EC2 thật có thư khớp phiên bản lúc 04:21:57.869 UTC. RDS, SageMaker và EKS chỉ thử ngưỡng bằng dữ liệu mô phỏng ngoại tuyến. |
| Snapshot mới và API lịch sử | AWS, 22/12 | Hai lượt 10:21:10 và 10:36:10 giờ Việt Nam cách nhau 900 giây. Cả 8/8 snapshot khớp giữa log Lambda, DynamoDB và API lịch sử. |
| Snapshot mới, cũ, thiếu, rỗng | Cục bộ, 22/12 | 12/12 ca đạt, bao gồm phân biệt bốn trạng thái dữ liệu. |
| Kiểm thử sau nâng cấp | Cục bộ, 27/12 | 25/25 ca đạt, gồm 5 ca quản lý lịch theo phiên, 9 ca hồi quy Python, 4 ca giao diện và 7 ca kiểm tra thu thập dữ liệu và cảnh báo. [Bộ kiểm thử](verify_project.py) |
| Cảnh báo chi phí 10 USD | Mô phỏng và AWS, 27/12 | Kiểm tra điều kiện chạm ngưỡng bằng dữ liệu mô phỏng. Trên AWS, hai lần gọi gửi thử cùng khóa tạo một Message ID và một thư trong Gmail. Chi phí thực tế dưới ngưỡng. |
| API thiếu tham số, token sai | Cục bộ và AWS | API Gateway trả 400 khi thiếu tham số bắt buộc. Token sai trả 401. |
| S3 riêng tư | AWS | URL ký còn hạn, không ký và hết hạn lần lượt trả 200, 403, 403. |
| Làm mới dashboard và cache | AWS, 22/12 | 10/10 trả 200, từ 378,1 đến 1.284,3 ms. Đủ 10 log Reader khớp request ID. Không ghi nhận lượt gọi Cost Explorer trong cửa sổ 4,77 giây. |
| Cảnh báo vượt ngưỡng | AWS, đầu vào mô phỏng | 0 → 1 → 2 → 0 → 1 tạo hai tin SQS, ở vị trí 1 và 4 tính từ 0. |
| Cảnh báo email | AWS, EC2 thật, 26/12 | Đã nhận thư trong Gmail. Số EC2, ngưỡng và phiên bản snapshot khớp với lượt chạm ngưỡng lúc 16:02:05 UTC. [Đối chiếu email và log](Tuan-4-Canh-bao-email-EC2.md) |
| Giới hạn Cost Explorer | AWS | Quy tắc chi phí đúng lịch, giới hạn cấu hình 3. Bộ đếm ngày 21–22/12 UTC không có bản ghi trong lần đọc. |
| T08 CloudWatch | AWS, cửa sổ 19–20/12 | 268 lỗi Inventory và 3 lỗi Cost khớp theo hàm và phút với 271 lượt SCP chặn `kms:Decrypt`. Inventory phục hồi, Cost thành công qua lịch thử ngày 27/12. [Điều tra và phòng ngừa](bien-ban-t08.md) |

**Lịch Inventory.** [Lần đo đầu](evidence/week4-acceptance.json) chỉ thu được một lượt nên chưa đủ để tính chu kỳ. [Lần đo tiếp theo](evidence/week4-cadence.json) xác nhận hai lượt cách nhau đúng 900 giây và 8/8 snapshot khớp. [API 400](evidence/week4-snapshot.json) · [Kiểm thử ngày 22/12](evidence/local-tests.txt) · [Báo cáo Tuần 3](../tuan_3/bao-cao-nop.md)

**Lịch Cost.** [Ngày 20/12](van-hanh.md#đối-chiếu-lịch-cost-lúc-0830), EventBridge kích hoạt đúng 08:30. Chính sách kiểm soát dịch vụ (SCP) chặn giải mã của LabRole và Lambda ghi nhận một sự kiện bị loại lúc 08:33. [Ngày 22/12](evidence/t08-kms.json) có thêm ba lần từ chối. Ngày 27/12, lịch thử 19:28 chạy thành công. Ngày 28/12, lịch chính chuyển từ 08:30 sang 12:00 giờ Việt Nam. CloudWatch ghi nhận cost_complete từ aws.events, cùng phiên bản với DynamoDB và cùng thời điểm quan sát với API.

### Kiểm tra bổ sung ngày 27/12

[Lượt thử Cost](evidence/cost-integration-27-12.json) trả HTTP 200, khớp tổng tháng và thời gian trong DynamoDB. Với dữ liệu mô phỏng 9,99 → 10 → 11 USD, hai sự kiện đạt ngưỡng chỉ tạo một thư tại mốc 10 USD. [Ảnh dashboard và Gmail](README.md#kiểm-thử-tích-hợp-tối-2712) · [Biên bản tích hợp](van-hanh.md#kiểm-thử-tích-hợp-tối-2712)

### Xác minh trên stack hiện hữu

Ngày 27/12 từ 22:42 đến 22:45 giờ Việt Nam, cả hai rule chuyển từ ENABLED sang DISABLED rồi trở lại ENABLED. Một lượt kiểm tra trùng lúc tạm dừng đã dừng ở điều kiện yêu cầu lịch bật. Chạy lại sau khi khôi phục cho kết quả 10/10 HTTP 200 trong 430–461 ms, bộ đếm trang Cost Explorer giữ nguyên ở 2. API và DynamoDB cùng ghi nhận EC2 giảm từ 1 xuống 0.

AWS chấp nhận cả hai mẫu CloudFormation. Hai mẫu khớp stack hiện hữu, mã bốn hàm Lambda và tệp HTML trên S3 khớp nguồn triển khai. Phép thử cập nhật tham số của stack chính, không dựng lại tài khoản trống. [Kết quả AWS](evidence/final-aws-27-12.json) · [25 ca ngoại tuyến](evidence/local-tests-27-12.txt)

## Chi phí và bàn giao

DynamoDB on-demand phù hợp với tải thưa. Với 300 lượt làm mới và 30 trang Cost Explorer trong 30 ngày, mô hình có máy demo và thư cảnh báo là 1,1944 USD. Bốn alarm và phần đọc ghi bổ sung tăng khoảng 0,4066 USD, đưa tổng lên **1,6010 USD/tháng** trước ưu đãi. Mức dùng toàn Lab trên Academy lần lượt là 0 USD ngày 22/12, 0,10 USD ngày 27/12 và **0,20/50 USD** tại lần quan sát ngày 28/12. [Chi phí tháng](chi-phi-thang.md)

Phiên chiều 28/12 ghi nhận 0 EC2 chạy ở cả hai vùng, bốn alarm OK và hai lịch DISABLED trước End Lab. Tại phút 09:16, video ghi nhận 0 EC2 tại us-east-1. Giữ hai stack, bucket và ổ gp3 8 GiB để phục vụ buổi bảo vệ. [Bàn giao và dọn tài nguyên](ban-giao.md)

## AI hỗ trợ và phần sinh viên xác nhận

**Sinh viên.** Trần Hữu Thành Đô chọn ngưỡng chi phí 10 USD, xác nhận đăng ký SNS, tham gia đối chiếu T08, quay và thuyết minh thao tác bật, dừng EC2. Sinh viên quyết định phạm vi demo, yêu cầu phân biệt cảnh báo mô phỏng và cảnh báo thật, rà soát nội dung và tự thực hiện commit, push.

**Phần có AI hỗ trợ.** ChatGPT/Codex hỗ trợ viết và sửa mã Lambda, CloudFormation, giao diện và kiểm thử, vận hành CloudShell trong phiên được cấp quyền, đối chiếu CloudWatch với CloudTrail và soạn tài liệu. AI cũng hỗ trợ kịch bản, phụ đề, cân bằng âm lượng và đối chiếu các mốc trong video. Claude được dùng để rà soát theo tiêu chí, qua đó phát hiện thiếu biểu đồ và điểm chưa rõ trong nhật ký.

**Cách kiểm chứng.** T08 dựa vào mã sự kiện và mốc giờ thay vì suy đoán thời điểm đóng Lab. Đối với cảnh báo, so thời gian quan sát và phiên bản trong thư với bản ghi API và log relay. Phần chi phí tách số trả về từ Cost Explorer, mức sử dụng Academy và ca thử 10 USD. [Nhật ký](worklog.md) · [Bằng chứng](nghiem-thu-28-12.md)
