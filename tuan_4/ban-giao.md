# Kiểm kê và bàn giao AWS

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

## Thứ tự chốt

1. Thu đủ minh chứng và xác nhận video phát được. Ghi mốc dùng ngân sách của Lab.
2. So khớp danh sách theo Project/Owner với tài nguyên thực tế. Chỉ dọn tài nguyên thử hoặc tài nguyên đã xác nhận không cần bàn giao. Ca SNS xóa hai tin SQS đã khớp. Khi rà DynamoDB, kiểm tra mục `TEST#…` / `ALERT#COUNT` theo log của ca thử, vì mã tạo trạng thái riêng và không gắn TTL cho mục này.
3. Đọc lại danh sách tài nguyên và trạng thái lịch. Ghi trạng thái sau dọn, lý do giữ từng mục, mốc kết thúc Lab và mức chi phí quan sát khi chốt.

**Trạng thái hiện tại:** Chờ demo và kiểm kê sau dọn.

Lưu kết quả `describe-stack-resources` trước và sau dọn. Đối chiếu thêm bằng Tag Editor, CloudWatch Logs và S3 vì phạm vi hỗ trợ tag thay đổi theo dịch vụ. Khi đóng Lab, lưu mốc thời gian theo UTC+7. Trước khi kết thúc, lưu ảnh chi phí đang hiển thị và xác nhận lịch nào còn bật qua `aws events describe-rule`. Dùng [hướng dẫn triển khai Tuần 2](../tuan_2/README.md) nếu cần phục hồi cho buổi bảo vệ.
