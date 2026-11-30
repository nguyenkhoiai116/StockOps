"""Huấn luyện mô hình dự báo nhu cầu (HistGradientBoosting) và CHỈ lưu khi thắng seasonal-naive.

Chạy (offline, cần requirements-ml.txt):  python -m ml.train
Kết quả: ml/models/demand.joblib + ml/models/demand.json (MAE model, MAE baseline, ngày huấn luyện).

Kiểm tra: giữ lại 28 ngày cuối làm holdout theo thời gian. Baseline seasonal-naive = số của 7 ngày trước.
Model chỉ được phục vụ khi MAE trên holdout NHỎ HƠN baseline (luật dự án). Không thắng -> xóa model cũ, không lưu.
Sau đó huấn luyện lại trên toàn bộ dữ liệu rồi mới lưu.
"""
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import os

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")   # tránh cảnh báo đếm nhân CPU trên Windows

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

from .features import FEATS, build, codes, daily

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "models"
HOLD = 28


def model():
    return HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=31,
                                         min_samples_leaf=20, l2_regularization=0.1, random_state=7)


def evaluate(df):
    """MAE của model và của seasonal-naive trên 28 ngày cuối. Trả (mae_model, mae_naive, n_dòng)."""
    sku_map = codes(df)
    x = build(df, sku_map)
    cut = x["d"].max() - np.timedelta64(HOLD - 1, "D")
    tr, te = x[x["d"] < cut], x[x["d"] >= cut]
    m = model().fit(tr[FEATS], tr["qty"])
    pred = np.clip(m.predict(te[FEATS]), 0, None)
    mae = float(np.mean(np.abs(pred - te["qty"])))
    mae_naive = float(np.mean(np.abs(te["lag7"] - te["qty"])))
    return mae, mae_naive, len(te)


def main(db_path=None):
    db_path = db_path or str(ROOT.parent / "wms.db")
    con = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True)   # chỉ đọc database
    try:
        df = daily(con)
    finally:
        con.close()
    if df.empty or df["d"].nunique() < 28 * 3:
        sys.exit("Chưa đủ lịch sử xuất kho (cần >= 84 ngày) để huấn luyện")
    mae, mae_naive, n = evaluate(df)
    print(f"Holdout {HOLD} ngày ({n} dòng): MAE model = {mae:.2f}, MAE seasonal-naive = {mae_naive:.2f}")
    OUT.mkdir(exist_ok=True)
    if mae >= mae_naive:
        for f in ("demand.joblib", "demand.json"):
            (OUT / f).unlink(missing_ok=True)
        print("Model KHÔNG thắng baseline -> không phục vụ. Kvis sẽ dùng dự báo thống kê.")
        return False
    sku_map = codes(df)
    x = build(df, sku_map)
    m = model().fit(x[FEATS], x["qty"])
    joblib.dump({"model": m, "sku_map": sku_map}, OUT / "demand.joblib")
    meta = {"mae": round(mae, 3), "mae_naive": round(mae_naive, 3), "holdout_days": HOLD, "rows": int(len(x)),
            "features": FEATS, "last_day": str(df["d"].max().date()), "trained_at": datetime.now().isoformat(timespec="seconds"),
            "algo": "HistGradientBoostingRegressor"}
    (OUT / "demand.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã lưu model (thắng baseline {(1 - mae / mae_naive) * 100:.1f}%) -> {OUT / 'demand.joblib'}")
    return True


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
