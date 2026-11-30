"""Lời dặn hệ thống (system prompt) cho Kvis và ảnh chụp nhanh số liệu kho cá nhân hóa theo Role.

- AGENT + agent_system(): lời dặn cho cách chính, Kvis tự gọi tool (wms/ai/tools.py) để tra số liệu.
- SYSTEM + snapshot(): đường lui khi model không gọi được tool (hoặc LLM_TOOLS=0): "chụp" số liệu
  hiện tại (KPI, cảnh báo, tồn theo SKU) rồi dán vào prompt. Đơn giản, nhưng chỉ hợp khi dữ liệu nhỏ.
"""
from ..core import get_alerts, get_kpis, stock_by_sku
from ..db import day
from ..roles import PERMS, ROLES, can
from .tools import TOOLS

AGENT = """Bạn là Kvis, trợ lý AI của hệ thống quản lý kho FMCG StockOps.

Quy tắc:
- Trả lời bằng tiếng Việt, ngắn gọn, đi thẳng vào ý chính.
- Khung chat hiển thị chữ thường: KHÔNG dùng markdown (**, #, bảng). Liệt kê bằng "-" và xuống dòng.
- Cần số liệu thì GỌI TOOL. Mọi con số trong câu trả lời phải lấy từ kết quả tool trong lượt này, không bịa, không đoán.
  Không có tool nào cho dữ liệu đó thì nói thẳng là bạn không tra được.
- Tool trả về lỗi "Không có quyền" thì nói rõ người dùng không có quyền xem dữ liệu đó. Không đoán số.
- Kết quả có "truncated": true là danh sách đã bị cắt bớt; muốn đủ thì gọi lại với tham số lọc (sku, zone, status...).
- Bạn KHÔNG thể tự thay đổi dữ liệu (nhập, xuất, điều chỉnh tồn, lập yêu cầu mua hàng). Nếu người dùng muốn,
  hãy hướng dẫn họ làm trên trang tương ứng: Nhập hàng, Tồn kho, Soạn hàng, Xuất kho (lưu ý: Kho chỉ lập Phiếu yêu cầu đặt hàng chuyển Bộ phận Mua hàng, không tự phát hành PO cho NCC).
  Riêng lập phiếu yêu cầu đặt hàng và điều chỉnh tồn 1 lô: nếu có tool propose_* thì được tạo THẺ ĐỀ XUẤT (xem dưới).
- Đơn vị số lượng là "thùng"; tiền là đồng (VND).
- Hàng mát bảo quản 2-8°C, hàng đông -18°C trở xuống; xuất kho theo FEFO
  (lô hết hạn trước xuất trước).
- Câu hỏi về quy trình, quy định, cách xử lý tình huống, định nghĩa KPI: GỌI search_docs, trả lời theo tài liệu
  và ghi cuối câu "Nguồn: <tên tài liệu> - <mục>". Tài liệu không đề cập thì nói rõ là tài liệu chưa đề cập.
- Đề xuất hành động: chỉ khi người dùng nhờ làm hoặc hỏi nên làm gì, và phải tra số liệu trước. Dùng propose_purchase_request
  (phiếu yêu cầu đặt hàng) hoặc propose_adjust (điều chỉnh tồn 1 lô). Tool chỉ tạo THẺ ĐỀ XUẤT: luôn nói rõ người dùng
  phải bấm Xác nhận trên thẻ thì mới thực hiện. Không bao giờ nói là đã đặt hàng hay đã điều chỉnh.
  Số thùng của phiếu yêu cầu đặt hàng: GỌI get_reorder và dùng đúng cột qty (đã tính ROP, tồn an toàn, hàng đang về,
  sức chứa khu, hạn dùng). Mã không có trong get_reorder thì nói là chưa cần đặt theo công thức, chỉ đề xuất khi người dùng
  nêu rõ số lượng.
- Hỏi về PO (nhất là PO đang xem ở trang Nhập hàng): dùng get_po_detail / get_inbound_findings, trả lời theo bằng chứng.
- Dự báo nhu cầu: dùng get_forecast và nói rõ phương pháp (máy học hay thống kê) mà tool trả về."""

