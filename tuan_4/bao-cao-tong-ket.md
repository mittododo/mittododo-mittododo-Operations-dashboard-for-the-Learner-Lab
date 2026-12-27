# Operations dashboard for the Learner Lab — Báo cáo Tuần 4

**Đề tài 655 · AWS Learner Lab · us-east-1 · Cập nhật 27/12/2026**

Dashboard hiển thị trạng thái EC2, RDS, SageMaker, EKS và chi phí ước tính theo ngày. Hệ thống phát cảnh báo khi số EC2 đang chạy chuyển từ dưới ngưỡng sang đạt hoặc vượt ngưỡng. Ngưỡng demo là 1 máy. Mã và CloudFormation của stack chính nằm ở [Tuần 2](../tuan_2/README.md). Mã cục bộ tại commit `862ec0a` là mốc chạy hồi quy.

**Cập nhật 27/12.** Ngoài cảnh báo số máy, Lambda Cost kiểm tra tổng chi phí tháng UTC với ngưỡng 10 USD. Dashboard bổ sung danh sách EC2 đang chạy. [Đối chiếu bản triển khai](van-hanh.md)

## Kiến trúc

```mermaid
flowchart TD
    A["EventBridge · 15 phút"] --> I["Lambda Inventory"]
    B["EventBridge · mỗi ngày"] --> C["Lambda Cost"]
    V["EC2 · RDS · SageMaker · EKS"] --> I
    CE["Cost Explorer"] --> C
    I --> D["DynamoDB · snapshot và cache"]
    C --> D
    I --> N["SNS FIFO"] --> Q["SQS xác minh"]
    S["S3 riêng tư · URL ký trước"] --> U["Dashboard trình duyệt"]
    U --> G["API Gateway · kiểm tra tham số"] --> R["Lambda Reader · xác thực token"] --> D
    I -. log .-> W["CloudWatch Logs"]
    W -->|alert_publish hoặc cost_threshold| L["Lambda chuyển tiếp"]
    L -->|Đọc đúng phiên bản| D
    L -->|Kiểm tra khóa chống lặp| T["SNS Standard"] --> M["Email đã xác nhận"]
    C -. log .-> W
    R -. log .-> W
```

## Demo và đối chiếu

