# Operations dashboard for the Learner Lab — Báo cáo Tuần 4

**Đề tài 655 · AWS Learner Lab · us-east-1 · Cập nhật 27/12/2026**

Dashboard hiển thị trạng thái EC2, RDS, SageMaker, EKS và chi phí ước tính theo ngày. Hệ thống phát cảnh báo khi số EC2 đang chạy chuyển từ dưới ngưỡng sang đạt hoặc vượt ngưỡng. Ngưỡng demo là 1 máy. Mã và CloudFormation của stack chính nằm ở [Tuần 2](../tuan_2/README.md). Đợt kiểm thử ngày 22/12 sử dụng mã tại commit `862ec0a`.

**Cập nhật 27/12.** Ngoài cảnh báo số máy, Lambda Cost kiểm tra tổng chi phí tháng UTC với ngưỡng 10 USD. Dashboard bổ sung danh sách EC2 đang chạy. [Đối chiếu bản triển khai](van-hanh.md)

## Kiến trúc

```mermaid
flowchart TD
    A["EventBridge · 15 phút"] --> I["Lambda Inventory"]
    B["EventBridge · 08:30 UTC+7"] --> C["Lambda Cost · ngưỡng tháng 10 USD"]
    V["EC2 · RDS · SageMaker · EKS"] --> I
    CE["Cost Explorer"] --> C
    I --> D["DynamoDB · snapshot và cache"]
    C --> D
    I --> N["SNS FIFO"] --> Q["SQS xác minh"]
    S["S3 riêng tư · URL ký trước"] --> U["Dashboard trình duyệt"]
    U --> G["API Gateway · kiểm tra tham số"] --> R["Lambda Reader · xác thực token"] --> D
    I -. log .-> W["CloudWatch Logs"]
    W -->|alert_publish hoặc cost_threshold| L["Lambda chuyển tiếp"]
    L -->|Đọc snapshot và ghi khóa chống lặp| D
    L -->|Gửi khi đủ điều kiện| T["SNS Standard"] --> M["Email đã xác nhận"]
    C -. log .-> W
    R -. log .-> W
```

## Demo và đối chiếu