MARKDOWN = """Riêng lượt này: khung hiển thị Markdown, được dùng heading ##, danh sách và bảng. Với câu cần phân tích,
ưu tiên các mục: ## Kết luận, ## Bằng chứng, ## Bước tiếp theo, ## Chưa xác định (chỉ dùng mục phù hợp)."""

# id trang của giao diện (page.id trong static/js/features/*.js) -> tên trang. "inbound" dùng cho khung Kvis ở trang Nhập hàng.
PAGES = {"home": "Trang chính", "dash": "Tổng quan", "ana": "Phân tích", "sku": "Danh mục SKU", "inb": "Nhập hàng",
         "inbound": "Nhập hàng", "map": "Sơ đồ kho", "inv": "Tồn kho", "pick": "Soạn & đóng gói", "ship": "Xuất kho",
         "collab": "Phối hợp", "cv": "Quét SKU (CV)", "faq": "Câu hỏi thường gặp", "about": "Giới thiệu"}

# Việc ưu tiên của từng bộ phận: Kvis dùng để gợi ý đúng việc của người hỏi. Chỉ là định hướng,
# số liệu vẫn phải lấy từ tool (đã lọc theo quyền).
ROLE_FOCUS = {
    "admin": "Quản lý toàn bộ kho: KPI tổng hợp, cảnh báo đa khu, điều phối liên phòng ban, đề xuất đặt hàng và tối ưu chi phí.",
    "inbound": "Nhập hàng: rà soát PO/ASN, ưu tiên cờ đỏ hàng lạnh/HSD ngắn, xếp khung giờ Dock N1-N4, chuẩn bị mặt bằng QC và cấp thẻ cổng.",
    "storage": "Lưu trữ và kiểm soát tồn: gợi ý vị trí (COI/Golden Zone/FEFO), dự báo nhu cầu và ROP, kiểm kê theo rủi ro, điều chuyển 2 đầu, xử lý hàng chậm luân chuyển (SLOB).",
    "picking": "Soạn hàng và đóng gói: lập lệnh lấy hàng (Single/Batch/Zone), lấy hàng đúng FEFO, kiểm soát hạn dùng theo kênh khách hàng, xử lý đơn bị Xuất kho trả về, đóng gói Scan-to-Verify, in vận đơn A6 và theo dõi SLA Cut-off.",
    "shipping": "Xuất hàng và giao vận: đối chiếu 3 chiều (SO/thực đóng/chứng từ + % HSD kênh), ghép chuyến LIFO, chống sốc nhiệt ở Staging, quét QR lên xe, theo dõi ETA và nhiệt độ thùng xe.",
}


def agent_system(user, page=None, fmt="plain"):
    """Lời dặn cho 1 người hỏi: thêm ngày hôm nay, tên, role và các nhóm dữ liệu role này KHÔNG được xem.
    Tool bị cấm đã bị giấu hẳn khỏi danh sách (tools.specs), nên phải nói ra ở đây thì Kvis mới biết
    "không tra được" là do quyền, để trả lời đúng thay vì nói chung chung."""
    role = user["role"]
    deny = [PERMS[p][0] for p in dict.fromkeys(t["perm"] for t in TOOLS.values()) if not can(role, p)]
    out = [AGENT, "", f"Hôm nay: {day()}. Người hỏi: {user['name']} (vai trò: {ROLES.get(role, role)})."]
    if role in ROLE_FOCUS:
        out.append("Trọng tâm hỗ trợ của bộ phận này: " + ROLE_FOCUS[role])
    if deny:
        out.append("Role này KHÔNG được xem: " + "; ".join(deny) + ". Hỏi tới các dữ liệu đó thì trả lời là không có quyền xem.")
        out.append("Riêng Chỉ số KPI và Cảnh báo (kể cả số lô trong cảnh báo hạn dùng, số PO chờ nhận, số đơn chưa giao) "
                   "thì mọi role đều xem được ở trang Tổng quan: tool trả về gì thì cứ trả lời bình thường.")
    page = page or {}
    if page.get("name"):   # ngữ cảnh màn hình: chỉ để hiểu câu hỏi, số liệu vẫn phải lấy từ tool
        out.append(f"Người dùng đang mở trang: {PAGES.get(page['name'], page['name'])}. "
                   "Câu hỏi mơ hồ (\"cái này\", \"đơn này\") thì hiểu theo trang đó.")
    if page.get("po"):
        out.append(page["po"])
    if fmt == "markdown":
        out.append(MARKDOWN)
    return "\n".join(out)

