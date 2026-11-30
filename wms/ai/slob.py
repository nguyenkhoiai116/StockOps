"""AI gợi ý phương án xử lý 1 lô cận date / hết hạn / lỗi (CV5 Lưu kho).

Chỉ ĐỌC số liệu lô rồi hỏi model SLOB_MODEL (qua llm.py) -> trả phương án để người dùng xem và tự bấm xác nhận.
Không ghi gì vào kho. AI tắt / lỗi / trả sai định dạng -> dùng luật rule_plan (storage_ai.py).
Lô đã hết hạn hoặc lô lỗi (cách ly) luôn là 'dispose', AI không được đổi.
"""
import json
import re

from ..storage_ai import rule_plan, slob_analysis
from . import llm

ACTS = ("promo_push", "dispose", "re_slot_front")

SYS = """Bạn là chuyên gia xử lý hàng cận date / hết hạn trong kho FMCG ở Việt Nam.
Dựa trên số liệu 1 lô hàng, chọn MỘT phương án tối ưu giá trị thu hồi và an toàn thực phẩm:
- promo_push: giảm giá / combo / đẩy kênh khác (tạp hóa, HORECA, xả nội bộ, tặng/từ thiện khi giảm sâu)
- re_slot_front: chỉ dời ra kệ mặt trước để soạn trước (khi còn đủ thời gian bán, không cần giảm giá)
- dispose: hủy (bắt buộc nếu đã hết hạn hoặc lô lỗi)
Chỉ trả về đúng 1 object JSON, không thêm chữ nào khác:
{"action_type": "...", "discount_pct": 0-80, "channel": "...", "method": "cách làm cụ thể, 1-2 câu",
 "reason": "lý do ngắn dựa trên số liệu", "recovery": số tiền VND thu về dự kiến (số nguyên)}"""


def _parse(raw):
    """Lấy object JSON đầu tiên trong câu trả lời của model."""
    s = (raw or "").strip()
    m = re.search(r"\{.*\}", s, re.S)
    if not m:
        raise ValueError("không có JSON")
    return json.loads(m.group(0))


def suggest(con, bid):
    """Gợi ý phương án cho lô bid. Trả về dict: action_type, discount_pct, channel, method, reason, recovery, source, model?"""
    lot = next((e for e in slob_analysis(con)["expiry_risks"] if e["batch_id"] == bid), None)
    if not lot:
        b = con.execute("""SELECT b.*, p.sku, p.name, p.price, p.storage, COALESCE(p.shelf, 180) AS shelf_days
                           FROM batches b JOIN products p ON p.id=b.product_id WHERE b.id=? AND b.qty>0""", (bid,)).fetchone()
        if not b:
            raise ValueError("Không tìm thấy lô hàng còn tồn")
        from ..core import shelf_pct
        from ..db import today
        from datetime import date
        left = (date.fromisoformat(b["exp"]) - today()).days
        pct = shelf_pct(b["exp"], b["shelf_days"])
        lot = {"sku": b["sku"], "name": b["name"], "batch_no": b["batch_no"], "qty": b["qty"],
               "price": b["price"], "lot_val": b["qty"] * (b["price"] or 0), "left_days": left,
               "shelf_pct": pct, "sellout_days": 0, "defect": b["q_status"] == "quarantine",
               "q_status": b["q_status"], "loc": f"{b['zone']}-{b['bin']:02d}" if b["zone"] and b["bin"] else "Chờ xếp kệ",
               "plan": rule_plan(left, pct, b["q_status"] == "quarantine", b["qty"] * (b["price"] or 0))}
    base = dict(lot["plan"])
    if base["action_type"] == "dispose":   # hết hạn / lỗi: không cần hỏi AI
        return base

    st = con.execute("SELECT storage FROM products WHERE sku=?", (lot["sku"],)).fetchone()
    facts = {k: lot.get(k) for k in ("sku", "name", "batch_no", "qty", "price", "lot_val", "left_days",
                                       "shelf_pct", "sellout_days", "q_status", "loc")}
    facts["storage"] = st["storage"] if st else ""
    facts["goi_y_theo_luat"] = {k: base[k] for k in ("action_type", "discount_pct", "method")}
    try:
        r = llm.chat([{"role": "system", "content": SYS},
                      {"role": "user", "content": json.dumps(facts, ensure_ascii=False)}],
                     temp=0.2, max_out=400, model=llm.cfg()["slob_model"])
        d = _parse(r["text"])
        act = str(d.get("action_type") or "").strip()
        if act not in ACTS or act == "dispose":   # còn hạn, không lỗi -> không để AI tự đề nghị hủy
            raise ValueError("phương án không hợp lệ")
        disc = max(0, min(80, int(d.get("discount_pct") or 0)))
        out = {"action_type": act, "discount_pct": disc,
               "channel": str(d.get("channel") or base["channel"])[:120],
               "method": str(d.get("method") or base["method"])[:300],
               "reason": str(d.get("reason") or base["reason"])[:300],
               "recovery": max(0, int(d.get("recovery") or lot["lot_val"] * (100 - disc) / 100)),
               "source": "ai", "model": r["model"]}
        return out
    except (llm.LLMError, ValueError, TypeError, json.JSONDecodeError) as e:
        base["note"] = f"Dùng gợi ý theo luật (AI không dùng được: {e})"
        return base
