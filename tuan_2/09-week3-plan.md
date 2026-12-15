# Kế hoạch Tuần 3 — Kiểm tra vận hành AWS Learner Lab

Mục tiêu là xác minh luồng chạy ổn định sau khi chuyển lịch kiểm kê về 15 phút, phát hiện lỗi thu thập và chuẩn bị một lượt demo có thể lặp lại. Tiếp tục sử dụng stack và dữ liệu Tuần 2 tại `us-east-1`.

| Thứ tự | Việc cần làm | Kết quả cần lưu |
| --- | --- | --- |
| 1 | Theo dõi hai lần chạy EventBridge liên tiếp ở chu kỳ 15 phút. Đối chiếu log Lambda, bản ghi DynamoDB và dữ liệu API. | Hai sự kiện có thời điểm và ID riêng, đủ bốn nguồn mỗi lần. Ghi nguồn nào thiếu nếu có. |
| 2 | Kiểm tra chỉ số lỗi, số lượt gọi và thời lượng của các Lambda trong CloudWatch. Thử cảnh báo lỗi và phục hồi bằng ca cô lập nếu Learner Lab cấp quyền. | Ảnh hoặc log CloudWatch. Ghi giới hạn quyền nếu chưa thử được alarm. |
| 3 | Chạy hồi quy dashboard và REST API với snapshot mới, snapshot cũ hoặc thiếu dữ liệu, token sai và URL ký trước hết hạn. Lặp phép đo 10 lượt làm mới. | Bảng kết quả kỳ vọng và quan sát. Lưu request ID để kiểm tra luồng đọc không gọi Cost Explorer. |
| 4 | Chạy lại chuỗi ngưỡng SNS, kiểm tra thông báo trùng và rà soát cấu hình S3, log và giới hạn gọi Cost Explorer. | Log SNS/SQS theo ID ca thử, kết quả kiểm tra cấu hình và worklog theo đầu việc. |

[Kết quả nghiệm thu Tuần 2](README.md#kết-quả-nghiệm-thu-tuần-2) · [Bảng chi phí làm mốc](chi-phi-thang.md)
