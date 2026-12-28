# Tuần 4 — Nghiệm thu cảnh báo email khi EC2 chạm ngưỡng

**Đề tài 655 · AWS Learner Lab · us-east-1 · 26/12/2026**

## Triển khai

**Bổ sung 27/12.** Mã dựng stack hiện có trong [email_stack.py](../tuan_2/email_stack.py), mã gửi trong [email_relay.py](../tuan_2/email_relay.py). Stack giữ nguyên đăng ký email và thêm luồng chi phí. [Cách thử và phạm vi đã xác minh](van-hanh.md)

Cảnh báo kích hoạt khi số EC2 đang chạy chuyển từ dưới ngưỡng sang đạt hoặc vượt ngưỡng. Bản demo cấu hình ngưỡng **1 EC2**. Nếu lần kiểm kê tiếp theo vẫn ở trên ngưỡng, hệ thống không tạo sự kiện cảnh báo mới.

Stack **learner-lab-ops-ec2-email** theo dõi log **alert_publish** cho EC2 thật trong CloudWatch. Lambda chuyển tiếp đọc snapshot DynamoDB theo phiên bản ghi trong sự kiện, rồi phát thông báo tới SNS Standard để chuyển vào email đã xác nhận. SNS FIFO tiếp tục đưa cảnh báo tới hàng đợi SQS của luồng nghiệm thu ban đầu.

~~~mermaid
flowchart LR
    L["CloudWatch log cảnh báo EC2"] --> R["Lambda chuyển tiếp"]
    R --> T["SNS Standard"] --> M["Hộp thư đã xác nhận"]
~~~

## Kết quả ca thử EC2 thật

| Kiểm tra | Kết quả |
| --- | --- |
| Đăng ký nhận email | AWS ghi nhận **1 đăng ký email đã xác nhận**. |
| Mốc dưới ngưỡng | Snapshot ghi nhận **0 EC2** lúc **16:01:19.062 UTC** ngày 26/12/2026. |
| Mốc chạm ngưỡng | Snapshot ghi nhận **1 EC2** lúc **16:02:05.959 UTC**, tức **23:02:05** giờ Việt Nam. |
| Đối chiếu snapshot | `2026-12-26T16:02:05.414Z#bfa04a3d-8915-4327-8de2-c323f4cd5d5f`. |
| Phát thông báo qua SNS | Log relay ghi `ec2_email_published` cho cùng phiên bản snapshot. SNS trả Message ID `5fa36a58-17f7-5e5b-853b-09f1f0b0bbd7`. |
| Xác minh hộp thư đến | **Đã nhận thư trong Gmail.** Thư ghi nhận 1 máy, ngưỡng 1, đúng thời điểm kiểm kê và mã snapshot nêu trên. |

## Đối chiếu thư đã nhận

![Thư SNS về EC2 tại us-east-1, thời điểm kiểm kê 16:02:05.959 UTC](evidence/email-ec2.png)

Ảnh này thuộc lượt thử ngày 26/12. Trường Snapshot trong thư dùng để đối chiếu với phiên bản ở log group `/aws/lambda/learner-lab-ops-ec2-email-relay`. Thời điểm 16:02:05.959 UTC là giờ kiểm kê trong thư. Lượt kiểm kê lúc 16:42:20 UTC trên dashboard diễn ra sau đó.

## Đối chiếu ngày 28/12/2026

Email thực nhận có cùng thời gian quan sát 04:21:57.869 UTC và phiên bản với lượt Inventory 04:21:55.454Z. Đây là lần đối chiếu riêng sau video ngày 26/12. [Minh chứng AWS](nghiem-thu-28-12.md)

## Thư trong video nộp ngày 28/12

Ở phút 06:26 của [bản nộp](demo.md), thư báo 1 EC2, ngưỡng 1, cập nhật lúc 12:13:01.471 UTC. Thẻ EC2 lúc 06:00 ghi 12:13:08.771 UTC. Hai mốc cách nhau 7,3 giây. Để kiểm tra phiên bản khớp chính xác, dùng [thư của lượt 04:21:57 UTC](evidence/gmail28.png) và [log relay](evidence/metrics28.png).
