// Feature: Giới thiệu nhóm thực hiện StockOps.
import { esc } from "../core.js";

const members = [
  ["Đặng Thùy Dương", "Thành viên nhóm", "dang-thuy-duong.jpg"],
  ["Nguyễn Khắc Minh Khôi", "Thành viên nhóm", "nguyen-khac-minh-khoi.jpg"],
  ["Vũ Trọng Minh", "Thành viên nhóm", "vu-trong-minh.jpg"],
  ["Nguyễn Dương Đại Nam", "Thành viên nhóm", "nguyen-duong-dai-nam.jpg"],
  ["Hồ Tấn Tài", "Thành viên nhóm", "ho-tan-tai.jpg"],
];

function render() {
  return `<div class="head"><div><h1>Giới thiệu về chúng tôi</h1><p class="sub">Đội ngũ đứng sau StockOps — cùng xây dựng một cách làm kho rõ ràng, an toàn và dễ sử dụng.</p></div></div>
    <section class="about-hero card"><div class="about-mark">S</div><div><span class="eyebrow">StockOps · Team</span><h2>Vận hành tốt hơn bắt đầu từ dữ liệu đúng</h2><p>Chúng tôi phát triển StockOps để kết nối con người, hàng hóa và quyết định vận hành trong một không gian thống nhất. Mỗi tính năng đều hướng tới việc giảm sai sót, tiết kiệm thời gian và giúp cả nhóm nhìn thấy cùng một bức tranh.</p></div></section>
    <section class="about-section"><div class="about-section-head"><div><h2>Thành viên nhóm</h2><p>Ảnh cá nhân có thể bổ sung sau trong thư mục <code>data/avt/</code>.</p></div><span class="tag info">5 thành viên</span></div>
      <div class="team-grid">${members.map(([name, role, file]) => `<article class="member-card"><div class="member-avatar"><img src="/data/avt/${encodeURIComponent(file)}" alt="Ảnh ${esc(name)}" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span hidden>${esc(name.split(" ").map((x) => x[0]).slice(0, 2).join(""))}</span></div><div><h3>${esc(name)}</h3><p>${esc(role)}</p></div></article>`).join("")}</div>
    </section>
    <section class="about-values"><div><span class="about-value-icon">01</span><h3>Chính xác</h3><p>Dữ liệu và quy trình là nền tảng của mọi quyết định.</p></div><div><span class="about-value-icon">02</span><h3>Minh bạch</h3><p>Mỗi vai trò nhìn thấy đúng phần việc và trách nhiệm của mình.</p></div><div><span class="about-value-icon">03</span><h3>Cùng tiến bộ</h3><p>Phản hồi từ người dùng giúp sản phẩm tốt hơn mỗi ngày.</p></div></section>`;
}

export const page = { perm: ["chat.use"], id: "about", name: "Giới thiệu về chúng tôi", desc: "Đội ngũ và định hướng StockOps", icon: "user", render };
