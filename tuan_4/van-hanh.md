# Đề tài 655 · Triển khai và đối chiếu hệ thống

**Ngày 27/12/2026 · us-east-1** · [Sơ đồ](bao-cao-tong-ket.md#kiến-trúc) · [Số liệu đã lược thông tin cá nhân](evidence/aws-27-12.json) · [Bàn giao](ban-giao.md)

## Hai chức năng mới

- Bấm Làm mới và xem bảng dưới các thẻ tài nguyên để biết tên, Instance ID và loại máy đang chạy tại thời điểm kiểm kê. Bộ thu thập loại trùng theo ID, lưu tối đa 100 dòng chi tiết nhưng đếm toàn bộ máy chạy. Snapshot cũ chỉ có số lượng. Tên máy được hiển thị bằng textContent, không ghép vào HTML. Tránh thông tin cá nhân trong tag Name.
- Lambda Cost lấy UnblendedCost của toàn tài khoản từ ngày 1 đến ngày hiện tại theo UTC. Ngưỡng 10 USD áp dụng cho cả tháng đang xem, độc lập với số ngày người dùng lọc. Chỉ xét sau khi đọc hết trang với đơn vị USD. Hết hạn mức 3 trang/ngày hoặc lỗi thì giữ snapshot tốt trước đó. Kiểm tra nhãn dữ liệu cũ và giờ UTC. Số liệu có thể điều chỉnh, không phải hóa đơn cuối cùng.

## Các bước tái triển khai

Trong AWS Academy, chọn **Start Lab** và mở CloudShell tại `us-east-1`. Dùng LabRole và bucket riêng tư theo [hướng dẫn Tuần 1](../tuan_1/huong-dan-kiem-tra-nen-tang.md). Bucket cần tag `Project=learner-lab-ops-dashboard`, tag `Owner` và cả bốn cờ Block Public Access.

Chạy các lệnh trong thư mục `tuan_2` với tệp shell ở định dạng LF. Khi cập nhật stack hiện hữu, dùng lại tệp `.demo-token` của lần triển khai trước. Khi triển khai mới, `deploy.sh` tự tạo token. Giữ token ngoài Git và gói ZIP.

**Cấu hình chung**

```bash
export AWS_DEFAULT_REGION=us-east-1
export DASHBOARD_BUCKET=learner-lab-ops-dashboard-w1-2b7e1a
export EC2_THRESHOLD=1 COST_THRESHOLD_USD=10
```

**Đăng ký email**

Chỉ chạy hai lệnh sau khi tạo stack email lần đầu hoặc thay đổi địa chỉ nhận cảnh báo. Khi cập nhật với địa chỉ hiện có, giữ biến `ALERT_EMAIL` ở trạng thái chưa đặt.

```bash
read -r -p "Email nhận cảnh báo " ALERT_EMAIL
export ALERT_EMAIL
```

**Triển khai và kiểm tra**

Chạy `bash deploy.sh`. Với địa chỉ mới, xác nhận đăng ký qua thư SNS trước khi kiểm tra. Script yêu cầu đúng một đăng ký email đã xác nhận.

```bash
python3 check_lab.py --inventory --cost
```

Tùy chọn `--cost` sử dụng hạn mức truy vấn Cost Explorer. Để chỉ đọc kết quả đã lưu, chạy `python3 check_lab.py`.

**Truy cập dashboard**

Tạo URL có hiệu lực 15 phút bằng lệnh dưới đây. Mở URL và nhập token vào ô mật khẩu. Giữ kín cả URL đã ký và token truy cập.

```bash
aws s3 presign "s3://$DASHBOARD_BUCKET/dashboard/index.html" --region us-east-1 --expires-in 900
```

## Cơ chế cảnh báo và giới hạn

| Nguồn | Điều kiện | Khóa chống gửi lặp |
| --- | --- | --- |
| EC2 | Có mốc dưới ngưỡng, sau đó số máy chạy đạt ít nhất 1 | PK theo vùng và EC2, SK theo phiên bản |
| Chi phí | Tổng lũy kế tháng đạt ít nhất 10 USD | PK theo tháng UTC, SK EMAIL#MONTH |

Inventory phát SNS FIFO cho SQS và ghi alert_publish. Cost ghi cost_threshold. Hai bộ lọc CloudWatch Logs chuyển sự kiện thật vào Lambda relay. Relay đọc SNAP# theo đúng phiên bản, so lại ngưỡng, giữ khóa DynamoDB 45 giây, gửi SNS Standard rồi ghi Message ID. TTL của khóa là 60 ngày. Hai lần thử lại được cấu hình cho Lambda bất đồng bộ. Nếu SNS nhận tin nhưng lần ghi kết quả bị lỗi, vẫn có khả năng thư trùng. Kiểm tra email_error, cost_email_published, ec2_email_published và hậu tố _duplicate trong log relay. Không bảo đảm giao thư đúng một lần.

## Minh chứng sau triển khai

| Mốc UTC ngày 27/12 | Quan sát |
| --- | --- |
| 11:39:15.589 | EC2 running 1, có 1 dòng chi tiết. API 200, khớp LATEST cả dữ liệu và giờ. |
| 11:39:20.536 | Cost gọi thủ công thành công. Dữ liệu lũy kế xấp xỉ 0 USD, reached=false. |
| 11:40:44.490 | Sau khi dừng máy demo, running 0 và 0 dòng, API 200 khớp LATEST. |
| 11:41 | Gọi publish_once hai lần cùng khóa TEST riêng trên CloudShell, dùng DynamoDB và SNS thật. Một Message ID và một kết quả rỗng. Gmail trường hiển thị một thư [TEST] lúc 18:41 giờ Việt Nam. |

Mốc 10 USD được kiểm thử bằng số liệu mô phỏng cục bộ. Thư thử xác nhận đoạn gửi và chống lặp trên AWS. Không ghi chi phí giả vào bảng dữ liệu thật. Chưa quan sát luồng tự động trọn vẹn khi chi phí thật chạm ngưỡng. Lịch Cost bật với cron(30 1 * * ? *). Lần gọi thủ công không chứng minh ca chạy tự động lúc 08:30 giờ Việt Nam. [T08](bien-ban-t08.md) còn mở.

Để kiểm tra lịch khi Lab đang hoạt động, xem log Cost sau 08:30, lọc cost_complete có trigger aws.events. So versionKey trong log với SNAP# cùng phiên bản ở PK COST#LAB_ACCOUNT#YYYY-MM. Kiểm tra Invocations, Errors và AsyncEventsDropped trong cùng phút. Nếu không có log thành công, ghi thiếu bằng chứng và xem quyền LabRole, trạng thái phiên, lịch và target trước khi kết luận.

## Thử lại thư trong CloudShell

Trong tuan_2 của bản mã đầy đủ, chạy `python3 test_email_aws.py` để xem chế độ thử không gửi. Để thực sự gửi, đặt ALERT_EMAIL trùng với email đã xác nhận rồi chạy `python3 test_email_aws.py --send`. Chương trình chỉ chấp nhận topic có đúng một đích email đã xác nhận, dùng khóa TEST theo ngày UTC, không thay đổi chi phí hay khóa cảnh báo của tháng. Chạy lại cùng ngày sẽ bị chặn nếu lần trước đã ghi Message ID. Tìm tiêu đề `[TEST] AWS Learner Lab - Thu canh bao 10 USD` trong Gmail.

## Kiểm tra cục bộ và dọn máy

Từ gốc repo, chạy `python tuan_4/verify_project.py` với Python 3.11 trở lên, Node.js 22 trở lên và Git. Lệnh gọi smoke Tuần 2, 9 kiểm thử hồi quy, 4 kiểm thử giao diện, 7 kiểm thử thông báo, sinh hai mẫu CloudFormation và rà mẫu bí mật trong văn bản. Quét mẫu không đọc nội dung hình ảnh, video hay kho nén. CI dùng cùng lệnh, không cần AWS credentials.

Trong CloudShell ở thư mục tuan_2, chạy `python3 cleanup_demo.py` để chỉ kiểm kê. Muốn dừng máy, dùng `python3 cleanup_demo.py --stop ID_MAY_DEMO` với ID vừa kiểm tra. Script yêu cầu đúng một máy demo-dashboard-ec2 ở us-east-1 và không xóa ổ đĩa. Sau dừng, chạy `python3 check_lab.py --inventory`, xác nhận running 0, sau đó End Lab. Không dùng Reset Lab.

## Khi cần khôi phục

Giữ bộ mã triển khai cũ và token riêng. Kiểm tra Events của stack lỗi và trạng thái rollback. Nếu chỉ cần khôi phục giao diện, dùng bản index.html cũ đã thay đúng endpoint rồi tải lại dashboard/index.html với Cache-Control no-store. Nếu cần hoàn nguyên Lambda, dùng gói và mẫu CloudFormation của lần triển khai tốt, không xóa bảng Snapshots hoặc đăng ký SNS. Hai stack cập nhật độc lập nên cần kiểm tra lại cả hai sau khi khôi phục.