Ngày 26/12, dashboard ghi nhận 0 → 1 → 0 EC2 đang chạy tại các mốc 16:37:27, 16:42:20 và 16:52:50 UTC. Lượt giữa hiển thị cảnh báo. Khi dừng máy và kiểm kê lại, dashboard trở về dưới ngưỡng. [Ảnh theo mốc video](README.md#video-demo)

Trong bản quay gốc, so sánh bằng với tiền tố `SNAP#` trả về 0 dòng. Bản dựng cuối bổ sung hướng dẫn và kết quả đọc thật ngày 27/12. Với PK `INV#us-east-1#EC2`, dùng SK bắt đầu bằng `SNAP#` để xem lịch sử hoặc SK bằng `LATEST` để xem bản mới nhất. Minh chứng đối chiếu 8/8 snapshot bên dưới thuộc hai lượt ngày 22/12.

## Nghiệm thu

| Ca | Môi trường | Kết quả |
| --- | --- | --- |
| Snapshot mới và API lịch sử | AWS, 22/12 | Hai lượt 10:21:10 và 10:36:10 giờ Việt Nam cách nhau 900 giây. Cả 8/8 snapshot khớp giữa log Lambda, DynamoDB và API lịch sử. |
| Snapshot mới, cũ, thiếu, rỗng | Cục bộ, fixture | Python và JavaScript phân biệt được bốn trạng thái. Tổng hồi quy 12/12. |
| API thiếu tham số, token sai | Cục bộ và AWS | API Gateway trả 400 khi thiếu tham số bắt buộc. Token sai trả 401. |
| S3 riêng tư | AWS | URL ký còn hạn, không ký và hết hạn lần lượt trả 200, 403, 403. |
| Làm mới dashboard và cache | AWS | 10/10 trả 200, từ 378,1 đến 1.284,3 ms. Đủ 10 log Reader khớp request ID. Không ghi nhận lượt gọi Cost Explorer trong cửa sổ 4,77 giây. |
| Cảnh báo vượt ngưỡng | AWS, đầu vào mô phỏng | 0 → 1 → 2 → 0 → 1 tạo hai tin SQS, ở vị trí 1 và 4 tính từ 0. |
| Cảnh báo email | AWS, EC2 thật, 26/12 | Đã nhận thư trong Gmail. Số EC2, ngưỡng và phiên bản snapshot khớp với lượt chạm ngưỡng lúc 16:02:05 UTC. [Đối chiếu email và log](Tuan-4-Canh-bao-email-EC2.md) |
| Giới hạn Cost Explorer | AWS | Quy tắc chi phí đúng lịch, giới hạn cấu hình 3. Bộ đếm ngày 21–22/12 UTC không có bản ghi trong lần đọc. |
| T08 CloudWatch | AWS, đối chiếu lịch sử | Rà từng mốc 5 phút bằng chuỗi 60 giây và log. 89 sự kiện Inventory và 1 sự kiện Cost bị loại bỏ trùng phút có Errors và thiếu Invocations. Nguyên nhân loại bỏ còn mở. |

[JSON nghiệm thu AWS](evidence/week4-acceptance.json) · [JSON API 400](evidence/week4-snapshot.json) · [JSON hai lượt EventBridge](evidence/week4-cadence.json) · [Kết quả cục bộ](evidence/local-tests.txt) · [Biên bản T08](bien-ban-t08.md). JSON nghiệm thu ban đầu ghi ca lịch chưa đạt vì chỉ có một lượt. JSON hai lượt được thu sau và xác nhận ca đạt. Kết quả Tuần 3 giữ riêng để đối chiếu, gồm 8/8 snapshot qua ba tầng, EC2 0→1→0 và kiểm thử alarm cô lập. [Báo cáo Tuần 3](../tuan_3/bao-cao-nop.md)

Trong cửa sổ giám sát 24 giờ của lượt nghiệm thu mới, Cost không có điểm Invocations hoặc Duration. Một điểm Errors xuất hiện lúc 08:30 giờ Việt Nam. Giữ ca lịch Cost ở trạng thái cần kiểm tra qua mốc chạy khi Lab hoạt động. Kết quả cache khi làm mới đã được kiểm tra riêng.

## Chi phí và bàn giao

DynamoDB on-demand phù hợp với tải kiểm kê định kỳ và lượt làm mới thưa. Ước tính toàn stack khoảng **0,40 USD/tháng** ở tải demo theo đơn giá tham chiếu của hồ sơ Tuần 2. Chi phí API Cost Explorer chiếm khoảng **0,30 USD/tháng** theo giả định một trang/ngày. Màn hình Learner Lab quan sát mức **0 USD/50 USD** cho toàn tài khoản, có độ trễ cập nhật. [Chi phí tháng](chi-phi-thang.md)

Kiểm kê trước dọn ghi nhận stack ở trạng thái UPDATE_COMPLETE, với 15 tài nguyên có đủ Project/Owner tại us-east-1. DynamoDB đang dùng PAY_PER_REQUEST. Các lịch và tài nguyên phục vụ demo được giữ để bảo toàn khả năng trình diễn. [Bàn giao và dọn tài nguyên](ban-giao.md)

## AI hỗ trợ và phần sinh viên xác nhận

ChatGPT hỗ trợ đọc phản hồi, đối chiếu T08, tổng hợp minh chứng và soạn hồ sơ. Ngày 27/12, Codex hỗ trợ viết mã, cập nhật hai stack và kiểm tra dữ liệu, thư thử cùng video. Sinh viên chọn ngưỡng chi phí 10 USD. [Worklog](worklog.md)
