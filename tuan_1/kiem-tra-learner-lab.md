# Biên bản kiểm tra Learner Lab tuần 1

**Sinh viên phụ trách đề tài** — Trần Hữu Thành Đô  
**Phiên kiểm tra đã ghi nhận** — Khoảng 19:40 ngày 08/12/2026 (UTC+07), trong AWS Academy Learner Lab  
**Vùng tài nguyên** — `us-east-1`

| Hạng mục                                   | Kết quả ghi nhận                                                                                                     |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------- |
| IAM · `LabRole`                            | Đã thấy role có sẵn và trust policy cho `lambda.amazonaws.com`.                                                      |
| S3 · `learner-lab-ops-dashboard-w1-2b7e1a` | Đã tạo bucket riêng tư tại `us-east-1`. Cả bốn tùy chọn Block Public Access được bật.                                |
| VPC · `us-east-1`                          | Lúc 00:01 ngày 11/12/2026 (UTC+07), AWS Console hiển thị 1 VPC ở trạng thái `Available`, cột `Default VPC` là `Yes`. |
| Tag bucket                                 | Đã kiểm tra `Project=learner-lab-ops-dashboard` và sự hiện diện của tag `Owner`.                                     |

## Quyết định về VPC cho bản đầu

Luồng dự kiến chỉ gọi API quản lý của các dịch vụ AWS và đọc hoặc ghi DynamoDB. Hai Lambda dự kiến dùng mạng do Lambda quản lý. Chỉ xem xét kết nối Lambda với VPC của Learner Lab nếu phát sinh nhu cầu truy cập tài nguyên có địa chỉ riêng, chẳng hạn kết nối trực tiếp đến cơ sở dữ liệu. [Cấu hình VPC cho AWS Lambda](https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html).

Mục **VPC → Your VPCs** của Learner Lab tại `us-east-1` hiển thị VPC mặc định với dải IPv4 `172.31.0.0/16`. Đây là kết quả quan sát hiện trạng trước khi nộp báo cáo tuần 1. [Hướng dẫn kiểm tra nền tảng](huong-dan-kiem-tra-nen-tang.md#kiểm-tra-tài-nguyên-đã-ghi-nhận).

## Kiểm tra lại ngày 08/12/2026

Đã vào lại Learner Lab và xác nhận `LabRole` vẫn có `lambda.amazonaws.com` trong trust policy, bucket vẫn ở `us-east-1`, bốn tùy chọn Block Public Access đều bật và có tag `Project`, `Owner`. Giá trị `Project` là `learner-lab-ops-dashboard`.

## Kiểm tra bổ sung bằng AWS CLI ngày 11/12/2026

Từ **00:54:09 đến 00:54:14 (UTC+07)**, CloudShell trong Learner Lab xác nhận một VPC mặc định `available` tại `us-east-1` thuộc tài khoản phiên hiện tại. Các lệnh S3 kiểm tra thành công chủ bucket, vùng, bốn cờ Block Public Access, giá trị tag `Project` và sự hiện diện của `Owner`. [Đầu ra CLI đã lọc mã tài khoản](evidence/2026-12-11-vpc-s3-cli.md).

## Ảnh S3 bổ sung ngày 09/12/2026

Bucket overview xác nhận vùng `us-east-1` và ngày tạo **08/12/2026, 19:40:13 (UTC+07)**. Bảng tag xác nhận `Project=learner-lab-ops-dashboard` và sự hiện diện của `Owner`. Phần cài đặt chi tiết cho thấy bốn tùy chọn Block Public Access đều được chọn. [Xem ảnh S3 và IAM](evidence/README.md).
