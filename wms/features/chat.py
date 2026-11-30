"""Feature: Chat với trợ lý Kvis (nối LLM qua OpenRouter).

Luồng: giao diện gửi câu hỏi -> agent Kvis (wms/ai/agent.py) tự gọi tool đọc số liệu theo quyền
của người hỏi -> trả câu trả lời kèm tên các tool đã tra. API key chỉ nằm ở backend, trình duyệt không bao giờ thấy.
"""
import threading

from flask import Blueprint, g, jsonify

from ..ai import actions, agent, forecast
from ..ai.llm import LLMError, cfg, ready
from ..ai.prompts import PAGES
from ..db import bad, body, db, text

bp = Blueprint("chat", __name__)

# Nạp sẵn model dự báo ở luồng nền khi khởi động (không chặn app, lỗi thì bỏ qua)
threading.Thread(target=forecast.warm, daemon=True, name="forecast-warm").start()

MAX_LEN = 1000    # độ dài tối đa 1 câu hỏi (ký tự)
MAX_HIST = 6      # chỉ gửi kèm 6 tin nhắn gần nhất -> đỡ tốn token


@bp.get("/api/chat/status")
def api_status():
    """Cho giao diện biết chat đã sẵn sàng chưa và đang dùng model nào (không lộ key)."""
    return jsonify(ready=ready(), model=cfg()["model"])


@bp.post("/api/chat")
def api_chat():
    """Nhận {text, history} và trả {reply, model, mode, tools, actions, sources} (xem agent.ask)."""
    d = body()   # body hỏng -> {} -> "Câu hỏi đang trống", không gọi LLM
    q = text(d.get("text"))
    if not q:
        return bad("Câu hỏi đang trống")
    if len(q) > MAX_LEN:
        return bad(f"Câu hỏi dài quá {MAX_LEN} ký tự")

    # Lịch sử từ giao diện: chỉ nhận đúng 2 vai user/assistant, cắt ngắn từng tin
    hist = []
    his = d.get("history") if isinstance(d.get("history"), list) else []
    for m in his[-MAX_HIST:]:
        if isinstance(m, dict) and m.get("role") in ("user", "assistant"):
            hist.append({"role": m["role"], "content": str(m.get("content", ""))[:MAX_LEN * 2]})

    page = text(d.get("page"))   # trang người dùng đang mở (ngữ cảnh), chỉ nhận tên trang đã biết
    page = {"name": page} if page in PAGES else None
    try:
        r = agent.ask(g.user, q, hist, page=page)   # tool chỉ trả dữ liệu mà role của người hỏi được xem
    except LLMError as e:
        return bad(str(e), 502)   # 502 = lỗi từ dịch vụ bên ngoài
    return jsonify(reply=r["reply"], model=r["model"], mode=r["mode"], tools=r["tools"],
                   actions=r["actions"], sources=r["sources"])


# ---------- Thẻ đề xuất của Kvis (A3): Kvis chỉ đề xuất, người bấm Xác nhận mới thành nghiệp vụ ----------
@bp.get("/api/agent/actions")
def api_actions():
    """Đề xuất đang chờ (còn hạn 24 giờ) của chính người hỏi, để vẽ lại thẻ khi mở khung chat."""
    con = db()
    try:
        return jsonify(items=actions.pending(con, g.user["id"]))
    finally:
        con.close()


@bp.post("/api/agent/actions/<int:aid>/confirm")
def api_action_confirm(aid):
    con = db()
    try:
        ok, res = actions.confirm(con, aid, g.user)
    except LookupError as e:
        return bad(str(e), 404)
    except PermissionError as e:
        return bad(str(e), 403)
    finally:
        con.close()
    return jsonify(ok=True, result=res) if ok else bad(res)


@bp.post("/api/agent/actions/<int:aid>/reject")
def api_action_reject(aid):
    con = db()
    try:
        actions.reject(con, aid, g.user)
    except LookupError as e:
        return bad(str(e), 404)
    except ValueError as e:
        return bad(str(e))
    finally:
        con.close()
    return jsonify(ok=True)
