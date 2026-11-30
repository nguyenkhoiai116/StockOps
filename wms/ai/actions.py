"""Thẻ đề xuất của Kvis (agent_actions, phần A3): liệt kê, xác nhận, từ chối.

LLM chỉ tạo đề xuất (tools.propose_*). Nghiệp vụ thật chỉ chạy khi NGƯỜI có quyền bấm Xác nhận:
- Kiểm: đúng chủ đề xuất, còn 'proposed', chưa quá 24 giờ, có quyền theo loại (pr/adjust cần inv.adjust).
- Trong CÙNG 1 transaction có lock(con): kiểm lại status rồi gọi core.create_purchase_request / core.do_adjust,
  đổi sang 'confirmed'. Bấm đúp chỉ chạy 1 lần nhờ lock + kiểm lại status.
- Nghiệp vụ báo lỗi -> transaction quay lui, đề xuất vẫn 'proposed'; lý do ghi vào `result` ở transaction thứ hai.
"""
import json
from datetime import timedelta

from .. import core
from ..db import lock, now, rows
from ..roles import can

TTL = timedelta(hours=24)
NEED = {"pr": "inv.adjust", "adjust": "inv.adjust", "po": "po.create"}


def since():
    return (now() - TTL).isoformat(timespec="seconds")


def pending(con, uid):
    """10 đề xuất đang chờ, còn hạn, của chính người hỏi."""
    return rows(con, """SELECT id, ts, kind, summary, reason, status, result FROM agent_actions
                        WHERE user_id=? AND status='proposed' AND ts>=? ORDER BY id DESC LIMIT 10""", (uid, since()))


def get(con, aid, user):
    a = con.execute("SELECT * FROM agent_actions WHERE id=?", (aid,)).fetchone()
    if not a or a["user_id"] != user["id"]:
        raise LookupError("Không tìm thấy đề xuất của bạn")
    return a


def apply(con, a):
    """Chạy nghiệp vụ của 1 đề xuất (nơi gọi giữ transaction + lock). Trả chuỗi kết quả."""
    p = json.loads(a["payload"])
    note = f"Theo đề xuất Kvis #{a['id']}: {a['reason'] or ''}".strip()
    if a["kind"] == "pr":
        r = core.create_purchase_request(con, [{"product_id": p["product_id"], "qty": p["qty"]}], reason=note)
        return f"Đã lập {r['req_no']} ({'đã duyệt' if r['status'] == 'approved' else 'chờ Quản lý kho duyệt'})"
    if a["kind"] == "adjust":
        b = con.execute("SELECT qty FROM batches WHERE id=?", (p["batch_id"],)).fetchone()
        if not b or b["qty"] != p["qty"]:
            raise ValueError("Lô đã thay đổi từ lúc đề xuất, hãy hỏi lại Kvis")
        core.do_adjust(con, p["batch_id"], p["delta"], note)
        return f"Đã điều chỉnh lô {p['batch_no']}: {p['delta']:+d} thùng"
    raise ValueError("Loại đề xuất này không còn được hỗ trợ")


def confirm(con, aid, user):
    """Trả (ok, kết quả). Lỗi quyền / không thấy -> PermissionError / LookupError."""
    a = get(con, aid, user)
    if not can(user["role"], NEED.get(a["kind"], "admin.only")):
        raise PermissionError("Bạn không có quyền thực hiện loại đề xuất này")
    try:
        with con:
            lock(con)
            a = con.execute("SELECT * FROM agent_actions WHERE id=?", (aid,)).fetchone()   # đọc lại sau khi giữ khóa
            if a["status"] != "proposed":
                raise ValueError(f"Đề xuất đã {'được xác nhận' if a['status'] == 'confirmed' else 'bị từ chối'} rồi")
            if a["ts"] < since():
                raise ValueError("Đề xuất đã quá 24 giờ, hãy hỏi lại Kvis")
            res = apply(con, a)
            con.execute("UPDATE agent_actions SET status='confirmed', decided_by=?, decided_at=?, result=? WHERE id=?",
                        (user["id"], now().isoformat(timespec="seconds"), res, aid))
        return True, res
    except ValueError as e:
        with con:   # transaction chính đã quay lui -> ghi lý do ở transaction riêng (vẫn 'proposed')
            lock(con)
            con.execute("UPDATE agent_actions SET result=? WHERE id=? AND status='proposed'", (str(e), aid))
        return False, str(e)


def reject(con, aid, user):
    get(con, aid, user)
    with con:
        lock(con)
        n = con.execute("""UPDATE agent_actions SET status='rejected', decided_by=?, decided_at=?, result='Người dùng từ chối'
                           WHERE id=? AND status='proposed'""", (user["id"], now().isoformat(timespec="seconds"), aid)).rowcount
    if not n:
        raise ValueError("Đề xuất không còn ở trạng thái chờ")