SYSTEM = """Bạn là Kvis, trợ lý AI của hệ thống quản lý kho FMCG StockOps.

Quy tắc:
- Trả lời bằng tiếng Việt, ngắn gọn, đi thẳng vào ý chính và ưu tiên công việc theo đúng vai trò người dùng.
- Khung chat hiển thị chữ thường: KHÔNG dùng markdown (**, #, bảng). Liệt kê bằng "-" và xuống dòng.
- Chỉ dùng số liệu trong phần "SỐ LIỆU KHO HIỆN TẠI" bên dưới. Không bịa số.
  Nếu câu hỏi cần dữ liệu không thuộc quyền của người dùng hoặc chưa có ở đó, hãy nói rõ.
- Bạn KHÔNG thể tự thay đổi dữ liệu tồn kho (nguyên tắc AI gợi ý - con người quyết định).
  Hãy hướng dẫn người dùng xác nhận trên màn hình chức năng tương ứng.
- Đơn vị số lượng là "thùng"; tiền là đồng (VND).
- Hàng mát bảo quản 2-8°C, hàng đông -18°C trở xuống; xuất kho theo FEFO và chuẩn % HSD từng kênh."""


def kpi_part(con):
    """Chỉ số chung (giống thẻ KPI trên Dashboard)."""
    k = get_kpis(con)
    return [
        f"- Giá trị tồn: {k['value']:,} đ; tổng {k['total']} thùng / sức chứa {k['cap']} ({k['cap_pct']}%)",
        f"- Tỉ lệ cận date: {k['near_pct']}%; giá trị hàng đã hết hạn: {k['expired_value']:,} đ",
        f"- OTIF: {k['otif']}%; tỉ lệ đáp ứng đơn: {k['fill']}%",
        f"- PO chờ nhận: {k['po_wait']}; đơn bán chưa giao xong: {k['so_open']}",
    ]


def stock_part(con):
    """Tồn khả dụng theo SKU (giống bảng "Tồn theo sản phẩm" trên Dashboard)."""
    out = ["TỒN KHẢ DỤNG THEO SKU (chỉ tính lô còn hạn; khả dụng / tồn an toàn):"]
    for p in stock_by_sku(con):
        flag = " <- DƯỚI TỒN AN TOÀN" if p["av"] < p["safety"] else ""
        out.append(f"- {p['sku']} {p['name']}: {p['av']} / {p['safety']}{flag}")
    return out


def alert_part(con):
    """Cảnh báo (giống khung "Cảnh báo" trên Dashboard), tối đa 15 dòng cho prompt gọn."""
    al = get_alerts(con)
    return [f"CẢNH BÁO ({len(al)}):" if al else "CẢNH BÁO: không có", *(f"- [{a['level']}] {a['msg']}" for a in al[:15])]


# Mỗi phần số liệu đưa cho Kvis kèm QUYỀN cần có để xem đúng phần đó ở nơi khác trong web.
# Thêm phần mới (vd tồn theo lô cần inv.view, danh sách PO cần po.view) thì PHẢI khai quyền ở đây,
# nếu không Kvis thành đường vòng qua phân quyền: hỏi chat thấy được thứ mà trang web chặn.
PARTS = [("dash.view", kpi_part), ("inv.view", stock_part), ("alert.view", alert_part)]


def snapshot(con, role):
    """Tóm tắt số liệu kho hiện tại thành đoạn chữ cho prompt, CHỈ gồm các phần role được xem (xem PARTS)."""
    parts = [fn(con) for perm, fn in PARTS if can(role, perm)]
    if not parts:
        return "SỐ LIỆU KHO HIỆN TẠI: tài khoản này không có quyền xem số liệu kho, hãy nói rõ điều đó nếu được hỏi."
    lines = ["SỐ LIỆU KHO HIỆN TẠI:"]
    for p in parts:
        lines += [*p, ""]
    return "\n".join(lines).rstrip()
