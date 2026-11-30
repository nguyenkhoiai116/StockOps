"""Dự báo nhu cầu cho tool get_forecast của Kvis.

1. Có model ML (ml/models/demand.joblib + demand.json, đã thắng seasonal-naive trên 28 ngày) và đã cài
   requirements-ml.txt -> dự báo từng ngày bằng model, đệ quy (ngày sau dùng số dự báo của ngày trước).
2. Không có -> lấy dự báo thống kê của trang Lưu kho (storage_ai.demand_and_replenishment), cùng cách như ROP.
Chỉ đọc database.
"""
import json
import os
from datetime import timedelta
from pathlib import Path

from ..db import today

DIR = Path(__file__).resolve().parent.parent.parent / "ml" / "models"
_ml = {"mtime": None, "obj": None, "meta": None}
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")   # joblib trên Windows: tránh cảnh báo đếm nhân CPU


def load():
    """(obj, meta) của model đang phục vụ, hoặc (None, lý do). Nạp lại khi file đổi."""
    f, mf = DIR / "demand.joblib", DIR / "demand.json"
    if not f.is_file() or not mf.is_file():
        return None, "chưa huấn luyện (chạy python -m ml.train)"
    try:
        meta = json.loads(mf.read_text(encoding="utf-8"))
        if not meta["mae"] < meta["mae_naive"]:
            return None, "model không thắng baseline"
        mt = f.stat().st_mtime
        if _ml["mtime"] != mt:
            import joblib
            _ml.update(mtime=mt, obj=joblib.load(f), meta=meta)
        return _ml["obj"], _ml["meta"]
    except Exception as e:   # chưa cài sklearn/joblib, file hỏng...
        return None, f"không nạp được model ({type(e).__name__})"


def stock(con):
    from ..core import stock_by_sku
    return {p["sku"]: p["av"] for p in stock_by_sku(con)}


_memo = {}   # dự báo ML theo (ngày, giao dịch cuối, sku, số ngày): lịch sử chưa đổi thì không tính lại


def predict(con, sku=None, days=14):
    obj, meta = load()
    av = stock(con)
    if obj is not None:
        key = (str(today()), con.execute("SELECT MAX(id) FROM txs").fetchone()[0], (sku or "").upper(), days, _ml["mtime"])
        if key not in _memo:
            try:
                _memo.clear()
                _memo[key] = ml_predict(con, obj, meta, sku, days, {})
            except ValueError:
                raise
            except Exception:
                _memo.pop(key, None)
        if key in _memo:   # gắn tồn khả dụng mới nhất (tồn đổi liên tục, dự báo thì không)
            return [{**r, "available": av.get(r["sku"], 0),
                     "days_cover": round(av.get(r["sku"], 0) / r["avg_day"], 1) if r["avg_day"] > 0 else None}
                    for r in _memo[key]]
        meta = "lỗi khi chạy model"
    return stat_predict(con, sku, days, av, meta)


def ml_predict(con, obj, meta, sku, days, av):
    import pandas as pd
    from ml.features import FEATS, daily, next_row
    df = daily(con, end=today() - timedelta(days=1))
    if sku:
        df = df[df["sku"].str.upper() == sku.upper()]
        if df.empty:
            raise ValueError(f"SKU {sku} chưa có lịch sử xuất kho")
    m, smap = obj["model"], obj["sku_map"]
    out = []
    for s, g in df.sort_values("d").groupby("sku"):
        hist = [float(x) for x in g["qty"]]
        if len(hist) < 28 or s not in smap:
            continue
        preds = []
        for i in range(days):
            d = pd.Timestamp(today() + timedelta(days=i))
            x = pd.DataFrame([next_row(hist, d, smap[s])])[FEATS]
            y = max(0.0, float(m.predict(x)[0]))
            preds.append(round(y, 1))
            hist.append(y)
        out.append(row(s, preds, av.get(s, 0),
                       f"Máy học HistGradientBoosting (MAE {meta['mae']} < baseline {meta['mae_naive']}, huấn luyện {meta['trained_at'][:10]})"))
    return out


def stat_predict(con, sku, days, av, why):
    from ..storage_ai import demand_and_replenishment
    out = []
    for r in demand_and_replenishment(con):
        if sku and r["sku"].upper() != sku.upper():
            continue
        out.append(row(r["sku"], [r["forecast_day"]] * days, av.get(r["sku"], r["av"]),
                       f"Thống kê {r['model']} (ML chưa dùng: {why})"))
    if sku and not out:
        raise ValueError(f"Không có SKU {sku}")
    return out


def row(sku, preds, av, method):
    tot = round(sum(preds), 1)
    per = tot / len(preds) if preds else 0
    return {"sku": sku, "daily": preds if len(preds) <= 14 else None, "total": tot, "avg_day": round(per, 1),
            "available": av, "days_cover": round(av / per, 1) if per > 0 else None, "method": method}


def warm():
    """Nạp sẵn model + thư viện (pandas/sklearn mất ~8 giây lần đầu) ở luồng nền, để câu hỏi dự báo đầu tiên không phải chờ."""
    try:
        if load()[0] is not None:
            import ml.features  # noqa: F401
    except Exception:
        pass
