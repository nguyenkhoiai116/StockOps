# -*- coding: utf-8 -*-
"""Bộ slide giới thiệu StockOps (19 slide, phương án A "Navy Ops").

Chạy lại để dựng lại file .pptx:
    <python có python-pptx> docs/presentation/build_stockops_intro.py
Cần skill slide-maker (deckkit) ở ~/.claude/skills/slide-maker/scripts.
Ảnh chụp màn hình đặt trong docs/presentation/assets/ (thiếu ảnh thì vẽ khung chờ).
Mọi con số trên slide đều có nguồn ghi trong speaker notes.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL = Path.home() / ".claude" / "skills" / "slide-maker" / "scripts"
sys.path.insert(0, str(SKILL))

import deckkit as dk  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR  # noqa: E402

ASSETS = ROOT / "assets"
OUT = ROOT / "StockOps_Introduction.pptx"

# ---------- Màu lấy từ static/css/theme.css (không tạo bảng màu thứ hai) ----------
def C(h):
    return RGBColor.from_string(h)

NAVY, BLUE, BLUE_D, BLUE_BG = C("123A7A"), C("2F62D6"), C("264FAE"), C("EAF0FC")
AMBER = C("F5B94A")
BG, CARD, RAISED = C("F7F8FA"), C("FFFFFF"), C("EEF0F3")
LINE = C("DCDEE3")
INK, INK2, MUTED = C("171717"), C("4D4D52"), C("66666C")
OK, OK_BG = C("14704A"), C("E3F2EA")
WARN, WARN_BG = C("855300"), C("FBEED3")
BAD, BAD_BG = C("B92B2B"), C("FBE5E4")
TEAL = C("0D9488")
SIDE_TEXT, SIDE_MUTED = C("E6EEFC"), C("A9BDE3")
WHITE = C("FFFFFF")

FONT = "Segoe UI"   # web dùng IBM Plex; slide dùng Segoe UI vì máy trình chiếu Windows luôn có
dk.set_palette(deep="123A7A", blue="2F62D6", magenta="F5B94A", font=FONT, display=FONT)
dk.FONT = FONT
dk.SVG_ICONS = False   # PowerPoint không hiện được bản SVG của icon, chỉ nhúng PNG

W, H = 10.0, 5.625
RW = 3.0                     # bề rộng thanh xanh bên trái (giống thanh menu của web)
RX, RWID = 3.35, 6.25        # vùng nội dung bên phải thanh xanh
TOTAL = 19


def R(t, size, color=INK, bold=False, italic=False):
    return (t, size, color, bold, italic, FONT)


def T(s, x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, ls=None, sa=4):
    return dk.text(s, x, y, w, h, paras, align=align, anchor=anchor, line_spacing=ls, space_after=sa)


def bg(s, color):
    dk.box(s, 0, 0, W, H, fill=color)


def foot(s, n, dark=False, x=None):
    c = SIDE_MUTED if dark else MUTED
    x0 = RX if x is None else x
    T(s, x0, H - 0.36, 4.5, 0.24, [[R("StockOps · Giới thiệu sản phẩm", 8.5, c)]])
    T(s, W - 1.2, H - 0.36, 0.8, 0.24, [[R(f"{n:02d} / {TOTAL}", 8.5, c)]], align=PP_ALIGN.RIGHT)


def rail(s, n, eyebrow, title, notes_lines=None):
    """Bố cục A: thanh xanh trái mang kết luận của slide, nội dung bên phải."""
    bg(s, BG)
    dk.box(s, 0, 0, RW, H, fill=NAVY)
    T(s, 0.4, 0.5, RW - 0.7, 0.3, [[R(f"{n:02d} · {eyebrow}", 10, AMBER, True)]])
    T(s, 0.4, 0.85, RW - 0.65, 2.4, [[R(title, 19, WHITE, True)]], ls=1.08)
    if notes_lines:
        paras = [[R(t, 10, SIDE_TEXT)] for t in notes_lines]
        T(s, 0.4, 3.35, RW - 0.65, 1.7, paras, ls=1.05, sa=6)
    T(s, 0.4, H - 0.36, 2.0, 0.24, [[R("StockOps", 8.5, SIDE_MUTED, True)]])
    T(s, W - 1.2, H - 0.36, 0.8, 0.24, [[R(f"{n:02d} / {TOTAL}", 8.5, MUTED)]], align=PP_ALIGN.RIGHT)


def wide(s, n, eyebrow, title):
    """Bố cục rộng cho sơ đồ: dải xanh mảnh trên cùng + tiêu đề kết luận."""
    bg(s, BG)
    dk.box(s, 0, 0, W, 0.09, fill=NAVY)
    dk.box(s, 0.5, 0.09, 0.9, 0.05, fill=AMBER)
    T(s, 0.5, 0.32, 6, 0.28, [[R(f"{n:02d} · {eyebrow}", 10, BLUE, True)]])
    T(s, 0.5, 0.58, 9.0, 0.5, [[R(title, 20, NAVY, True)]])
    foot(s, n, x=0.5)


def shot(s, name, x, y, w, h, alt, caption=None):
    """Ảnh chụp thật trong khung trắng viền mảnh; thiếu ảnh thì vẽ khung chờ."""
    dk.box(s, x, y, w, h, fill=CARD, line=LINE, line_w=0.75)
    p = ASSETS / name
    if p.exists():
        dk.picture(s, str(p), x + 0.06, y + 0.06, w - 0.12, h - 0.12, fit="contain", alt=alt)
    else:
        T(s, x, y + h / 2 - 0.2, w, 0.4, [[R(f"[Ảnh chụp: {name}]", 11, MUTED)]], align=PP_ALIGN.CENTER)
    if caption:
        T(s, x, y + h + 0.04, w, 0.24, [[R(caption, 8.5, MUTED, False, True)]])


def tag(s, x, y, w, label, fill, ink, size=9, h=0.26):
    dk.box(s, x, y, w, h, fill=fill, round=True, r=0.05)
    T(s, x, y, w, h, [[R(label, size, ink, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, sa=0)


def card(s, x, y, w, h, fill=CARD, line=LINE):
    dk.box(s, x, y, w, h, fill=fill, line=line, line_w=0.75, round=True, r=0.08)


def step_row(s, x, y, w, steps, h=0.62, fill=CARD, ink=NAVY, sub_ink=MUTED, arrow_c=None):
    """Hàng các bước nối mũi tên; mỗi bước = (tiêu đề, dòng phụ)."""
    n = len(steps)
    gap = 0.22
    bw = (w - gap * (n - 1)) / n
    rects = []
    for i, (t, sub) in enumerate(steps):
        bx = x + i * (bw + gap)
        card(s, bx, y, bw, h, fill=fill)
        paras = [[R(t, 10.5, ink, True)]]
        if sub:
            paras.append([R(sub, 8.5, sub_ink)])
        T(s, bx + 0.08, y + 0.04, bw - 0.16, h - 0.08, paras, anchor=MSO_ANCHOR.MIDDLE, sa=1, ls=1.0)
        rects.append((bx, y, bw, h))
    for a, b in zip(rects, rects[1:]):
        dk.connect_boxes(s, a, b, color=arrow_c or BLUE, width=1.25)
    return rects


def icon_png(name, color, px=160):
    """Dùng lại bộ icon SVG của web (static/icons), tô lại màu."""
    import icons
    src = ROOT.parent.parent / "static" / "icons" / f"{name}.svg"
    out = ASSETS / "icons" / f"{name}_{color}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        try:
            icons.icon_png(str(src), str(out), color="#" + color, px=px)
        except Exception as e:  # không vẽ được icon thì bỏ qua, slide vẫn đọc được
            print("icon lỗi:", name, e)
            return None
    return str(out)


def ico(s, name, x, y, size, color="2F62D6", tile=None, alt=None):
    p = icon_png(name, color)
    if not p:
        return
    if tile:
        dk.box(s, x - 0.08, y - 0.08, size + 0.16, size + 0.16, fill=tile, round=True, r=0.08)
    dk.picture(s, p, x, y, size, size, fit="contain", alt=alt or name)


prs = dk.blank_deck()

# =====================================================================
# 1. Cover
# =====================================================================
s = dk.add_slide(prs)
bg(s, NAVY)
dk.box(s, 0.6, 1.55, 0.9, 0.06, fill=AMBER)
T(s, 0.6, 0.75, 4.6, 0.8, [[R("StockOps", 40, WHITE, True)]])
T(s, 0.6, 1.8, 4.4, 1.3, [[R("Quản lý kho FMCG theo lô và hạn dùng, có trợ lý AI Kvis", 17, SIDE_TEXT)]], ls=1.1)
T(s, 0.6, 3.25, 4.3, 0.9, [[R("Nhập · Lưu kho · Soạn & đóng gói · Xuất kho", 11, SIDE_MUTED)],
                           [R("Một nguồn dữ liệu, năm vai trò, AI có kiểm soát", 11, SIDE_MUTED)]], sa=4)
T(s, 0.6, 4.45, 4.5, 0.3, [[R("Giới thiệu sản phẩm · 12/2026", 10, AMBER, True)]])
dk.box(s, 5.3, 1.0, 4.3, 3.2, fill=C("1B4A93"))
shot(s, "dashboard_cover.jpg", 5.45, 1.15, 4.0, 2.9, "Ảnh chụp màn hình Tổng quan của StockOps")
dk.speaker_notes(s, (
    "Chào mọi người. Hôm nay nhóm giới thiệu StockOps: một web quản lý kho cho hàng tiêu dùng nhanh (FMCG), "
    "quản lý theo lô và hạn dùng, có trợ lý AI tên Kvis.\n"
    "Ảnh bên phải là màn hình Tổng quan thật, chụp từ bản chạy thử, dữ liệu mẫu năm 2025.\n"
    "Thông điệp chính của buổi này: kho chạy theo dữ liệu, AI hỗ trợ, nhưng con người luôn là người quyết định.\n"
    "Nguồn: README.md (mô tả sản phẩm), data/README.md (dữ liệu mẫu 2025)."))

# =====================================================================
# 2. Bài toán
# =====================================================================
s = dk.add_slide(prs)
rail(s, 2, "Bài toán", "Kho FMCG mất tiền ở ba chỗ: hạn dùng, nhiệt độ và sổ sách lệch")
rows = [
    ("inv", "Hàng hết hạn nằm trên kệ",
     "Xuất sai thứ tự lô khiến hàng cận date bị bỏ quên tới khi phải hủy."),
    ("bell", "Chuỗi lạnh đứt mà không ai biết",
     "Kho mát, kho đông vượt ngưỡng nhiệt độ, phát hiện khi hàng đã hỏng."),
    ("scan", "Sổ sách lệch với thực tế",
     "Nhận thiếu, kiểm kê lệch, không truy được ai đã làm gì và vì sao."),
]
y = 0.75
for name, head, body in rows:
    card(s, RX, y, RWID, 1.05)
    ico(s, name, RX + 0.3, y + 0.33, 0.4, tile=BLUE_BG, alt=head)
    T(s, RX + 1.0, y + 0.17, RWID - 1.2, 0.35, [[R(head, 14, NAVY, True)]])
    T(s, RX + 1.0, y + 0.52, RWID - 1.2, 0.45, [[R(body, 11, INK2)]])
    y += 1.22
T(s, RX, y + 0.05, RWID, 0.5, [[R("Bảng tính và giấy tờ không trả lời được: lô nào phải xuất trước, và ai đã duyệt?",
                                  11, BLUE_D, True, True)]])
dk.speaker_notes(s, (
    "Kho hàng tiêu dùng nhanh có ba điểm đau. Một: hàng có hạn dùng, xuất sai thứ tự lô là hàng cận date bị bỏ quên. "
    "Hai: hàng lạnh, hàng đông cần nhiệt độ ổn định, vượt ngưỡng mà không biết kịp thì mất cả lô. "
    "Ba: số trên sổ lệch với số trên kệ, và khi lệch thì không biết ai làm gì.\n"
    "Slide này nêu vấn đề, không đưa số liệu thiệt hại vì nhóm chưa có số đo thực tế.\n"
    "Nguồn: knowledge/02-luu-tru-ton-kho.md, knowledge/01-nhap-hang.md (quy trình FEFO, chuỗi lạnh, kiểm kê)."))

# =====================================================================
# 3. Tầm nhìn
# =====================================================================
s = dk.add_slide(prs)
rail(s, 3, "Tầm nhìn", "Dữ liệu đúng, quy trình rõ, AI hỗ trợ — con người quyết định")
pillars = [
    ("inv", "FEFO theo lô", "Mỗi thùng hàng thuộc một lô có hạn dùng. Hệ thống tự chọn lô hết hạn trước khi soạn hàng."),
    ("user", "Đúng người, đúng việc", "Năm vai trò, mỗi vai trò chỉ thấy và làm phần việc của mình. Máy chủ chặn mặc định."),
    ("logo", "AI có kiểm soát", "Kvis đọc, giải thích, gợi ý và soạn đề xuất. Không bao giờ tự đổi tồn kho."),
]
cw = (RWID - 0.3) / 3
for i, (name, head, body) in enumerate(pillars):
    x = RX + i * (cw + 0.15)
    card(s, x, 0.75, cw, 3.25)
    dk.box(s, x, 0.75, cw, 0.07, fill=BLUE if i < 2 else AMBER)
    ico(s, name, x + 0.25, 1.15, 0.42, tile=BLUE_BG, alt=head)
    T(s, x + 0.2, 1.8, cw - 0.4, 0.7, [[R(head, 13.5, NAVY, True)]], ls=1.0)
    T(s, x + 0.2, 2.5, cw - 0.4, 1.4, [[R(body, 11, INK2)]], ls=1.1)
card(s, RX, 4.2, RWID, 0.65, fill=BLUE_BG, line=BLUE_BG)
T(s, RX + 0.2, 4.2, RWID - 0.4, 0.65,
  [[R("Quy mô thiết kế: ", 10.5, BLUE_D, True),
    R("2–10 máy trong mạng LAN, truy cập từ xa qua Cloudflare Tunnel, chạy trên 1 máy Windows.", 10.5, BLUE_D)]],
  anchor=MSO_ANCHOR.MIDDLE)
dk.speaker_notes(s, (
    "Tầm nhìn có ba trụ. FEFO: hết hạn trước, xuất trước, áp dụng theo từng lô. "
    "Phân quyền: năm vai trò Quản trị, Nhập kho, Lưu kho, Soạn hàng, Xuất kho; máy chủ chặn mọi thứ chưa được cho phép. "
    "AI có kiểm soát: trợ lý Kvis chỉ đọc và đề xuất, người có quyền mới bấm xác nhận.\n"
    "Quy mô: thiết kế cho 2 đến 10 máy trong kho, có thể mở từ xa qua Cloudflare Tunnel.\n"
    "Nguồn: docs/architecture.md ADR-013, ADR-014, ADR-005, ADR-017, ADR-018."))

# =====================================================================
# 4. Tổng quan hệ thống: ma trận role × chức năng
# =====================================================================
s = dk.add_slide(prs)
wide(s, 4, "Tổng quan hệ thống", "5 vai trò, 11 màn hình, một nguồn dữ liệu")
roles = ["Quản trị", "Nhập kho", "Lưu kho", "Soạn hàng", "Xuất kho"]
feats = [
    ("Tổng quan, Phân tích", "LLLLL", "D----"),
    ("Nhập hàng: PO, ASN/Dock, đối chiếu", "", "DDV--"),
    ("Tồn kho, Sơ đồ kho 2D/3D", "", "DVDV-"),
    ("Soạn hàng & đóng gói", "", "D--DV"),
    ("Xuất kho, ghép chuyến, e-POD", "", "D--VD"),
    ("Kvis, chat nội bộ, quét ảnh SKU", "", "DDDDD"),
]
x0, y0 = 0.5, 1.35
lw, cwid, rh = 3.3, 1.2, 0.46
for j, r in enumerate(roles):
    T(s, x0 + lw + j * cwid, y0, cwid, 0.32, [[R(r, 10.5, NAVY, True)]], align=PP_ALIGN.CENTER)
y = y0 + 0.4
for name, _, cells in feats:
    dk.box(s, x0, y, lw + cwid * 5, rh - 0.12, fill=CARD, line=LINE, line_w=0.5)
    T(s, x0 + 0.15, y, lw - 0.2, rh - 0.12, [[R(name, 10.5, INK)]], anchor=MSO_ANCHOR.MIDDLE, sa=0)
    for j, c in enumerate(cells):
        cx = x0 + lw + j * cwid + 0.2
        if c == "D":
            tag(s, cx, y + 0.04, cwid - 0.4, "Làm", BLUE, WHITE, 9, h=0.26)
        elif c == "V":
            tag(s, cx, y + 0.04, cwid - 0.4, "Xem", BLUE_BG, BLUE_D, 9, h=0.26)
        else:
            T(s, cx, y + 0.04, cwid - 0.4, 0.26, [[R("—", 10, MUTED)]], align=PP_ALIGN.CENTER, sa=0)
    y += rh
T(s, 0.5, y + 0.12, 9.0, 0.5,
  [[R("Quyền nằm trong code (wms/roles.py) và được chặn ở máy chủ. Nút trên giao diện chỉ ẩn/hiện, không phải lớp bảo vệ.",
      10, MUTED, False, True)]])
dk.speaker_notes(s, (
    "Đây là toàn cảnh: 5 vai trò ở cột, các nhóm chức năng ở hàng. Ô xanh đậm là được thao tác, ô nhạt là chỉ xem.\n"
    "Điểm đáng chú ý: Soạn hàng không xem được đơn mua (PO); Xuất kho không xem được tồn kho. Mỗi người thấy đúng việc của mình. "
    "Quyền khai báo một chỗ trong wms/roles.py, máy chủ chặn mặc định ở hàm guard(); test tự động kiểm mọi API đều đã khai quyền.\n"
    "11 màn hình: Tổng quan, Phân tích, Danh mục SKU, Nhập hàng, Sơ đồ kho, Tồn kho, Soạn & đóng gói, Xuất kho, Phối hợp, "
    "Câu hỏi thường gặp, Giới thiệu.\n"
    "Nguồn: docs/roles.md (bảng chức năng theo role), static/js/app.js (danh sách 11 trang)."))

# =====================================================================
# 5. Hành trình 1 đơn hàng
# =====================================================================
s = dk.add_slide(prs)
wide(s, 5, "Luồng nghiệp vụ", "Một thùng hàng đi qua kho: vào theo PO, ra theo FEFO")
T(s, 0.5, 1.3, 2.0, 0.3, [[R("VÀO KHO", 10, BLUE, True)]])
inb = step_row(s, 0.5, 1.6, 9.0, [
    ("PO & ASN", "Nhập kho lên lịch xe, Dock"),
    ("Dock: kiểm nhiệt, QC", "Sai nhiệt thì từ chối tại cửa"),
    ("Đối chiếu PO", "Lệch: hồ sơ DCL, không tự nhập"),
    ("Xếp kệ", "Lưu kho theo gợi ý Slotting"),
])
dk.box(s, 0.5, 2.55, 9.0, 0.62, fill=NAVY, round=True, r=0.08)
T(s, 0.7, 2.55, 8.6, 0.62,
  [[R("Tồn kho theo lô & hạn dùng ", 12.5, WHITE, True),
    R("— một nguồn số liệu duy nhất (SQLite), mọi thao tác ghi khóa và ghi sổ giao dịch", 11, SIDE_TEXT)]],
  anchor=MSO_ANCHOR.MIDDLE)
T(s, 0.5, 3.35, 2.0, 0.3, [[R("RA KHO", 10, TEAL, True)]])
outb = step_row(s, 0.5, 3.65, 9.0, [
    ("Đơn bán (SO)", "Xuất kho tạo, đọc file Excel"),
    ("Soạn FEFO", "Lô hết hạn trước lấy trước"),
    ("Đóng gói", "Scan-to-Verify, nhãn A6"),
    ("Xuất & giao", "Đối chiếu 3 chiều, QR, e-POD"),
], arrow_c=TEAL)
roles_in = ["Nhập kho", "Nhập kho", "Nhập kho", "Lưu kho"]
roles_out = ["Xuất kho", "Soạn hàng", "Soạn hàng", "Xuất kho"]
for (bx, by, bw, bh), r in zip(inb, roles_in):
    T(s, bx, by - 0.27, bw, 0.24, [[R(r, 8.5, MUTED)]], align=PP_ALIGN.RIGHT, sa=0)
for (bx, by, bw, bh), r in zip(outb, roles_out):
    T(s, bx, by + bh + 0.04, bw, 0.24, [[R(r, 8.5, MUTED)]], align=PP_ALIGN.RIGHT, sa=0)
dk.speaker_notes(s, (
    "Đi theo một thùng hàng. Vào kho: Nhập kho nhận lịch PO, lập kế hoạch ASN và Dock; tại cửa Dock kiểm nhiệt độ và QC, sai thì từ chối ngay; "
    "đối chiếu số thực giao với PO, khớp thì nhận, lệch thì lập hồ sơ DCL để Lưu kho quyết định. Lô mới nằm chờ xếp kệ tới khi Lưu kho cất theo gợi ý.\n"
    "Ở giữa là tồn kho theo lô, một nguồn số liệu duy nhất; mọi lệnh ghi đều khóa để hai người bấm cùng lúc không làm sai tồn.\n"
    "Ra kho: Xuất kho tạo đơn bán; Soạn hàng lấy theo FEFO và đóng gói có quét kiểm; Xuất kho đối chiếu 3 chiều, ghép chuyến, quét QR lên xe và xác nhận giao e-POD.\n"
    "Nguồn: docs/roles.md, docs/review-2026-11-30-pr3.md (đối chiếu lệch, xếp kệ riêng), docs/architecture.md ADR-015, ADR-023."))

# =====================================================================
# 6. Dashboard
# =====================================================================
s = dk.add_slide(prs)
rail(s, 6, "Dashboard", "Quản lý thấy KPI, cảnh báo và nhiệt độ kho trên một màn hình",
     )
shot(s, "dashboard.jpg", RX, 0.5, RWID, 2.84, "Màn hình Tổng quan: KPI, biểu đồ nhập xuất, cảnh báo",
     "Ảnh chụp bản chạy thử, dữ liệu mẫu năm 2025. Nhiệt độ lấy từ trình mô phỏng temp_sim.")
dcards = [("Nhiệt độ sống", "4 khu, cập nhật mỗi 1 giây; báo trước ≤ 15 phút khi sắp vượt ngưỡng"),
          ("Cảnh báo đang mở", "Lô cận hạn, tồn thấp, nhiệt độ; nổi lên cho Quản trị và Lưu kho"),
          ("KPI vận hành", "Tồn kho, tỷ lệ đáp ứng, OTIF, cận date, giá trị tồn")]
cw = (RWID - 0.3) / 3
for i, (t, sub) in enumerate(dcards):
    x = RX + i * (cw + 0.15)
    card(s, x, 3.75, cw, 1.1)
    dk.box(s, x, 3.75, 0.06, 1.1, fill=BLUE)
    T(s, x + 0.2, 3.75, cw - 0.3, 1.1, [[R(t, 11.5, NAVY, True)], [R(sub, 9.5, INK2)]], anchor=MSO_ANCHOR.MIDDLE, sa=2)
dk.speaker_notes(s, (
    "Màn hình Tổng quan dành cho Quản lý kho: chỉ số, biểu đồ nhập xuất và danh sách cảnh báo.\n"
    "Ô nhiệt độ ở thanh bên hỏi máy chủ mỗi 1 giây. Khi nhiệt độ một khu đang tăng, hệ thống tính số phút tới ngưỡng và báo 'sắp vượt' khi còn 15 phút hoặc ít hơn.\n"
    "Lưu ý trung thực: nhiệt độ hiện đến từ trình mô phỏng temp_sim, chưa phải cảm biến thật.\n"
    "Nguồn: docs/architecture.md ADR-021 (dự báo sớm), ADR-024 (1 giây), docs/roles.md (cảnh báo nổi cho Quản trị, Lưu kho)."))

# =====================================================================
# 7. Inbound
# =====================================================================
s = dk.add_slide(prs)
rail(s, 7, "Inbound", "Hàng về lệch PO thì lập hồ sơ — không tự nhập kho",
     ["Kiểm nhiệt độ và QC ngay tại Dock",
      "Khớp 100% mới nhận; lệch chuyển Lưu kho quyết",
      "Kvis Inbound rà PO bằng bộ luật, kèm bằng chứng"])
step_row(s, RX, 0.5, RWID, [("ASN / Dock", ""), ("Kiểm nhiệt, QC", ""), ("Đối chiếu PO", "")], h=0.46)
tag(s, RX, 1.08, RWID / 2 - 0.08, "Khớp 100% → nhận, lô chờ xếp kệ", OK_BG, OK, 9.5, h=0.3)
tag(s, RX + RWID / 2 + 0.08, 1.08, RWID / 2 - 0.08, "Lệch → hồ sơ DCL cho Lưu kho", WARN_BG, WARN, 9.5, h=0.3)
shot(s, "inbound.jpg", RX, 1.6, RWID, 2.84, "Màn hình Nhập hàng: chứng từ, lịch xe, nhận lô")
dk.speaker_notes(s, (
    "Nhập hàng có ba chốt. Một: tại Dock kiểm nhiệt độ và QC, hàng lạnh sai nhiệt có thể bị từ chối ngay. "
    "Hai: đối chiếu hàng thực giao với PO theo SKU, đơn vị, số lượng, hàng hỏng, hạn dùng, nhiệt độ. Khớp 100% thì nhận; "
    "lệch thì lập hồ sơ DCL, chuyển tổ Lưu kho quyết: nhận theo thực tế, cách ly QC hoặc từ chối cả chuyến. API nhận hàng chặn PO đang treo lệch.\n"
    "Ba: Kvis Inbound rà các PO và chỉ ra thiếu ASN, hạn dùng ngắn, trễ ETA... Đây là bộ luật xác định, chưa dùng LLM; "
    "mỗi cảnh báo có bằng chứng và hướng xử lý, và bấm 'Hoàn tất' khi vấn đề còn trong dữ liệu sẽ bị chặn.\n"
    "Nguồn: docs/review-2026-11-30-pr3.md mục 1 và 3, docs/tinh-huong-ai.md D4, wms/inbound_intelligence.py."))

# =====================================================================
# 8. Inventory
# =====================================================================
s = dk.add_slide(prs)
rail(s, 8, "Inventory", "Mỗi lô có chỗ đúng, mỗi lần lệch có nguyên nhân",
     ["Sơ đồ kho chữ U: 4 khu, 204 ô kệ, xem 2D hoặc 3D",
      "Kiểm kê lệch: gợi ý nguyên nhân, Quản lý duyệt",
      "Hàng chậm bán (SLOB) → Phiếu hủy 03-HH có duyệt"])
shot(s, "map3d.jpg", RX, 0.5, RWID, 2.84, "Sơ đồ kho 3D chữ U với kệ theo khu")
chips = [("Slotting", "ABC, FEFO, tải trọng"), ("Kiểm kê RCA", "2 chữ ký người"), ("SLOB", "giảm giá, chuyển kênh, hủy")]
cw = (RWID - 0.3) / 3
for i, (t, sub) in enumerate(chips):
    x = RX + i * (cw + 0.15)
    card(s, x, 3.75, cw, 0.95)
    T(s, x + 0.15, 3.75, cw - 0.3, 0.95, [[R(t, 11.5, NAVY, True)], [R(sub, 9.5, INK2)]], anchor=MSO_ANCHOR.MIDDLE, sa=2)
dk.speaker_notes(s, (
    "Lưu kho là nơi giữ số liệu đúng. Sơ đồ kho vẽ theo mặt bằng chữ U, 4 khu: khô, mỹ phẩm, mát, đông, tổng 204 ô kệ, xem được 2D hoặc 3D bằng Three.js.\n"
    "Xếp kệ theo gợi ý Slotting: xét nhóm ABC, FEFO, tải trọng. Kiểm kê lệch thì hệ thống đưa giả thuyết nguyên nhân (RCA), "
    "người Lưu kho chọn kết luận và Quản lý kho duyệt. Hàng chậm bán, cận hạn được gợi ý giảm giá, chuyển kênh hoặc hủy, kèm Phiếu hủy hàng Mẫu 03-HH có duyệt.\n"
    "Nguồn: docs/architecture.md ADR-012 (204 ô), docs/tinh-huong-ai.md D1–D3, docs/review-2026-11-30-pr3.md (SLOB, 03-HH)."))

# =====================================================================
# 9. Picking & Packing
# =====================================================================
s = dk.add_slide(prs)
rail(s, 9, "Picking & Packing", "Lấy đúng lô hết hạn trước, đóng đúng thứ đã soạn",
     ["Pick List: Single, Batch hoặc Zone",
      "Quét tại kệ, báo sự cố ngay khi thiếu hàng",
      "Bàn đóng gói quét kiểm, trừ vật tư, in nhãn A6"])
step_row(s, RX, 0.5, RWID, [("Pick List FEFO", "Single/Batch/Zone"), ("Quét tại kệ", "báo sự cố"),
                            ("Scan-to-Verify", "in nhãn A6")], h=0.6)
shot(s, "picking.jpg", RX, 1.35, RWID, 2.84, "Màn hình Soạn & đóng gói")
dk.speaker_notes(s, (
    "Soạn hàng nhận đơn và hệ thống chọn lô theo FEFO: lô hết hạn trước lấy trước; lô chưa xếp kệ thì không được soạn.\n"
    "Pick List có 3 kiểu: theo từng đơn, gộp nhiều đơn, hoặc theo khu. Nhân viên quét tại kệ, thiếu hàng thì báo sự cố.\n"
    "Bàn đóng gói dùng Scan-to-Verify: quét từng món để chắc đóng đúng thứ đã soạn, trừ vật tư đóng gói và in nhãn A6.\n"
    "Nguồn: docs/roles.md (Pick List, Scan-to-Verify, nhãn A6), migration 015_picking_packing.sql."))

# =====================================================================
# 10. Shipping
# =====================================================================
s = dk.add_slide(prs)
rail(s, 10, "Shipping", "Xe chỉ rời kho khi đơn, hàng và chứng từ khớp nhau",
     ["Đối chiếu 3 chiều theo % hạn dùng kênh bán",
      "Ghép chuyến LIFO, xếp Dock, quét QR lên xe",
      "Xác nhận đã giao (e-POD), phiếu trả hàng 04-TH"])
step_row(s, RX, 0.5, RWID, [("Đối chiếu 3 chiều", ""), ("Ghép chuyến LIFO", ""), ("Quét QR", ""), ("e-POD", "")], h=0.46)
shot(s, "shipping.jpg", RX, 1.15, RWID, 2.84, "Màn hình Xuất kho: đối chiếu 3 chiều chặn xuất")
card(s, RX, 4.12, RWID, 0.5, fill=BAD_BG, line=BAD_BG)
T(s, RX + 0.2, 4.12, RWID - 0.4, 0.5,
  [[R("Trong ảnh: ", 9.5, BAD, True),
    R("đơn đủ 100% số lượng nhưng lô chỉ còn 3,8% hạn dùng, kênh Đại lý/Nhà hàng cần ≥ 50% → Chặn xuất.", 9.5, BAD)]],
  anchor=MSO_ANCHOR.MIDDLE, sa=0)
T(s, RX, 4.72, RWID, 0.3, [[R("Còn mô phỏng: nhiệt độ thùng xe; mã QR in ra chưa quét được bằng máy quét thật.", 9, WARN, False, True)]])
dk.speaker_notes(s, (
    "Xuất kho đối chiếu 3 chiều đơn, hàng đã soạn và chứng từ, có xét phần trăm hạn dùng còn lại theo kênh của khách. "
    "Ghép chuyến theo LIFO: đơn giao sau xếp vào trước. Quét mã QR khi lên xe, xác nhận đã giao bằng e-POD. Có Phiếu trả hàng Mẫu 04-TH hai chiều.\n"
    "Nói rõ phần còn mô phỏng: nhiệt độ thùng xe là số mô phỏng; mã QR là hình vẽ từ mã đơn, hiện 'quét' bằng cách gõ hoặc đọc mã.\n"
    "Nguồn: docs/architecture.md ADR-023 (mục Tradeoff), docs/review-2026-11-30-pr3.md (04-TH)."))

# =====================================================================
# 11. Kvis AI
# =====================================================================
s = dk.add_slide(prs)
rail(s, 11, "Kvis AI", "Hỏi bằng tiếng Việt — Kvis tự tra số liệu theo đúng quyền người hỏi",
     ["17 tool: 13 tool đọc, tài liệu, dự báo, 2 tool đề xuất",
      "Tối đa 5 bước tra cho một câu hỏi",
      "Dưới câu trả lời ghi rõ “Đã tra: …”"])
shot(s, "kvis.jpg", RX, 0.5, 3.1, 4.35, "Khung chat Kvis trả lời câu hỏi buổi sáng, kèm dòng Đã tra")
kx, kw = RX + 3.3, RWID - 3.3
card(s, kx, 0.5, kw, 1.55)
T(s, kx + 0.18, 0.5, kw - 0.36, 1.55,
  [[R("Câu hỏi thật", 11, NAVY, True)],
   [R("“Sáng nay kho có gì cần lo?” — Kvis tự gọi 6 tool: Cảnh báo, KPI, Gợi ý đặt hàng, Đơn bán, Rà soát PO, Tồn theo lô.", 9.5, INK2)]],
  anchor=MSO_ANCHOR.MIDDLE, sa=3)
card(s, kx, 2.2, kw, 1.15)
T(s, kx + 0.18, 2.2, kw - 0.36, 1.15,
  [[R("Đúng quyền", 11, NAVY, True)],
   [R("Soạn hàng hỏi về PO → Kvis trả lời không có quyền xem.", 9.5, INK2)]], anchor=MSO_ANCHOR.MIDDLE, sa=3)
card(s, kx, 3.5, kw, 1.35, fill=BLUE_BG, line=BLUE_BG)
T(s, kx + 0.18, 3.5, kw - 0.36, 1.35,
  [[R("Bộ chấm 20 câu, LLM thật", 11, BLUE_D, True)],
   [R("deepseek-v4.1-flash đúng 14/15 câu có đáp án, trung vị 3,8 giây.", 9.5, BLUE_D)]], anchor=MSO_ANCHOR.MIDDLE, sa=3)
dk.speaker_notes(s, (
    "Kvis là trợ lý chat. Người dùng hỏi bằng tiếng Việt, Kvis tự chọn tool để tra số liệu sống: KPI, cảnh báo, tồn theo SKU, lô, khu, đơn, PO, "
    "OTIF, hiệu suất soạn hàng, nhà cung cấp, dự báo; tra tài liệu quy trình qua RAG.\n"
    "Kvis chỉ được đưa những tool mà vai trò của người hỏi có quyền; nếu model cố gọi tool ngoài quyền, máy chủ kiểm lần hai và từ chối.\n"
    "Kết quả chấm thật ngày 30/11: deepseek-v4.1-flash đúng 14 trên 15 câu có đáp án, trung vị 3,8 giây; đây là model đang dùng.\n"
    "Nguồn: wms/ai/tools.py (17 tool), docs/architecture.md ADR-022, changelog 2026-11-30, README mục 4."))

# =====================================================================
# 12–18. 13 tính năng AI (theo báo cáo reports/zalo-ai/StockOps_TinhNang_AI.pdf, 30/11/2026)
# =====================================================================
SRC_AI = "Nguồn: reports/zalo-ai/StockOps_TinhNang_AI.pdf (báo cáo Tính năng AI, 30/11/2026)"
KIND = {"LLM": (BLUE_BG, BLUE_D), "Luật": (RAISED, INK2), "Máy học": (OK_BG, OK),
        "Mới": (WARN_BG, WARN), "RAG": (BLUE_BG, BLUE_D), "Thống kê": (RAISED, INK2)}


def ktag(s, x, y, kind, w=None):
    f, k = KIND[kind]
    w = w or (0.32 + 0.075 * len(kind))
    tag(s, x, y, w, kind, f, k, 8, h=0.22)
    return w


def fhead(s, x, y, w, num, title, kinds):
    """Đầu thẻ tính năng: số thứ tự + tên + nhãn loại."""
    dk.box(s, x, y, 0.34, 0.34, fill=NAVY, round=True, r=0.08)
    T(s, x, y, 0.34, 0.34, [[R(str(num), 11, WHITE, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, sa=0)
    T(s, x + 0.44, y - 0.02, w - 0.44, 0.38, [[R(title, 12, NAVY, True)]], anchor=MSO_ANCHOR.MIDDLE, sa=0)
    tx = x + w
    for kd in reversed(kinds):
        tw = 0.32 + 0.075 * len(kd)
        tx -= tw
        ktag(s, tx, y + 0.06, kd, tw)
        tx -= 0.06


def chat(s, x, y, w, h, q, a_paras, foot_txt=None):
    """Khung ví dụ hỏi đáp: câu hỏi xanh, câu trả lời, dòng nguồn nhỏ."""
    dk.box(s, x, y, w, h, fill=BG, line=LINE, line_w=0.5, round=True, r=0.06)
    paras = [[R("Hỏi: ", 9, BLUE, True), R(q, 9, BLUE_D, True)]]
    paras += [[R(t, 9, INK2)] for t in a_paras]
    if foot_txt:
        paras.append([R(foot_txt, 8, MUTED, False, True)])
    T(s, x + 0.12, y + 0.06, w - 0.24, h - 0.12, paras, sa=2, ls=1.0)


# ---------- 12. Tổng quan 13 tính năng ----------
s = dk.add_slide(prs)
wide(s, 12, "Tính năng AI", "13 tính năng AI trên bản thật — mỗi việc trong kho có một trợ thủ")
lx = 0.5
for kd, lab in [("LLM", "mô hình ngôn ngữ"), ("Luật", "thuật toán, thống kê"), ("Máy học", "khi thắng baseline"), ("Mới", "thêm 30/11")]:
    w_ = ktag(s, lx, 1.17, kd)
    T(s, lx + w_ + 0.06, 1.15, 1.5, 0.26, [[R(lab, 8.5, MUTED)]], sa=0)
    lx += w_ + 0.06 + 1.55
feats = [
    (1, "Kvis hỏi đáp số liệu", "Tra tồn, PO, đơn, KPI theo quyền", ["LLM"]),
    (2, "Tra tài liệu quy trình", "Trả lời theo quy định, ghi nguồn", ["RAG", "Mới"]),
    (3, "Thẻ đề xuất", "Kvis gợi ý, người bấm mới chạy", ["Mới"]),
    (4, "Kvis hiểu trang đang mở", "Một trợ lý chung, biết PO đang chọn", ["Mới"]),
    (5, "Phân tích cho Quản lý", "OTIF, soạn hàng, nhà cung cấp", ["Mới"]),
    (6, "Dự báo nhu cầu", "Máy học khi thắng baseline", ["Máy học"]),
    (7, "Rà soát PO tự động", "Thiếu ASN, HSD ngắn, lệch số", ["Luật"]),
    (8, "Đọc file PO, đơn khách", "Excel, CSV, văn bản → dòng chuẩn", ["Luật"]),
    (9, "Quét nhãn bằng ảnh", "Đọc SKU, lô, HSD từ ảnh chụp", ["LLM"]),
    (10, "Lưu kho thông minh", "Ô kệ, đặt hàng lại, kiểm kê, SLOB", ["Luật"]),
    (11, "Soạn hàng theo FEFO", "Lộ trình lấy hàng, quét xác nhận", ["Luật"]),
    (12, "Xuất kho thông minh", "3 chiều, ghép chuyến, xếp cửa", ["Luật"]),
    (13, "Cảm biến báo sớm", "Còn bao nhiêu phút thì vượt ngưỡng", ["Thống kê"]),
]
cols, gx, gy = 5, 0.12, 0.12
cw = (9.0 - gx * (cols - 1)) / cols
ch = 1.12
for i, (n, t, sub, kinds) in enumerate(feats):
    x = 0.5 + (i % cols) * (cw + gx)
    y = 1.55 + (i // cols) * (ch + gy)
    card(s, x, y, cw, ch)
    T(s, x + 0.12, y + 0.08, 0.5, 0.3, [[R(f"{n:02d}", 11, BLUE, True)]], sa=0)
    tx = x + cw - 0.1
    for kd in reversed(kinds):
        tw = 0.32 + 0.075 * len(kd)
        tx -= tw
        ktag(s, tx, y + 0.1, kd, tw)
        tx -= 0.05
    T(s, x + 0.12, y + 0.4, cw - 0.24, 0.68, [[R(t, 10, NAVY, True)], [R(sub, 8.5, INK2)]], sa=1, ls=1.0)
# 2 ô còn lại: thông điệp chính
x = 0.5 + 3 * (cw + gx)
y = 1.55 + 2 * (ch + gy)
dk.box(s, x, y, cw * 2 + gx, ch, fill=NAVY, round=True, r=0.08)
T(s, x + 0.2, y, cw * 2 + gx - 0.4, ch,
  [[R("AI gợi ý, con người quyết định", 13, AMBER, True)],
   [R("1 trợ lý Kvis · 17 công cụ tra cứu · 3–11 giây/câu", 9.5, SIDE_TEXT)]], anchor=MSO_ANCHOR.MIDDLE, sa=3)
dk.speaker_notes(s, (
    "Phần tiếp theo đi nhanh qua 13 tính năng AI đang chạy trên bản thật. Màu nhãn cho biết bản chất: LLM là mô hình ngôn ngữ, "
    "Luật là thuật toán và thống kê xác định, Máy học là dự báo, Mới là phần thêm ngày 30/11.\n"
    "Ý chính: phần lớn 'AI' trong kho là luật và thuật toán có thể kiểm chứng; LLM chỉ dùng ở chỗ cần hiểu ngôn ngữ hoặc đọc ảnh.\n"
    + SRC_AI + ", trang 1–2."))

# ---------- 13. Trợ lý Kvis: tính năng 1–4 ----------
s = dk.add_slide(prs)
wide(s, 13, "Trợ lý Kvis · 1–4", "Hỏi tiếng Việt, Kvis tra số thật, trích tài liệu và soạn thẻ chờ duyệt")
bw, bh = 4.42, 1.85
boxes = [
    (1, "Hỏi đáp số liệu", ["LLM"], "SKU nào sắp hết trong tuần này?",
     ["SKU-005 Kem que socola: còn 145 thùng, đủ ~3,5 ngày.", "SKU-009 Nước mắm 750ml: còn 146 thùng, đủ ~2,2 ngày."],
     "Đã tra: Tồn theo SKU, Dự báo nhu cầu"),
    (2, "Tra tài liệu quy trình", ["RAG", "Mới"], "Kho mát lên 9 độ thì tôi phải làm gì?",
     ["Kiểm tra cửa kho, dàn lạnh, báo kỹ thuật.", "Quá 15 phút chưa về dưới 8°C: chuyển lô sang kho dự phòng."],
     "Nguồn: Lưu trữ và tồn kho › Hỏi đáp thường gặp"),
    (3, "Thẻ đề xuất cần xác nhận", ["Mới"], "Lập giúp tôi phiếu yêu cầu cho mã gấp nhất.",
     ["Thẻ: đặt 290 thùng SKU-005 → [Xác nhận] → phiếu YCMH chờ Quản lý kho duyệt."],
     "Ví dụ minh họa · bấm đúp vẫn 1 phiếu · thẻ hết hạn sau 24 giờ"),
    (4, "Hiểu trang và PO đang mở", ["Mới"], "PO này còn vướng gì? (PO-250020)",
     ["Kết luận: lệch số, cần chốt trước khi đóng PO.", "Bằng chứng: đặt 300, nhận 295 · Bước tiếp: hồ sơ lệch."],
     "Gộp 2 trợ lý cũ thành 1 · dữ liệu mẫu"),
]
for i, (n, t, kinds, q, a, f) in enumerate(boxes):
    x = 0.5 + (i % 2) * (bw + 0.16)
    y = 1.25 + (i // 2) * (bh + 0.14)
    card(s, x, y, bw, bh)
    fhead(s, x + 0.14, y + 0.12, bw - 0.28, n, t, kinds)
    chat(s, x + 0.14, y + 0.56, bw - 0.28, bh - 0.68, q, a, f)
dk.speaker_notes(s, (
    "Bốn tính năng của Kvis. Một: hỏi đáp số liệu, Kvis tự chọn công cụ, mỗi con số lấy từ hệ thống; ví dụ hỏi SKU sắp hết, Kvis tra tồn và dự báo. "
    "Hai: tra tài liệu quy trình bằng RAG, trả lời kèm tên tài liệu và mục; tài liệu không nói thì báo chưa có. "
    "Ba: thẻ đề xuất, Kvis không tự ghi dữ liệu, người có quyền bấm Xác nhận thì hệ thống kiểm lại luật rồi mới lập phiếu. "
    "Bốn: một trợ lý chung cho mọi trang; ở trang Nhập hàng, Kvis biết PO đang chọn và trả lời theo khung Kết luận, Bằng chứng, Bước tiếp theo.\n"
    + SRC_AI + ", trang 3–4. Ví dụ 3 là minh họa; ví dụ 1, 2, 4 là câu trả lời thật trên dữ liệu mẫu, đã rút gọn."))

# ---------- 14. Phân tích và dự báo: 5–6 ----------
s = dk.add_slide(prs)
wide(s, 14, "Phân tích & dự báo · 5–6", "Quản lý thấy xu hướng; model dự báo phải thắng baseline")
lw = 5.0
card(s, 0.5, 1.25, lw, 3.75)
fhead(s, 0.64, 1.37, lw - 0.28, 5, "Phân tích cho Quản lý kho", ["Mới"])
T(s, 0.64, 1.78, lw - 0.28, 0.28, [[R("Hỏi: ", 9, BLUE, True), R("OTIF mấy tuần gần đây thế nào?", 9, BLUE_D, True)]], sa=0)
otif = [("W41", 93.5), ("W42", 85.7), ("W43", 93.1), ("W44", 87.2), ("W45", 100), ("W46", 98.9), ("W47", 100), ("W48", 100)]
base_y, top_y = 4.0, 2.35        # trục: 80% ở base_y, 100% ở top_y
px0, pw = 0.8, lw - 0.6
bwid = pw / len(otif) - 0.12
for i, (wk, v) in enumerate(otif):
    bx = px0 + i * (pw / len(otif))
    hh = (v - 80) / 20 * (base_y - top_y)
    dk.box(s, bx, base_y - hh, bwid, hh, fill=AMBER if v < 90 else BLUE)
    T(s, bx - 0.1, base_y - hh - 0.24, bwid + 0.2, 0.22, [[R(f"{v:g}".replace(".", ","), 8, INK2, True)]], align=PP_ALIGN.CENTER, sa=0)
    T(s, bx - 0.1, base_y + 0.03, bwid + 0.2, 0.22, [[R(wk, 8, MUTED)]], align=PP_ALIGN.CENTER, sa=0)
dk.box(s, px0 - 0.05, base_y, pw + 0.05, 0.015, fill=LINE)
T(s, 0.64, 4.3, lw - 0.28, 0.65,
  [[R("OTIF % theo tuần, cột tính từ mốc 80%; cam = dưới 90%. ", 8.5, MUTED, False, True)],
   [R("NCC hỏng nhiều nhất: Hóa Phẩm Xanh, 3,8% hàng hỏng khi nhận.", 9, INK2)]], sa=1)
rx, rw = 0.5 + lw + 0.16, 9.0 - lw - 0.16
card(s, rx, 1.25, rw, 3.75)
fhead(s, rx + 0.14, 1.37, rw - 0.28, 6, "Dự báo nhu cầu", ["Máy học"])
T(s, rx + 0.18, 1.82, rw - 0.36, 0.3, [[R("SKU-005 Kem que socola · 7 ngày tới (thùng)", 9.5, NAVY, True)]], sa=0)
days = [54, 45, 20, 60, 0, 37, 74]
dw = (rw - 0.36 - 0.06 * 6) / 7
for i, v in enumerate(days):
    x = rx + 0.18 + i * (dw + 0.06)
    dk.box(s, x, 2.18, dw, 0.42, fill=BLUE_BG, round=True, r=0.05)
    T(s, x, 2.18, dw, 0.42, [[R(str(v), 10, BLUE_D, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, sa=0)
T(s, rx + 0.18, 2.75, rw - 0.36, 0.7,
  [[R("Tổng nhu cầu ", 9.5, INK2), R("290 thùng", 11, NAVY, True)],
   [R("Tồn khả dụng ", 9.5, INK2), R("145 thùng · đủ 3,5 ngày", 11, NAVY, True)]], sa=2)
card(s, rx + 0.14, 3.55, rw - 0.28, 1.32, fill=WARN_BG, line=WARN_BG)
T(s, rx + 0.28, 3.55, rw - 0.56, 1.32,
  [[R("Model chỉ dùng khi tốt hơn “lặp lại tuần trước”: ", 9, WARN, True), R("hiện tốt hơn 17% trên dữ liệu mẫu.", 9, WARN)],
   [R("Bản thật chưa đủ dữ liệu lịch sử → đang dùng dự báo thống kê.", 9, WARN)]], anchor=MSO_ANCHOR.MIDDLE, sa=3)
dk.speaker_notes(s, (
    "Tính năng 5, chỉ cho Quản trị: hỏi OTIF theo tuần, hiệu suất soạn hàng, nhà cung cấp giao trễ hay hàng hỏng. Ví dụ OTIF: "
    "4 tuần đầu quanh 86–93%, từ W45 lên 99–100%. Nhà cung cấp hỏng nhiều nhất là Hóa Phẩm Xanh, 3,8%.\n"
    "Tính năng 6: dự báo số thùng xuất mỗi ngày của từng SKU và số ngày còn đủ hàng. Model máy học chỉ được dùng khi tốt hơn cách "
    "'lặp lại tuần trước' trên 28 ngày gần nhất; hiện tốt hơn 17% (MAE 47,5 so với 57,2). Nói rõ: đó là dữ liệu mẫu; bản thật chưa đủ dữ liệu nên đang dùng dự báo thống kê.\n"
    + SRC_AI + ", trang 5. Số OTIF là số thật trên dữ liệu mẫu."))

# ---------- 15. Nhập hàng: 7–9 ----------
s = dk.add_slide(prs)
wide(s, 15, "Nhập hàng · 7–9", "Bắt lỗi PO trước khi xe tới, đọc file và nhãn thay cho gõ tay")
cw3 = (9.0 - 0.32) / 3
for i in range(3):
    card(s, 0.5 + i * (cw3 + 0.16), 1.25, cw3, 3.75)
x = 0.5
fhead(s, x + 0.14, 1.37, cw3 - 0.28, 7, "Rà soát PO", ["Luật"])
T(s, x + 0.14, 1.8, cw3 - 0.28, 0.6, [[R("Tìm thiếu ASN, HSD quá ngắn, trễ ETA, lệch số. Người nhập kho bấm Tiếp nhận hoặc Bỏ qua.", 9, INK2)]], sa=0)
for j, (t, sub, fill, ink) in enumerate([
        ("PO-2026-089 · HSD còn 41%", "Hàng mát cần tối thiểu 60% hạn dùng", BAD_BG, BAD),
        ("PO-250020 · nhận 295 / đặt 300", "Mức trung bình · chốt lệch với NCC", WARN_BG, WARN)]):
    yy = 2.55 + j * 0.85
    dk.box(s, x + 0.14, yy, cw3 - 0.28, 0.72, fill=fill, round=True, r=0.06)
    T(s, x + 0.26, yy, cw3 - 0.52, 0.72, [[R(t, 9.5, ink, True)], [R(sub, 8.5, ink)]], anchor=MSO_ANCHOR.MIDDLE, sa=1)
T(s, x + 0.14, 4.3, cw3 - 0.28, 0.5, [[R("Dữ liệu mẫu: 34/446 PO lệch số", 8.5, MUTED, False, True)]], sa=0)
x = 0.5 + cw3 + 0.16
fhead(s, x + 0.14, 1.37, cw3 - 0.28, 8, "Đọc file đơn hàng", ["Luật"])
T(s, x + 0.14, 1.8, cw3 - 0.28, 0.6, [[R("Dán văn bản hoặc tải Excel, CSV; chuẩn hóa mã SKU, kiểm sức chứa hoặc đủ tồn trước khi tạo.", 9, INK2)]], sa=0)
dk.box(s, x + 0.14, 2.55, cw3 - 0.28, 0.55, fill=BG, line=LINE, line_w=0.5, round=True, r=0.06)
T(s, x + 0.24, 2.55, cw3 - 0.48, 0.55, [[R("“mi tom chua cay 120 thung, nuoc mam 750 40 thung”", 8.5, INK2, False, True)]], anchor=MSO_ANCHOR.MIDDLE, sa=0)
T(s, x + 0.14, 3.12, cw3 - 0.28, 0.25, [[R("↓ tách và chuẩn hóa", 8.5, BLUE, True)]], align=PP_ALIGN.CENTER, sa=0)
for j, (sku, name, qty) in enumerate([("SKU-001", "Mì gói tôm chua cay", "120"), ("SKU-009", "Nước mắm 750ml", "40")]):
    yy = 3.42 + j * 0.52
    dk.box(s, x + 0.14, yy, cw3 - 0.28, 0.42, fill=CARD, line=LINE, line_w=0.5, round=True, r=0.05)
    T(s, x + 0.24, yy, cw3 - 1.1, 0.42, [[R(sku + "  ", 8.5, BLUE_D, True), R(name, 8.5, INK2)]], anchor=MSO_ANCHOR.MIDDLE, sa=0)
    T(s, x + cw3 - 0.95, yy, 0.4, 0.42, [[R(qty, 9, NAVY, True)]], align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, sa=0)
    tag(s, x + cw3 - 0.5, yy + 0.1, 0.3, "đủ", OK_BG, OK, 8, h=0.22)
x = 0.5 + 2 * (cw3 + 0.16)
fhead(s, x + 0.14, 1.37, cw3 - 0.28, 9, "Quét nhãn ảnh", ["LLM"])
T(s, x + 0.14, 1.8, cw3 - 0.28, 0.6, [[R("Chụp nhãn thùng, phiếu nhập bằng webcam hoặc điện thoại; đọc SKU, lô, HSD, số PO rồi đối chiếu kho.", 9, INK2)]], sa=0)
for j, (k, v, ok) in enumerate([("SKU-014", "khớp", True), ("Lô L2611-07", "khớp", True), ("HSD 18/03/2027", "", None), ("PO-2026-089", "đang chờ", False)]):
    yy = 2.55 + j * 0.52
    dk.box(s, x + 0.14, yy, cw3 - 0.28, 0.42, fill=CARD, line=LINE, line_w=0.5, round=True, r=0.05)
    T(s, x + 0.24, yy, cw3 - 1.2, 0.42, [[R(k, 9, NAVY, True)]], anchor=MSO_ANCHOR.MIDDLE, sa=0)
    if v:
        tag(s, x + cw3 - 1.0, yy + 0.1, 0.8, v, OK_BG if ok else WARN_BG, OK if ok else WARN, 8, h=0.22)
T(s, x + 0.14, 4.6, cw3 - 0.28, 0.3, [[R("Ví dụ minh họa", 8.5, MUTED, False, True)]], sa=0)
dk.speaker_notes(s, (
    "Nhập hàng có ba tính năng. Bảy: rà soát toàn bộ PO bằng luật, tìm thiếu ASN, hạn dùng quá ngắn, trễ ETA, lệch số; mỗi vấn đề có mức độ và bằng chứng. "
    "Tám: dán văn bản hoặc tải Excel, CSV, hệ thống tách thành dòng, chuẩn hóa mã SKU và kiểm sức chứa hoặc đủ tồn trước khi tạo. "
    "Chín: quét nhãn bằng ảnh, model nhìn ảnh đọc SKU, mã vạch, lô, HSD, số PO rồi đối chiếu ngay với kho.\n"
    + SRC_AI + ", trang 6. Ví dụ 7–9 là minh họa trên dữ liệu mẫu."))

# ---------- 16. Lưu kho và soạn hàng: 10–11 ----------
s = dk.add_slide(prs)
wide(s, 16, "Lưu kho & soạn hàng · 10–11", "Mỗi gợi ý kèm lý do; lô hết hạn trước luôn được lấy trước")
lw = 5.4
card(s, 0.5, 1.25, lw, 3.75)
fhead(s, 0.64, 1.37, lw - 0.28, 10, "Lưu kho thông minh", ["Luật"])
tools4 = [("Gợi ý ô kệ", "Sữa chua mới → CHL-04, tầng thấp gần cửa xuất: nhóm A, đúng 2–8°C."),
          ("Đặt hàng lại (ROP)", "SKU-009 chạm điểm đặt: mua 120 thùng, đã trừ hàng đang về."),
          ("Kiểm kê theo rủi ro", "Chọn 10 ô nên đếm hôm nay theo 6 yếu tố: giá trị, tần suất, lỗi cũ…"),
          ("Hàng chậm bán (SLOB)", "Dầu gội tồn 180 ngày: gợi ý khuyến mãi hoặc trả NCC.")]
tw4 = (lw - 0.28 - 0.12) / 2
for i, (t, sub) in enumerate(tools4):
    x = 0.64 + (i % 2) * (tw4 + 0.12)
    y = 1.85 + (i // 2) * 1.2
    dk.box(s, x, y, tw4, 1.08, fill=BG, line=LINE, line_w=0.5, round=True, r=0.06)
    T(s, x + 0.12, y + 0.06, tw4 - 0.24, 0.96, [[R(t, 10, NAVY, True)], [R(sub, 8.5, INK2)]], sa=2, ls=1.0)
T(s, 0.64, 4.3, lw - 0.28, 0.6, [[R("Kiểm kê lệch: gợi ý nguyên nhân (xuất nhầm lô, nhập thiếu…), cấp duyệt theo giá trị chênh lệch.", 8.5, MUTED, False, True)]], sa=0)
rx, rw = 0.5 + lw + 0.16, 9.0 - lw - 0.16
card(s, rx, 1.25, rw, 3.75)
fhead(s, rx + 0.14, 1.37, rw - 0.28, 11, "Soạn hàng FEFO", ["Luật"])
T(s, rx + 0.14, 1.8, rw - 0.28, 0.5, [[R("Hàng khô trước, hàng lạnh lấy cuối; đóng gói quét mã bắt sai SKU, sai lô.", 9, INK2)]], sa=0)
stops = [("DRY-12", "Mì gói, lô L2401 (HSD sớm nhất)"), ("COS-03", "Dầu gội, đóng kiện riêng khỏi thực phẩm"), ("CHL-07", "Chặng lạnh, lấy cuối · sữa chua")]
for i, (b, d) in enumerate(stops):
    y = 2.45 + i * 0.75
    dk.box(s, rx + 0.18, y + 0.12, 0.36, 0.36, fill=TEAL if i < 2 else BLUE, round=True, r=0.18)
    T(s, rx + 0.18, y + 0.12, 0.36, 0.36, [[R(str(i + 1), 10, WHITE, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, sa=0)
    T(s, rx + 0.64, y, rw - 0.82, 0.62, [[R(b, 10, NAVY, True)], [R(d, 8.5, INK2)]], anchor=MSO_ANCHOR.MIDDLE, sa=1, ls=1.0)
T(s, rx + 0.14, 4.6, rw - 0.28, 0.3, [[R("Ví dụ minh họa · phiếu soạn 3 điểm dừng", 8.5, MUTED, False, True)]], sa=0)
dk.speaker_notes(s, (
    "Mười: bốn công cụ cho Lưu kho, mỗi kết quả kèm lý do để người quyết: gợi ý ô kệ, đặt hàng lại theo ROP, chọn ô kiểm kê theo rủi ro, và hàng chậm bán. "
    "Kiểm kê lệch thì gợi ý nguyên nhân và cấp duyệt theo giá trị chênh lệch.\n"
    "Mười một: FEFO bắt buộc trong lõi hệ thống; lộ trình lấy hàng chia chặng theo khu, hàng khô trước, hàng lạnh lấy cuối; đóng gói quét mã bắt sai SKU, sai lô.\n"
    + SRC_AI + ", trang 7. Ví dụ là minh họa."))

# ---------- 17. Xuất kho và cảm biến: 12–13 ----------
s = dk.add_slide(prs)
wide(s, 17, "Xuất kho & cảm biến · 12–13", "Xe đúng cửa, đúng giờ; kho sắp quá nhiệt được báo trước")
lw = 5.4
card(s, 0.5, 1.25, lw, 3.75)
fhead(s, 0.64, 1.37, lw - 0.28, 12, "Xuất kho thông minh", ["Luật"])
ship4 = [("Đối chiếu 3 chiều", "Đủ 100% số lượng, đạt % hạn dùng theo kênh (siêu thị 65%), đủ chứng từ."),
         ("Ghép chuyến", "Gộp đơn cùng tuyến, cùng nhiệt độ; xếp tải LIFO."),
         ("Xếp cửa xuất", "Cửa X1–X4, khung 06:00–18:00; ưu tiên đơn gần hạn, hàng lạnh."),
         ("Nhiệt thùng xe", "Phân biệt mở cửa dỡ hàng với hỏng máy lạnh (số mô phỏng).")]
for i, (t, sub) in enumerate(ship4):
    x = 0.64 + (i % 2) * (tw4 + 0.12)
    y = 1.85 + (i // 2) * 1.2
    dk.box(s, x, y, tw4, 1.08, fill=BG, line=LINE, line_w=0.5, round=True, r=0.06)
    T(s, x + 0.12, y + 0.06, tw4 - 0.24, 0.96, [[R(t, 10, NAVY, True)], [R(sub, 8.5, INK2)]], sa=2, ls=1.0)
T(s, 0.64, 4.3, lw - 0.28, 0.6, [[R("Ví dụ: chuyến Q9 3 đơn lạnh → cửa X2 lúc 06:30, ưu tiên lạnh; Q1 5 đơn khô → X1 lúc 08:00.", 8.5, MUTED, False, True)]], sa=0)
rx, rw = 0.5 + lw + 0.16, 9.0 - lw - 0.16
card(s, rx, 1.25, rw, 3.75, fill=NAVY, line=NAVY)
T(s, rx + 0.2, 1.37, rw - 0.4, 0.34, [[R("13 · Cảm biến báo sớm", 12, WHITE, True)]], sa=0)
T(s, rx + 0.2, 1.85, rw - 0.4, 0.8, [[R("7,4°C", 34, AMBER, True)]], sa=0)
T(s, rx + 0.2, 2.7, rw - 0.4, 0.5, [[R("Kho mát CHL đang tăng 0,12°C mỗi phút", 10, SIDE_TEXT)]], sa=0)
dk.box(s, rx + 0.2, 3.2, rw - 0.4, 0.55, fill=AMBER, round=True, r=0.06)
T(s, rx + 0.2, 3.2, rw - 0.4, 0.55, [[R("Còn khoảng 5 phút chạm 8°C", 11.5, NAVY, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, sa=0)
T(s, rx + 0.2, 3.9, rw - 0.4, 1.0,
  [[R("Cảm biến gửi mỗi giây; mất tín hiệu quá 60 giây thì bỏ dự báo.", 9, SIDE_TEXT)],
   [R("Hiện số đến từ trình mô phỏng temp_sim.", 8.5, SIDE_MUTED, False, True)]], sa=3)
dk.speaker_notes(s, (
    "Mười hai: xuất kho đối chiếu 3 chiều theo phần trăm hạn dùng của kênh, ghép chuyến cùng tuyến cùng nhiệt độ, xếp cửa X1 đến X4 theo khung giờ, "
    "ưu tiên đơn gần hạn và hàng lạnh. Nhiệt thùng xe phân biệt mở cửa dỡ hàng với hỏng máy lạnh; số này hiện là mô phỏng.\n"
    "Mười ba: từ tốc độ tăng nhiệt, hệ thống tính còn bao nhiêu phút thì chạm ngưỡng và báo trước: 7,4 độ, tăng 0,12 độ mỗi phút, còn khoảng 5 phút chạm 8 độ.\n"
    + SRC_AI + ", trang 8. Ví dụ là minh họa; nhiệt độ kho hiện lấy từ trình mô phỏng temp_sim."))

# ---------- 18. Nguyên tắc an toàn + công nghệ ----------
s = dk.add_slide(prs)
wide(s, 18, "Nguyên tắc an toàn", "AI gợi ý, con người quyết định — 6 nguyên tắc áp cho mọi tính năng")
rules = [("Không tự ghi dữ liệu", "Công cụ Kvis chỉ đọc; thẻ đề xuất chỉ chạy khi người có quyền bấm Xác nhận."),
         ("Đúng quyền", "Kvis chỉ tra dữ liệu vai trò người hỏi được xem; ngoài quyền thì báo không có quyền."),
         ("Không bịa số", "Mỗi con số lấy từ công cụ trong lượt đó; quy trình trả lời theo tài liệu, ghi nguồn."),
         ("Luật kho ở lõi", "FEFO, chặn tồn âm, sức chứa, nhiệt độ luôn kiểm lại, kể cả khi AI đề xuất."),
         ("Máy học phải thắng", "Tốt hơn cách đơn giản trên 28 ngày gần nhất mới dùng; không thì dùng thống kê."),
         ("Mất mạng vẫn chạy", "Tra tài liệu chuyển sang tìm từ khóa; thuật toán kho không cần mạng.")]
rw3 = (9.0 - 0.32) / 3
for i, (t, sub) in enumerate(rules):
    x = 0.5 + (i % 3) * (rw3 + 0.16)
    y = 1.25 + (i // 3) * 1.25
    card(s, x, y, rw3, 1.13)
    dk.box(s, x, y, 0.07, 1.13, fill=BLUE)
    T(s, x + 0.2, y + 0.08, rw3 - 0.32, 1.0, [[R(f"{i + 1}  ", 11, AMBER, True), R(t, 11, NAVY, True)], [R(sub, 9, INK2)]], sa=2, ls=1.0)
T(s, 0.5, 3.85, 4, 0.26, [[R("Công nghệ", 10, BLUE, True)]], sa=0)
tech = [("Trợ lý Kvis", "deepseek-v4.1-flash qua OpenRouter"), ("Tra tài liệu", "bge-m3 + BM25"),
        ("Quét ảnh", "gemini-2.5-flash"), ("Dự báo", "HistGradientBoosting"), ("Nền tảng", "Flask + SQLite")]
tw5 = (9.0 - 0.12 * 4) / 5
for i, (t, sub) in enumerate(tech):
    x = 0.5 + i * (tw5 + 0.12)
    dk.box(s, x, 4.15, tw5, 0.85, fill=BLUE_BG, round=True, r=0.06)
    T(s, x + 0.1, 4.15, tw5 - 0.2, 0.85, [[R(t, 9.5, BLUE_D, True)], [R(sub, 8.5, INK2)]], anchor=MSO_ANCHOR.MIDDLE, sa=1, ls=1.0)
dk.speaker_notes(s, (
    "Sáu nguyên tắc áp cho mọi tính năng AI: không tự ghi dữ liệu, đúng quyền, không bịa số, luật kho nằm ở lõi, máy học phải thắng cách đơn giản mới được dùng, "
    "và mất mạng vẫn chạy.\n"
    "Công nghệ: Kvis dùng deepseek-v4.1-flash qua OpenRouter với vòng lặp tự viết; tra tài liệu bằng embedding bge-m3 kết hợp BM25; quét ảnh bằng gemini-2.5-flash; "
    "dự báo bằng HistGradientBoosting; nền tảng Flask và SQLite.\n"
    + SRC_AI + ", trang 9."))

# =====================================================================
# 19. Kết luận + nhóm
# =====================================================================
s = dk.add_slide(prs)
bg(s, NAVY)
dk.box(s, 0.6, 0.62, 0.9, 0.06, fill=AMBER)
T(s, 0.6, 0.8, 8.8, 1.2, [[R("Kho chạy theo dữ liệu. AI đứng cạnh, không đứng thay con người.", 24, WHITE, True)]], ls=1.05)
vals = [("Đúng hàng", "FEFO theo lô, chặn tồn âm, khóa ghi"),
        ("Đúng người", "5 role, chặn quyền ở máy chủ, vết kiểm toán"),
        ("Đúng mức AI", "đọc, gợi ý, soạn đề xuất; người quyết")]
cw = (8.8 - 0.4) / 3
for i, (t, sub) in enumerate(vals):
    x = 0.6 + i * (cw + 0.2)
    dk.box(s, x, 2.25, cw, 1.0, fill=C("1B4A93"), round=True, r=0.08)
    T(s, x + 0.2, 2.25, cw - 0.4, 1.0, [[R(t, 14, AMBER, True)], [R(sub, 10, SIDE_TEXT)]], anchor=MSO_ANCHOR.MIDDLE, sa=3)
T(s, 0.6, 3.6, 4.0, 0.3, [[R("Nhóm thực hiện", 10, SIDE_MUTED, True)]])
team = ["Đặng Thùy Dương", "Nguyễn Khắc Minh Khôi", "Vũ Trọng Minh", "Nguyễn Dương Đại Nam", "Hồ Tấn Tài"]
T(s, 0.6, 3.92, 8.8, 0.4, [[R("   ·   ".join(team), 11, WHITE, True)]], sa=0)
T(s, 0.6, 4.5, 6, 0.4, [[R("Cảm ơn — mời đặt câu hỏi", 14, AMBER, True)]])
dk.speaker_notes(s, (
    "Tóm lại, StockOps mang ba giá trị: đúng hàng nhờ FEFO và luật lõi có khóa; đúng người nhờ phân quyền chặn ở máy chủ và vết kiểm toán; "
    "đúng mức AI: Kvis đọc, gợi ý, soạn đề xuất, còn quyết định là của con người.\n"
    "Cảm ơn mọi người. Nếu có thời gian, nhóm demo theo kịch bản 10 phút trong docs/tinh-huong-ai.md mục 5.\n"
    "Nguồn: static/js/features/about.js (danh sách thành viên)."))

# ---------- Kiểm tra hình học trước khi lưu ----------
dk.lint_layout(prs, verbose=True)
prs.save(str(OUT))
print("Đã lưu", OUT)
