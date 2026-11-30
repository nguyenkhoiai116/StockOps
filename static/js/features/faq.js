// Feature: Câu hỏi thường gặp, tổng hợp từ rule doc và các tình huống sử dụng phổ biến.
import { esc } from "../core.js";

const groups = [
  {
    name: "Bắt đầu sử dụng",
    items: [
      ["StockOps dùng để làm gì?", "StockOps là hệ thống quản lý kho theo lô và hạn dùng, hỗ trợ theo dõi nhập, lưu kho, soạn hàng, xuất hàng, cảnh báo và báo cáo vận hành."],
      ["Tôi cần làm gì khi mới đăng nhập?", "Bạn có thể bắt đầu từ Trang chính, sau đó chọn chức năng phù hợp với vai trò. Nếu chưa rõ quyền của mình, hãy liên hệ quản trị viên."],
      ["Dữ liệu của tôi có được cập nhật ngay không?", "Các chỉ số vận hành được đọc từ hệ thống kho. Những màn hình theo dõi trực tiếp tự làm mới định kỳ; bạn có thể tải lại trang nếu cần kiểm tra ngay."],
    ],
  },
  {
    name: "Nhập hàng và tồn kho",
    items: [
      ["StockOps có quản lý theo hạn dùng không?", "Có. Hàng được theo dõi theo lô và hạn sử dụng; khi soạn hàng, hệ thống ưu tiên lô hết hạn trước (FEFO) để giảm rủi ro hàng quá hạn."],
      ["Vì sao không thể xuất quá số lượng tồn?", "Hệ thống luôn chặn tồn âm. Cần kiểm tra lại số lượng thực tế, các đơn đang giữ hàng và những lô chưa được nhận hoàn tất trước khi xuất."],
      ["Tôi nên làm gì khi hàng nhận thực tế lệch chứng từ?", "Ghi nhận số lượng thực tế và đối chiếu với chứng từ. Các trường hợp lệch cần được xử lý theo quy trình phê duyệt/đối chiếu của kho, không tự ý sửa số liệu ngoài luồng."],
      ["Hàng đang về có được tính vào tồn kho không?", "Không. Hàng đang chờ nhận chỉ là số liệu tham khảo; tồn kho khả dụng chỉ tăng sau khi quy trình nhận hàng hoàn tất."],
    ],
  },
  {
    name: "Phân quyền và an toàn",
    items: [
      ["Tại sao tôi không thấy một số nút hoặc trang?", "Giao diện ẩn các thao tác ngoài quyền được cấp. Quyền được kiểm tra lại ở máy chủ, vì vậy không thể dùng việc tự hiện nút để vượt phân quyền."],
      ["Tôi quên mật khẩu thì phải làm sao?", "Liên hệ quản trị viên để được hỗ trợ đặt lại mật khẩu. Không chia sẻ mật khẩu hoặc thông tin đăng nhập trong phần chat hay tài liệu chung."],
      ["Kvis có tự ý sửa tồn kho hay tạo đơn không?", "Không. Trợ lý chỉ đọc số liệu và tài liệu để trả lời; các đề xuất thay đổi phải được người có quyền xem xét và xác nhận."],
    ],
  },
  {
    name: "Hỗ trợ và xử lý lỗi",
    items: [
      ["Nếu thấy cảnh báo nhiệt độ thì nên làm gì?", "Kiểm tra khu kho và thiết bị đo thực tế, đồng thời báo người phụ trách lưu kho. Không bỏ qua cảnh báo nếu nhiệt độ tiếp tục vượt ngưỡng."],
      ["Tôi gặp lỗi không kết nối được máy chủ thì sao?", "Kiểm tra máy chủ StockOps đang chạy và kết nối mạng nội bộ, sau đó thử lại. Nếu lỗi vẫn còn, gửi thời điểm, màn hình và thao tác vừa thực hiện cho quản trị viên."],
      ["Tôi có thể đề xuất thêm câu hỏi không?", "Có. Hãy gửi câu hỏi hoặc quy trình cần bổ sung cho nhóm vận hành để cập nhật bộ FAQ và tài liệu hướng dẫn chung."],
    ],
  },
];

function render() {
  const total = groups.reduce((n, g) => n + g.items.length, 0);
  return `<div class="head"><div><h1>Câu hỏi thường gặp</h1><p class="sub">${total} câu trả lời nhanh cho các tình huống thường gặp trong StockOps</p></div></div>
    <div class="faq-note"><span class="faq-note-mark">?</span><div><b>Trả lời ngắn, đúng quy trình</b><p>Nội dung được tổng hợp từ rule doc của dự án và bổ sung các câu hỏi phổ biến. Khi có khác biệt, quy trình và quyền trên hệ thống là căn cứ áp dụng.</p></div></div>
    <div class="faq-list">${groups.map((g) => `<section class="faq-group"><h2>${esc(g.name)}</h2>${g.items.map(([q, a]) => `<details class="faq-item"><summary>${esc(q)}<span aria-hidden="true">+</span></summary><p>${esc(a)}</p></details>`).join("")}</section>`).join("")}</div>`;
}

export const page = { perm: ["chat.use"], id: "faq", name: "Câu hỏi thường gặp", desc: "Hướng dẫn nhanh và giải đáp phổ biến", icon: "logo", render };
