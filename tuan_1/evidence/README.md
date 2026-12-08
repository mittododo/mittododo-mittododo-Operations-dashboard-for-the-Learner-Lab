# Minh chứng AWS Learner Lab tuần 1

Ảnh được chụp khi kiểm tra lại trên AWS Console ngày 08/12/2026 (UTC+07). Ảnh đã cắt bỏ thanh tài khoản và giá trị tag `Owner`. [Biên bản kiểm tra](../kiem-tra-learner-lab.md) ghi bối cảnh, kết quả và các bước chưa kiểm chứng.

## IAM · LabRole

Trust policy liệt kê `lambda.amazonaws.com` trong danh sách dịch vụ được phép assume `LabRole`.

![Trust policy của LabRole hiển thị lambda.amazonaws.com](01-labrole-trusted-entities.jpg)

## S3 · Chặn truy cập công khai

Bucket `learner-lab-ops-dashboard-w1-2b7e1a` ở `us-east-1` có **Block all public access** bật. Bốn tùy chọn riêng lẻ đều ở trạng thái bật khi đối chiếu trong Console.

![Bucket S3 với Block all public access bật](02-s3-block-public-access.jpg)

## S3 · Tag tài nguyên

Bảng tag có hai khóa `Owner` và `Project`. Giá trị `Project` đã đối chiếu là `learner-lab-ops-dashboard`. Ảnh chỉ hiển thị cột khóa.

![Hai khóa tag Owner và Project của bucket S3](03-s3-tag-keys.jpg)
