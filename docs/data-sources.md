# Nguồn dữ liệu cho bảng điều khiển

Phạm vi thử nghiệm ban đầu là `us-east-1` cho tài nguyên theo vùng. Bảng dưới đây là thiết kế. Quyền và dữ liệu trả về cần được kiểm tra bằng Lambda dùng `LabRole` trong Learner Lab.

| Nguồn | API dự kiến | Dữ liệu hiển thị và quy ước |
| --- | --- | --- |
| EC2 | `DescribeInstances` | Đếm instance có trạng thái `running`. Lưu mã, trạng thái và vùng. |
| RDS | `DescribeDBInstances` | Đếm DB instance có trạng thái `available`. Giữ trạng thái gốc để phân biệt instance đang chuyển trạng thái. |
| SageMaker | `ListEndpoints`, `ListNotebookInstances` | Đếm endpoint và notebook instance `InService` theo hai loại. Phạm vi MVP là hai loại tài nguyên này. |
| EKS | `ListClusters`, `DescribeCluster` | Liệt kê cụm rồi lấy trạng thái từng cụm. Đếm cụm `ACTIVE`. |
| Cost Explorer | `GetCostAndUsage` | Lấy `UnblendedCost` theo ngày cho tháng hiện tại. Hiển thị đơn vị tiền do API trả về, phạm vi chi phí, kỳ dữ liệu, trạng thái ước tính và thời điểm lấy. |

## Thu thập và hiển thị

- Duyệt hết các trang kết quả của từng nguồn rồi mới tính tổng. Nếu lỗi giữa chừng, đánh dấu kết quả chưa đầy đủ và giữ kết quả thành công gần nhất nếu có. Một truy vấn thành công mà không có tài nguyên mới được ghi nhận là 0.
- Cost Explorer là dữ liệu chi phí theo phạm vi tài khoản xem được. Xác minh quyền và bộ lọc trước khi gắn nhãn chi phí riêng của dự án hoặc của một vùng. Ngày kết thúc truy vấn là mốc loại trừ. Cộng các khoản cùng đơn vị tiền và ghi rõ ngày cuối kỳ hiện có.
- DynamoDB lưu bản mới nhất và các snapshot phục vụ xem lịch sử. Bản mới nhất, lần thử gần nhất và lịch sử được đọc theo khóa riêng. Xem [mô hình khóa và ví dụ truy vấn DynamoDB](../tuan_1/thiet-ke-s3-dynamodb.md#mô-hình-dynamodb). Lambda đọc kiểm tra mốc làm mới riêng. TTL chỉ phục vụ dọn bản ghi vì việc xóa diễn ra bất đồng bộ.
- Chi phí được làm mới theo lịch riêng và ghi số lần gọi thực tế, kể cả phân trang. API dashboard đọc bản đã lưu. Khi bị từ chối quyền Cost Explorer, hiển thị nguồn chi phí chưa khả dụng hoặc dữ liệu cũ có dấu thời gian. Dữ liệu mẫu, nếu dùng để kiểm tra giao diện, phải được ghi nhãn.

## Cách xác minh trong tuần 2

1. Chạy Lambda với `LabRole` và ghi kết quả từng API gồm vùng hoặc phạm vi, thời điểm, mã lỗi nếu có và số lượng.
2. Đối chiếu số lượng với trang dịch vụ trong Console ở cùng vùng và thời điểm. Kiểm tra ba tình huống có kết quả, rỗng và lỗi quyền.
3. Gọi API dashboard liên tục và đối chiếu log để kiểm tra thao tác làm mới giao diện không phát sinh truy vấn Cost Explorer. Đối chiếu thời điểm hiển thị với bản ghi trong DynamoDB.

## Tài liệu AWS

- [EC2 DescribeInstances](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_DescribeInstances.html)
- [RDS DescribeDBInstances](https://docs.aws.amazon.com/AmazonRDS/latest/APIReference/API_DescribeDBInstances.html)
- [SageMaker ListEndpoints](https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_ListEndpoints.html) và [ListNotebookInstances](https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_ListNotebookInstances.html)
- [EKS ListClusters](https://docs.aws.amazon.com/eks/latest/APIReference/API_ListClusters.html) và [DescribeCluster](https://docs.aws.amazon.com/eks/latest/APIReference/API_DescribeCluster.html)
- [Cost Explorer GetCostAndUsage](https://docs.aws.amazon.com/aws-cost-management/latest/APIReference/API_GetCostAndUsage.html)
- [DynamoDB và cách xử lý bản ghi hết hạn](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ttl-expired-items.html)
