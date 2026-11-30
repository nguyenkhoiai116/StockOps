"""Tool CHỈ ĐỌC cho Kvis: LLM chọn tool + tham số, backend tự chạy truy vấn có sẵn (LLM không viết SQL).

Mỗi tool gồm: quyền cần có (trong wms/roles.py), nhãn tiếng Việt (hiện ở dòng "Đã tra"), mô tả cho LLM,
schema tham số (kiểu JSON Schema, dùng luôn để kiểm tham số) và hàm chạy.
- specs(role): chỉ đưa cho LLM các tool role đó được dùng -> LLM không biết tới tool bị cấm.
- call(...): kiểm lại quyền lần nữa (LLM có thể bịa tên tool), kiểm tham số, chạy, cắt kết quả cho gọn.
  Lỗi trả về {"error": "..."} để LLM đọc rồi tự sửa, không bao giờ làm sập vòng lặp agent.
"""
import json
import sqlite3
import unicodedata
from datetime import date, timedelta

from ..core import get_alerts, get_kpis, reorder, stock_by_sku, stock_status, zone_status
from ..db import day, rows, today
from ..roles import PERMS, can

MAX_ROWS = 50      # mỗi kết quả tối đa 50 dòng
MAX_CHARS = 4000   # và tối đa khoảng 4.000 ký tự JSON -> đỡ tốn token, mỗi bước agent gửi lại toàn bộ


def plain(s):
    """Chữ không dấu, chữ thường: "Sữa chua Đà Lạt" -> "sua chua da lat" (để tìm kiểu gõ không dấu)."""
    s = unicodedata.normalize("NFD", str(s or "").replace("đ", "d").replace("Đ", "D"))
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn").lower()


# ---------- Kiểu tham số (JSON Schema rút gọn) ----------
def S(desc, n=64):
    return {"type": "string", "description": desc, "maxLength": n}


def E(desc, *vals):
    return {"type": "string", "description": desc, "enum": list(vals)}


def I(desc, lo, hi):
    return {"type": "integer", "description": desc, "minimum": lo, "maximum": hi}


def clean(params, a):
    """Kiểm tham số LLM gửi theo schema; trả dict đã chuẩn hóa. Khóa lạ bỏ qua, None/"" coi như không có."""
    out = {}
    for k, p in params.items():
        v = a.get(k)
        if v is None or v == "":
            continue
        if p["type"] == "integer":
            ok = isinstance(v, int) and not isinstance(v, bool)
            if isinstance(v, float) and v.is_integer():
                v, ok = int(v), True
            if isinstance(v, str) and v.strip().lstrip("-").isdigit():
                v, ok = int(v.strip()), True
            if not ok or not p["minimum"] <= v <= p["maximum"]:
                raise ValueError(f"Tham số {k} phải là số nguyên từ {p['minimum']} đến {p['maximum']}")
        else:
            if not isinstance(v, str):
                raise ValueError(f"Tham số {k} phải là chữ")
            v = v.strip()
            if "enum" in p:
                v = v.lower()
                if v not in p["enum"]:
                    raise ValueError(f"Tham số {k} chỉ nhận: {', '.join(p['enum'])}")
            elif len(v) > p["maxLength"]:
                raise ValueError(f"Tham số {k} dài quá {p['maxLength']} ký tự")
        out[k] = v
    return out


def listing(rs):
    """Kết quả dạng danh sách; count = tổng số dòng tìm thấy (trước khi cắt)."""
    return {"rows": rs, "count": len(rs)}


def fit(r):
    """Cắt danh sách còn MAX_ROWS dòng và JSON còn khoảng MAX_CHARS ký tự, đánh dấu truncated."""
    if "rows" not in r:
        return r
    if len(r["rows"]) > MAX_ROWS:
        r["rows"], r["truncated"] = r["rows"][:MAX_ROWS], True
    while r["rows"] and len(json.dumps(r, ensure_ascii=False)) > MAX_CHARS:
        r["truncated"] = True
        r["rows"].pop()
    return r


