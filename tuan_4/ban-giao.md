# Kiểm kê và bàn giao AWS

## Tình trạng theo lần kiểm tra gần nhất

Sau khi quay demo buổi tối 28/12, giao diện AWS Academy hiển thị **Terminated**, đồng hồ **00:00** và mức sử dụng **0,20/50 USD**. Chỉ số ngân sách có thể cập nhật chậm. Trạng thái phiên không xác nhận trạng thái từng quy tắc EventBridge.

| Hạng mục | Kết quả lưu được | Khi mở lại |
|---|---|---|
| EC2 | Chiều 28/12, hai vùng có 0 máy chạy. [Video buổi tối](evidence/demo-0916.png) xác nhận 0 máy tại us-east-1 lúc 19:29:21 giờ Việt Nam. | Kiểm tra cả hai vùng vì Start Lab có thể khởi động lại máy. |
| EventBridge và CloudWatch | Phiên chiều kết thúc với hai lịch DISABLED và bốn alarm OK. Video buổi tối không xác nhận lại trạng thái cuối phiên của hai lịch. | Đọc trạng thái trước khi bật lại. Kiểm tra lần chạy kế tiếp của Inventory và Cost. |
| Hạ tầng giữ lại | Hai stack và bucket riêng tư phục vụ bảo vệ. Ổ gp3 8 GiB gắn với máy demo vẫn có thể phát sinh phí. | Đối chiếu Project và Owner trước khi dọn. |
| Ngân sách | [Academy](evidence/end28.png) ghi 0,20/50 USD trong ngày 28/12. | Ghi số cuối đợt sau phiên cuối cùng. |

