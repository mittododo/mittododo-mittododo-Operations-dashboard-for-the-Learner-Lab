# Worklog tuần 4 · Trần Hữu Thành Đô · 24110012

**Đề tài 655 · Operations dashboard for the Learner Lab**

Em phụ trách đề tài cá nhân, từ lựa chọn tình huống kiểm thử đến rà soát kết quả, quay demo và quản lý phiên bản trên GitHub.

## 1. Thời gian trực tiếp thực hiện

**Đã xác nhận 4 giờ cho T08 và quay demo cộng lại.** Hai dòng 1 và 5 dùng để tách 4 giờ này. Khi tính tổng tuần, chỉ cộng các dòng 1–8 một lần.

| STT | Mốc tháng 12/2026 | Công việc cần xác nhận | Giờ | Phút | Minh chứng |
|---:|---|---|---:|---:|---|
| 1 | 22, 27–28/12 | Điều tra T08, đối chiếu các mốc lỗi Inventory và Cost với CloudWatch và CloudTrail | ___ | ___ | [Biên bản](bien-ban-t08.md) · [CSV](evidence/Tuan_4_T08_ket_qua.csv) |
| 2 | 22, 27–28/12 | Kiểm tra lịch EventBridge, snapshot DynamoDB, phản hồi API, quyền S3 và thao tác làm mới dashboard | ___ | ___ | [Hai chu kỳ](evidence/week4-cadence.json) · [Kết quả AWS](evidence/final-aws-27-12.json) |
| 3 | 26–28/12 | Xác nhận đăng ký SNS, kiểm tra bật và dừng EC2, đối chiếu email, cảnh báo trùng và CloudWatch Alarm | ___ | ___ | [EC2 và SNS](Tuan-4-Canh-bao-email-EC2.md) · [Alarm](evidence/live655-alarm.jpg) |
| 4 | 22, 27–28/12 | Chọn ngưỡng 10 USD, rà dự toán tháng, đối chiếu ngân sách Lab và so sánh hai chế độ DynamoDB | ___ | ___ | [Chi phí](chi-phi-thang.md) · [Thử ngưỡng](evidence/cost-integration-27-12.json) |
| 5 | 28/12 | Quay màn hình và thuyết minh video AWS-24110012.mp4 | ___ | ___ | [Mục lục video](demo.md) |
| 6 | 22, 28/12 | Chuẩn bị kịch bản, rà sơ đồ và báo cáo, chọn minh chứng, kiểm tra phụ đề và âm thanh | ___ | ___ | [Báo cáo tổng kết](bao-cao-tong-ket.md) · [Mốc demo](README.md#video-demo) |
| 7 | 22, 27–28/12 | Rà danh sách tài nguyên, trạng thái EC2, hai lịch và kết quả kết thúc phiên Lab | ___ | ___ | [Bàn giao](ban-giao.md) · [Kiểm kê](evidence/week4-inventory.json) |
| 8 | 28/12 | Kiểm tra thay đổi, đồng bộ tài liệu với video, commit và push lên GitHub | ___ | ___ | [Hồ sơ tuần 4](README.md) · Commit `35f4367` và `f1a4541` |
| | | **Tổng thời gian trực tiếp tuần 4** | **___** | **___** | [Kế hoạch tuần 4](../tuan_3/09-week4-plan.md) |

Các ngày trên là mốc công việc hoặc minh chứng. Khi xác nhận, sửa ngày theo thực tế và điền 0 nếu không trực tiếp làm. Nếu vừa quay vừa kiểm thử, chỉ tính khoảng thời gian đó ở một dòng. Không tính thời gian máy tự chạy, chờ lịch hoặc xuất video. Mức yêu cầu 8 giờ/tuần được đối chiếu với tổng thực tế.

## 2. Nhật ký và kết quả đối chiếu

| Ngày | Phần em thực hiện | Kết quả và minh chứng |
|---|---|---|
| 22/12 | Tham gia đối chiếu T08, xem xét giả thuyết phiên Lab kết thúc giữa chừng, chuẩn bị nội dung báo cáo và kịch bản | Rà 178 mốc Inventory và 2 mốc Cost. Hai lượt EventBridge cách nhau 900 giây, 8/8 snapshot khớp. [Kết quả nghiệm thu](evidence/week4-acceptance.json) · [Chu kỳ](evidence/week4-cadence.json) |
| 26/12 | Xác nhận đăng ký SNS và kiểm tra luồng bật, dừng EC2 | Hộp thư nhận cảnh báo khi EC2 đạt ngưỡng 1 máy. [Đối chiếu email](Tuan-4-Canh-bao-email-EC2.md) |
| 27/12 | Chọn ngưỡng 10 USD và yêu cầu xác minh nguyên nhân T08 | Trong cửa sổ 19–20/12, 271 lỗi Lambda trùng hàm và phút với 271 lượt SCP từ chối `kms:Decrypt`. Chuỗi chi phí mô phỏng 9,99 → 10 → 11 USD tạo một thư. [CloudTrail](evidence/t08-kms.json) · [Kiểm thử chi phí](evidence/cost-integration-27-12.json) |
| 28/12 | Đối chiếu yêu cầu đề tài, đề nghị đổi lịch Cost sang 12:00 giờ Việt Nam, quay và thuyết minh demo, rà tài liệu và cập nhật GitHub | [Lịch Cost](evidence/cost-noon-28-12.png) chạy thành công trong phiên Lab. [37 ca ngoại tuyến](evidence/verify-655.txt) đạt. Video dài 09:39,63, thể hiện EC2 từ 0 lên 1 rồi về 0. [Nghiệm thu](nghiem-thu-28-12.md) |

## 3. Phần có AI hỗ trợ

- **ChatGPT/Codex** hỗ trợ tổng hợp JSON và CSV, đối chiếu CloudWatch với CloudTrail, sửa mã, triển khai hai stack, bổ sung biểu đồ và phân trang, chạy kiểm thử và kiểm tra token, S3, Gmail cùng trạng thái tài nguyên.
- **ChatGPT/Codex** hỗ trợ tính dự toán, soạn sơ đồ, báo cáo và kịch bản, canh phụ đề theo lời thuyết minh và cân bằng âm lượng.
- **Claude** hỗ trợ rà soát hồ sơ theo tiêu chí đề tài.

[Phân công và cách kiểm chứng kết quả AI](bao-cao-tong-ket.md#ai-hỗ-trợ-và-phần-sinh-viên-xác-nhận) · [Báo cáo tuần 4](bao-cao-nop.md)