# ---------- Các tool ----------
def t_kpis(con):
    return get_kpis(con)


def t_alerts(con, kind=None):
    return listing([{k: a[k] for k in ("kind", "level", "msg")} for a in get_alerts(con) if not kind or a["kind"] == kind])


def t_stock(con, sku=None, q=None):
    out = []
    for p in stock_by_sku(con):
        if sku and p["sku"].upper() != sku.upper():
            continue
        if q and plain(q) not in plain(p["name"]) and plain(q) not in plain(p["sku"]):
            continue
        out.append({"sku": p["sku"], "name": p["name"], "av": p["av"], "safety": p["safety"],
                    "status": stock_status(p["av"], p["safety"])})
    return listing(out)


def t_lots(con, sku=None, zone=None, near_days=None):
    sql, args = """SELECT b.batch_no, p.sku, p.name, b.exp, b.qty, b.reserved, b.zone, b.bin
                   FROM batches b JOIN products p ON p.id=b.product_id WHERE b.qty>0""", []
    if sku:
        sql, args = sql + " AND UPPER(p.sku)=?", [*args, sku.upper()]
    if zone:
        sql, args = sql + " AND UPPER(b.zone)=?", [*args, zone.upper()]
    if near_days is not None:
        sql, args = sql + " AND b.exp<=?", [*args, day(near_days)]   # gồm cả lô đã hết hạn
    out = []
    for b in rows(con, sql + " ORDER BY b.exp, b.id", args):
        left = (date.fromisoformat(b["exp"]) - today()).days
        out.append({"batch_no": b["batch_no"], "sku": b["sku"], "name": b["name"], "exp": b["exp"],
                    "days_left": left, "expired": left < 0, "qty": b["qty"], "reserved": b["reserved"],
                    "av": b["qty"] - b["reserved"] if b["zone"] and b["bin"] else 0,
                    "zone": b["zone"] or "STAGING",
                    "bin": f"{b['zone']}-{b['bin']:02d}" if b["zone"] and b["bin"] else "Chờ xếp kệ"})
    return listing(out)


def t_zones(con, zone=None):
    keep = ("code", "name", "storage", "cap", "used", "pct", "bins", "temp", "tmin", "tmax")
    return listing([{k: z[k] for k in keep} for z in zone_status(con) if not zone or z["code"].upper() == zone.upper()])


def t_orders(con, status=None, sku=None, customer=None):
    sql, args = """SELECT s.so_no, s.customer, p.sku, p.name, s.qty, s.due, s.status, s.plate, s.on_time
                   FROM sos s JOIN products p ON p.id=s.product_id WHERE 1=1""", []
    if status:
        sql, args = sql + " AND s.status=?", [*args, status]
    if sku:
        sql, args = sql + " AND UPPER(p.sku)=?", [*args, sku.upper()]
    rs = rows(con, sql + " ORDER BY s.due, s.id", args)   # sắp tới hạn giao nằm đầu: danh sách dài bị cắt vẫn giữ đơn gấp
    return listing([r for r in rs if not customer or plain(customer) in plain(r["customer"])])


def t_pos(con, status=None, sku=None):
    sql, args = """SELECT o.po_no, p.sku, p.name, o.qty, o.eta, o.status, o.recv, o.dmg
                   FROM pos o JOIN products p ON p.id=o.product_id WHERE 1=1""", []
    if status:
        sql, args = sql + " AND o.status=?", [*args, status]
    if sku:
        sql, args = sql + " AND UPPER(p.sku)=?", [*args, sku.upper()]
    return listing(rows(con, sql + " ORDER BY o.eta, o.id", args))   # sắp về nằm đầu


def t_reorder(con):
    return listing(reorder(con))


# ---------- A2: tài liệu quy trình (RAG) ----------
def t_docs(con, query):
    from . import rag
    hits = rag.search(con, query, k=4)
    return listing([{"doc": h["doc"], "heading": h["heading"], "text": h["text"][:900]} for h in hits])


