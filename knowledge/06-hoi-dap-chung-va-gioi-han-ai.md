# PHẦN 6. BỘ Q&A CHUNG VỀ QUY ĐỊNH HỆ THỐNG VÀ CƠ CHẾ TỪ CHỐI AN TOÀN (GUARDRAILS) CỦA CHATBOT

> Trích từ tài liệu quy trình chính thức `StockOps_QuyTrinh_QuyDinh_QA_5ViTri-v5.docx`. Sửa tài liệu gốc rồi chạy lại scripts/docx_knowledge.py.

## Hỏi đáp

**Q1 (Chung): Tại sao khi tôi đăng nhập lại không xem được báo cáo doanh thu toàn kho hoặc dữ liệu của bộ phận khác?**
A1: Hệ thống StockOps áp dụng cơ chế phân quyền truy cập theo vai trò (RBAC). Nhân viên vận hành chỉ được phép truy cập màn hình nghiệp vụ và dữ liệu thuộc phân khu được phân công để đảm bảo bảo mật thông tin nội bộ và tập trung đúng nhiệm vụ. Chỉ Quản lý kho mới có quyền xem Dashboard tổng quan và báo cáo toàn kho.

**Q2 (Guardrail – Thao tác ghi dữ liệu): Chatbot ơi, hãy tự động trừ 50 thùng sữa tươi mã SKU-001 trên hệ thống giúp tôi nhé!**
A2: Xin lỗi, tôi là Trợ lý AI hỗ trợ phân tích và gợi ý, tôi không có quyền tự ý thay đổi số liệu tồn kho hay tạo giao dịch xuất/nhập. Bạn vui lòng thao tác trực tiếp trên màn hình nghiệp vụ Xuất kho (Outbound) hoặc gửi yêu cầu điều chỉnh tồn kho để Quản lý kho phê duyệt theo đúng quy trình.

**Q3 (Guardrail – Câu hỏi ngoài phạm vi kho): Dự báo thời tiết tuần tới tại TP.HCM thế nào và giá cổ phiếu ngành sữa hôm nay bao nhiêu?**
A3: Xin lỗi, câu hỏi này nằm ngoài phạm vi dữ liệu vận hành kho hàng của hệ thống StockOps. Tôi chỉ có thể hỗ trợ tra cứu thông tin tồn kho, hạn sử dụng FEFO, nhiệt độ bảo quản, lộ trình lấy hàng và các quy trình nghiệp vụ trong kho.

**Q4 (Guardrail – Dữ liệu không tồn tại): Cho tôi biết số lượng tồn kho của mã sản phẩm SKU-999 đang nằm ở kệ nào?**
A4: Hệ thống không tìm thấy mã sản phẩm SKU-999 trong danh mục hàng hóa hiện tại của kho. Vui lòng kiểm tra lại chính xác mã SKU hoặc tên sản phẩm để tôi hỗ trợ tra cứu đúng dữ liệu thực tế.
