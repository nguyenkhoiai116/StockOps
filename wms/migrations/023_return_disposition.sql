-- Trạng thái xử lý hàng khách trả: nhập lại kho hoặc hủy hàng.
ALTER TABLE return_vouchers ADD COLUMN disposition TEXT NOT NULL DEFAULT 'receive'
  CHECK (disposition IN ('receive', 'dispose'));