# ---------- Gộp Kvis Nhập hàng: PO cần xử lý + chi tiết 1 PO ----------
PO_SQL = """SELECT o.*, p.sku, p.name, p.supplier, p.unit, p.storage, p.shelf
            FROM pos o JOIN products p ON p.id=o.product_id"""


def t_inbound(con):
    from ..inbound_intelligence import analyze_pos
    r = analyze_pos(rows(con, PO_SQL + " ORDER BY o.id DESC LIMIT 500"))
    keep = ("entity_id", "field", "severity", "title", "message", "result", "expected", "actual")
    out = [{k: f.get(k) for k in keep if k in f} for f in r.get("findings", [])]
    return {"stats": r.get("stats", {}), **listing(out)}


def t_po(con, po_no):
    from ..inbound_intelligence import analyze_pos
    po = con.execute(PO_SQL + " WHERE UPPER(o.po_no)=?", (po_no.upper(),)).fetchone()
    if po is None:
        raise ValueError(f"Không tìm thấy PO {po_no}")
    d = dict(po)
    keep = ("po_no", "sku", "name", "supplier", "qty", "recv", "dmg", "eta", "status", "plan_status", "asn_no",
            "asn_exp", "asn_batch", "asn_uom", "dock", "slot_time", "priority", "need_qc", "reject_reason")
    return {"po": {k: d.get(k) for k in keep}, "findings": analyze_pos([d]).get("findings", [])}


# ---------- Tool phân tích cho quản lý ----------
def t_otif(con, weeks=8):
    """OTIF theo tuần hạn giao (chỉ đơn đã giao), cũ trước mới sau."""
    rs = rows(con, """SELECT strftime('%Y-W%W', due) AS wk, COUNT(*) AS n, SUM(on_time=1) AS ok
                      FROM sos WHERE status='delivered' AND due IS NOT NULL GROUP BY wk ORDER BY wk DESC LIMIT ?""", (weeks,))
    out = [{"week": r["wk"], "delivered": r["n"], "on_time": r["ok"] or 0,
            "otif_pct": round((r["ok"] or 0) / r["n"] * 100, 1) if r["n"] else 0} for r in reversed(rs)]
    late = rows(con, """SELECT s.so_no, s.customer, p.sku, s.due, s.status FROM sos s JOIN products p ON p.id=s.product_id
                        WHERE s.status NOT IN ('delivered','cancelled') AND s.due<? ORDER BY s.due LIMIT 10""", (day(),))
    return {**listing(out), "overdue_open": late}


def t_picking(con, days=30):
    """Hiệu suất soạn hàng theo người: số phiếu, phiếu xong, phút trung bình/phiếu, số sự cố."""
    since = day(-days)
    rs = rows(con, """SELECT l.assignee, COUNT(*) AS lists, SUM(l.status='completed') AS done,
                             AVG(CASE WHEN l.completed_at IS NOT NULL
                                 THEN (julianday(l.completed_at)-julianday(l.created_at))*1440 END) AS avg_min,
                             (SELECT COUNT(*) FROM picking_issues i JOIN pick_lists x ON x.id=i.pick_list_id
                              WHERE x.assignee=l.assignee AND substr(i.created_at,1,10)>=?) AS issues
                      FROM pick_lists l WHERE substr(l.created_at,1,10)>=? GROUP BY l.assignee ORDER BY lists DESC""",
              (since, since))
    for r in rs:
        r["avg_min"] = round(r["avg_min"], 1) if r["avg_min"] is not None else None
    # Toàn kho theo đơn: số đơn đã đóng gói, phút trung bình từ lúc bắt đầu soạn tới lúc đóng gói xong, số sự cố
    o = con.execute("""SELECT COUNT(*) AS packed,
                              AVG((julianday(packed_at)-julianday(pick_started_at))*1440) AS avg_min
                       FROM sos WHERE packed_at IS NOT NULL AND pick_started_at IS NOT NULL
                       AND substr(packed_at,1,10)>=?""", (since,)).fetchone()
    iss = con.execute("SELECT COUNT(*) FROM picking_issues WHERE substr(created_at,1,10)>=?", (since,)).fetchone()[0]
    total = {"orders_packed": o["packed"], "avg_pick_to_pack_min": round(o["avg_min"], 1) if o["avg_min"] else None,
             "issues": iss}
    note = None if rs else "Chưa có phiếu soạn hàng (pick list) nào trong khoảng này nên chưa tính được theo từng nhân viên."
    return {"since": since, "total": total, **listing(rs), **({"note": note} if note else {})}


