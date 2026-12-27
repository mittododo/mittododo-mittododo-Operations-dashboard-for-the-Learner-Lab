# Tuần 4 — Nghiệm thu và bàn giao

Đề tài 655 · Operations dashboard for the Learner Lab · us-east-1 · Cập nhật 27/12/2026.

**Trần Hữu Thành Đô · MSSV 24110012** · [Báo cáo tổng kết](bao-cao-tong-ket.md) · [Cảnh báo qua email](Tuan-4-Canh-bao-email-EC2.md) · [Bàn giao](ban-giao.md)

## Nâng cấp và kiểm tra ngày 27/12

[Cách triển khai và kiểm tra](van-hanh.md) · [Số liệu AWS sau cập nhật](evidence/aws-27-12.json) · [Kiểm tra ngoại tuyến](verify_project.py)

Hai stack cập nhật thành công. Lambda, DynamoDB và API đồng nhất trước và sau khi dừng máy. Gmail trường nhận một thư thử 10 USD. Chi phí thật dưới ngưỡng. Kết quả này bổ sung cho đợt nghiệm thu 22/12 và video quay ngày 26/12.

## Video demo

| 04:04 · Trước khi bật | 05:53 · Chạm ngưỡng | 08:25 · Sau lệnh dừng |
| --- | --- | --- |
| ![EC2 đang chạy bằng 0](evidence/ec2-truoc.png) | ![EC2 đang chạy bằng 1](evidence/ec2-cham-nguong.png) | ![EC2 đang chạy trở về 0](evidence/ec2-sau.png) |

Tại **06:25**, [thư đã nhận](evidence/email-ec2.png) ghi nhận lượt kiểm kê lúc 16:02 UTC. Lượt bật máy trong phần demo có mốc 16:42 UTC. Tại **07:05**, [kiểm thử SNS và SQS](evidence/week4-acceptance.json) dùng đầu vào mô phỏng. Tại **07:46**, dashboard hiển thị chi phí ngày 19 và 20/12 cùng nhãn dữ liệu cũ.

## Đối chiếu kế hoạch

| Đầu việc theo nhận xét Tuần 3 | Kết quả Tuần 4 |
| --- | --- |
| 1. Đối chiếu T08 | Đã rà 178/178 mốc Inventory và 2/2 mốc Cost. CloudWatch ghi 89 sự kiện Inventory và 1 sự kiện Cost bị loại bỏ trong các phút có Errors và thiếu Invocations. Nguyên nhân còn mở. |
| 2. Kiểm thử hệ thống | Ngày 22/12 đạt 12/12 ca cục bộ. Ngày 27/12 đạt 20/20 ca sau khi mở rộng bộ kiểm thử. Trên AWS, 8/8 snapshot khớp với hai lượt EventBridge cách nhau 900 giây. |
| 3. Chi phí | Mô hình gốc ước tính 0,40 USD/tháng ở tải demo, chưa tính ổ gp3. AWS Academy hiển thị mức sử dụng 0 USD ngày 22/12 và 0,10 USD ngày 27/12 trên hạn mức 50 USD. |
| 4. Báo cáo và demo | Đã hoàn thành video, sơ đồ, báo cáo và minh chứng email. Worklog đã ghi 8 giờ 15 phút. |
| 5. Kiểm kê và dọn | Đã đối chiếu hai vùng ngày 27/12, dừng máy demo và kết thúc Lab. Giữ hai stack và ổ gp3 8 GiB để bảo vệ. [Bàn giao](ban-giao.md) |

- [Báo cáo tổng kết](bao-cao-tong-ket.md)
- [Biên bản T08](bien-ban-t08.md) · [CSV đối chiếu từng mốc](evidence/Tuan_4_T08_ket_qua.csv) · [JSON CloudWatch](evidence/week4-t08-live.json) · [Metric bất đồng bộ](evidence/week4-t08-async.json)
- [JSON nghiệm thu AWS](evidence/week4-acceptance.json) · [JSON API 400](evidence/week4-snapshot.json) · [JSON hai lượt EventBridge](evidence/week4-cadence.json) · [Log hồi quy](evidence/local-tests.txt)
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
