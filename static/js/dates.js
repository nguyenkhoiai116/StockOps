// ===== NGÀY THÁNG: hàm tính ngày + nút chọn nhanh cho mọi ô ngày =====
// Quy tắc: ngày "YYYY-MM-DD" luôn tính theo giờ máy người dùng (giờ kho).
// KHÔNG dùng new Date(...).toISOString().slice(0, 10): đó là ngày UTC, trước 7h sáng giờ VN sẽ lùi 1 ngày.

// dayAfter: hôm nay cộng n ngày (n âm = lùi), dạng "YYYY-MM-DD"
export function dayAfter(n = 0) {
  const d = new Date();
  d.setDate(d.getDate() + n);
  return d.toLocaleDateString("sv-SE");
}

// addDays: cộng n ngày vào chuỗi "YYYY-MM-DD" (tính trên UTC cả 2 chiều nên không lệch múi giờ)
export function addDays(iso, n) {
  const d = new Date(String(iso).slice(0, 10) + "T00:00:00Z");
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

// Các nút chọn nhanh: [chữ hiện, số ngày tính từ hôm nay]
const QUICK = [["Hôm nay", 0], ["Mai", 1], ["+7", 7], ["+30", 30], ["+90", 90]];

// Ghi ngày vào ô và báo cho code của trang (giống người dùng tự chọn)
function setDay(inp, iso) {
  if (inp.min && iso < inp.min) iso = inp.min;
  if (inp.max && iso > inp.max) iso = inp.max;
  inp.value = iso;
  inp.dispatchEvent(new Event("input", { bubbles: true }));
  inp.dispatchEvent(new Event("change", { bubbles: true }));
  markOn(inp);
}

// Tô nút đang khớp với giá trị trong ô
function markOn(inp) {
  const box = inp.nextElementSibling;
  if (!box?.classList.contains("dq")) return;
  for (const b of box.children) b.classList.toggle("on", dayAfter(+b.dataset.n) === inp.value);
}

// Gắn hàng nút dưới 1 ô ngày. Bỏ qua ô trong bảng (dòng sẽ phình to), ô khóa, hoặc ô có data-noquick.
function attach(inp) {
  inp.dataset.dq = "1";
  if (inp.closest("td, [data-noquick]") || inp.readOnly || inp.disabled) return;
  const box = document.createElement("span");
  box.className = "dq";
  for (const [label, n] of QUICK) {
    const iso = dayAfter(n);
    if ((inp.min && iso < inp.min) || (inp.max && iso > inp.max)) continue;   // ngoài khoảng cho phép thì ẩn nút
    const b = document.createElement("button");
    b.type = "button";
    b.tabIndex = -1;   // Tab vẫn nhảy thẳng sang ô kế tiếp
    b.dataset.n = n;
    b.textContent = label;
    b.title = `Điền ${iso.split("-").reverse().join("/")}`;
    b.addEventListener("click", () => setDay(inp, iso));
    box.append(b);
  }
  if (!box.children.length) return;
  inp.after(box);
  inp.addEventListener("change", () => markOn(inp));
  markOn(inp);
}

// Phím tắt khi đang đứng ở ô ngày: T = hôm nay, + / - = tăng / giảm 1 ngày
function onKey(e) {
  const inp = e.target;
  if (!(inp instanceof HTMLInputElement) || inp.type !== "date" || inp.readOnly || inp.disabled) return;
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const k = e.key;
  if (k === "t" || k === "T") setDay(inp, dayAfter(0));
  else if (k === "+" || k === "=") setDay(inp, inp.value ? addDays(inp.value, 1) : dayAfter(1));
  else if (k === "-") setDay(inp, inp.value ? addDays(inp.value, -1) : dayAfter(0));
  else return;
  e.preventDefault();
}

// mountDates: bật cho cả trang, gọi 1 lần. Ô ngày vẽ sau (hộp thoại, đổi trang) cũng tự có nút.
let on = false;
export function mountDates() {
  if (on) return;
  on = true;
  const scan = () => document.querySelectorAll('input[type="date"]:not([data-dq])').forEach(attach);
  new MutationObserver(scan).observe(document.body, { childList: true, subtree: true });
  document.addEventListener("keydown", onKey, true);
  scan();
}
