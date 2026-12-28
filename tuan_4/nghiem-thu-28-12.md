# Kiểm thử dashboard trên AWS ngày 28/12/2026

**Đề tài 655 · Account ID 642644420071 · us-east-1**. Giờ trong ảnh CLI là UTC. Giờ Việt Nam bằng UTC cộng 7 giờ. Ảnh CLI giữ dòng thời gian, kết quả STS và vùng. Ảnh giao diện được cắt theo nội dung, đối chiếu với CLI cùng lượt.

## Từ lần kiểm kê đến thư cảnh báo

| Giờ Việt Nam | Kết quả | Minh chứng |
| --- | --- | --- |
| 11:21–11:22 | Stack chính cập nhật xong. Stack email giữ nguyên. S3 chặn công khai 4/4, HTML khớp nguồn đã thay endpoint. API trả 200. | [CloudFormation, lịch, S3 và DynamoDB](evidence/aws28.png) |
| 11:21:57 | EC2 có 1 máy t3.micro, ba nguồn khác trả EMPTY. Truy vấn 22–28/12 UTC trả 94 snapshot mỗi nguồn. | [Dữ liệu API rút gọn](evidence/api-28-12.json) |
| 11:22:05 | Log relay ghi ec2_email_published. Hộp thư trường nhận đúng phiên bản bắt đầu 04:21:55.454Z, thời điểm quan sát 04:21:57.869Z. | [Log relay cuối ảnh](evidence/metrics28.png) · [Gmail đã cắt liên kết hủy đăng ký](evidence/gmail28.png) |
| 11:23:51 | Gọi Cost thủ công trong Lab, LATEST và API cùng thời gian. Lũy kế tháng là −3,9 × 10⁻⁹ USD, dưới 10 USD. | [CloudTrail và lần chạy lại](evidence/trail28.png) |
| 11:25–11:26 | Dừng máy demo. Lambda, DynamoDB và API trả 0 máy, danh sách chi tiết rỗng. Cả hai vùng có 0 EC2 chạy, 0 EBS available và 0 EIP chưa gắn. | [Kiểm kê sau dừng](evidence/cleanup28.png) · [Academy cuối phiên](evidence/end28.png) |

Tệp JSON giữ trạng thái và các ngày chi phí lúc 11:22, trước khi chạy lại Cost. Mỗi nguồn lịch sử chỉ giữ số bản ghi, cờ phân trang và mẫu mới nhất. Vì thế số liệu chi phí trong tệp này thuộc lần thu ngày 27/12. Ảnh biểu đồ chi phí bên dưới dùng bản thu mới ngày 28/12.

## Ba biểu đồ trên S3

**Số lượng gần nhất.** Mỗi cột là một chỉ số riêng. Snapshot không có dữ liệu hiện dấu gạch ngang. Cột bằng 0 nghĩa là nguồn có số liệu. Các thẻ phía trên cho biết độ mới.

![Một EC2 đang chạy và bốn chỉ số bằng 0](evidence/dashboard28.png)

**Lịch sử.** Sau khi dừng máy, chọn 01/12 đến trước 29/12 UTC và EC2 Running. Xem lịch sử trả 100 lượt. Bấm Tải thêm lượt cũ nhận thêm 43 lượt, tổng cộng 143. Ngày không có snapshot không được điền bằng 0. Đường ngắt khi hai lượt cách nhau hơn 20 phút. Trục thời gian dùng giờ lịch của sự kiện, có thể sớm hơn lúc hoàn tất kiểm kê.

![Lịch sử EC2 sau khi đọc hết hai trang](evidence/page143.png)

**Chi phí theo ngày.** Cột âm thể hiện giá trị âm rất nhỏ do nguồn trả về. Bảng giữ số thô, nhãn lũy kế làm tròn bốn chữ số. Không suy ra số dư Academy từ các cột này.

![Chi phí từng ngày và số liệu gốc](evidence/cost28.png)

## Kiểm tra lịch chính lúc 08:30

