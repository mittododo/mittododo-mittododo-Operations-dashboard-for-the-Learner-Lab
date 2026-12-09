# Báo cáo tuần 1 — Bảng điều khiển vận hành AWS Learner Lab

**Sinh viên** — Trần Hữu Thành Đô  
**Nhóm đề tài** — Monitoring & Operations  
**Kho mã** — [Operations dashboard for the Learner Lab](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab)

## Kết quả tuần 1

Đã chuẩn bị thiết kế dashboard theo dõi tài nguyên, chi phí ước tính và cảnh báo. Thiết kế dùng EventBridge và Lambda để thu thập, DynamoDB để lưu snapshot và lưu đệm chi phí, API Gateway và Lambda để đọc dữ liệu, S3 lưu giao diện và SNS gửi cảnh báo. Tài liệu nguồn dữ liệu mô tả API, cách tính số lượng và cách xử lý dữ liệu thiếu từ EC2, RDS, SageMaker, EKS và Cost Explorer.

Trong phiên Learner Lab khoảng 19:40 ngày 08/12/2026 (UTC+07), Codex đã kiểm tra trust policy của `LabRole` và tạo bucket S3 riêng tư tại `us-east-1`, có đủ bốn tùy chọn Block Public Access và tag `Project`, `Owner`. [Biên bản kiểm tra](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/ba6382c049f3e12593f36cd07e028ecc609f85ca/tuan_1/kiem-tra-learner-lab.md) ghi phạm vi và kết quả của phiên này. Phiên kiểm tra lại cùng ngày đã đối chiếu trust policy, vùng bucket, cấu hình chặn truy cập công khai và tag. Ngày 09/12/2026 bổ sung ảnh S3 thể hiện ngày tạo bucket, giá trị tag Project và bốn tùy chọn chặn truy cập công khai. Xem [ảnh minh chứng](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/ba6382c049f3e12593f36cd07e028ecc609f85ca/tuan_1/evidence/README.md). Quyền gọi từng API qua Lambda vẫn cần được kiểm tra khi triển khai.

**Tổng thời lượng thực tế** — 8 giờ 06 phút, do sinh viên xác nhận.

**Hỗ trợ AI** — Codex hỗ trợ soạn, tổ chức tài liệu, lên kế hoạch và thao tác kiểm tra `LabRole`, tạo bucket ở phiên trên. Sinh viên trực tiếp thao tác Git, tạo commit và push hồ sơ lên kho mã.

Hồ sơ có thêm [ma trận nghiệm thu](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/84d4ee5ccd8a49b97f27cfa91156f7749544f90c/tuan_1/yeu-cau-va-tieu-chi.md), [hướng dẫn kiểm tra nền tảng](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/84d4ee5ccd8a49b97f27cfa91156f7749544f90c/tuan_1/huong-dan-kiem-tra-nen-tang.md) và [mẫu CloudFormation cho bucket S3](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/84d4ee5ccd8a49b97f27cfa91156f7749544f90c/tuan_1/infra/s3-foundation.json). Mẫu dùng để tái tạo cấu hình S3 khi cần và chưa chạy trên Learner Lab.

[Bộ sơ đồ thiết kế](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/84d4ee5ccd8a49b97f27cfa91156f7749544f90c/tuan_1/diagrams/README.md) gồm kiến trúc tổng quan, UML Sequence cho thao tác làm mới và Flowchart cho cảnh báo SNS.

## Liên kết đối chiếu

| Hạng mục | Liên kết |
| --- | --- |
| Commit thiết kế và hồ sơ tuần 1 | [`2cbd131` · Thiết kế, nhật ký và kế hoạch](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/commit/2cbd131df0e6f0d11afec8d6881e38562a6be740) |
| Commit nguồn dữ liệu | [`5601bf5` · API nguồn và cách xác minh](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/commit/5601bf518186ca18ea9afdc9ce21bb8bc5cc5bb7) |
| Bản bổ sung sơ đồ và minh chứng | [Commit bổ sung sơ đồ và ảnh](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/commit/84d4ee5ccd8a49b97f27cfa91156f7749544f90c) |
| Bộ sơ đồ thiết kế | [Sơ đồ kiến trúc, UML Sequence và Flowchart](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/84d4ee5ccd8a49b97f27cfa91156f7749544f90c/tuan_1/diagrams/README.md) |
| Ảnh minh chứng AWS | [Minh chứng IAM và S3](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/ba6382c049f3e12593f36cd07e028ecc609f85ca/tuan_1/evidence/README.md) |
| README tuần 1 | [Thiết kế và kết quả](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/84d4ee5ccd8a49b97f27cfa91156f7749544f90c/tuan_1/README.md) |
| Nguồn dữ liệu | [`data-sources.md`](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/5601bf518186ca18ea9afdc9ce21bb8bc5cc5bb7/docs/data-sources.md) |
| Kế hoạch tuần 2 | [`09-week2-plan.md`](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/2cbd131df0e6f0d11afec8d6881e38562a6be740/tuan_1/09-week2-plan.md) |
| Nhật ký công việc và thời lượng | [`10-week1-assignment-and-time.md`](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/3002177288fc5c8d251644234ba2682877b18779/tuan_1/10-week1-assignment-and-time.md) |

## Kế hoạch tuần 2

Xác minh quyền của từng nguồn, chạy thu thập và lưu snapshot, làm API đọc dữ liệu và giao diện tối thiểu. Sau đó kiểm thử làm mới liên tục, cảnh báo SNS và lập bảng ước tính chi phí tháng, gồm so sánh hai chế độ dung lượng DynamoDB.

---

Ghi chú trước khi nộp. Sau khi push ảnh bổ sung, cố định link biên bản, bộ ảnh và nhật ký bằng SHA của commit chứa phiên bản tương ứng. Mở thử các link với quyền của giảng viên rồi xóa ghi chú này.



