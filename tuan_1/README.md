# Tuần 1 — Thiết kế bảng điều khiển vận hành Learner Lab

**Trạng thái** — Bản nháp để sinh viên kiểm tra và chỉnh sửa trước khi nộp.

## Phạm vi

Bảng điều khiển dự kiến hiển thị số tài nguyên đang hoạt động theo dịch vụ, chi phí ước tính trong tháng và trạng thái cảnh báo. Tuần 1 tập trung vào thiết kế, chọn nguồn dữ liệu và kiểm tra nền tảng của Learner Lab. Dự kiến dùng `us-east-1`, gắn tag `Project` và `Owner` cho tài nguyên của đề tài, dùng `LabRole` cho Lambda và `LabInstanceProfile` nếu cần EC2. Không tạo IAM user hoặc role mới.

## Kiến trúc dự kiến

```mermaid
flowchart LR
    Schedule["EventBridge theo lịch"] --> Collector["Lambda thu thập"]
    Collector --> Inventory["EC2 · RDS · SageMaker · EKS"]
    Collector --> Cost["Cost Explorer"]
    Collector --> Store["DynamoDB · snapshot và bộ nhớ đệm"]
    Collector --> Alerts["SNS · cảnh báo vượt ngưỡng"]
    S3["S3 · tệp giao diện"] --> Browser["Trình duyệt"]
    Browser --> Gateway["API Gateway"]
    Gateway --> Reader["Lambda đọc dữ liệu"]
    Reader --> Store
```

- Lambda ghi snapshot theo vùng và thời điểm thu thập. Mỗi nguồn có trạng thái, số lượng và thời điểm cập nhật riêng. Khi nguồn lỗi quyền, giao diện hiển thị trạng thái lỗi để tránh hiểu nhầm là số lượng bằng 0.
- Giả định ban đầu là cập nhật tài nguyên mỗi 15 phút và chi phí tối đa một lượt làm mới theo lịch mỗi 24 giờ. Tách lịch theo loại dữ liệu. Lambda đọc chỉ trả dữ liệu đã lưu, bao gồm thời điểm cập nhật và cờ dữ liệu cũ.
- API dự kiến kiểm tra token trong header, giới hạn vùng được hỗ trợ và kiểm tra định dạng khoảng ngày. Token nhập khi sử dụng bản demo, không đặt trong tệp tĩnh. Kiểm tra cách phân phối giao diện S3 trong giới hạn Learner Lab trước khi mở quyền truy cập.
- Đánh giá số lượng tài nguyên và chi phí theo ngưỡng riêng. Lưu trạng thái theo ngưỡng để chỉ gửi SNS khi chuyển từ dưới ngưỡng sang chạm hoặc vượt ngưỡng. Dữ liệu thiếu hoặc cũ được đánh dấu để tránh cảnh báo sai.

## Kiểm tra nền tảng đã ghi nhận

Lúc khoảng 19:40 ngày 08/12/2026 (giờ Việt Nam), trong phiên Learner Lab trước, Codex đã kiểm tra thấy `LabRole` có trust policy cho `lambda.amazonaws.com` và đã tạo bucket riêng tư `learner-lab-ops-dashboard-w1-2b7e1a` tại `us-east-1`. Cả bốn tùy chọn Block Public Access được bật, bucket có tag `Project=learner-lab-ops-dashboard` và tag `Owner`. Cần kiểm tra lại trạng thái hiện tại và bổ sung ảnh đã che mã tài khoản AWS, mã sinh viên và thông tin nhạy cảm. Quyền gọi từng API dưới `LabRole`, việc triển khai Lambda và việc phân phối giao diện vẫn cần xác minh.

## Tài liệu

- [Nguồn dữ liệu và cách xác minh](../docs/data-sources.md)
- [Kế hoạch tuần 2](09-week2-plan.md)
- [Phân công và nhật ký thời lượng](10-week1-assignment-and-time.md)
- [Bản nháp báo cáo nộp](bao-cao-nop.md)
