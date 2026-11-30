"""RAG cho Kvis: tìm đoạn tài liệu trong knowledge/*.md (phần A2 spec Kvis).

- Cắt đoạn: mỗi mục ## là 1 đoạn, dài quá MAX_CHUNK ký tự thì cắt tiếp theo đoạn văn.
- Chỉ mục nằm trong bảng doc_chunks (migration 010), do scripts/build_index.py ghi (vector float32 đã chuẩn hóa).
- Cách tìm, tự chọn theo cái đang có (nhanh và không bắt cài thêm thư viện trên máy chủ):
  1. Embedding qua API OpenRouter (EMBED_MODEL, mặc định baai/bge-m3, ~0,6 giây/câu hỏi) - đi qua wms/ai/llm.py.
  2. Embedding cục bộ sentence-transformers (nếu đã cài requirements-rag.txt).
  3. BM25 trên chữ không dấu, thuần Python: khi chưa có chỉ mục vector hoặc API lỗi. Luôn chạy được.
- Cosine tính bằng Python thuần (vài chục đoạn x 1024 chiều là rất nhẹ), không cần numpy trên máy chủ.
- embed(texts, kind) thay được trong test.
"""
import math
import re
import unicodedata
from array import array
from collections import Counter
from pathlib import Path

from . import llm

DIR = Path(__file__).resolve().parent.parent.parent / "knowledge"
LOCAL = "intfloat/multilingual-e5-small"
MAX_CHUNK = 2500
_model = None
_cache = {"key": None, "rows": [], "mat": None, "bm": None, "model": None, "mem": None}


# ---------- Cắt đoạn ----------
def chunks(name, text):
    """1 file markdown -> [{doc, title, heading, text}]."""
    title = next((l[2:].strip() for l in text.splitlines() if l.startswith("# ")), name)
    secs, head, buf = [], "", []
    for l in text.splitlines():
        if l.startswith("## "):
            secs.append((head, buf))
            head, buf = l[3:].strip(), []
        elif not l.startswith("# ") and not l.startswith("> "):   # bỏ tiêu đề tài liệu và dòng ghi nguồn
            buf.append(l)
    secs.append((head, buf))
    out = []
    for head, buf in secs:
        body = "\n".join(buf).strip()
        if len(body) < 40:
            continue
        part = ""
        for para in re.split(r"\n\s*\n", body):
            if part and len(part) + len(para) > MAX_CHUNK:
                out.append({"doc": name, "title": title, "heading": head, "text": part.strip()})
                part = ""
            part += para + "\n\n"
        if part.strip():
            out.append({"doc": name, "title": title, "heading": head, "text": part.strip()[:MAX_CHUNK * 2]})
    return out


def load_docs(d=None):
    """Đọc mọi knowledge/*.md -> danh sách đoạn."""
    out = []
    for f in sorted(Path(d or DIR).glob("*.md")):
        out += chunks(f.name, f.read_text(encoding="utf-8"))
    return out


def passage(c):
    """Chữ đem đi embedding / chấm BM25: có kèm tên tài liệu và tên mục."""
    return f"{c['title']} - {c['heading']}\n{c['text']}"


# ---------- Embedding ----------
def norm(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def has_st():
    try:
        import sentence_transformers  # noqa: F401
        return True
    except Exception:
        return False


def embed(texts, kind, model):
    """Vector đã chuẩn hóa (list[list[float]]). model = 'api:<tên>' (OpenRouter) hoặc tên model cục bộ.
    kind = 'passage' | 'query' (tiền tố cho model họ e5)."""
    pre = (lambda t: f"{kind}: {t}") if "e5" in model else (lambda t: t)
    if model.startswith("api:"):
        return [norm(v) for v in llm.embed([pre(t) for t in texts], model=model[4:])]
    global _model
    from sentence_transformers import SentenceTransformer
    if _model is None:
        _model = SentenceTransformer(model)
    return [list(map(float, v)) for v in _model.encode([pre(t) for t in texts], normalize_embeddings=True)]


def pick_model():
    """Model embedding sẽ dùng khi build: API trước (nhanh, không cần PyTorch), rồi cục bộ, không có thì None (BM25)."""
    c = llm.cfg()
    if llm.ready() and c["embed_model"].lower() not in ("", "off", "0", "none"):
        return "api:" + c["embed_model"]
    return LOCAL if has_st() else None


# ---------- BM25 (đường lui không cần thư viện) ----------
def plain(s):
    """Chữ không dấu, chữ thường (giống tools.plain; chép lại để tránh import vòng)."""
    s = unicodedata.normalize("NFD", str(s or "").replace("đ", "d").replace("Đ", "D"))
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn").lower()


def toks(s):
    return re.findall(r"[a-z0-9]+", plain(s))


class BM25:
    def __init__(self, docs, k1=1.4, b=0.75):
        self.tf = [Counter(toks(d)) for d in docs]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = (sum(self.len) / len(self.len)) if self.len else 1
        df = Counter(w for t in self.tf for w in t)
        n = len(docs)
        self.idf = {w: math.log(1 + (n - f + .5) / (f + .5)) for w, f in df.items()}
        self.k1, self.b = k1, b

    def scores(self, q):
        qs = toks(q)
        out = []
        for tf, ln in zip(self.tf, self.len):
            s = 0.0
            for w in qs:
                if w in tf:
                    f = tf[w]
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * ln / self.avg))
            out.append(s)
        return out


