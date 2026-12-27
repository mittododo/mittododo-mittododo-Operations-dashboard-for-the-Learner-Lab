# Tuần 4 — Nghiệm thu và bàn giao

Đề tài 655 · Operations dashboard for the Learner Lab · us-east-1 · Cập nhật 27/12/2026.

**Trần Hữu Thành Đô · MSSV 24110012** · [Báo cáo tổng kết](bao-cao-tong-ket.md) · [Cảnh báo qua email](Tuan-4-Canh-bao-email-EC2.md) · [Bàn giao](ban-giao.md)

## Nâng cấp và kiểm tra ngày 27/12

[Cách triển khai và kiểm tra](van-hanh.md) · [Số liệu AWS sau cập nhật](evidence/aws-27-12.json) · [Kiểm tra ngoại tuyến](verify_project.py)

Hai stack cập nhật thành công. Lambda, DynamoDB và API đồng nhất trước và sau khi dừng máy. Gmail trường nhận một thư thử 10 USD. Chi phí thật dưới ngưỡng. Kết quả này bổ sung cho đợt nghiệm thu 22/12 và video quay ngày 26/12.

## Video demo

Bản nộp đề xuất `AWS-655-final.mp4` dài 8 phút 47 giây, lưu riêng ngoài Git. Bản này giữ âm thanh và phụ đề của `AWS-150pct.mp4`, bổ sung đối chiếu DynamoDB ở 05:31 và kết quả kiểm tra ngày 27/12 ở 08:33. Các mốc dưới đây tính từ đầu video.

| 04:04 · Trước khi bật | 05:53 · Chạm ngưỡng | 08:25 · Sau lệnh dừng |
| --- | --- | --- |
| ![EC2 đang chạy bằng 0](evidence/ec2-truoc.png) | ![EC2 đang chạy bằng 1](evidence/ec2-cham-nguong.png) | ![EC2 đang chạy trở về 0](evidence/ec2-sau.png) |

Tại **06:25**, [thư đã nhận](evidence/email-ec2.png) ghi nhận lượt kiểm kê lúc 16:02 UTC. Lượt bật máy trong phần demo có mốc 16:42 UTC. Tại **07:05**, [kiểm thử SNS và SQS](evidence/week4-acceptance.json) dùng đầu vào mô phỏng. Tại **07:46**, dashboard hiển thị chi phí ngày 19 và 20/12 cùng nhãn dữ liệu cũ.

## Đối chiếu kế hoạch

| Đầu việc theo nhận xét Tuần 3 | Kết quả Tuần 4 |
| --- | --- |
| 1. Đối chiếu T08 | Đã rà 178/178 mốc Inventory và 2/2 mốc Cost. CloudWatch ghi 89 sự kiện Inventory và 1 sự kiện Cost bị loại bỏ trong các phút có Errors và thiếu Invocations. Nguyên nhân còn mở. |
| 2. Kiểm thử hệ thống | 12/12 ca cục bộ đạt. AWS đạt refresh, HTTP 400/401, S3, SNS và khớp 8/8 snapshot của hai lượt EventBridge cách nhau 900 giây. |
| 3. Chi phí | Ước tính khoảng 0,40 USD/tháng ở tải demo. Mốc giao diện Lab hiển thị 0 USD đã dùng trên hạn mức 50 USD. |
| 4. Báo cáo và demo | Đã hoàn thành video, sơ đồ, báo cáo và minh chứng email. Worklog đã ghi 8 giờ 15 phút. |
| 5. Kiểm kê và dọn | Đã đối chiếu hai vùng ngày 27/12, dừng máy demo và kết thúc Lab. Giữ hai stack và ổ gp3 8 GiB để bảo vệ. [Bàn giao](ban-giao.md) |

- [Báo cáo tổng kết](bao-cao-tong-ket.md)
- [Biên bản T08](bien-ban-t08.md) · [CSV đối chiếu từng mốc](evidence/Tuan_4_T08_ket_qua.csv) · [JSON CloudWatch](evidence/week4-t08-live.json) · [Metric bất đồng bộ](evidence/week4-t08-async.json)
- [JSON nghiệm thu AWS](evidence/week4-acceptance.json) · [JSON API 400](evidence/week4-snapshot.json) · [JSON hai lượt EventBridge](evidence/week4-cadence.json) · [Log hồi quy](evidence/local-tests.txt)
- [Ước tính chi phí](chi-phi-thang.md) · [Kiểm kê và bàn giao](ban-giao.md) · [Worklog](worklog.md)
- [Kế hoạch đã nộp](../tuan_3/09-week4-plan.md)

## Chạy lại kiểm thử

Tại thư mục gốc, chạy `python tuan_3/test_local.py` và `node --test tuan_3/test_dashboard.mjs`. Trong CloudShell của phiên Lab và trên cùng stack, dùng bộ kiểm thử đã có:

```bash
python3 tuan_3/verify_aws.py \
  --token-file tuan_2/.demo-token \
  --since "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --wait-minutes 35 --sns --output week4-acceptance.json
```

Dùng tệp token đúng phiên triển khai. Tùy chọn `--sns` phát thử hai thông báo trong đường kiểm tra cô lập. Kiểm tra JSON trước khi đưa vào Git.
