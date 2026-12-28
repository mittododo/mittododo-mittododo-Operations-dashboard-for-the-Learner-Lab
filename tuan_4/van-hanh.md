# Đề tài 655 · Triển khai và đối chiếu hệ thống

## Mở lại sau đợt kiểm thử chiều 28/12

Chờ Lab Ready, mở CloudShell us-east-1. Hai lịch đã được tạm dừng và xác minh DISABLED trước End Lab. Thư mục hoạt động là `~/upgrade655/tuan_2`. Không dùng lại token ở thư mục noon655.

```bash
cd ~/upgrade655/tuan_2
python3 ~/lab_schedules.py resume --apply
python3 ops.py rotate --hours 24
python3 check_lab.py --inventory
```

Chỉ cần đổi khi hết hạn hoặc muốn thu hồi token. Đọc riêng tệp .demo-token, không quay màn hình lúc đọc. Khi cập nhật bị gián đoạn, kiểm tra trạng thái stack trước khi xử lý .demo-token.pending. Không đưa các tệp token lên Git. Dùng hướng dẫn tạo URL ký trước ở dưới.

| Lệnh trong tuan_2 | Tác dụng |
|---|---|
| `python3 ops.py bucket --owner 24110012` | Chỉ dùng trên tài khoản mới. Dùng dòng export do lệnh in ra trước khi chạy deploy.sh. |
| `python3 ops.py alarm-test` | Gửi một thư thử Inventory khi alarm đang OK. Kiểm tra lý do TEST 655 và giờ UTC. |
| `python3 ops.py cleanup --owner "$owner"` | Chỉ xem trước. Lấy Owner theo lệnh ở biên bản bàn giao. |
| `python3 ~/lab_schedules.py pause --apply` | Tạm dừng hai lịch trước khi kết thúc Lab. |

Biến triển khai EC2_THRESHOLD, RDS_THRESHOLD, SAGEMAKER_THRESHOLD và EKS_THRESHOLD mặc định đều bằng 1. Giá trị được dùng ở cả Inventory và Relay. Ba alarm Lambda theo dõi Errors, alarm API theo dõi 5XXError của Learner Lab Week 2, stage week2. Kiểm tra log của đúng hàm hoặc Reader khi nhận thư. Alarm không phát hiện ngoại lệ mà ứng dụng đã bắt và xử lý thành trạng thái dữ liệu.