def t_suppliers(con):
    """Theo nhà cung cấp: số PO, PO quá ETA chưa nhận, số lần từ chối tại Dock, tỉ lệ hỏng khi nhận."""
    rs = rows(con, """SELECT COALESCE(p.supplier,'(chưa ghi)') AS supplier, COUNT(*) AS pos,
                             SUM(o.status='pending' AND o.eta<?) AS overdue,
                             SUM(o.recv) AS recv, SUM(o.dmg) AS dmg
                      FROM pos o JOIN products p ON p.id=o.product_id GROUP BY supplier""", (day(),))
    rej = {r["supplier"]: r["n"] for r in rows(con, """SELECT COALESCE(supplier,'(chưa ghi)') AS supplier, COUNT(*) AS n
                                                        FROM dock_rejections GROUP BY 1""")}
    for r in rs:
        tot = (r["recv"] or 0) + (r["dmg"] or 0)
        r["dmg_pct"] = round((r["dmg"] or 0) / tot * 100, 1) if tot else 0
        r["rejections"] = rej.get(r["supplier"], 0)
        r["overdue"] = r["overdue"] or 0
    rs.sort(key=lambda r: (-(r["overdue"] + r["rejections"]), -r["dmg_pct"]))
    return listing(rs)


# ---------- Dự báo nhu cầu (ML nếu đã có model thắng baseline, không thì thống kê) ----------
def t_forecast(con, sku=None, days=14):
    from . import forecast
    return listing(forecast.predict(con, sku=sku, days=days))


# ---------- A3: đề xuất (chỉ ghi agent_actions) ----------
def _pid(con, sku):
    p = con.execute("SELECT id, sku, name FROM products WHERE UPPER(sku)=?", (sku.upper(),)).fetchone()
    if not p:
        raise ValueError(f"Không có SKU {sku}")
    return p


def t_propose_pr(con, sku, qty, reason, ctx=None):
    p = _pid(con, sku)
    if not 1 <= qty <= 10000:
        raise ValueError("Số thùng phải từ 1 đến 10000")
    pay = {"product_id": p["id"], "sku": p["sku"], "qty": qty}
    summary = f"Lập phiếu yêu cầu đặt hàng {p['sku']} {p['name']}: {qty} thùng"
    return propose(con, ctx, "pr", pay, summary, reason)


def t_propose_adjust(con, batch_no, delta, reason, ctx=None):
    bs = rows(con, """SELECT b.id, b.batch_no, b.qty, b.reserved, p.sku FROM batches b JOIN products p ON p.id=b.product_id
                      WHERE UPPER(b.batch_no)=?""", (batch_no.upper(),))
    if not bs:
        raise ValueError(f"Không có lô {batch_no}")
    if len(bs) > 1:
        raise ValueError(f"Có {len(bs)} lô cùng số {batch_no}, hãy hỏi kèm mã SKU")
    b = bs[0]
    if delta == 0:
        raise ValueError("Số điều chỉnh phải khác 0")
    if b["qty"] + delta < b["reserved"]:
        raise ValueError(f"Lô đang giữ {b['reserved']} thùng cho đơn, không giảm xuống {b['qty'] + delta} được")
    pay = {"batch_id": b["id"], "batch_no": b["batch_no"], "delta": delta, "qty": b["qty"]}
    summary = f"Điều chỉnh lô {b['batch_no']} ({b['sku']}): {delta:+d} thùng, từ {b['qty']} còn {b['qty'] + delta}"
    return propose(con, ctx, "adjust", pay, summary, reason)


