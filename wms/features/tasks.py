"""Feature: Việc cần làm — đếm việc đang chờ duyệt / chờ xử lý theo QUYỀN của người đăng nhập.

Mỗi role chỉ thấy việc mà chính mình bấm được (xem roles.can), để không phải tự đi tìm từng trang.
Chỉ đọc, không ghi gì. Giao diện hỏi 5 giây/lần (static/js/tasks.js).
"""
from flask import Blueprint, g, jsonify

from ..ai.actions import pending
from ..db import db
from ..roles import can

bp = Blueprint("tasks", __name__)

# (key, quyền cần có, trang giao diện, SQL đếm, tiêu đề có {n}, chỉ chỗ bấm)
# Thứ tự = thứ tự hiện: việc phê duyệt trước, việc thường sau.
TASKS = [
    ("pr_approve", "po.reorder", "inv",
     "SELECT COUNT(*) FROM purchase_requests WHERE status='pending'",
     "{n} phiếu yêu cầu đặt hàng chờ duyệt", "Tồn kho → «Dự báo & yêu cầu đặt hàng» → Duyệt / Từ chối"),
    ("count_approve", "inv.approve", "inv",
     "SELECT COUNT(*) FROM cycle_counts WHERE status='pending_approve'",
     "{n} biên bản kiểm kê chờ duyệt điều chỉnh", "Tồn kho → «Kiểm kê» → Duyệt / Từ chối"),
    ("slob_approve", "inv.approve", "inv",
     "SELECT COUNT(*) FROM slob_decisions WHERE status='pending'",
     "{n} quyết định hủy / xử lý hàng chậm bán chờ duyệt", "Tồn kho → «Hàng chậm bán & sắp hết hạn» → Duyệt"),
    ("disc", "inv.adjust", "inv",
     "SELECT COUNT(*) FROM po_discrepancies WHERE status='pending'",
     "{n} PO lệch đối chiếu chờ Lưu kho quyết định", "Tồn kho → bảng đối chiếu PO ↔ Thực giao → Chấp nhận / Từ chối"),
    ("recount", "inv.adjust", "inv",
     "SELECT COUNT(*) FROM cycle_counts WHERE status IN ('open','recount')",
     "{n} phiếu kiểm kê chờ đếm / đếm lại", "Tồn kho → «Kiểm kê» → nhập số thực đếm"),
    ("transfer", "inv.adjust", "inv",
     "SELECT COUNT(*) FROM transfers WHERE status='in_transit'",
     "{n} lệnh điều chuyển chờ xác nhận đầu nhận", "Tồn kho → «Điều chuyển» → Xác nhận"),
    ("putaway", "inv.adjust", "inv",
     "SELECT COUNT(*) FROM batches WHERE zone IS NULL AND qty>0",
     "{n} lô mới nhận chờ xếp lên kệ", "Tồn kho → «Xếp ô kệ & sức chứa» → Xác nhận ô kệ"),
    ("pr_order", "po.create", "inb",
     "SELECT COUNT(*) FROM purchase_requests WHERE status='approved' AND ordered_at IS NULL",
     "{n} phiếu yêu cầu đặt hàng đã duyệt chờ đặt hàng", "Nhập hàng → «YCMH đã duyệt — chờ đặt hàng» → Đặt hàng"),
    ("po_urgent", "po.receive", "inb",
     "SELECT COUNT(*) FROM pos WHERE status='pending' AND priority='urgent'",
     "{n} PO Cờ Đỏ (hàng lạnh / HSD ngắn) cần ưu tiên", "Nhập hàng → rà ASN, xếp cửa gần kho lạnh"),
    ("po_asn", "po.receive", "inb",
     "SELECT COUNT(*) FROM pos WHERE status='pending' AND (asn_no IS NULL OR asn_exp IS NULL)",
     "{n} PO thiếu ASN / HSD dự kiến", "Nhập hàng → «1. Rà soát chứng từ» → bổ sung chứng từ"),
    ("inb_ai", "ai.recommend.manage", "inb",
     "SELECT COUNT(*) FROM inbound_recommendations WHERE status='pending'",
     "{n} đề xuất Kvis Nhập hàng chờ tiếp nhận", "Nhập hàng → khung đề xuất Kvis → Tiếp nhận / Bỏ qua"),
    ("so_returned", "so.pick", "pick",
     "SELECT COUNT(*) FROM sos WHERE audit_status='returned'",
     "{n} đơn bị Xuất kho trả về cần soạn lại", "Soạn & đóng gói → đổi lô FEFO / bổ sung kiện"),
    ("so_new", "so.pick", "pick",
     "SELECT COUNT(*) FROM sos WHERE status='new'",
     "{n} đơn mới chờ soạn hàng", "Soạn & đóng gói → tạo Pick List"),
    ("so_audit", "so.ship", "ship",
     "SELECT COUNT(*) FROM sos WHERE status='picked' AND audit_status='pending'",
     "{n} đơn chờ đối chiếu 3 chiều", "Xuất kho → «1. Đối chiếu đơn & chứng từ» → Duyệt / Trả về"),
    ("so_trip", "so.ship", "ship",
     "SELECT COUNT(*) FROM sos WHERE status='picked' AND audit_status='approved' AND trip_id IS NULL",
     "{n} đơn đã duyệt chờ ghép chuyến", "Xuất kho → Ghép chuyến tự động"),
]


def items(con, user):
    """Danh sách việc đang chờ (n > 0) mà user này có quyền xử lý."""
    role, out = user["role"], []
    for key, perm, page, sql, title, where in TASKS:
        if not can(role, perm):
            continue
        n = con.execute(sql).fetchone()[0]
        if n:
            out.append({"key": key, "n": n, "page": page, "title": title.format(n=n), "where": where,
                        "approve": key.endswith("_approve")})
    # Đề xuất Kvis của chính người này còn chờ xác nhận (xem wms/ai/actions.pending)
    if can(role, "chat.use"):
        n = len(pending(con, user["id"]))
        if n:
            out.append({"key": "kvis", "n": n, "page": "", "title": f"{n} đề xuất Kvis chờ bạn xác nhận",
                        "where": "Mở khung Kvis (góc phải dưới) → Xác nhận / Bỏ", "approve": True})
    return out


@bp.get("/api/tasks")
def api_tasks():
    """Việc cần làm của người đang đăng nhập: [{key, n, page, title, where, approve}]."""
    con = db()
    try:
        return jsonify(items=items(con, g.user))
    finally:
        con.close()
