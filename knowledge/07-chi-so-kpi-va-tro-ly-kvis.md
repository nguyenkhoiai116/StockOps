# Định nghĩa chỉ số KPI và cách dùng trợ lý Kvis

> Tài liệu soạn từ công thức trong mã nguồn StockOps (`wms/core.py` hàm `get_kpis`, `wms/ai/`). Sửa công thức trong code thì sửa cả tài liệu này.

## Giá trị tồn kho và tỉ lệ lấp đầy

- Giá trị tồn = tổng (số thùng của từng lô × đơn giá sản phẩm), tính bằng đồng (VND), gồm cả lô đã hết hạn.
- Tổng thùng = tổng số thùng của mọi lô đang có trong kho.
- Sức chứa = tổng sức chứa (thùng) của các khu kho.
- Tỉ lệ lấp đầy (%) = tổng thùng / sức chứa × 100. Khu vượt 85% được coi là có nguy cơ quá tải.

## Tỉ lệ cận date và giá trị hàng hết hạn

- Tỉ lệ cận date (%) = số thùng của các lô có hạn dùng từ hôm nay tới hết ngưỡng cận date / tổng thùng × 100.
- Giá trị hàng hết hạn = tổng (số thùng × đơn giá) của các lô có hạn dùng trước hôm nay. Lô hết hạn bị loại khỏi tồn khả dụng và không được xuất (FEFO).

## OTIF và tỉ lệ đáp ứng đơn

- OTIF (%) = số đơn bán giao đúng hạn / số đơn đã giao × 100. Đơn chưa giao không tính.
- Tỉ lệ đáp ứng đơn (%) = số đơn đã soạn trở đi (không còn ở trạng thái mới, không bị hủy) / số đơn không bị hủy × 100.
- PO chờ nhận = số đơn mua đang ở trạng thái chờ nhận. Đơn bán chưa giao xong = số đơn chưa giao và chưa hủy.

## Tồn khả dụng, tồn an toàn và gợi ý đặt hàng

- Tồn khả dụng của 1 SKU = tổng thùng các lô còn hạn, chất lượng đạt, trừ phần đã giữ cho đơn.
- Trạng thái: ok khi khả dụng ≥ tồn an toàn; low khi dưới tồn an toàn; crit khi hết hàng hoặc dưới nửa tồn an toàn.
- Gợi ý đặt hàng chỉ tính SKU dưới tồn an toàn và đã trừ hàng đang về (PO chờ nhận cộng lô đã nhận nhưng chưa xếp kệ).
- Kho không tự phát hành PO cho nhà cung cấp: Bộ phận Lưu kho lập Phiếu yêu cầu đặt hàng, Quản lý kho duyệt rồi chuyển Bộ phận Mua hàng.

## Trợ lý Kvis tra được gì

- Kvis tự tra số liệu sống bằng các công cụ chỉ đọc: KPI, cảnh báo, tồn theo SKU, tồn theo lô, khu kho, đơn bán, đơn mua, gợi ý đặt hàng, PO cần xử lý ở khâu nhập hàng, xu hướng OTIF, hiệu suất soạn hàng, nhà cung cấp giao trễ và dự báo nhu cầu.
- Kvis chỉ trả lời dữ liệu mà vai trò của người hỏi được xem. Câu hỏi ngoài quyền sẽ được trả lời là không có quyền xem.
- Câu hỏi về quy trình, quy định được trả lời từ tài liệu trong thư viện tri thức và có ghi nguồn tài liệu.
- Kvis biết bạn đang mở trang nào (và PO nào ở trang Nhập hàng) để trả lời đúng ngữ cảnh.

## Đề xuất hành động của Kvis

- Kvis không bao giờ tự ghi dữ liệu. Khi bạn nhờ, Kvis chỉ tạo thẻ đề xuất trong khung chat: lập phiếu yêu cầu đặt hàng hoặc điều chỉnh tồn 1 lô.
- Thẻ đề xuất chỉ thành nghiệp vụ thật khi người có quyền bấm Xác nhận. Hệ thống kiểm lại đầy đủ luật (tồn không âm, không thấp hơn phần đã giữ, sức chứa) lúc xác nhận.
- Đề xuất quá 24 giờ thì hết hiệu lực. Lô đã thay đổi số lượng từ lúc đề xuất thì không xác nhận được, hãy hỏi lại Kvis.
- Mọi đề xuất và quyết định đều được lưu lại để kiểm toán.

## Dự báo nhu cầu bằng máy học

- Mô hình máy học (HistGradientBoosting) học từ lịch sử xuất kho theo ngày của từng SKU, cùng các đặc trưng ngày trong tuần, trễ 1, 7, 14 ngày và trung bình trượt.
- Mô hình chỉ được dùng khi thắng mô hình so sánh "lặp lại tuần trước" (seasonal-naive) trên 28 ngày gần nhất. Không thắng thì hệ thống dùng dự báo thống kê ở trang Lưu kho.
