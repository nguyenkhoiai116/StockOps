-- Kvis A3: thêm loại đề xuất 'pr' = Phiếu yêu cầu đặt hàng (Kho không tự tạo PO, chỉ lập yêu cầu chuyển Bộ phận Mua hàng).
-- SQLite không sửa được CHECK -> dựng lại bảng agent_actions, giữ nguyên dữ liệu cũ.
CREATE TABLE agent_actions_new (
  id INTEGER PRIMARY KEY,
  ts TEXT NOT NULL,
  user_id INTEGER REFERENCES users(id),
  chat_id INTEGER REFERENCES chat_logs(id),
  kind TEXT NOT NULL CHECK (kind IN ('po', 'adjust', 'pr')),
  payload TEXT NOT NULL,                     -- JSON: pr {product_id, sku, qty}; adjust {batch_id, batch_no, delta, qty}
  summary TEXT NOT NULL,                     -- câu tiếng Việt hiện trên thẻ
  reason TEXT,                               -- lý do Kvis đưa ra
  status TEXT NOT NULL DEFAULT 'proposed' CHECK (status IN ('proposed', 'confirmed', 'rejected')),
  decided_by INTEGER REFERENCES users(id),
  decided_at TEXT,
  result TEXT);                              -- vd "YC-0012", hoặc lý do lần xác nhận cuối bị từ chối
INSERT INTO agent_actions_new SELECT * FROM agent_actions;
DROP TABLE agent_actions;
ALTER TABLE agent_actions_new RENAME TO agent_actions;
CREATE INDEX IF NOT EXISTS ix_agent_actions ON agent_actions(user_id, status);
