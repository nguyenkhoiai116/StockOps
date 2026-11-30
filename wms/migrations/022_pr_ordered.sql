-- Phiếu YCMH đã duyệt -> Nhập hàng bấm "Đặt hàng" để lập PO chờ nhận.
-- Đánh dấu phiếu đã đặt bằng cột mới (status vẫn 'approved', không phải dựng lại bảng vì CHECK).
ALTER TABLE purchase_requests ADD COLUMN ordered_at TEXT;
ALTER TABLE purchase_requests ADD COLUMN ordered_name TEXT;
ALTER TABLE purchase_requests ADD COLUMN po_nos TEXT;            -- vd "PO-012, PO-013"