MAX_PROPOSALS = 3   # tối đa 3 đề xuất mỗi câu hỏi


def propose(con, ctx, kind, pay, summary, reason):
    """Ghi 1 dòng agent_actions (transaction ngắn có lock). Trùng đề xuất đang chờ -> trả lại cái cũ."""
    from ..db import lock, now
    ctx = ctx if ctx is not None else {}
    if not ctx.get("user_id"):
        raise ValueError("Thiếu người hỏi")
    if ctx.get("n", 0) >= MAX_PROPOSALS:
        raise ValueError(f"Mỗi câu hỏi tối đa {MAX_PROPOSALS} đề xuất")
    js = json.dumps(pay, ensure_ascii=False, sort_keys=True)
    with con:
        lock(con)
        old = con.execute("""SELECT id FROM agent_actions WHERE user_id=? AND kind=? AND payload=? AND status='proposed'
                             AND ts>=?""", (ctx["user_id"], kind, js, (now() - timedelta(hours=24)).isoformat(timespec="seconds"))).fetchone()
        if old:
            aid = old["id"]
        else:
            aid = con.execute("""INSERT INTO agent_actions (ts, user_id, chat_id, kind, payload, summary, reason)
                                 VALUES (?,?,?,?,?,?,?)""",
                              (now().isoformat(timespec="seconds"), ctx["user_id"], ctx.get("chat_id"), kind, js,
                               summary, reason[:300])).lastrowid
    ctx["n"] = ctx.get("n", 0) + 1
    ctx.setdefault("actions", [])
    if aid not in ctx["actions"]:
        ctx["actions"].append(aid)
    return {"action_id": aid, "summary": summary, "status": "proposed",
            "note": "Đã tạo thẻ đề xuất trong khung chat. Người có quyền phải bấm Xác nhận thì mới thành nghiệp vụ."}