**Cập nhật 28/12/2026 · us-east-1** · [Sơ đồ](bao-cao-tong-ket.md#kiến-trúc) · [Số liệu đã lược thông tin cá nhân](evidence/aws-27-12.json) · [Bàn giao](ban-giao.md)

## Biểu đồ và lịch sử

Mặc định hiển thị bảy ngày UTC tính cả hôm nay. Khoảng ngày là [đầu, cuối), tối đa 31 ngày. Làm mới tải số lượng gần nhất và chi phí từ cache. Xem lịch sử tải riêng chỉ số đã chọn. Tải thêm lượt cũ nối trang vào đồ thị. Đổi ngày, token hoặc nguồn làm mất hiệu lực trang cũ.

API cũ với `history=1` giữ giới hạn 100 bản ghi mỗi nguồn. Dashboard dùng `history=1&source=EC2` hoặc RDS, EKS, SAGEMAKER. Reader đọc giảm dần, tối đa 100 mục còn hạn mỗi trang. Nếu còn trang, truyền lại `before` bằng URLSearchParams để mã hóa dấu #. Khóa phân vùng do máy chủ xác định. Sai nguồn, định dạng hoặc ngày ngoài khoảng trả 400. [Cách kiểm tra trên AWS](nghiem-thu-28-12.md)

## Chi tiết EC2 và cảnh báo chi phí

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

Ở lượt 18:41 giờ Việt Nam, thư [TEST] xác nhận khâu gửi và chống lặp trên AWS. Lượt 19:26 bên dưới kiểm tra thêm điều kiện 10 USD bằng dữ liệu mô phỏng trên AWS, tách riêng khỏi bảng thật. Chi phí thực tế của tài khoản vẫn dưới ngưỡng.

Để kiểm tra lịch khi Lab đang hoạt động, xem log Cost sau 12:00 giờ Việt Nam (05:00 UTC), lọc cost_complete có trigger aws.events. So versionKey trong log với SNAP# cùng phiên bản ở PK COST#LAB_ACCOUNT#YYYY-MM. Kiểm tra Invocations, Errors và AsyncEventsDropped trong cùng phút. Nếu không có log thành công, ghi thiếu bằng chứng và xem quyền LabRole, trạng thái phiên, lịch và target trước khi kết luận.

## Quản lý lịch theo phiên Lab

Áp dụng khi chỉ cần thu thập trong giờ thực hành. Sau sự cố [T08](bien-ban-t08.md) do SCP chặn giải mã, cả hai lịch đã được thử tạm dừng và bật lại trên AWS. Công cụ giúp hạn chế lượt gọi ngoài phiên. Công cụ không thay đổi SCP, không bắt sự kiện End Lab và không tự dừng lịch khi Lab hết giờ.

Trong CloudShell, từ thư mục gốc dự án, kiểm tra hai lịch của stack `learner-lab-ops-week2` tại `us-east-1`.

```bash
python3 tuan_4/lab_schedules.py status
```

**Trước End Lab**, dành đủ thời gian để CloudFormation cập nhật. Xem trước bằng lệnh đầu, chỉ chạy lệnh thứ hai nếu muốn tạm ngừng cả hai lịch.

```bash
python3 tuan_4/lab_schedules.py pause
python3 tuan_4/lab_schedules.py pause --apply
```

Đợi `Verified DISABLED` hoặc `Already DISABLED`. Kiểm tra các lượt Lambda đang xử lý, dừng EC2 demo rồi chọn End Lab. Việc tắt lịch không hủy sự kiện đã gửi.

**Sau Start Lab**, chờ Ready, mở lại CloudShell tại thư mục gốc và chạy lần lượt.

```bash
python3 tuan_4/lab_schedules.py resume
python3 tuan_4/lab_schedules.py resume --apply
python3 tuan_4/lab_schedules.py status
```

Kiểm tra cả hai lịch `ENABLED` và giờ snapshot sau lượt chạy kế tiếp. Khoảng tạm dừng thiếu snapshot và cảnh báo mới. Nếu lỡ mốc 12:00, bật lại lịch không tự thu bù. Với yêu cầu giám sát liên tục, giữ lịch bật và chuyển mã sự kiện T08 cho quản trị viên AWS Academy.

Lệnh áp dụng dùng lại mẫu CloudFormation hiện có và giữ các tham số ngoài `ScheduleState`, `CostScheduleState`. Nếu hai lịch khác trạng thái, target sai hoặc cập nhật lỗi, xem CloudFormation → Events và EventBridge → Targets trước khi thử lại. Chạy lại `tuan_2/deploy.sh` sẽ bật cả hai lịch.

**Phạm vi kiểm thử.** Trong [sáu ca ngoại tuyến](test_lab_schedules.py), một ca kiểm tra thời điểm và dữ liệu của lịch Cost tự động. Năm ca còn lại kiểm tra chế độ chỉ đọc, tạm dừng và bật lại, trạng thái không đồng nhất, sai target và cập nhật chưa có hiệu lực. Ngày 27/12 đã chạy `pause --apply` và `resume --apply` trên stack thật. Xác nhận cả hai lịch DISABLED lúc 22:42:55 và ENABLED lúc 22:43:27 giờ Việt Nam. Mỗi lần kiểm tra đối chiếu cả target lẫn biểu thức lịch. [Minh chứng](evidence/final-aws-27-12.json)

## Lịch Cost lúc 12 giờ

Từ ngày 28/12/2026, rule chính CostRule của stack learner-lab-ops-week2 chạy hằng ngày lúc 12:00 giờ Việt Nam (05:00 UTC, `cron(0 5 * * ? *)`). Mở Lab trước giờ chạy và kiểm tra hai lịch ENABLED. Khi đã có log, chạy `python3 tuan_4/check_cost_schedule.py` từ thư mục dự án trên CloudShell. Không gọi Cost thủ công trong lúc đối chiếu. Đổi giờ giúp kiểm thử trong phiên Lab, không thay đổi SCP hay tự động mở Lab.

## Đối chiếu lịch Cost lúc 08:30

**Sự cố ngày 20/12, giờ Việt Nam.** EventBridge kích hoạt đúng lịch. CloudTrail ghi nhận chính sách kiểm soát dịch vụ (SCP) của tổ chức chặn quyền `kms:Decrypt` của `LabRole`. Lambda Cost không tạo được snapshot cho lượt này.

**Kết quả kiểm tra lại ngày 27/12.** Lúc 19:28, [lịch thử chạy một lần](evidence/cost-integration-27-12.json) tự gọi đúng hàm Cost. API trả 200, khớp thời gian và số tiền trong DynamoDB. Lúc 22:43, [cả hai lịch đã bật lại](evidence/final-aws-27-12.json) sau khi thử tạm dừng theo phiên. Ngày 28/12, [CloudTrail ghi ba lần SCP từ chối](nghiem-thu-28-12.md) lúc 08:30, 08:31, 08:33. Lần chạy thủ công trong Lab thành công. Không có bằng chứng thành công ở giờ cũ. [Lượt tự động 12:00 ngày 28/12](evidence/cost-noon-28-12.png) đã hoàn tất trong phiên Lab.

| Ngày 20/12 (UTC+7) | Chỉ số CloudWatch | Đối chiếu với CloudTrail |
| --- | --- | --- |
| 08:30 | EventBridge TriggeredRules = 1, Invocations = 1 | Lịch chính kích hoạt đúng giờ. |
| 08:30 | Lambda Cost AsyncEventsReceived = 1 | Lambda nhận một sự kiện bất đồng bộ. |
| 08:30, 08:31, 08:33 | Lambda Cost Errors = 1 mỗi phút | SCP chặn giải mã lúc 08:30:20, 08:31:13 và 08:33:22. |
| 08:33 | Lambda Cost AsyncEventsDropped = 1 | Lambda loại một sự kiện sau các mốc lỗi trên. |

[Chỉ số theo rule và Lambda](evidence/week4-t08-live.json) · [Chỉ số bất đồng bộ](evidence/week4-t08-async.json) · [Phân tích T08](bien-ban-t08.md)

Ngày 22/12, CloudTrail ghi thêm ba lượt từ chối tương tự, ngoài cửa sổ 19–20/12. [Mã sự kiện và thời điểm](evidence/t08-kms.json). Các chỉ số khớp theo phút, thiếu Request ID chung để xác định từng lượt thử lại. Kết quả PASS của `verify_project.py` xác nhận các tệp minh chứng nhất quán.

## Kiểm thử tích hợp tối 27/12

Ngày 27/12/2026, lịch EventBridge chạy một lần lúc 12:28 UTC gọi hàm Cost thật. CloudWatch ghi `cost_complete` với `trigger=aws.events`. Bản ghi SNAP# và LATEST khớp phiên bản. API trả 200 và khớp tổng chi phí tháng cùng thời điểm 12:28:45.742 UTC. Lịch chính tại thời điểm đó là `cron(30 1 * * ? *)`. Kết quả này chỉ xác minh luồng tự động ở giờ thử.

Trong ca tích hợp riêng, hai Lambda và một bảng DynamoDB tạm sử dụng mã thu thập và chuyển tiếp của dự án. Dữ liệu lũy kế mô phỏng đi vào hàm `cost_snapshot` thay cho kết quả Cost Explorer. CloudWatch Logs chuyển hai sự kiện đạt ngưỡng cho Lambda relay. Khóa tháng lưu Message ID ở mốc 10 USD. Lượt 11 USD ghi `cost_email_duplicate`. Gmail nhận đúng thư thử mang phiên bản của mốc 10 USD. [Dữ liệu và mã đối chiếu](evidence/cost-integration-27-12.json)

Để chạy lại trong thư mục `tuan_2` trên CloudShell, dùng [verify_cost_live.py](../tuan_2/verify_cost_live.py) cùng các tệp nguồn và token hiện hữu. Cần đặt ALERT_EMAIL đúng địa chỉ duy nhất đã xác nhận trên topic. Lệnh dưới đây tạo lịch tạm, sử dụng hạn mức Cost Explorer thật và gửi một thư thử.

```bash
read -r -p "Email đã xác nhận " ALERT_EMAIL
export ALERT_EMAIL
python3 -u verify_cost_live.py --schedule --integration
```

Tùy chọn `--schedule` kiểm tra lịch một lần. Tùy chọn `--integration` kiểm tra đường gửi thư cô lập. Giữ phiên đến khi có `TEST_CLEAN` và `RULE_CLEAN` nếu chạy cả hai. Nếu phiên bị ngắt, kiểm kê tài nguyên theo tên `lab655-proof-…` của lượt thử. Sau ca tối 27/12, AWS trả về 0 rule, 0 Lambda và 0 log group theo tiền tố thử, bảng tạm đã được xóa. Sau khi dừng máy demo, API và DynamoDB cùng ghi nhận 0 máy lúc 12:31:42.907 UTC.

Sau End Lab, AWS Academy chuyển từ `Shutting down` sang `Terminated`. Trạng thái này xác nhận phiên Lab đã kết thúc. Hai stack vẫn được giữ cho buổi bảo vệ.

## Thử lại thư trong CloudShell

Trong tuan_2 của bản mã đầy đủ, chạy `python3 test_email_aws.py` để xem chế độ thử không gửi. Để thực sự gửi, đặt ALERT_EMAIL trùng với email đã xác nhận rồi chạy `python3 test_email_aws.py --send`. Chương trình chỉ chấp nhận topic có đúng một đích email đã xác nhận, dùng khóa TEST theo ngày UTC, không thay đổi chi phí hay khóa cảnh báo của tháng. Chạy lại cùng ngày sẽ bị chặn nếu lần trước đã ghi Message ID. Tìm tiêu đề `[TEST] AWS Learner Lab - Thu canh bao 10 USD` trong Gmail.

## Kiểm tra cục bộ và dọn máy

Từ gốc repo, chạy `python tuan_4/verify_project.py` với Python 3.11 trở lên, Node.js 22 trở lên và Git. Lệnh chạy kiểm tra nhanh Tuần 2, 11 kiểm thử hồi quy, 6 kiểm thử giao diện, 9 kiểm thử thông báo, 5 kiểm thử vận hành và 6 kiểm thử quản lý và đối chiếu lịch. Lệnh cũng sinh hai mẫu CloudFormation, đối chiếu biên bản ngày 27/12 với cấu hình, kiểm tra sự hiện diện và định dạng hai ảnh JPEG, rồi rà mẫu bí mật trong văn bản. Quét mẫu không đọc nội dung hình ảnh, video hay kho nén. CI dùng cùng lệnh, không cần AWS credentials.

Trong CloudShell ở thư mục tuan_2, chạy `python3 cleanup_demo.py` để chỉ kiểm kê. Muốn dừng máy, dùng `python3 cleanup_demo.py --stop ID_MAY_DEMO` với ID vừa kiểm tra. Script yêu cầu đúng một máy demo-dashboard-ec2 ở us-east-1 và không xóa ổ đĩa. Sau dừng, chạy `python3 check_lab.py --inventory`, xác nhận running 0, sau đó End Lab. Không dùng Reset Lab.

## Checklist cho một phiên thực hành

| Mốc | Thao tác | Điều kiện hoàn tất |
| --- | --- | --- |
| Trước khi thao tác | Start Lab, đợi Ready, mở CloudShell tại us-east-1. Kiểm tra EC2 vì máy có thể tự bật lại. | Đúng tài khoản Lab, đúng máy demo, còn đủ thời gian phiên. |
| Sau khi mở | Chạy `python3 tuan_4/lab_schedules.py status` từ gốc dự án. Khôi phục nếu đã tạm dừng. | Hai rule ENABLED, đúng chu kỳ và đích. |
| Trong phiên | Chạy `python3 tuan_2/check_lab.py --inventory`. Mở dashboard qua URL ký và làm mới. | So thời gian UTC, số máy và bảng chi tiết với API. Kiểm tra nhãn dữ liệu cũ. |
| Trước khi kết thúc | Dừng đúng máy demo, đợi stopped, kiểm kê lại khi lịch còn bật. Nếu vận hành theo phiên, tạm dừng lịch sau khi đối chiếu. | EC2 về 0, đã lưu kết quả, đã ghi rõ trạng thái hai lịch. |
| Sau khi kết thúc | End Lab, kiểm tra trạng thái trên Academy. | Terminated. Giữ tài nguyên theo [biên bản bàn giao](ban-giao.md). |

## Xử lý sự cố

| Dấu hiệu | Kiểm tra | Cách xử lý |
| --- | --- | --- |
| Dashboard trả 403 khi mở | URL S3 có chữ ký còn hiệu lực không | Tạo URL mới trong phiên đang mở. Giữ Block Public Access. |
| API trả 400 hoặc 401 | Tham số vùng, thứ tự ngày, token đang dùng | Sửa tham số hoặc dùng lại token đúng của stack. Không ghi token vào log. |
| Dashboard vẫn hiện số cũ | So observedAt UTC và LATEST, kiểm tra trạng thái rule | Đợi chu kỳ kế tiếp hoặc kiểm kê chủ động. Nút Làm mới chỉ đọc bản đã lưu. |
| Thiếu log Lambda, có Errors | Tra CloudTrail Decrypt và LabRole theo [T08](bien-ban-t08.md) | Kiểm tra phiên Ready. Nếu vẫn có SCP deny, lưu Event ID và báo quản trị Lab. |
| Không có thư | Kiểm tra đăng ký SNS, log relay, chuyển ngưỡng EC2 và khóa tháng Cost | Phân biệt gửi trùng bị chặn với lỗi giao thư. Kiểm tra thư rác và phiên bản snapshot. |
| Kiểm tra báo lỗi ENABLED | Xem CloudFormation Events và `lab_schedules.py status` | Đợi thao tác resume hoàn tất rồi chạy lại. Không chạy kiểm tra yêu cầu ENABLED trong lúc pause. |
| Chi phí cũ hoặc gần 0 | So ngày UTC, trạng thái API, bộ đếm trang và thời gian Cost | Nếu đã đủ 3 trang/ngày, giữ bản tốt và chờ kỳ kế tiếp. Tách số liệu Cost khỏi ngân sách Academy. |

## Khi cần khôi phục

Giữ bộ mã triển khai cũ và token riêng. Kiểm tra Events của stack lỗi và trạng thái rollback. Nếu chỉ cần khôi phục giao diện, dùng bản index.html cũ đã thay đúng endpoint rồi tải lại dashboard/index.html với Cache-Control no-store. Nếu cần hoàn nguyên Lambda, dùng gói và mẫu CloudFormation của lần triển khai tốt, không xóa bảng Snapshots hoặc đăng ký SNS. Hai stack cập nhật độc lập nên cần kiểm tra lại cả hai sau khi khôi phục.
