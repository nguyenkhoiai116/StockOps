"""Nạp lại chỉ mục tài liệu knowledge/*.md vào bảng doc_chunks cho search_docs của Kvis.

Chạy: python scripts/build_index.py            (embedding qua API OpenRouter EMBED_MODEL nếu có key,
                                                không thì sentence-transformers cục bộ, không có nữa thì BM25)
      python scripts/build_index.py --bm25     (ép dùng BM25, không gọi mạng, không cần thư viện)
Chạy lại mỗi khi sửa knowledge/. Gọi API embedding trước, rồi mới xóa + nạp lại trong 1 transaction có lock(con).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from wms.ai import rag  # noqa: E402
from wms.db import db, lock, now  # noqa: E402
from wms.migrate import migrate  # noqa: E402


def main():
    cs = rag.load_docs()
    model = None if "--bm25" in sys.argv else rag.pick_model()
    embs = None
    if model:
        try:
            embs = rag.embed([rag.passage(c) for c in cs], "passage", model)   # gọi mạng NGOÀI transaction
        except Exception as e:
            print(f"Không tạo được embedding bằng {model} ({e}) -> dùng BM25")
            model = None
    con = db()
    migrate(con)
    try:
        with con:
            lock(con)
            n, used = rag.write(con, cs, embs, model or "bm25", now().isoformat(timespec="seconds"))
    finally:
        con.close()
    print(f"Đã nạp {n} đoạn tài liệu, cách tìm: {used}")


if __name__ == "__main__":
    main()