SKU = S("Mã SKU, vd SKU-001")
TOOLS = {
    "get_kpis": dict(perm="dash.view", label="Chỉ số KPI", fn=t_kpis, params={},
                     desc="Chỉ số chung của kho: giá trị tồn (VND), tổng thùng, sức chứa, % lấp đầy, % cận date, "
                          "giá trị hàng hết hạn, OTIF %, tỉ lệ đáp ứng đơn %, số PO chờ nhận, số đơn bán chưa giao xong."),
    "get_alerts": dict(perm="dash.view", label="Cảnh báo", fn=t_alerts,
                       params={"kind": E("Lọc loại cảnh báo: temp (nhiệt độ), cap (sức chứa), expiry (hạn dùng), stock (tồn thấp)",
                                         "temp", "cap", "expiry", "stock")},
                       desc="Danh sách cảnh báo hiện tại, mức high/med, xếp mức nặng trước."),
    "get_stock": dict(perm="sku.view", label="Tồn theo SKU", fn=t_stock,
                      params={"sku": SKU, "q": S("Tìm theo tên sản phẩm, gõ có dấu hay không dấu đều được")},
                      desc="Tồn khả dụng theo sản phẩm (chỉ tính lô còn hạn, đã trừ phần giữ cho đơn), tồn an toàn và "
                           "trạng thái ok / low (dưới tồn an toàn) / crit (hết hoặc dưới nửa tồn an toàn)."),
    "get_lots": dict(perm="inv.view", label="Tồn theo lô", fn=t_lots,
                     params={"sku": SKU, "zone": S("Mã khu: DRY, CHL, FRZ, COS..."),
                             "near_days": I("Chỉ lấy lô hết hạn trong vòng n ngày tới (gồm cả lô đã hết hạn)", 0, 365)},
                     desc="Các lô đang còn hàng: số lô, hạn dùng, số ngày còn lại, đã hết hạn chưa, số lượng, phần đã giữ, "
                          "phần khả dụng, khu và ô kệ. Xếp theo hạn dùng sớm nhất trước (FEFO)."),
    "get_zone_status": dict(perm="map.view", label="Khu kho", fn=t_zones, params={"zone": S("Mã khu, vd CHL")},
                            desc="Từng khu kho: loại hàng chứa, sức chứa, số thùng đang chứa, % lấp đầy, số ô kệ, "
                                 "nhiệt độ hiện tại và ngưỡng nhiệt độ cho phép."),
    "get_orders": dict(perm="so.view", label="Đơn bán", fn=t_orders,
                       params={"status": E("Lọc trạng thái: new (mới), picked (đã soạn), shipping (đang giao), "
                                           "delivered (đã giao), cancelled (đã hủy)",
                                           "new", "picked", "shipping", "delivered", "cancelled"),
                               "sku": SKU, "customer": S("Tìm theo tên khách hàng, không dấu cũng được")},
                       desc="Đơn bán, xếp theo hạn giao sớm nhất trước: số đơn, khách, SKU, số thùng, hạn giao, trạng thái, "
                            "biển số xe, giao đúng hạn (1/0)."),
    "get_pos": dict(perm="po.view", label="Đơn mua (PO)", fn=t_pos,
                    params={"status": E("Lọc trạng thái: pending (chờ nhận), received (đã nhận)", "pending", "received"),
                            "sku": SKU},
                    desc="Đơn mua hàng (PO), xếp theo ngày dự kiến đến sớm nhất trước: số PO, SKU, số thùng đặt, "
                         "ngày dự kiến đến, trạng thái, số đạt, số hỏng khi nhận."),
    "get_reorder": dict(perm="dash.view", label="Gợi ý đặt hàng", fn=t_reorder, params={},
                        desc="SKU dưới tồn an toàn kèm số thùng đang chờ trong PO và số thùng nên đặt thêm "
                             "(qty = 0 nghĩa là hàng đang về (PO chờ nhận + lô chờ xếp kệ) đã đủ bù). Dùng khi được hỏi nên nhập gì."),
    "search_docs": dict(perm="chat.use", label="Tài liệu quy trình", fn=t_docs,
                        params={"query": S("Câu hỏi về quy trình, quy định, cách xử lý, định nghĩa KPI", 300)},
                        req=["query"],
                        desc="Tìm trong tài liệu quy trình, quy định chính thức của kho (nhập hàng, lưu kho, nhiệt độ, FEFO, "
                             "soạn hàng, xuất hàng, quản lý, giới hạn của AI, định nghĩa KPI). Trả về đoạn tài liệu kèm tên "
                             "file và mục. KHÔNG dùng để lấy số liệu sống."),
    "get_inbound_findings": dict(perm="po.view", label="Rà soát PO nhập", fn=t_inbound, params={},
                                 desc="Bộ luật rà soát inbound: thống kê PO và danh sách vấn đề (thiếu ASN, HSD ngắn, trễ ETA, "
                                      "lệch số lượng...) kèm mức độ và bằng chứng."),
    "get_po_detail": dict(perm="po.view", label="Chi tiết PO", fn=t_po, params={"po_no": S("Số PO, vd PO-2026-089")}, req=["po_no"],
                          desc="Chi tiết 1 PO: SKU, NCC, số đặt/nhận/hỏng, ETA, trạng thái kế hoạch, ASN (số, HSD, số lô), "
                               "Dock, khung giờ, cần QC không, và các vấn đề luật inbound phát hiện cho PO này."),
    "get_otif_trend": dict(perm="dash.view", label="Xu hướng OTIF", fn=t_otif,
                           params={"weeks": I("Số tuần gần nhất, mặc định 8", 1, 26)},
                           desc="OTIF theo tuần (theo hạn giao, chỉ đơn đã giao) và tối đa 10 đơn đã quá hạn giao mà chưa giao."),
    "get_picking_performance": dict(perm="dash.view", label="Hiệu suất soạn hàng", fn=t_picking,
                                    params={"days": I("Số ngày gần nhất, mặc định 30", 1, 180)},
                                    desc="Theo từng nhân viên soạn hàng: số phiếu soạn, số phiếu xong, số phút trung bình "
                                         "mỗi phiếu, số sự cố báo khi soạn."),
    "get_supplier_performance": dict(perm="dash.view", label="Nhà cung cấp", fn=t_suppliers, params={},
                                     desc="Theo nhà cung cấp: số PO, số PO quá ETA chưa nhận, số lần bị từ chối tại Dock, "
                                          "tỉ lệ hàng hỏng khi nhận (%). NCC đáng lo nhất xếp trước."),
    "get_forecast": dict(perm="inv.view", label="Dự báo nhu cầu", fn=t_forecast,
                         params={"sku": SKU, "days": I("Số ngày dự báo, mặc định 14", 1, 28)},
                         desc="Dự báo số thùng xuất mỗi ngày của SKU cho n ngày tới, tổng nhu cầu, tồn khả dụng và số ngày "
                              "đủ hàng. Ghi rõ dùng model máy học (đã thắng baseline) hay dự báo thống kê."),
    "propose_purchase_request": dict(perm="inv.adjust", label="Đề xuất yêu cầu đặt hàng", fn=t_propose_pr, write=True,
                                     params={"sku": SKU, "qty": I("Số thùng đề xuất", 1, 10000),
                                             "reason": S("Lý do ngắn, dựa trên số liệu đã tra", 300)},
                                     req=["sku", "qty", "reason"],
                                     desc="CHỈ tạo thẻ đề xuất lập Phiếu yêu cầu đặt hàng (chuyển Bộ phận Mua hàng), chờ người "
                                          "dùng bấm Xác nhận. Không tạo PO. Chỉ dùng khi người dùng nhờ lập yêu cầu / hỏi nên đặt gì."),
    "propose_adjust": dict(perm="inv.adjust", label="Đề xuất điều chỉnh tồn", fn=t_propose_adjust, write=True,
                           params={"batch_no": S("Số lô"), "delta": I("Số thùng tăng (+) hoặc giảm (-)", -10000, 10000),
                                   "reason": S("Lý do ngắn, vd kiểm kê thiếu 2 thùng", 300)},
                           req=["batch_no", "delta", "reason"],
                           desc="CHỈ tạo thẻ đề xuất điều chỉnh tồn 1 lô, chờ người dùng bấm Xác nhận. Không tự đổi tồn. "
                                "Chỉ dùng khi người dùng nhờ điều chỉnh."),
}