Ngày 28/12, CloudWatch ghi ba điểm Errors lúc 08:30, 08:31, 08:33 và một AsyncEventsDropped lúc 08:33. Invocations không có điểm trong cửa sổ đo. [Ảnh CloudWatch](evidence/metrics28.png)

Trong cùng ba phút, CloudTrail ghi ba sự kiện Decrypt của đúng hàm Cost bị AccessDenied do SCP. Hai sự kiện Decrypt khác trong cửa sổ không được tính cho Cost. Phiên Lab kiểm thử được mở sau mốc này. Không có bằng chứng cho thấy thao tác kết thúc phiên cụ thể gây ra lệnh cấm. [Ảnh CloudTrail](evidence/trail28.png)

**Kết luận.** Chưa chứng minh được lịch chính hoàn tất thành công lúc 08:30. Lần gọi thủ công lúc 11:23 và [lịch thử một lần ngày 27/12](evidence/cost-integration-27-12.json) xác nhận hàm xử lý được khi có quyền. Không thay đổi SCP hoặc LabRole.

## Kiểm tra lịch mới lúc 12:00

Ngày 28/12, CloudFormation cập nhật riêng CostRule của stack chính sang `cron(0 5 * * ? *)`. Rule ENABLED trỏ đúng Lambda Cost. Phiên Lab đã Ready trước thời điểm chạy. Không tạo rule thử hoặc gọi Cost thủ công trong lần kiểm tra buổi trưa.

| Giờ Việt Nam | Minh chứng |
| --- | --- |
| 12:00:00 | EventBridge phát sự kiện `e9cde325-8a14-b63a-d1d7-d7d4f2851e28` theo lịch hằng ngày. |
| 12:00:09 | CloudWatch ghi cost_explorer_call trang 1 với nguồn aws.events. |
| 12:00:10.058 | cost_complete trả OK. Phiên bản khớp LATEST. API trả 200 và khớp thời gian, tổng tháng −3,9 × 10⁻⁹ USD, dưới ngưỡng 10 USD. |
| 12:01 | Công cụ trả MATCH. Hai vùng không còn EC2 chạy. |

![CloudShell đối chiếu lịch chính với CloudWatch, DynamoDB và API](evidence/cost-noon-28-12.png)

Kết quả xác nhận lịch chính hoạt động khi Lab đang mở. SCP vẫn có thể chặn các lượt ngoài phiên. Mốc 08:30 ở phần trước thuộc cấu hình cũ.

**Cách tái hiện.** Mở Lab trước 12:00 giờ Việt Nam, xác nhận Ready và CostRule ENABLED. Không bấm Test. Sau 12:05, chạy `python3 tuan_4/check_cost_schedule.py` từ gốc dự án trong CloudShell với token tại `tuan_2/.demo-token`. [Công cụ chỉ đọc](check_cost_schedule.py) kiểm tra rule, target, sự kiện aws.events lúc 05:00 UTC, phiên bản LATEST, thời điểm và tổng tiền qua API. UNVERIFIED có thể do log đến chậm hoặc snapshot mới hơn đã thay thế LATEST. Chỉ ghi nhận thành công khi lượt tự động có snapshot mới khớp với API. Dừng máy demo và kết thúc phiên sau kiểm tra.

## Tái hiện

Sau [triển khai](van-hanh.md), chạy trong CloudShell tại thư mục `tuan_2` có token cũ.

```bash
python3 check_lab.py
python3 check_charts.py
```

Lệnh thứ hai so khớp HTML S3 với mã, đọc API trong bảy ngày UTC và kiểm tra trang kế nếu có. Tệp cục bộ `chart-result.json` chứa chi tiết tài nguyên, cần kiểm tra và rút gọn trước khi chia sẻ. Hai lệnh trên không gọi Cost Explorer.

[Nhật ký và phân công](worklog.md) · [Đối chiếu sự cố T08](bien-ban-t08.md) · [Bàn giao](ban-giao.md)
