# Tuần 3 — Tích hợp, kiểm thử hồi quy và giám sát

Tiếp tục dùng stack Tuần 2 tại `us-east-1`. 

## Kết quả

| Hạng mục | Kết quả | Minh chứng |
| --- | --- | --- |
| EventBridge, DynamoDB và API lịch sử | Hai sự kiện cách nhau 15 phút. **8/8 snapshot** khớp bốn nguồn qua cả ba tầng. | [JSON AWS](evidence/2026-12-20-week3-aws.json) |
| Dashboard S3 và API | Dashboard thật hiển thị bốn nguồn với dữ liệu mới và một dòng chi phí. URL ký/không ký/hết hạn trả **200/403/403**. Token sai trả **401**. | [Ảnh dashboard](evidence/2026-12-20-dashboard.jpg) |
| Cache và cảnh báo | **10/10** lượt gọi API làm mới từ CloudShell trả 200, có log tương ứng và **0 lượt gọi Cost Explorer** trong cửa sổ đo. SNS phát đúng hai thông báo trong ca vượt ngưỡng mô phỏng. | [Ảnh CloudShell](evidence/2026-12-20-aws-verification.jpg) |
| Giám sát Lambda | Ngày 19–20/12, Inventory và Cost có lỗi giải mã. Ngày 27/12, CloudTrail xác nhận SCP chặn `kms:Decrypt`. Inventory đã chạy lại thành công, Cost ghi snapshot qua lịch thử 19:28. | [Số đo ban đầu](bao-cao-nop.md#giám-sát-lỗi-và-thời-lượng-lambda) · [Kết luận T08](../tuan_4/bien-ban-t08.md) |
| Hồi quy và hồ sơ | **12/12** ca local đạt. Sinh viên xác nhận 8 giờ thực tế, có phân bổ theo từng đầu việc và ghi nhận phần tự kiểm tra cùng phần AI hỗ trợ. | [Kiểm thử local](evidence/local-tests.txt) · [Worklog](worklog.md) |

[Báo cáo nộp Tuần 3](bao-cao-nop.md) · [Danh mục minh chứng](evidence/README.md) · [Kế hoạch đã nộp từ Tuần 2](../tuan_2/09-week3-plan.md) · [Kế hoạch Tuần 4](09-week4-plan.md)
Cách sắp xếp báo cáo, worklog và minh chứng theo từng tuần được đối chiếu với [repo tham khảo](https://github.com/leminhhuy-ute/learnerlab-ops-dashboard).

## Chạy kiểm thử cục bộ

Từ thư mục gốc của repo, chạy bằng Python 3 và Node.js:

```text
python tuan_3/test_local.py
node --test tuan_3/test_dashboard.mjs
```

Python gọi trực tiếp handler đang dùng của Tuần 2. Node chạy mã JavaScript đang có trong trang và mô phỏng DOM, fetch và các đáp ứng API. [Đầu ra kiểm thử cục bộ](evidence/local-tests.txt).

## Thu minh chứng AWS Learner Lab

1. Mở CloudShell trong tài khoản Learner Lab đã triển khai Tuần 2. Dùng cùng stack và tệp token demo của phiên triển khai. Kiểm tra trạng thái quy tắc EventBridge kiểm kê là `ENABLED`, biểu thức là `rate(15 minutes)`. Ghi giờ UTC sau khi xác nhận cấu hình và dùng giờ đó làm `--since`. Nếu stack đã bị dọn, triển khai lại bằng quy trình trong [hồ sơ Tuần 2](../tuan_2/README.md) trước khi đo.
2. Chạy script từ CloudShell với Python 3 và AWS CLI. Ví dụ sau dùng mốc UTC của lần chạy bắt đầu ngay sau bước xác nhận cấu hình. Giá trị `--wait-minutes 35` đủ cho hai mốc lịch và độ trễ ghi log thông thường.

   ```bash
   python3 tuan_3/verify_aws.py \
     --token-file tuan_2/.demo-token \
     --since "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
     --wait-minutes 35 \
     --output week3-aws.json
   ```

   Có thể thêm `--sns` để chạy riêng chuỗi đầu vào mô phỏng trên Lambda và SQS xác minh của Tuần 2. Ca này ghi trạng thái thử nghiệm riêng trên DynamoDB, phát tin SNS và xóa các tin kiểm thử khớp ID sau khi nhận. Nếu kiểm tra lại khoảng thời gian đã quan sát, dùng mốc UTC khi bắt đầu đo và bỏ `--wait-minutes`.

3. Đọc kết quả trước khi đưa JSON đã rà soát vào thư mục minh chứng. Mỗi lượt gọi API làm mới từ CloudShell cần khớp request ID với log đọc DynamoDB và có `costExplorerCalls=0`. Nếu lịch thu thập chi phí tình cờ chạy trong cửa sổ đo, log đó xuất hiện riêng ở `costLogCountDuringMeasurement`. Script đọc thêm bộ đếm DynamoDB cho hôm qua và hôm nay theo UTC để kiểm tra giới hạn ba lượt/ngày. Giá trị rỗng cho biết chưa thấy bộ đếm của ngày đó. Script không gọi Cost Explorer trực tiếp.
4. Với CloudWatch, script lấy cửa sổ 24 giờ, độc lập với mốc bắt đầu đo EventBridge. Xem tổng `Invocations` và `Errors` theo cửa sổ đo, và `SampleCount`, `Average`, `Maximum` của `Duration` theo điểm dữ liệu 5 phút. Nếu Lambda chi phí chưa tới lịch trong cửa sổ, ghi **chưa có mẫu**, rồi đo lại với mốc bao trùm lần gọi đã lên lịch. Nếu cần thử alarm lỗi/phục hồi và Lab cấp quyền, dùng Lambda và alarm thử nghiệm cô lập, ghi nhận chuyển trạng thái trong lịch sử alarm và dọn tài nguyên sau thử. [Chỉ số Lambda trong CloudWatch](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html)
5. Mở giao diện thật từ URL ký trước của phiên demo. Đối chiếu ảnh hiển thị với API. Thử snapshot cũ và thiếu bằng dữ liệu kiểm thử local hoặc stack cô lập để giữ nguyên bản ghi đang vận hành. Với ảnh nộp giảng viên, lưu Account ID, Region và thời gian qua kênh riêng, giữ token và URL ký ngoài hồ sơ công khai.

Xem [cách lưu minh chứng](evidence/README.md) và [kế hoạch Tuần 3 đã nộp](../tuan_2/09-week3-plan.md).

## Rà soát bổ sung

- [Ma trận kiểm thử](test-matrix.md): phân biệt AWS thật, đầu vào mô phỏng và kiểm thử local.
- [Đối chiếu CloudWatch](monitoring-audit.md): căn chỉnh các điểm theo Timestamp, không coi dữ liệu thiếu là 0.

- [Kiểm thử bổ sung AWS 21/12](aws-live-followup.md): EC2 thật và truy vấn lại CloudWatch.
