# Tuần 4 — Nghiệm thu và bàn giao

Đề tài 655 · AWS Academy Learner Lab · us-east-1 · Cập nhật 22/12/2026. Hạn báo cáo trên Projects-FIT là 15:00 ngày 01/01/2027 giờ Việt Nam.

| Đầu việc theo nhận xét Tuần 3 | Kết quả Tuần 4 |
| --- | --- |
| 1. Đối chiếu T08 | Đã rà 178/178 mốc Inventory và 2/2 mốc Cost. CloudWatch ghi 89 sự kiện Inventory và 1 sự kiện Cost bị loại bỏ trong các phút có Errors và thiếu Invocations. Nguyên nhân còn mở. |
| 2. Kiểm thử hệ thống | 12/12 ca cục bộ đạt. AWS đạt refresh, HTTP 400/401, S3, SNS và khớp 8/8 snapshot của hai lượt EventBridge cách nhau 900 giây. |
| 3. Chi phí | Ước tính khoảng 0,40 USD/tháng ở tải demo. Mốc giao diện Lab hiển thị 0 USD đã dùng trên hạn mức 50 USD. |
| 4. Báo cáo và demo | Có sơ đồ, báo cáo, kịch bản 8 phút và worklog chờ sinh viên xác nhận. Video và ảnh nghiệm thu riêng còn chờ. |
| 5. Kiểm kê và dọn | Đã kiểm kê từ CloudFormation và đối chiếu tag tại cả hai region. Giữ môi trường để quay demo. Kiểm kê sau dọn còn chờ. |

- [Báo cáo tổng kết](bao-cao-tong-ket.md)
- [Biên bản T08](bien-ban-t08.md) · [CSV đối chiếu từng mốc](evidence/Tuan_4_T08_ket_qua.csv) · [JSON CloudWatch](evidence/week4-t08-live.json) · [Metric bất đồng bộ](evidence/week4-t08-async.json)
- [JSON nghiệm thu AWS](evidence/week4-acceptance.json) · [JSON API 400](evidence/week4-snapshot.json) · [JSON hai lượt EventBridge](evidence/week4-cadence.json) · [Log hồi quy](evidence/local-tests.txt)
- [Ước tính chi phí](chi-phi-thang.md) · [Kịch bản demo](demo.md) · [Kiểm kê và bàn giao](ban-giao.md) · [Worklog](worklog.md)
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
