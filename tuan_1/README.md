# Tuần 1 — Khảo sát, thiết kế và kiểm tra Learner Lab

**Sinh viên** — Trần Hữu Thành Đô  
**Đề tài** — Bảng điều khiển vận hành AWS Learner Lab

## Kết quả tuần 1

| Hạng mục | Kết quả và bước tiếp theo |
| --- | --- |
| Phạm vi thiết kế | Theo dõi tài nguyên đang hoạt động, chi phí ước tính tháng và cảnh báo vượt ngưỡng. Phạm vi thử nghiệm ban đầu là `us-east-1`. |
| Nguồn dữ liệu | Đã lập bảng API cho EC2, RDS, SageMaker, EKS và Cost Explorer, kèm cách đếm và cách hiển thị lỗi quyền. |
| Nền tảng Learner Lab | Phiên ngày 08/12/2026 đã ghi nhận `LabRole` cho Lambda và bucket S3 riêng tư có tag `Project`, `Owner`. Lần kiểm tra bổ sung ngày 11/12/2026 ghi nhận một VPC mặc định ở `us-east-1`. Thiết kế bản đầu dự kiến dùng mạng do Lambda quản lý. [Đầu ra CLI ngày 11/12](evidence/2026-12-11-vpc-s3-cli.md) đối chiếu VPC và cấu hình bucket. |
| Triển khai tiếp theo | Xác minh quyền gọi API qua `LabRole`, chạy Lambda và kiểm thử luồng đọc dữ liệu trong tuần 2. Dùng `LabInstanceProfile` nếu cần EC2. |

## Kiến trúc dự kiến

![Sơ đồ kiến trúc dashboard tuần 1 minh họa luồng thu thập, cảnh báo và đọc dữ liệu](diagrams/kien-truc-tuan-1.svg)

[Mở bản SVG](diagrams/kien-truc-tuan-1.svg) · [Nguồn Mermaid](diagrams/kien-truc-tuan-1.mmd)

<details>
<summary>Nguồn Mermaid</summary>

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

</details>

- Lambda ghi snapshot theo vùng và thời điểm thu thập. Mỗi nguồn có trạng thái, số lượng và thời điểm cập nhật riêng. Khi nguồn lỗi quyền, giao diện hiển thị trạng thái lỗi để tránh hiểu nhầm là số lượng bằng 0.
- Giả định ban đầu là cập nhật tài nguyên mỗi 15 phút và chi phí tối đa một lượt làm mới theo lịch mỗi 24 giờ. Tách lịch theo loại dữ liệu. Lambda đọc chỉ trả dữ liệu đã lưu, bao gồm thời điểm cập nhật và cờ dữ liệu cũ.
- REST API Gateway dùng request validator để kiểm tra sự hiện diện của các tham số bắt buộc. Lambda đọc xác thực token, kiểm tra vùng và khoảng ngày rồi mới đọc DynamoDB. Nhập token khi dùng bản demo và lưu bí mật ở phía máy chủ. Bản demo mở một tệp HTML từ bucket riêng tư bằng URL ký trước theo vùng. [Thiết kế S3 và DynamoDB](thiet-ke-s3-dynamodb.md) mô tả luồng trình duyệt, khóa dữ liệu và cách kiểm thử.
- Đánh giá số lượng tài nguyên và chi phí theo ngưỡng riêng. Lưu trạng thái theo ngưỡng để chỉ gửi SNS khi chuyển từ dưới ngưỡng sang chạm hoặc vượt ngưỡng. Dữ liệu thiếu hoặc cũ được đánh dấu để tránh cảnh báo sai.

## Sơ đồ chi tiết

| Sơ đồ thiết kế | Dùng khi rà soát |
| --- | --- |
| [UML Sequence · Làm mới dashboard](diagrams/trinh-tu-doc-dashboard.svg) | API Gateway kiểm tra tham số bắt buộc. Lambda xác thực token và đọc dữ liệu đã lưu khi yêu cầu hợp lệ. |
| [Flowchart · Cảnh báo SNS](diagrams/luong-canh-bao-sns.svg) | Nhánh dữ liệu cũ, dưới ngưỡng, mới vượt ngưỡng và bỏ qua thông báo lặp. |

[Xem ảnh và mã nguồn của ba sơ đồ](diagrams/README.md).

## Tài liệu và minh chứng

| Tài liệu | Dùng để đối chiếu |
| --- | --- |
| [Nguồn dữ liệu](../docs/data-sources.md) | API từng nguồn, kết quả dự kiến và cách xử lý khi thiếu quyền. |
| [Yêu cầu và tiêu chí nghiệm thu](yeu-cau-va-tieu-chi.md) | Cách kiểm tra kiểm kê, chi phí, API, làm mới và SNS. |
| [Hướng dẫn kiểm tra nền tảng](huong-dan-kiem-tra-nen-tang.md) | Các bước kiểm tra cấu hình AWS và phương án tái tạo S3. |
| [Mẫu CloudFormation cho S3](infra/s3-foundation.json) | Mẫu tái tạo bucket riêng tư. Trạng thái hiện tại: chưa chạy trên Learner Lab. |
| [Biên bản Learner Lab](kiem-tra-learner-lab.md) | Phạm vi và quan sát trong phiên kiểm tra `LabRole`, S3. |
| [Minh chứng Learner Lab](evidence/README.md) | Ảnh IAM/S3, đầu ra CLI có giờ kiểm tra và cách đối chiếu riêng Account ID. |
| [Kế hoạch tuần 2](09-week2-plan.md) | Đầu ra theo từng việc và các bài kiểm thử. |
| [Nhật ký công việc](10-week1-assignment-and-time.md) | Công việc sinh viên trực tiếp thực hiện và minh chứng. |
| [Báo cáo tuần 1](bao-cao-nop.md) | Nội dung để rà soát và đưa lên cổng đề tài. |

## Mốc đối chiếu trên GitHub

| Thời điểm (UTC+07) | Nội dung | Commit |
| --- | --- | --- |
| 08/12/2026 · 20:50 | Xác định các API nguồn và cách kiểm tra quyền. | [`5601bf5`](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/commit/5601bf518186ca18ea9afdc9ce21bb8bc5cc5bb7) |
| 08/12/2026 · 20:53 | Bổ sung thiết kế, nhật ký và kế hoạch tuần 2. | [`2cbd131`](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/commit/2cbd131df0e6f0d11afec8d6881e38562a6be740) |
| 08/12/2026 · 21:16 | Cập nhật nhật ký tuần 1. | [`63c9396`](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/commit/63c9396ecd4a0607543390a0e41f8185444c8753) |