Ngày 26/12, dashboard ghi nhận 0 → 1 → 0 EC2 đang chạy tại các mốc 16:37:27, 16:42:20 và 16:52:50 UTC. Lượt giữa hiển thị cảnh báo. Khi dừng máy và kiểm kê lại, dashboard trở về dưới ngưỡng. [Ảnh theo mốc video](README.md#video-demo)

Ngày 27/12, truy vấn DynamoDB với `PK = INV#us-east-1#EC2` và `SK = LATEST` cho kết quả khớp với API cả về thời điểm và số máy đang chạy. Lúc 11:39:15 UTC có 1 máy. Sau khi dừng máy, lúc 11:40:44 UTC số máy về 0. [Kết quả đối chiếu](evidence/aws-27-12.json)

## Nghiệm thu

| Ca | Môi trường | Kết quả |
| --- | --- | --- |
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
| T08 CloudWatch | AWS, đối chiếu lịch sử | Rà từng mốc 5 phút bằng chuỗi 60 giây và log. 89 sự kiện Inventory và 1 sự kiện Cost bị loại bỏ trùng phút có Errors và thiếu Invocations. [CloudTrail](bien-ban-t08.md) ghi 271 lần SCP chặn `kms:Decrypt`, khớp 271 lỗi theo hàm và phút. |

[JSON nghiệm thu AWS](evidence/week4-acceptance.json) · [JSON API 400](evidence/week4-snapshot.json) · [JSON hai lượt EventBridge](evidence/week4-cadence.json) · [Kết quả cục bộ](evidence/local-tests.txt) · [Biên bản T08](bien-ban-t08.md). JSON nghiệm thu ban đầu ghi ca lịch chưa đạt vì chỉ có một lượt. JSON hai lượt được thu sau và xác nhận ca đạt. Kết quả Tuần 3 giữ riêng để đối chiếu, gồm 8/8 snapshot qua ba tầng, EC2 0→1→0 và kiểm thử alarm cô lập. [Báo cáo Tuần 3](../tuan_3/bao-cao-nop.md)

[CloudWatch ngày 20/12](van-hanh.md#đối-chiếu-lịch-cost-lúc-0830) xác nhận lịch chính kích hoạt đúng 08:30, Lambda nhận sự kiện và ghi nhận lỗi. Lúc 08:33 có một sự kiện bị loại. Trong cửa sổ giám sát 24 giờ ngày 22/12, Lambda Cost có một điểm Errors lúc 08:30 giờ Việt Nam và thiếu dữ liệu Invocations, Duration. Lần gọi thủ công ngày 27/12 thành công. Chưa có minh chứng xác nhận lượt chạy tự động lúc 08:30 khi Lab đang hoạt động.

### Kiểm tra bổ sung ngày 27/12

Lịch EventBridge chạy một lần lúc 19:28 giờ Việt Nam đã kích hoạt Lambda Cost. Tổng chi phí và thời điểm trên API khớp DynamoDB. Lịch chính vẫn giữ nguyên mốc 08:30. Trong ca tích hợp dùng dữ liệu mô phỏng 9,99 → 10 → 11 USD, hai sự kiện đạt ngưỡng chỉ tạo một thư tại mốc 10 USD. [Ảnh dashboard và Gmail](README.md#kiểm-thử-tích-hợp-tối-2712) · [Biên bản tích hợp](van-hanh.md#kiểm-thử-tích-hợp-tối-2712)

### Xác minh trên stack hiện hữu

Ngày 27/12 từ 22:42 đến 22:45 giờ Việt Nam, cả hai rule chuyển từ ENABLED sang DISABLED rồi trở lại ENABLED. Một lượt kiểm tra trùng lúc tạm dừng đã dừng ở điều kiện yêu cầu lịch bật. Chạy lại sau khi khôi phục cho kết quả 10/10 HTTP 200 trong 430–461 ms, bộ đếm trang Cost Explorer giữ nguyên ở 2. API và DynamoDB cùng ghi nhận EC2 giảm từ 1 xuống 0.

AWS chấp nhận cả hai mẫu CloudFormation. Hai mẫu khớp stack hiện hữu, mã bốn hàm Lambda và tệp HTML trên S3 khớp nguồn triển khai. Phép thử cập nhật tham số của stack chính, không dựng lại tài khoản trống. [Kết quả AWS](evidence/final-aws-27-12.json) · [25 ca ngoại tuyến](evidence/local-tests-27-12.txt)

## Chi phí và bàn giao

DynamoDB on-demand phù hợp với tải kiểm kê định kỳ và lượt làm mới thưa. Mô hình gốc khoảng **0,40 USD/tháng** cho dashboard. Khi tính cả ổ gp3, 10 giờ EC2 và IPv4, tổng dự kiến tăng từ 1,1875 lên **1,1944 USD/tháng** sau nâng cấp. Chi phí API Cost Explorer chiếm khoảng **0,30 USD/tháng** theo giả định một trang/ngày. AWS Academy hiển thị mức sử dụng toàn tài khoản **0 USD ngày 22/12** và **0,10 USD ngày 27/12** trên hạn mức 50 USD. [Chi phí tháng](chi-phi-thang.md)

Số tài nguyên có đủ hai tag Project và Owner tại us-east-1 tăng từ 15 ngày 22/12 lên 19 ngày 27/12. Khi kết thúc phiên Lab, hai vùng đã kiểm kê đều có 0 EC2 chạy. Hai stack và ổ gp3 8 GiB được giữ lại để phục vụ buổi bảo vệ. [Bàn giao và dọn tài nguyên](ban-giao.md)

## AI hỗ trợ và phần sinh viên xác nhận

Sinh viên thực hiện video demo và xác nhận đăng ký email SNS. ChatGPT hỗ trợ viết mã, chạy kiểm thử trên AWS, đối chiếu T08 và tổng hợp kết quả. [Nhật ký thực hiện](worklog.md)
