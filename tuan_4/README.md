# Tuần 4 · Nghiệm thu và bàn giao

**Operations dashboard for the Learner Lab · Đề tài 655**

Trần Hữu Thành Đô · 24110012 · AWS Academy Learner Lab · us-east-1 · 28/12/2026

[Nội dung Projects-FIT](Projects-FIT.md) · [Báo cáo nộp](bao-cao-nop.md) · [Báo cáo tổng kết](bao-cao-tong-ket.md) · [Kiến trúc](bao-cao-tong-ket.md#kiến-trúc) · [Nhật ký](worklog.md) · [Hướng dẫn vận hành](van-hanh.md)

Dashboard đọc dữ liệu đã lưu trong DynamoDB. Khi hai lịch bật, Inventory kiểm kê bốn dịch vụ mỗi 15 phút và Cost cập nhật lúc 12:00 giờ Việt Nam. Trong lần thử ngày 27/12, cả 10 lượt làm mới trả HTTP 200 trong 430–461 ms. Bộ đếm truy vấn Cost Explorer giữ nguyên ở 2.

## Kết quả theo kế hoạch

| Đầu việc | Kết quả | Minh chứng |
|---|---|---|
| 1. Điều tra T08 | Đã rà 178 mốc Inventory và 2 mốc Cost. Trong cửa sổ 19–20/12, 271 lỗi Lambda trùng hàm và phút với 271 lần SCP từ chối `kms:Decrypt`. | [CSV từng mốc](evidence/Tuan_4_T08_ket_qua.csv) · [CloudTrail](evidence/t08-kms.json) · [Kết luận](bien-ban-t08.md) |
| 2. Kiểm thử hệ thống | 8/8 snapshot khớp giữa Lambda, DynamoDB và API qua hai lượt cách nhau 900 giây. Bộ kiểm thử mới nhất đạt 37/37 ca ngoại tuyến. | [Chu kỳ](evidence/week4-cadence.json) · [Kết quả AWS](evidence/final-aws-27-12.json) · [Kiểm thử](evidence/verify-655.txt) |
| 3. Chi phí | Chọn DynamoDB on-demand cho tải thưa. Dự toán 1,6010 USD/tháng gồm máy demo và bốn alarm tính đủ giá. Academy hiển thị 0,20/50 USD cho toàn Lab tại mốc quan sát ngày 28/12. | [Giả định và phép tính](chi-phi-thang.md) · [Ngân sách](evidence/end28.png) |
| 4. Báo cáo và demo | Video dài 09:39,63. EC2 thay đổi từ 0 lên 1 rồi về 0. Email ghi nhận 1 máy khi ngưỡng là 1. | [Mốc video](demo.md) · [Đối chiếu thư](Tuan-4-Canh-bao-email-EC2.md) |
| 5. Kiểm kê và bàn giao | Phiên nghiệm thu chiều 28/12 ghi nhận 0 EC2 đang chạy ở cả hai vùng, bốn alarm OK và hai lịch tạm dừng. Giữ hạ tầng để bảo vệ. | [Kiểm kê](evidence/live655-preview.jpg) · [Phạm vi bàn giao](ban-giao.md) |

[Kế hoạch tuần 4](../tuan_3/09-week4-plan.md) · [Tiêu chí ban đầu](../tuan_1/yeu-cau-va-tieu-chi.md)

## Kiểm thử theo chức năng

| Chức năng | Kết quả và giới hạn |
|---|---|
| Kiểm kê và giao diện | EC2, RDS, SageMaker và EKS có trạng thái riêng. [Lịch sử EC2](evidence/page143.png) trả 143 bản ghi qua hai trang 100 và 43. [Kiểm thử trên S3](nghiem-thu-28-12.md) gồm ba biểu đồ. |
| Chi phí và bộ nhớ đệm | [Lịch chính lúc 12:00](evidence/cost-noon-28-12.png) tự tạo snapshot khớp API. Ứng dụng giới hạn 3 trang Cost Explorer mỗi ngày. Làm mới dashboard chỉ đọc dữ liệu đã lưu. |
| Xác thực và quyền truy cập | [Thiếu tham số](evidence/week4-snapshot.json) trả 400. Sau [đổi token](evidence/live655-token.jpg), token cũ trả 401 và token mới trả 200. URL S3 ký còn hạn trả 200, không ký hoặc hết hạn trả 403. |
| Cảnh báo tài nguyên | EC2 thật tạo thư khi đạt 1 máy. Chuỗi [mô phỏng 0 → 1 → 2 → 0 → 1](evidence/week4-acceptance.json) tạo hai tin SQS. Các ngưỡng RDS, SageMaker và EKS đã thử ngoại tuyến. |
| Lỗi hệ thống | [Bốn alarm](evidence/live655-alarm.jpg) theo dõi Inventory, Cost, Relay và API 5XX. Đặt trạng thái thử cho alarm Inventory đã tạo [email](evidence/live655-inbox.jpg). |
| Triển khai | [Hai stack hiện hữu](evidence/live655-deploy.jpg) cập nhật thành công. Chưa thử dựng từ tài khoản trống. |

## Video demo

Nộp riêng **AWS-24110012.mp4** · 2152 × 1080 · 30 fps · 158 đoạn phụ đề tiếng Việt đã gắn vào hình. Các mốc sau tính từ đầu video. Thời điểm trên dashboard dùng UTC ngày 28/12/2026.

| Mốc phát | Nội dung | Quan sát |
|---|---|---|
| 04:05 | [Trước khi bật](evidence/demo-0405.png) | 0 EC2 lúc 11:27:53.237 UTC |
| 06:00 | [Chạm ngưỡng](evidence/demo-0600.png) | 1 EC2 lúc 12:13:08.771 UTC |
| 06:26 | Gmail | Thư ghi 1 EC2, ngưỡng 1, cập nhật lúc 12:13:01.471 UTC |
| 09:16 | [Sau khi dừng](evidence/demo-0916.png) | 0 EC2 lúc 12:29:21.406 UTC |

Thư và thẻ EC2 cách nhau 7,3 giây. Hai màn hình cùng ghi nhận 1 máy nhưng không chứng minh cùng phiên bản snapshot. [Ca đối chiếu đúng phiên bản](nghiem-thu-28-12.md) dùng dữ liệu riêng lúc 04:21:57.869 UTC.

## Kiểm thử tích hợp tối 27/12

Với đầu vào mô phỏng 9,99 → 10 → 11 USD trên AWS, hệ thống gửi một thư tại 10 USD. Chi phí thật vẫn dưới ngưỡng. [Ảnh dashboard](evidence/dashboard-ec2-cost.jpg) · [Thư thử](evidence/email-cost-10usd.jpg) · [Kết quả](evidence/cost-integration-27-12.json)

## Chạy lại kiểm thử

Từ thư mục gốc, dùng Python 3.11 trở lên và Node.js 22 trở lên.

```bash
python tuan_4/verify_project.py
```

Bộ kiểm thử gồm 11 ca hồi quy, 6 giao diện, 9 thông báo, 6 quản lý lịch và 5 vận hành. Lệnh còn kiểm tra mẫu CloudFormation, minh chứng lưu sẵn, liên kết nội bộ và mẫu bí mật trong văn bản. Để kiểm tra trực tiếp trên AWS, xem [quy trình mở lại Lab](van-hanh.md).
