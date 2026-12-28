# Đối chiếu T08 trên AWS

## Kết luận bổ sung ngày 27/12/2026

CloudTrail ghi nhận chính sách kiểm soát dịch vụ (SCP) của tổ chức từ chối rõ ràng thao tác `kms:Decrypt` của `LabRole`. Trong cửa sổ 24 giờ bên dưới, **271/271 lỗi Lambda trùng hàm và phút với 271 lượt từ chối**, gồm 268 Inventory và 3 Cost. Đây là bằng chứng cho lỗi giải mã khi Lambda khởi tạo, phù hợp với việc thiếu log của mã ứng dụng. Phép ghép theo phút không cung cấp Request ID chung.

| Ngày và giờ Việt Nam | Quan sát |
| --- | --- |
| 20/12 lúc 08:30:20, 08:31:13, 08:33:22 | Cost bị từ chối giải mã ở cả ba lần. Lambda ghi một sự kiện bị loại lúc 08:33. |
| 20/12 lúc 17:37:13 → 17:38:47 → 17:39:11 | Inventory bị chặn → đăng nhập Console thành công → giải mã thành công. |
| 20/12 lúc 19:54:32 → 19:56:15 → 19:58:36 | Inventory lặp lại trình tự trên. |
| 22/12 lúc 08:30:20, 08:31:16, 08:33:20 | Ba lượt từ chối Cost bổ sung, ngoài 271 lượt trên. |
| 27/12 lúc 19:28:44 | Cost giải mã thành công. Snapshot ghi lúc 19:28:45.742, API trả 200 và khớp DynamoDB trong [ca chạy lịch thử](van-hanh.md#kiểm-thử-tích-hợp-tối-2712). |

**Kết quả xử lý.** Inventory đã thu lại dữ liệu và Cost tạo snapshot thành công qua lịch thử một lần lúc 19:28 ngày 27/12. Chưa xác nhận thành công ở mốc 08:30. Tối cùng ngày, [kiểm thử trên stack hiện hữu](evidence/final-aws-27-12.json) xác nhận cả hai lịch tạm dừng lúc 22:42:55 và bật lại lúc 22:43:27. Biện pháp này giúp hạn chế lượt gọi ngoài phiên khi người vận hành chủ động tạm dừng lịch. SCP vẫn giữ nguyên.

**Giới hạn bằng chứng.** Hai lần phục hồi sau đăng nhập phù hợp với giả thuyết quyền bị hạn chế ngoài phiên Lab. Chưa có dữ liệu xác nhận thời điểm End Lab hoặc hết giờ. Vì vậy không thể quy lỗi cho thao tác của người dùng.

[Trích yếu và mã sự kiện](evidence/t08-kms.json) · [AWS Lambda và lỗi KMS](https://docs.aws.amazon.com/lambda/latest/api/API_Invoke.html) · [Chính sách SCP](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_evaluation.html)

Để đối chiếu độc lập trong thời gian CloudTrail còn lưu sự kiện, mở Event history tại `us-east-1`, lọc Event ID trong tệp trích yếu. Với cả cửa sổ, lọc Event name = Decrypt, chọn phiên LabRole có tên hàm tương ứng, kiểm tra AccessDenied và thông báo explicit deny in a service control policy. Đếm theo phút UTC rồi so với Errors (Sum, 60 giây) của từng FunctionName. Không công bố bản ghi thô chứa thông tin tài khoản.

## Tóm tắt đối chiếu

```mermaid
flowchart TD
    A["CloudWatch · 271 lỗi trong 24 giờ"] --> B["Inventory · 268"]
    A --> C["Cost · 3"]
    B --> D["CloudTrail · 271 lần SCP chặn kms:Decrypt"]
    C --> D
    D --> E["Khớp theo tên hàm và phút UTC"]
    E --> F["Đã xác định quyền bị chặn"]
    E --> G["Thiếu mốc End Lab để kết luận lý do"]
```

Ba lỗi Cost ngày 22/12 nằm ngoài cửa sổ trên. [Quy trình quản lý lịch đã thử trên AWS](van-hanh.md#quản-lý-lịch-theo-phiên-lab).

## Phòng ngừa trong Learner Lab

Nếu dự án chỉ cần chạy trong phiên thực hành, trước End Lab có thể cập nhật stack chính bằng mẫu hiện có, giữ các tham số khác và chuyển cả `ScheduleState` và `CostScheduleState` sang `DISABLED`. Đợi UPDATE_COMPLETE, kiểm tra cả hai rule và các lượt đang xử lý. Khi Lab Ready trở lại, đặt lại cả hai thành `ENABLED` và kiểm tra target. Khoảng tạm dừng sẽ thiếu snapshot, kể cả lượt Cost 12:00 giờ Việt Nam theo lịch mới nếu chưa bật lại. Nếu yêu cầu thu liên tục, giữ lịch và báo quản trị viên Academy kèm mã sự kiện để xác minh giới hạn SCP. Không thay đổi LabRole để xử lý lệnh cấm cấp tổ chức.

## Đối chiếu CloudWatch ban đầu ngày 22/12

**Ngày truy vấn:** 22/12/2026 · **Region:** us-east-1. Cửa sổ lịch sử 19/12 14:22:11 UTC đến 20/12 14:22:11 UTC. Kết quả GetMetricData chu kỳ 60 giây, statistic Sum, dùng FunctionName cho Lambda và RuleName cho EventBridge. Các chuỗi trả trạng thái Complete. Khi ghép lại, dùng đúng các khoảng 300 giây theo mốc Tuần 3.

| Chỉ số | Inventory | Cost |
| --- | ---: | ---: |
| Tổng điểm Invocations / Errors / Throttles | 12 / 268 / 0 | 1 / 3 / 0 |
| Điểm 60 giây Errors dương thiếu Invocations | 268 | 3 |
| Mốc 300 giây trong danh sách Tuần 3 đã đối chiếu | 178/178 | 2/2 |
| EventBridge Invocations trong cửa sổ | 96 | 1 |
| Số điểm FailedInvocations được trả về | 0 | 0 |
| Số sự kiện log Lambda đọc được trong cửa sổ | 86 | 5 |

Trong 180 khoảng thiếu mẫu đã ghi ở Tuần 3, mỗi khoảng có ít nhất một phút có Errors dương và thiếu Invocations. Không có log Lambda trong các khoảng đó để gắn với Request ID. Không có điểm FailedInvocations được trả về. Ngày 22/12, CloudWatch chỉ cho biết khi nào có lỗi. Ngày 27/12, [CloudTrail](evidence/t08-kms.json) cho thấy SCP đã chặn giải mã trong các phút này.

## Đối chiếu xử lý bất đồng bộ

| Metric đối chiếu trong cùng cửa sổ | Inventory | Cost |
| --- | ---: | ---: |
| AsyncEventsReceived | 96 | 1 |
| AsyncEventsDropped | 89 | 1 |
| Số phút có cả Drop và Errors dương, thiếu Invocations | 89 | 1 |
| Số phút có Drop và có Received trước đó đúng 3 phút | 88 | 1 |
| Số trường hợp khớp Received ở phút 0, Errors ở phút 0/1/3, Drop phút 3 | 88 | 1 |

Một mốc Drop của Inventory không tìm thấy Received tương ứng trong cửa sổ. Quan hệ theo phút cho thấy có sự kiện bất đồng bộ bị loại bỏ quanh các mốc lỗi. Các chuỗi số liệu tổng hợp chưa cung cấp mã liên kết từng lần nhận với từng lần Drop, nguyên nhân Drop hay thời điểm phiên Lab mở/đóng. Mẫu 0–1–3 phù hợp với hai lần thử lại mặc định của Lambda đối với lỗi thực thi bất đồng bộ. Lần đọc ngày 22/12 với ListFunctionEventInvokeConfigs trả danh sách rỗng cho cả hai function. Đây là đối chiếu theo thời gian, cấu hình thử lại tại thời điểm xảy ra lỗi chưa được xác nhận. [Cơ chế thử lại](https://docs.aws.amazon.com/lambda/latest/dg/invocation-async-error-handling.html) [Định nghĩa metric](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html) · [JSON metric bất đồng bộ](evidence/week4-t08-async.json)

Một khoảng Inventory bổ sung bắt đầu 20/12 lúc 10:37 UTC có điểm Errors ở phút 10:37 và điểm Invocations ở phút 10:39. Bảng 300 giây xem chúng là cùng khoảng, dữ liệu 60 giây tách được hai phút. Khoảng này có log nhưng không có dấu hiệu lỗi theo bộ lọc đã sử dụng.

[JSON truy vấn](evidence/week4-t08-live.json) · [CSV đối chiếu từng mốc](evidence/Tuan_4_T08_ket_qua.csv) · [Nguồn mốc Tuần 3](../tuan_3/evidence/cloudwatch-aligned.csv)

## Đối chiếu ngày 28/12/2026

**Sau khi chuyển giờ.** [Lịch chính 12:00](evidence/cost-noon-28-12.png) hoàn tất lúc 12:00:10.058 trong phiên Lab. CloudFormation chỉ cập nhật giờ CostRule. Các mốc 08:30 bên dưới thuộc lịch cũ.

Ngày 28/12 xuất hiện thêm ba lần chặn KMS của Cost cùng phút với Errors. Các lượt này nằm ngoài cửa sổ 271 lỗi ban đầu. Khi Lab mở, Cost chạy thủ công thành công lúc 11:23:51 giờ Việt Nam. Chưa xác nhận thành công tự động lúc 08:30. [Minh chứng AWS](nghiem-thu-28-12.md)
