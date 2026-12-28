# Tuần 4 — Nghiệm thu và bàn giao

**[Báo cáo nộp tuần 4](bao-cao-nop.md)** · [Phiên kiểm tra chiều 28/12](van-hanh.md) · Video mới dài 9 phút 58,52 giây, gồm 15 giây minh chứng bổ sung sau bản buổi trưa.

Đề tài 655 · Operations dashboard for the Learner Lab · us-east-1 · Cập nhật 28/12/2026.

**Trần Hữu Thành Đô · MSSV 24110012** · [Báo cáo tổng kết](bao-cao-tong-ket.md) · [Cảnh báo qua email](Tuan-4-Canh-bao-email-EC2.md) · [Bàn giao](ban-giao.md)

## Nghiệm thu toàn dự án

**[Đợt kiểm tra ngày 28/12](nghiem-thu-28-12.md)** · Biểu đồ tổng quan, lịch sử EC2 qua hai trang (100 + 43) và chi phí theo ngày đã chạy trên S3. Thư EC2 khớp lượt Inventory 04:21:57 UTC. [Kết quả kiểm thử ngoại tuyến](evidence/local-tests-28-12.txt)

Đối chiếu [yêu cầu ban đầu](../tuan_1/yeu-cau-va-tieu-chi.md) với các kiểm tra bên dưới. Các mốc trong bảng dùng giờ Việt Nam. [Sơ đồ hệ thống](bao-cao-tong-ket.md#kiến-trúc) · [Vận hành và xử lý sự cố](van-hanh.md#xử-lý-sự-cố)

| Yêu cầu | Kết quả quan sát | Minh chứng |
| --- | --- | --- |
| Kiểm kê EC2, RDS, SageMaker, EKS | 8/8 snapshot khớp qua hai chu kỳ cách nhau 900 giây. EC2 từ 1 về 0 trong lần kiểm tra cuối. | [Lịch](evidence/week4-cadence.json) · [AWS 27/12](evidence/final-aws-27-12.json) |
| Trạng thái dữ liệu | Đã thử mới, cũ, thiếu, rỗng và giữ kết quả tốt khi lần đọc sau lỗi. | [Kiểm thử cục bộ](evidence/local-tests-27-12.txt) · [Đợt đầu](evidence/local-tests.txt) |
| Chi phí | SCP chặn giải mã lúc 08:30 ngày 20, 22 và 28/12. Lịch thử lúc 19:28 ngày 27/12 tạo snapshot khớp API. [Lịch chính 12:00 ngày 28/12](evidence/cost-noon-28-12.png) chạy tự động, API 200 khớp DynamoDB. | [Cost](evidence/cost-integration-27-12.json) · [T08](bien-ban-t08.md) |
| Làm mới | 10/10 HTTP 200 trong 430–461 ms. Bộ đếm Cost Explorer trước và sau đều là 2. | [Lần cuối](evidence/final-aws-27-12.json) |
| API và truy cập riêng tư | Thiếu tham số trả 400, sai token trả 401. HTML khớp nguồn, URL ký trả 200, không ký trả 403. | [API và S3](evidence/final-aws-27-12.json) · [Kiểm tra Gateway](evidence/week4-snapshot.json) |
| Cảnh báo | Chuỗi mô phỏng EC2 tạo hai tin SQS. Thư EC2 thật ngày 26/12. Dữ liệu thử 9,99 → 10 → 11 USD chỉ gửi một thư. | [SNS/SQS](evidence/week4-acceptance.json) · [EC2](Tuan-4-Canh-bao-email-EC2.md) · [Cost](evidence/email-cost-10usd.jpg) |
| Quyền và bàn giao | Dùng LabRole, kiểm kê tag, S3 chặn công khai 4/4. Đã dừng máy và kết thúc Lab. | [Kiểm kê](ban-giao.md) · [T08](evidence/t08-kms.json) |
| Dự toán | So sánh DynamoDB trên cùng tải và tách chi phí máy demo khỏi chi phí chức năng mới. | [Chi phí tháng](chi-phi-thang.md) |
| Triển khai | Hai mẫu hợp lệ và khớp stack. Bốn hàm khớp mã. Đã tắt và bật lại cả hai lịch trên stack hiện hữu. | [Hướng dẫn](van-hanh.md) · [Kết quả](evidence/final-aws-27-12.json) |

### Danh sách kiểm tra bàn giao

- [x] Mã và mẫu triển khai đã đối chiếu trên AWS, 29/29 ca ngoại tuyến đạt ngày 28/12.
- [x] Đã kiểm tra liên kết nội bộ, minh chứng, quyền S3 và mẫu bí mật trong văn bản.
- [x] Hai lịch đã khôi phục. Hai vùng không còn máy chạy tại lần kiểm tra cuối, phiên Lab kết thúc.
- [x] Đã ghi phạm vi thử nghiệm và tài nguyên giữ lại cho buổi bảo vệ.

Video được nộp riêng. Phạm vi nghiệm thu là hai stack hiện hữu, không bao gồm dựng tài khoản trống hay tạo chi phí thật 10 USD.

## Nâng cấp và kiểm tra ngày 27/12

[Cách triển khai và kiểm tra](van-hanh.md) · [Số liệu AWS sau cập nhật](evidence/aws-27-12.json) · [Kiểm tra ngoại tuyến](verify_project.py)

Hai stack cập nhật thành công. Lambda, DynamoDB và API đồng nhất trước và sau khi dừng máy. Gmail trường nhận một thư thử 10 USD. Chi phí thật dưới ngưỡng. Kết quả này bổ sung cho đợt nghiệm thu 22/12 và video quay ngày 26/12.

### Lịch chạy theo phiên Learner Lab

[Điều tra T08](bien-ban-t08.md) ghi nhận 271 lỗi Lambda trùng hàm và phút với 271 lần SCP chặn giải mã. [Công cụ quản lý lịch](lab_schedules.py) cho phép tạm dừng Inventory và Cost trước End Lab, sau đó bật lại khi Lab sẵn sàng. Công cụ chạy theo yêu cầu, đã qua 5 ca ngoại tuyến và [một vòng tạm dừng, khôi phục trên AWS](evidence/final-aws-27-12.json). [Hướng dẫn và giới hạn](van-hanh.md#quản-lý-lịch-theo-phiên-lab)

### Kiểm thử tích hợp tối 27/12

Lịch chính kích hoạt đúng 08:30 ngày 20/12, nhưng SCP chặn `kms:Decrypt`. Ngày 27/12, EventBridge tự gọi Lambda Cost lúc 19:28 qua lịch thử một lần. API trả HTTP 200, khớp snapshot trong DynamoDB. Từ 28/12, lịch chính chuyển sang 12:00 giờ Việt Nam. [Đối chiếu lịch chính](van-hanh.md#đối-chiếu-lịch-cost-lúc-0830) · [Kết quả thử](evidence/cost-integration-27-12.json)

**Dashboard thật** hiển thị một máy EC2 đang chạy và chi phí gần 0 USD tại thời điểm kiểm tra. Giá trị âm rất nhỏ hiển thị thành `-0.0000 USD` do làm tròn.

![Bảng EC2, thời gian thu thập và ngưỡng 10 USD](evidence/dashboard-ec2-cost.jpg)

**Thư thử nghiệm** sử dụng dữ liệu mô phỏng trên hạ tầng AWS riêng. Mốc 9,99 USD không tạo sự kiện, 10 USD gửi một thư và 11 USD bị chặn gửi trùng trong cùng tháng.

![Thư Gmail và phiên bản snapshot thử tại ngưỡng 10 USD](evidence/email-cost-10usd.jpg)

## Video demo

Bản buổi trưa dài khoảng 9 phút 44 giây. Phần bổ sung từ 08:48 dùng ảnh kiểm thử có chú thích. Bảng EC2, biểu đồ và email EC2 lấy từ AWS. Thư chi phí dùng số liệu mô phỏng trên AWS.

| 04:04 · Trước khi bật | 05:53 · Chạm ngưỡng | 08:25 · Sau lệnh dừng |
| --- | --- | --- |
| ![EC2 đang chạy bằng 0](evidence/ec2-truoc.png) | ![EC2 đang chạy bằng 1](evidence/ec2-cham-nguong.png) | ![EC2 đang chạy trở về 0](evidence/ec2-sau.png) |

Tại **06:25**, [thư đã nhận](evidence/email-ec2.png) ghi nhận lượt kiểm kê lúc 16:02 UTC. Lượt bật máy trong phần demo có mốc 16:42 UTC. Tại **07:05**, [kiểm thử SNS và SQS](evidence/week4-acceptance.json) dùng đầu vào mô phỏng. Tại **07:46**, dashboard hiển thị chi phí ngày 19 và 20/12 cùng nhãn dữ liệu cũ.

## Đối chiếu kế hoạch

| Đầu việc theo nhận xét Tuần 3 | Kết quả Tuần 4 |
| --- | --- |
| 1. Đối chiếu T08 | [CloudTrail](bien-ban-t08.md) xác nhận 271 lượt SCP chặn giải mã trong cửa sổ 19–20/12. Inventory phục hồi, Cost trả dữ liệu qua lịch thử. Đã kiểm tra tạm dừng và bật lại cả hai lịch để vận hành theo phiên. |
| 2. Kiểm thử hệ thống | Ngày 22/12 đạt 12/12 ca cục bộ. Ngày 27/12 đạt 25/25 ca, bao gồm 5 ca quản lý lịch theo phiên. Trên AWS, 8/8 snapshot khớp với hai lượt EventBridge cách nhau 900 giây. |
| 3. Chi phí | Dự toán sau nâng cấp khoảng 1,1944 USD/tháng gồm ổ gp3 và 10 giờ chạy máy demo kèm IPv4. AWS Academy hiển thị mức sử dụng 0 USD ngày 22/12 và 0,10 USD ngày 27/12 trên hạn mức 50 USD. |
| 4. Báo cáo và demo | Đã hoàn thành video, sơ đồ, báo cáo và minh chứng email. [Nhật ký Tuần 4](worklog.md) phân biệt phần sinh viên tự làm và phần AI hỗ trợ. |
| 5. Kiểm kê và dọn | Đã đối chiếu hai vùng ngày 27/12, dừng máy demo và kết thúc Lab. Giữ hai stack và ổ gp3 8 GiB để bảo vệ. [Bàn giao](ban-giao.md) |

- [Báo cáo tổng kết](bao-cao-tong-ket.md)
- [Biên bản T08](bien-ban-t08.md) · [CSV đối chiếu từng mốc](evidence/Tuan_4_T08_ket_qua.csv) · [JSON CloudWatch](evidence/week4-t08-live.json) · [Metric bất đồng bộ](evidence/week4-t08-async.json)
- [JSON nghiệm thu AWS](evidence/week4-acceptance.json) · [JSON API 400](evidence/week4-snapshot.json) · [JSON hai lượt EventBridge](evidence/week4-cadence.json) · [Log 22/12](evidence/local-tests.txt) · [Log 25 ca ngày 27/12](evidence/local-tests-27-12.txt)
- [Ước tính chi phí](chi-phi-thang.md) · [Kiểm kê và bàn giao](ban-giao.md) · [Worklog](worklog.md)
- [Kế hoạch đã nộp](../tuan_3/09-week4-plan.md)

## Chạy lại kiểm thử

Từ thư mục gốc, chạy `python tuan_4/verify_project.py` để kiểm tra toàn bộ dự án ngoại tuyến. Để đối chiếu hai lượt EventBridge trên AWS, chạy lệnh sau trong CloudShell của phiên Lab.

```bash
python3 tuan_3/verify_aws.py \
  --token-file tuan_2/.demo-token \
  --since "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --wait-minutes 35 --sns --output week4-acceptance.json
```

Dùng tệp token đúng phiên triển khai. Tùy chọn `--sns` phát thử hai thông báo trong đường kiểm tra cô lập.
