# QUY ĐỊNH CHUNG VÀ NGUYÊN TẮC BẮT BUỘC TRONG VẬN HÀNH KHO STOCKOPS

> Trích từ tài liệu quy trình chính thức `StockOps_QuyTrinh_QuyDinh_QA_5ViTri-v5.docx`. Sửa tài liệu gốc rồi chạy lại scripts/docx_knowledge.py.

## Quy định 1 – Luồng di chuyển một chiều (U-Shaped Flow)

Mọi hoạt động vận hành trong kho phải tuân thủ luồng di chuyển chữ U khép kín từ cổng nhập (Inbound) → khu tập kết & kiểm đếm (Receiving & Staging) → khu cách ly kiểm định (Quarantine) → các phân khu lưu trữ (Storage Zone) → khu soạn & đóng gói (Picking & Packing) → cửa xuất hàng (Outbound). Cấm tuyệt đối việc đi ngược chiều gây xung đột giao thông xe nâng và thất lạc hàng hóa.

## Quy định 2 – Kiểm soát nhiệt độ bảo quản 5 phân khu

Hàng hóa FMCG bắt buộc phải được lưu trữ và vận chuyển đúng dải nhiệt độ tiêu chuẩn: Kho mát (2°C – 8°C) cho sữa thanh trùng, sữa chua, thực phẩm chế biến; Kho đông (≤ -18°C) cho thịt, thủy hải sản, kem đông lạnh; Kho thường (18°C – 28°C) cho bánh kẹo, sữa tiệt trùng; Kho khô (15°C – 35°C) cho mì gói, gia vị, đồ uống đóng chai; Khu Hóa mỹ phẩm (15°C – 35°C) tách biệt hoàn toàn khỏi khu thực phẩm để tránh nhiễm mùi hóa chất.

## Quy định 3 – Kỷ luật luân chuyển hàng hóa FEFO, FIFO và LIFO

Các lô hàng có hạn sử dụng gần nhất bắt buộc phải được ưu tiên xuất kho trước (FEFO – First-Expired, First-Out); đối với các lô có cùng hạn sử dụng hoặc hàng hóa không áp dụng hạn dùng ngắn, áp dụng nguyên tắc nhập trước xuất trước (FIFO – First-In, First-Out); riêng hoạt động chất xếp hàng lên phương tiện vận tải áp dụng nguyên tắc vào sau ra trước (LIFO – Last-In, First-Out) theo thứ tự điểm giao. Hệ thống tự động khóa toàn bộ các lô đã hết hạn sử dụng (số ngày còn lại ≤ 0) và cấm tuyệt đối việc xuất bán dưới mọi hình thức.

## Quy định 4 – Chặn tồn kho âm và Ranh giới quyền hạn của AI

Lớp xử lý nghiệp vụ (Backend Flask) là cổng duy nhất được phép ghi nhận biến động tồn kho và từ chối mọi lệnh xuất vượt quá lượng tồn khả dụng thực tế. Trợ lý AI chỉ thực hiện quyền đọc dữ liệu, phân tích và đưa ra khuyến nghị; AI không được tự ý tạo giao dịch, điều chỉnh số liệu tồn kho hay hủy lô hàng khi chưa có xác nhận của nhân viên/quản lý có thẩm quyền.

## Quy định 5 – Phân quyền truy cập (RBAC) và Bảo mật dữ liệu

Nhân viên vận hành chỉ được truy cập màn hình nghiệp vụ và dữ liệu thuộc phân khu được phân công. Không chia sẻ tài khoản đăng nhập; mọi thao tác xác nhận đều được lưu vết kiểm toán (Audit Trail) gắn với mã định danh nhân viên.