def specs(role):
    """Schema các tool role này được dùng, đúng định dạng "tools" của API chuẩn OpenAI."""
    return [{"type": "function", "function": {"name": n, "description": t["desc"],
                                              "parameters": {"type": "object", "properties": t["params"],
                                                             **({"required": t["req"]} if t.get("req") else {})}}}
            for n, t in TOOLS.items() if can(role, t["perm"])]


def call(con, user, name, args, ctx=None):
    """Chạy 1 tool cho người hỏi `user` (cần user["role"]). args: chuỗi JSON từ LLM ("" / None = không tham số).
    ctx: {user_id, chat_id, n, actions} cho tool propose_* (đếm số đề xuất trong 1 câu hỏi, gom id thẻ)."""
    t = TOOLS.get(name)
    if not t:
        return {"error": f"Không có tool {name}"}
    if not can(user["role"], t["perm"]):
        return {"error": f"Không có quyền: {PERMS[t['perm']][0]}"}
    try:
        a = json.loads(args) if isinstance(args, str) and args.strip() else args
    except ValueError:
        return {"error": "Tham số không phải JSON hợp lệ"}
    if a is None or a == "":
        a = {}
    if not isinstance(a, dict):
        return {"error": 'Tham số phải là 1 object JSON, vd {"sku": "SKU-001"}'}
    try:
        a = clean(t["params"], a)
        miss = [k for k in t.get("req", []) if k not in a]
        if miss:
            return {"error": "Thiếu tham số: " + ", ".join(miss)}
        if t.get("write"):
            return t["fn"](con, ctx=ctx if ctx is not None else {"user_id": user.get("id")}, **a)
        return fit(t["fn"](con, **a))
    except (ValueError, TypeError, sqlite3.Error) as e:
        return {"error": str(e)}
