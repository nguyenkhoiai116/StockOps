"""Đặc trưng cho mô hình dự báo nhu cầu. Dùng CHUNG cho huấn luyện (ml/train.py) và dự báo (wms/ai/forecast.py).

Chuỗi gốc: tổng số thùng xuất (txs kind='OUT') mỗi ngày của mỗi SKU, ngày không xuất = 0.
Đặc trưng của ngày t chỉ dùng số liệu tới ngày t-1 (không rò rỉ tương lai):
    dow, lag1, lag7, lag14, roll7 (TB 7 ngày trước), roll28, sku_code (mã số của SKU).
"""
import pandas as pd

FEATS = ["dow", "lag1", "lag7", "lag14", "roll7", "roll28", "sku_code"]
MIN_HIST = 28   # cần ít nhất 28 ngày lịch sử để tính đủ đặc trưng


def daily(con, end=None):
    """DataFrame [product_id, sku, d, qty] đủ mọi ngày từ ngày xuất đầu tiên tới `end` (mặc định: ngày xuất cuối)."""
    raw = pd.read_sql_query("""SELECT t.product_id, p.sku, substr(t.ts,1,10) AS d, SUM(ABS(t.qty)) AS qty
                               FROM txs t JOIN products p ON p.id=t.product_id
                               WHERE t.kind='OUT' GROUP BY t.product_id, d""", con)
    if raw.empty:
        return raw
    raw["d"] = pd.to_datetime(raw["d"])
    last = max(pd.to_datetime(end), raw["d"].max()) if end is not None else raw["d"].max()
    days = pd.date_range(raw["d"].min(), last, freq="D")
    out = []
    for (pid, sku), g in raw.groupby(["product_id", "sku"]):
        s = g.set_index("d")["qty"].reindex(days, fill_value=0)
        out.append(pd.DataFrame({"product_id": pid, "sku": sku, "d": days, "qty": s.values}))
    return pd.concat(out, ignore_index=True)


def codes(df):
    """SKU -> số nguyên ổn định (theo thứ tự chữ cái), để model phân biệt SKU."""
    return {s: i for i, s in enumerate(sorted(df["sku"].unique()))}


def build(df, sku_map):
    """Thêm cột đặc trưng cho từng ngày; bỏ các dòng chưa đủ lịch sử."""
    parts = []
    for sku, g in df.sort_values("d").groupby("sku"):
        g = g.copy()
        q = g["qty"].astype(float)
        g["dow"] = g["d"].dt.dayofweek
        g["lag1"] = q.shift(1)
        g["lag7"] = q.shift(7)
        g["lag14"] = q.shift(14)
        g["roll7"] = q.shift(1).rolling(7).mean()
        g["roll28"] = q.shift(1).rolling(28).mean()
        g["sku_code"] = sku_map.get(sku, -1)
        parts.append(g.iloc[MIN_HIST:])
    return pd.concat(parts, ignore_index=True) if parts else df.iloc[0:0]


def next_row(hist, d, code):
    """Đặc trưng cho 1 ngày tương lai d từ chuỗi lịch sử `hist` (list số thùng, phần tử cuối = hôm trước d)."""
    return {"dow": d.dayofweek, "lag1": hist[-1], "lag7": hist[-7], "lag14": hist[-14],
            "roll7": sum(hist[-7:]) / 7, "roll28": sum(hist[-28:]) / 28, "sku_code": code}
