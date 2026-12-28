# Tuần 4 · Operations dashboard for the Learner Lab

Trần Hữu Thành Đô · MSSV 24110012 · Đề tài 655

Em đã kiểm thử hệ thống trong AWS Academy Learner Lab tại us-east-1. Video AWS-24110012.mp4 dài 09:39,63. Ba mốc 04:05, 06:00 và 09:16 cho thấy số EC2 đang chạy thay đổi từ 0 lên 1 rồi về 0.

1. **T08.** Em rà 178 mốc Inventory và 2 mốc Cost. Trong cửa sổ 19–20/12, 271 lỗi Lambda trùng hàm và phút với 271 lần SCP từ chối kms:Decrypt. Lịch Cost mới lúc 12:00 giờ Việt Nam đã chạy tự động thành công trong phiên Lab.
2. **Nghiệm thu.** Hai chu kỳ Inventory cách nhau 900 giây có 8/8 snapshot khớp. Cả 10 lần làm mới trả HTTP 200 trong 430–461 ms, bộ đếm Cost Explorer giữ nguyên ở 2. API trả 400 khi thiếu tham số, 401 với token cũ và 200 với token mới. Bộ kiểm thử ngoại tuyến đạt 37/37 ca.
3. **Chi phí.** Em chọn DynamoDB on-demand cho tải thưa. Dự toán khoảng 1,60 USD/tháng gồm máy demo và bốn alarm tính đủ giá. Mức dùng toàn Lab hiển thị ngày 28/12 là 0,20/50 USD.
4. **Cảnh báo và demo.** EC2 thật đạt ngưỡng 1 máy và có thư SNS. Chuỗi mô phỏng 0 → 1 → 2 → 0 → 1 tạo hai tin SQS. Thử 9,99 → 10 → 11 USD bằng dữ liệu mô phỏng trên AWS chỉ gửi một thư tại 10 USD. Ba ngưỡng RDS, EKS và SageMaker được kiểm tra ngoại tuyến.
5. **Bàn giao.** Phiên chiều đã kiểm kê hai vùng, dừng máy demo và tạm dừng hai lịch trước End Lab. Sau bản quay buổi tối, Academy hiển thị Terminated. Hai stack, bucket và ổ gp3 được giữ để bảo vệ.

**Phần em thực hiện.** Em chọn tình huống và ngưỡng, tham gia đối chiếu T08, xác nhận đăng ký SNS, quay và thuyết minh demo, rà soát báo cáo và quản lý phiên bản.

**AI hỗ trợ.** ChatGPT/Codex hỗ trợ viết mã, triển khai, chạy kiểm thử, phân tích log, kiểm tra email, tổng hợp báo cáo, canh phụ đề và xử lý âm thanh. Claude hỗ trợ rà soát theo tiêu chí. Em đối chiếu kết quả với ảnh AWS, JSON, CSV và thư đã nhận.

[Mã nguồn và minh chứng](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/tree/main/tuan_4) · [Báo cáo tổng kết](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/main/tuan_4/bao-cao-tong-ket.md) · [T08](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/main/tuan_4/bien-ban-t08.md) · [Chi phí](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/main/tuan_4/chi-phi-thang.md) · [Worklog](https://github.com/mittododo/mittododo-mittododo-Operations-dashboard-for-the-Learner-Lab/blob/main/tuan_4/worklog.md)
