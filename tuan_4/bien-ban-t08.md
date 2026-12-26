# Đối chiếu T08 trên AWS

**Ngày truy vấn:** 22/12/2026 · **Region:** us-east-1. Cửa sổ lịch sử 19/12 14:22:11 UTC đến 20/12 14:22:11 UTC. Kết quả GetMetricData chu kỳ 60 giây, statistic Sum, dùng FunctionName cho Lambda và RuleName cho EventBridge. Các chuỗi trả trạng thái Complete. Khi ghép lại, dùng đúng các khoảng 300 giây theo mốc Tuần 3.

| Chỉ số | Inventory | Cost |
| --- | ---: | ---: |
| Tổng điểm Invocations / Errors / Throttles | 12 / 268 / 0 | 1 / 3 / 0 |
| Điểm 60 giây Errors dương thiếu Invocations | 268 | 3 |
| Mốc 300 giây trong danh sách Tuần 3 đã đối chiếu | 178/178 | 2/2 |
| EventBridge Invocations trong cửa sổ | 96 | 1 |
| Số điểm FailedInvocations được trả về | 0 | 0 |
| Số sự kiện log Lambda đọc được trong cửa sổ | 86 | 5 |

Trong 180 khoảng đã báo ở Tuần 3, mỗi khoảng vẫn có ít nhất một phút có Errors dương và thiếu Invocations. Không có bản ghi Lambda trong các khoảng đó để gắn lỗi với Request ID. Không có điểm FailedInvocations được trả về. Chưa có giờ bắt đầu và kết thúc phiên Lab tương ứng. Do đó nguyên nhân lịch sử **chưa xác định**.

## Đối chiếu xử lý bất đồng bộ

| Metric đối chiếu trong cùng cửa sổ | Inventory | Cost |
| --- | ---: | ---: |
| AsyncEventsReceived | 96 | 1 |
| AsyncEventsDropped | 89 | 1 |
| Số phút có cả Drop và Errors dương, thiếu Invocations | 89 | 1 |
| Số phút có Drop và có Received trước đó đúng 3 phút | 88 | 1 |
| Số trường hợp khớp Received ở phút 0, Errors ở phút 0/1/3, Drop phút 3 | 88 | 1 |

Một mốc Drop của Inventory không tìm thấy Received tương ứng trong cửa sổ. Quan hệ theo phút cho thấy có sự kiện bất đồng bộ bị loại bỏ quanh các mốc lỗi. Các chuỗi số liệu tổng hợp chưa cung cấp mã liên kết từng lần nhận với từng lần Drop, nguyên nhân Drop hay thời điểm phiên Lab mở/đóng. Mẫu 0–1–3 phù hợp với hai lần thử lại mặc định của Lambda đối với lỗi thực thi bất đồng bộ. Lần đọc ngày 22/12 với ListFunctionEventInvokeConfigs trả danh sách rỗng cho cả hai function. Đây là đối chiếu theo thời gian, vì vậy nguyên nhân lỗi đầu tiên và cấu hình lịch sử vẫn cần xác minh. [Cơ chế thử lại](https://docs.aws.amazon.com/lambda/latest/dg/invocation-async-error-handling.html) [Định nghĩa metric](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html) · [JSON metric bất đồng bộ](evidence/week4-t08-async.json)

Một khoảng Inventory bổ sung bắt đầu 20/12 lúc 10:37 UTC có điểm Errors ở phút 10:37 và điểm Invocations ở phút 10:39. Bảng 300 giây xem chúng là cùng khoảng, dữ liệu 60 giây tách được hai phút. Khoảng này có log nhưng không có dấu hiệu lỗi theo bộ lọc đã sử dụng.

[JSON truy vấn](evidence/week4-t08-live.json) · [CSV đối chiếu từng mốc](evidence/Tuan_4_T08_ket_qua.csv) · [Nguồn mốc Tuần 3](../tuan_3/evidence/cloudwatch-aligned.csv)
