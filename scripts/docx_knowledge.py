"""Chuyển tài liệu quy trình chính thức (rule_doc/*.docx) thành các file knowledge/*.md cho RAG của Kvis.

Chạy: python scripts/docx_knowledge.py            (sau khi rule_doc/ có bản .docx mới)
Rồi:  python scripts/build_index.py                (nạp lại chỉ mục doc_chunks)

Chỉ dùng thư viện chuẩn (zipfile + re). Mỗi "PHẦN" của tài liệu thành 1 file, mỗi CV / Quy định / Hỏi đáp thành 1 mục ##.
"""
import html
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Chỉ đọc đúng 1 file quy trình chính thức. rule_doc/ còn có file khác do phiên/người khác tạo (FAQ, PDF...),
# không được tự lấy "file mới nhất". Đổi bản quy trình thì sửa tên file ở đây (hoặc truyền đường dẫn làm tham số).
SRC = [Path(sys.argv[1])] if len(sys.argv) > 1 else [ROOT / "rule_doc" / "StockOps_QuyTrinh_QuyDinh_QA_5ViTri-v5.docx"]
OUT = ROOT / "knowledge"

# Tên file cho từng phần (theo thứ tự trong tài liệu)
NAMES = ["00-quy-dinh-chung", "01-nhap-hang", "02-luu-tru-ton-kho", "03-soan-hang-dong-goi",
         "04-xuat-hang-giao-nhan", "05-quan-ly-kho", "06-hoi-dap-chung-va-gioi-han-ai"]


def paras(path):
    """Đọc các đoạn chữ của file .docx (bỏ đoạn rỗng)."""
    x = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
    out = []
    for p in re.findall(r"<w:p[ >].*?</w:p>", x, re.S):
        t = html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))).strip()
        if t:
            out.append(t)
    return out


def split(ps):
    """Chia thành các phần: [(tiêu đề phần, [đoạn...])]. Phần đầu là 'Quy định chung'."""
    parts, cur = [], None
    for t in ps:
        if t.startswith("QUY ĐỊNH CHUNG") or re.match(r"PHẦN \d+\.", t):
            cur = (t, [])
            parts.append(cur)
        elif cur:
            cur[1].append(t)
    return parts


def md(title, body, src):
    """1 phần -> Markdown: CV n / Quy định bắt buộc / Hỏi đáp thành mục ##."""
    lines = [f"# {title}", "",
             f"> Trích từ tài liệu quy trình chính thức `{src}`. Sửa tài liệu gốc rồi chạy lại scripts/docx_knowledge.py.", ""]
    head = False
    for t in body:
        if re.match(r"CV \d+:", t):
            lines += ["", f"## {t}", ""]
            head = True
        elif t.startswith("Quy định bắt buộc"):
            lines += ["", "## Quy định bắt buộc", ""]
            head = True
        elif t.startswith("Bộ câu hỏi"):
            lines += ["", "## Hỏi đáp thường gặp", ""]
            head = True
        elif t.startswith("- Quy định") and not head:
            lines += ["", "## " + t.split(":", 1)[0].lstrip("- ").strip(), "", t.split(":", 1)[-1].strip()]
        elif re.match(r"- Q\d+", t):
            lines += ["", f"**{t.lstrip('- ').strip()}**"]
        else:
            lines.append(t)
    if not any(x.startswith("## ") for x in lines):   # phần chỉ có hỏi đáp (Phần 6)
        lines.insert(4, "## Hỏi đáp")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"


def main():
    if not SRC[0].is_file():
        sys.exit(f"Không thấy file {SRC[0]}")
    src = SRC[-1]
    parts = split(paras(src))
    OUT.mkdir(exist_ok=True)
    for i, (title, body) in enumerate(parts):
        name = NAMES[i] if i < len(NAMES) else f"{i:02d}-phan-{i}"
        (OUT / f"{name}.md").write_text(md(title, body, src.name), encoding="utf-8")
        print(f"knowledge/{name}.md  ({len(body)} đoạn)")


if __name__ == "__main__":
    main()
