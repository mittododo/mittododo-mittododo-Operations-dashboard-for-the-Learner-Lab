# Minh chứng AWS Learner Lab tuần 1

Ảnh `LabRole` được chụp ngày 08/12/2026. Ba ảnh S3 bổ sung được chụp trực tiếp trên AWS Console ngày 09/12/2026, theo giờ Việt Nam. Ảnh đã cắt bỏ thanh tài khoản. Giá trị tag `Owner` được che trong bộ ảnh này.

## Kiểm tra CLI bổ sung ngày 11/12/2026

[Đầu ra CloudShell](2026-12-11-vpc-s3-cli.md) ghi thời gian kiểm tra từ **00:54:09 đến 00:54:14 (UTC+07)**. Đã đối chiếu VPC mặc định, vùng và chủ bucket, bốn cờ Block Public Access, tag `Project` và sự hiện diện của tag `Owner`. Bản công khai đã lược Account ID. Xem cách đối chiếu bản đủ thông tin qua kênh nộp riêng trong tài liệu CLI.

## IAM · LabRole

Trust policy của `LabRole` liệt kê `lambda.amazonaws.com` trong các dịch vụ có thể assume role.

![Trust policy của LabRole hiển thị lambda.amazonaws.com](01-labrole-trusted-entities.jpg)

## S3 · Bucket overview

Bucket `learner-lab-ops-dashboard-w1-2b7e1a` nằm tại `us-east-1`. Console ghi ngày tạo là **08/12/2026, 19:40:13 (UTC+07)**.

![Bucket overview cho thấy tên, vùng và thời điểm tạo bucket](04-s3-bucket-overview.jpg)

## S3 · Tag tài nguyên

Mục **User-defined tags** ghi `Project=learner-lab-ops-dashboard` và `Owner=24110012` theo ảnh gốc trên AWS Console.

![Bảng tag S3 có giá trị Project và khóa Owner, giá trị Owner đã được che](05-s3-tag-values.jpg)

## S3 · Bốn tùy chọn Block Public Access

**Block all public access** ở trạng thái **On**. Phần cài đặt chi tiết hiển thị bốn ô đều được chọn.

![Bốn tùy chọn Block Public Access của bucket S3 đều bật](06-s3-block-public-access-4-settings.jpg)

Xem [biên bản kiểm tra Learner Lab](../kiem-tra-learner-lab.md) để đối chiếu bối cảnh và phạm vi xác minh.