# ---------- Tìm ----------
def _load(con):
    """Nạp chỉ mục vào bộ nhớ, nạp lại khi built_at / số đoạn / model đổi."""
    key = tuple(con.execute("SELECT MAX(built_at), COUNT(*), MAX(model) FROM doc_chunks").fetchone())
    if _cache["key"] == key:
        return _cache
    rs = [dict(r) for r in con.execute("SELECT id, doc, title, heading, text, emb, model FROM doc_chunks ORDER BY id")]
    mat = [list(array("f", r["emb"])) for r in rs] if rs and all(r["emb"] for r in rs) else None
    _cache.update(key=key, rows=rs, mat=mat, model=rs[0]["model"] if rs else None,
                  bm=BM25([passage(r) for r in rs]) if rs else None)
    return _cache


def search(con, q, k=4):
    """[{doc, title, heading, text, score, how}] tốt nhất trước."""
    c = _load(con)
    if not c["rows"]:   # chưa chạy build_index -> BM25 thẳng trên file, không ghi gì vào database
        if _cache["mem"] is None:
            rs = load_docs()
            _cache["mem"] = {"rows": rs, "bm": BM25([passage(r) for r in rs]) if rs else None}
        c = {**_cache["mem"], "mat": None, "model": None}
        if not c["rows"]:
            raise ValueError("Thư mục knowledge/ chưa có tài liệu nào")
    sc, how = None, "bm25"
    if c["mat"] is not None and c["model"] and c["model"] != "bm25":
        try:
            qv = embed([q], "query", c["model"])[0]
            bm = c["bm"].scores(q)
            top = max(bm) or 1.0   # lai: cosine + 0,25 x BM25 chuẩn hóa -> câu có đúng từ khóa (11°C, OTIF...) lên trước
            sc = [sum(a * b for a, b in zip(qv, v)) + 0.25 * s / top for v, s in zip(c["mat"], bm)]
            how = c["model"] + "+bm25"
        except Exception:   # API lỗi / chưa cài thư viện -> BM25, không làm hỏng câu trả lời
            sc = None
    if sc is None:
        sc, how = c["bm"].scores(q), "bm25"
    best = sorted(range(len(sc)), key=lambda i: -sc[i])[:k]
    return [{"doc": c["rows"][i]["doc"], "title": c["rows"][i]["title"], "heading": c["rows"][i]["heading"],
             "text": c["rows"][i]["text"], "score": round(sc[i], 3), "how": how} for i in best if sc[i] > 0]


def build(con, built_at, model="auto"):
    """Xóa rồi nạp lại doc_chunks (nơi gọi giữ transaction + lock). model: 'auto' | None (BM25) | tên. Trả (số đoạn, model).
    Gọi API embedding TRƯỚC khi ghi -> lỗi mạng thì không mất chỉ mục cũ (nơi gọi nên embed trước khi lock)."""
    cs = load_docs()
    model = pick_model() if model == "auto" else model
    embs = embed([passage(c) for c in cs], "passage", model) if (model and cs) else None
    return write(con, cs, embs, model or "bm25", built_at)


def write(con, cs, embs, model, built_at):
    con.execute("DELETE FROM doc_chunks")
    for i, c in enumerate(cs):
        con.execute("INSERT INTO doc_chunks (doc, title, heading, text, emb, model, built_at) VALUES (?,?,?,?,?,?,?)",
                    (c["doc"], c["title"], c["heading"], c["text"],
                     array("f", embs[i]).tobytes() if embs is not None else None, model, built_at))
    _cache["key"] = None
    return len(cs), model