**Vận hành theo phiên** · [Kiểm tra, tạm dừng và bật lại lịch Inventory, Cost](van-hanh.md#quản-lý-lịch-theo-phiên-lab). Nếu cần thu thập liên tục, giữ hai lịch bật và theo dõi [giới hạn SCP của Learner Lab](bien-ban-t08.md).

**Mốc kiểm kê trước dọn:** 22/12/2026 03:24:13 UTC (10:24:13 giờ Việt Nam). Region us-east-1. Stack `learner-lab-ops-week2` ở trạng thái UPDATE_COMPLETE. Số lượng từ CloudFormation describe-stack-resources. Lần đọc lúc 03:31:05 UTC tìm thấy 15 tài nguyên có đủ Project/Owner tại us-east-1, gồm 1 bucket S3 và 1 stack CloudFormation, và 0 tài nguyên mang tag dự án tại us-west-2. API kiểm kê tag và CloudFormation có phạm vi khác nhau. [JSON kiểm kê tag](evidence/week4-inventory.json)

| Tài nguyên | Trước dọn | Lý do giữ trong lúc chờ demo |
| --- | ---: | --- |
| API Gateway | 1 REST API, 1 deployment, 1 stage | Cung cấp endpoint và kiểm tra mã HTTP |
| DynamoDB | 1 bảng | Snapshot, lịch sử, cache và bộ đếm |
| EventBridge | 2 rules | Chạy Inventory và Cost theo lịch |
| Lambda | 3 function, 3 permission | Thu thập và đọc dữ liệu |
| CloudWatch Logs | 3 log group | Đối chiếu request và metric |
| SNS/SQS | 1 topic, 1 subscription, 1 queue, 1 policy | Phát và kiểm chứng cảnh báo |
| S3 artifacts/dashboard | Bucket bên ngoài phạm vi kiểm kê stack | Giữ HTML và mã triển khai trong lúc demo |

CloudFormation chỉ bao phủ tài nguyên thuộc stack. Mốc sau demo cần đối chiếu tiếp Project/Owner ở hai region được phép, S3 và tài nguyên thử nghiệm riêng. Minh chứng Tuần 3 xác nhận EC2 test đã terminate và Lambda/alarm/log group thử đã được dọn ở lần thử đó. [Biên bản Tuần 3](../tuan_3/aws-live-followup.md)

Ngày 26/12, bổ sung stack `learner-lab-ops-ec2-email` trong `us-east-1`. Khi kiểm kê sau demo, ghi thêm SNS Standard, đăng ký email, Lambda chuyển tiếp, log group của Lambda, bộ lọc đăng ký trên log Inventory và quyền gọi Lambda từ CloudWatch Logs. Các tài nguyên này được tạo sau mốc 22/12. [Ca thử email](Tuan-4-Canh-bao-email-EC2.md)

## Thứ tự chốt

1. Thu đủ minh chứng và xác nhận video phát được. Ghi mốc dùng ngân sách của Lab.
2. So khớp danh sách theo Project/Owner với tài nguyên thực tế. Chỉ dọn tài nguyên thử hoặc tài nguyên đã xác nhận không cần bàn giao. Ca SNS xóa hai tin SQS đã khớp. Khi rà DynamoDB, kiểm tra mục `TEST#…` / `ALERT#COUNT` theo log của ca thử, vì mã tạo trạng thái riêng và không gắn TTL cho mục này.
3. Đọc lại danh sách tài nguyên và trạng thái lịch. Ghi trạng thái sau dọn, lý do giữ từng mục, mốc kết thúc Lab và mức chi phí quan sát khi chốt.

## Trạng thái sau demo

[Trước khi bật](evidence/ec2-truoc.png), [khi chạm ngưỡng](evidence/ec2-cham-nguong.png) và [sau khi dừng](evidence/ec2-sau.png) là ba ảnh từ đợt ngày 26/12 tại us-east-1.

| Giờ UTC | EC2 đang chạy | Kết quả quan sát |
| --- | ---: | --- |
| 16:37:27.777 | 0 | Dưới ngưỡng trước khi bật máy |
| 16:42:20.497 | 1 | Chạm ngưỡng sau khi bật máy |
| 16:52:50.882 | 0 | Dưới ngưỡng sau lệnh dừng và kiểm kê lại |

## Chốt phiên 27/12/2026

Máy demo t3.micro chuyển sang Stopped. API và DynamoDB ghi nhận 0 máy lúc 11:40:44 UTC. Hai vùng us-east-1 và us-west-2 đều có 0 EC2 chạy, 0 ổ ở trạng thái available và 0 Elastic IP chưa liên kết. Ổ gp3 8 GiB vẫn gắn với máy demo và có thể tiếp tục phát sinh phí lưu trữ.

Tại ngày 27/12, hai stack và bucket riêng tư được giữ lại, Inventory chạy mỗi 15 phút và Cost chạy lúc 01:30 UTC. Ngày 28/12, Cost chuyển sang 05:00 UTC. Kiểm kê theo hai tag cho kết quả 19 tài nguyên tại us-east-1 và 0 tại us-west-2. Đây là số tài nguyên API tag trả về, không phải tổng tài nguyên trong tài khoản.

AWS Academy hiển thị 0,10/50 USD trước khi End Lab. Đã xác nhận Lab terminated, đồng hồ 00:00. Khi Start Lab lại, máy từng dừng có thể tự khởi động. Kiểm tra EC2 trước buổi demo. [Số liệu đối chiếu](evidence/aws-27-12.json)

**Kiểm tra cuối ngày 27/12.** Sau khi xác định [SCP chặn giải mã trong các phút lỗi T08](bien-ban-t08.md), đã kiểm thử tạm dừng và bật lại cả hai lịch. Inventory giữ chu kỳ 15 phút, Cost giữ mốc 08:30 giờ Việt Nam. Lúc 22:44:39, API khớp DynamoDB với 0 máy và 0 dòng chi tiết. Hai vùng đều không có EC2 đang chạy. Academy xác nhận Terminated. Các lịch đang bật có thể tiếp tục gặp giới hạn quyền ngoài phiên. [Kết quả cuối](evidence/final-aws-27-12.json)

Lần bàn giao tiếp theo có thể chạy [quy trình kiểm tra và dừng máy](van-hanh.md). Không xóa stack hoặc bucket khi còn cần tra cứu minh chứng.

## Phiên sáng 28/12/2026

Máy demo đã dừng. API và DynamoDB cùng về 0 máy. Hai vùng không còn EC2 chạy. Giữ hai stack, bucket và ổ gp3. Trong lần kiểm tra buổi sáng, lịch chính vẫn ENABLED, có thể gặp SCP ngoài phiên. Academy xác nhận Terminated, mức sử dụng 0,20/50 USD. [Minh chứng AWS](nghiem-thu-28-12.md)


## Bàn giao cuối chiều 28/12

Hai stack UPDATE_COMPLETE. Đã bổ sung tag Project và Owner cho EC2 demo cùng ổ gp3 8 GiB sau khi đối chiếu ID và điểm gắn. [Preview 09:51:31 UTC](evidence/live655-preview.jpg) ghi nhận 5 phiên bản hoặc dấu xóa trên S3. Sau đó dừng máy bằng cleanup_demo.py. Inventory lúc 09:53:07 UTC khớp API, cả hai vùng không còn EC2 chạy. Bốn alarm về OK, hai lịch DISABLED, Lab Terminated. [Cách mở lại](van-hanh.md).

Chạy trong thư mục tuan_2 của CloudShell để xem kế hoạch.

```bash
owner=$(aws cloudformation describe-stacks --stack-name learner-lab-ops-week2 --query "Stacks[0].Parameters[?ParameterKey=='Owner'].ParameterValue|[0]" --output text)
python3 ops.py cleanup --owner "$owner"
```

Chỉ sau bảo vệ, sao lưu dữ liệu cần giữ, kiểm tra toàn bộ bucket và các tài nguyên cùng hai tag ở cả hai vùng. Cờ `--confirm-delete` yêu cầu chuỗi `DELETE-<AccountID>-<bucket>`. Khi xác nhận đúng, script xử lý máy đã dừng và ổ đĩa được gắn tag, stack email, stack chính rồi mọi phiên bản trong bucket dự án và bucket. Không dùng nếu bucket có dữ liệu khác. Ngoài phạm vi này, đối chiếu riêng tài nguyên thiếu tag, tài nguyên tạo thủ công và hạ tầng của Academy. Chưa chạy xóa thật.
