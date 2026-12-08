# Bản nháp báo cáo tuần 1

**Đề tài** — Bảng điều khiển vận hành (ops dashboard) cho Learner Lab.  
**Nhóm đề tài** — Monitoring & Operations.  
**Sinh viên** — [Điền họ tên và mã sinh viên vào bản nộp nếu được yêu cầu].  
**Kho mã** — [Operations dashboard for the Learner Lab](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab).

## Kết quả tuần 1

Bản thiết kế mô tả luồng EventBridge gọi Lambda theo lịch, lưu snapshot tài nguyên và dữ liệu chi phí vào DynamoDB. Giao diện dự kiến lưu trên S3 và đọc dữ liệu qua API Gateway cùng Lambda. SNS gửi cảnh báo khi tài nguyên hoặc chi phí chạm ngưỡng. Tài liệu nguồn dữ liệu nêu API dự kiến cho EC2, RDS, SageMaker, EKS và Cost Explorer, cách tính số lượng và cách xử lý khi thiếu quyền.

Lần kiểm tra trước, lúc khoảng 19:40 ngày 08/12/2026 (giờ Việt Nam), Codex đã xác nhận trust policy của `LabRole` cho Lambda và tạo bucket riêng tư có tag `Project` và `Owner` tại `us-east-1`. [Sinh viên kiểm tra lại, ghi thời điểm và kết quả thực tế, gắn link ảnh đã che thông tin nếu có.] Quyền API của Lambda và việc triển khai dashboard thuộc bước xác minh tiếp theo.

**Tổng thời lượng sinh viên thực hiện** — [Điền tổng thực tế từ nhật ký].

**Hỗ trợ AI** — Codex hỗ trợ soạn bản nháp hồ sơ và kế hoạch, đồng thời thực hiện lần kiểm tra `LabRole` và tạo bucket ở phiên trước. [Bổ sung phần sinh viên đã trực tiếp thực hiện, kiểm tra và chỉnh sửa.]

## Liên kết đối chiếu

| Hạng mục | Điền sau khi push |
| --- | --- |
| Commit chứa thiết kế và hồ sơ tuần 1 | [Link GitHub dạng `/commit/<SHA>`] |
| Commit mô tả nguồn dữ liệu | [Link GitHub dạng `/commit/<SHA>`] |
| Tài liệu thiết kế và kết quả rà soát | [Link cố định dạng `/blob/<SHA>/tuan_1/README.md`] |
| Nguồn dữ liệu | [Link cố định dạng `/blob/<SHA>/docs/data-sources.md`] |
| Kế hoạch tuần 2 | [Link cố định dạng `/blob/<SHA>/tuan_1/09-week2-plan.md`] |
| Phân công và thời lượng | [Link cố định dạng `/blob/<SHA>/tuan_1/10-week1-assignment-and-time.md`] |

## Kế hoạch tuần 2

Xác minh quyền của từng API trong Learner Lab, chạy luồng thu thập tới DynamoDB, làm API đọc dữ liệu và giao diện tối thiểu. Kiểm thử làm mới liên tục, cảnh báo vượt ngưỡng và ước tính chi phí tháng theo hai chế độ DynamoDB.

---

Ghi chú khi hoàn thiện bản nộp. Dùng SHA đúng cho từng tài liệu và thử mở toàn bộ liên kết với quyền tương đương quyền của giảng viên. Dán nội dung đã rà soát và các link vào phần báo cáo trên cổng đề tài. Xóa dòng ghi chú này khi nộp.
