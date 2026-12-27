# Hướng dẫn kiểm tra nền tảng Learner Lab

## Kiểm tra tài nguyên đã ghi nhận

1. Khởi động Learner Lab và mở AWS Console. Chọn vùng `us-east-1` cho S3.
2. Trong IAM, mở role `LabRole` và đối chiếu mục **Trust relationships** với service principal `lambda.amazonaws.com`. Ghi lại kết quả quan sát. Quyền đọc dữ liệu từng dịch vụ sẽ được xác minh ở bước chạy Lambda.
3. Trong S3, mở bucket đã nêu trong [biên bản tuần 1](kiem-tra-learner-lab.md). Kiểm tra vùng, bốn tùy chọn **Block Public Access** và hai tag `Project`, `Owner`. Nếu bucket hoặc quyền truy cập thay đổi, ghi đúng trạng thái hoặc mã lỗi quan sát được.
4. Trong **VPC → Your VPCs**, kiểm tra danh sách ở `us-east-1` và cột **Default VPC**. Ghi ngày giờ kiểm tra, vùng, trạng thái quan sát hoặc mã lỗi quyền. Đây là bước đối chiếu hiện trạng cho quyết định mạng trong [biên bản tuần 1](kiem-tra-learner-lab.md).
5. Bổ sung ngày giờ, mục kiểm tra và kết quả vào biên bản. Nếu có ảnh, che mã tài khoản AWS, mã sinh viên, thông tin xác thực và URL tạm trước khi đưa lên GitHub.

## Tái tạo cấu hình S3 khi cần

[Mẫu CloudFormation](infra/s3-foundation.json) dành cho trường hợp cần một bucket kiểm thử mới. Mẫu định nghĩa bucket riêng tư, mã hóa SSE-S3, tắt ACL qua `BucketOwnerEnforced` và yêu cầu điền `OwnerTag` lúc tạo stack. CloudFormation tự đặt tên bucket. Bucket hiện có trong biên bản được tạo qua Console, nên mẫu này sẽ không quản lý bucket đó.

- Nếu bucket hiện có vẫn dùng được, dùng lại bucket đó. Nếu cần tạo bucket mới bằng IaC, chọn vùng `us-east-1` và tải mẫu lên CloudFormation trong Learner Lab đã cấp quyền. Rà soát thay đổi trước khi thực thi.
- Nếu stack được tạo, lấy tên bucket từ **Outputs** rồi đối chiếu phần chặn truy cập công khai, quyền sở hữu, mã hóa và tag trong S3. Nếu bị từ chối quyền, ghi lại sự kiện lỗi của stack.
- Mẫu đặt `Retain` cho bucket khi xóa stack hoặc thay thế tài nguyên. Nếu từng tạo bucket thử nghiệm, theo dõi bucket còn lại và dọn riêng sau khi xác nhận dữ liệu trong bucket không còn cần thiết.

Mẫu mới được rà soát trên máy. Chưa có lần chạy CloudFormation cho mẫu này trong Learner Lab.

- [Cấu hình bucket trong CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-bucket.html)
- [Hành vi của DeletionPolicy](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-attribute-deletionpolicy.html)
