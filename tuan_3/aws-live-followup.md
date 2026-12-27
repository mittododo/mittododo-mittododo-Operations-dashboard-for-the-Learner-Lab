# Kiểm thử bổ sung trên AWS ngày 21/12

Region: us-east-1. Stack Week 2: UPDATE_COMPLETE. Thực hiện kiểm thử bằng bản triển khai thật có sẵn, không tạo IAM user/role.

## EC2 — dữ liệu thật

Một instance t3.micro Amazon Linux 2023 được gắn tag Project/Owner, không gán IP công khai; dùng VPC và security group mặc định, không thêm quy tắc mạng. Gọi thủ công Inventory của stack trước, trong và sau ca kiểm thử. Không đổi lịch EventBridge hoặc gọi Cost Explorer trực tiếp.

| Thời gian UTC+7 | Trạng thái | EC2 | Lambda | DynamoDB | API | HTTP |
|---|---|---:|---:|---:|---:|---:|
| 20:50:30 | Baseline | 0 | 0 | 0 | 0 | 200 |
| 20:50:50 | Running | 1 | 1 | 1 | 1 | 200 |
| 20:51:17 | Sau terminate | 0 | 0 | 0 | 0 | 200 |

**Đạt 3/3**, instance thử đã terminate; đếm EC2 quay về 0. Đây là ca tích hợp thực tế với lần gọi Inventory thủ công, không phải ca kiểm chứng lịch EventBridge. API trả số đếm kiểu chuỗi ở lượt đầu, nên script chuẩn hóa về integer để so sánh số lượng. Chưa chụp dashboard trình duyệt khi instance còn running; không đánh đồng kết quả API với ảnh giao diện.

## CloudWatch

Đã truy vấn lại metric lịch sử bằng GetMetricData 60 giây và đối chiếu log. Xem [phân tích chi tiết](monitoring-audit.md).

**Phân biệt hai ca.** [T08](../tuan_4/bien-ban-t08.md) là sự cố quyền giải mã của Inventory và Cost trong cửa sổ 19–20/12. Hai hàm đã có lượt chạy thành công sau đó. Lỗi ngày 21/12 dưới đây được tạo có chủ đích trên Lambda riêng để kiểm tra alarm trở về OK.

## CloudWatch Alarm — lỗi thật trên Lambda cô lập

Một Lambda riêng sử dụng LabRole và một alarm riêng, namespace AWS/Lambda, metric Errors, statistic Sum, period 60 giây, ngưỡng >=1, 1/1 datapoint, missing data notBreaching; không bật alarm actions, vì mục tiêu là xác minh trạng thái giám sát. Kiểm thử SNS của dashboard là ca độc lập đã có trong hồ sơ trước.

| Thời gian UTC+7 (StateUpdatedTimestamp) | Sự kiện | Errors | Trạng thái |
|---|---|---:|---|
| 20:52:31.878 | Invoke thành công | 0 | OK |
| 20:53:31.877 | Invoke lỗi có kiểm soát, FunctionError=Unhandled | 1 | ALARM |
| 20:54:31.879 | Invoke khôi phục thành công | 0 | OK |

**Đạt**: CloudWatch ghi lại cả ba chuyển trạng thái trong alarm history. Tài nguyên thử đã được dọn: alarm, Lambda, log group. Không thay đổi cấu hình Alarm của stack đang vận hành.

## Dữ liệu gốc và mã kiểm thử

- [EC2 thật](evidence/week3-ec2-live.json) · [Mã test EC2](week3-ec2-test.py)
- [Alarm thật](evidence/week3-alarm-live.json) · [Mã test Alarm](week3-alarm-test.py)
- [Truy vấn lại metric 60 giây](evidence/week3-monitoring-requery.json) · [Mã truy vấn](week3-monitoring-requery.py)

Các tệp JSON được tải nguyên vẹn từ AWS CloudShell. Mã test có thao tác tạo tài nguyên tạm và dọn trong finally; chỉ chạy trong Learner Lab khi được phép, không chạy trên tài khoản production. Chạy lại các ca tạo tài nguyên sẽ phát sinh mức sử dụng Lab nhỏ và có thể kích hoạt cảnh báo nghiệp vụ của stack. Không công khai token hoặc URL có chữ ký.
