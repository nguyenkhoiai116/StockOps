// ===== VIỆC CẦN LÀM: việc chờ duyệt / chờ xử lý của chính người đăng nhập (quyền task.view, mọi role) =====
// Hỏi /api/tasks mỗi 5 giây khi tab đang mở. Máy chủ chỉ trả việc mà role này bấm được (wms/features/tasks.py).
// Hiện ở 3 chỗ: số đỏ trên mục menu (core.setBadges), mục "Việc cần làm" trong thanh bên, thông báo nổi.
// Thông báo nổi: lần đầu mở trong phiên thì nổi các việc đang chờ; sau đó chỉ nổi khi số việc của 1 loại TĂNG lên.
import { api, esc, icon, setBadges } from "./core.js";

const EVERY = 5000;   // 5 giây/lần (polling 3–5 giây theo kiến trúc)
const SHOW = 10000;   // thông báo nổi 10 giây
const MAX = 3;        // tối đa 3 thông báo nổi cùng lúc

let list = [], busy = false;
const pops = new Map();   // key -> thông báo đang nổi

// Số việc đã báo trong phiên: {key: n}, mất khi đóng tab. Dữ liệu hỏng thì coi như chưa báo gì
function seen() {
  try {
    const v = JSON.parse(sessionStorage.getItem("taskSeen") || "{}");
    return v && typeof v === "object" && !Array.isArray(v) ? v : {};
  } catch { return {}; }
}
const keep = (s) => sessionStorage.setItem("taskSeen", JSON.stringify(s));

// Bấm vào 1 việc: tới đúng trang; đề xuất Kvis thì mở khung chat
function go(t) {
  if (t.page) location.hash = "#/" + t.page;
  else document.getElementById("chatFab")?.click();
}

async function tick() {
  if (busy || document.visibilityState !== "visible") return;
  busy = true;
  try {
    list = (await api("/tasks")).items;
    const by = {};
    for (const t of list) if (t.page) by[t.page] = (by[t.page] || 0) + t.n;
    setBadges(by);
    draw();
    popNew();
  } catch { /* mất mạng: im lặng, lần sau thử lại */ } finally { busy = false; }
}

// Mục "Việc cần làm" trong thanh bên: việc phê duyệt chấm đỏ, việc thường chấm vàng
function draw() {
  const box = document.getElementById("sideTasks"), n = list.reduce((s, t) => s + t.n, 0);
  box.hidden = !list.length;
  box.innerHTML = `<div class="gh"><span>Việc cần làm</span><b>${n > 99 ? "99+" : n}</b></div>`
    + list.map((t) => `<button type="button" class="sa${t.approve ? " high" : ""}" data-k="${esc(t.key)}" title="${esc(t.where)}">
        <i aria-hidden="true"></i><span>${esc(t.title)}</span></button>`).join("");
}

// Nổi thông báo cho loại việc mới xuất hiện hoặc tăng số; loại đã hết việc thì xóa khỏi danh sách đã báo
function popNew() {
  const old = seen(), now = {};
  for (const t of list) {
    now[t.key] = t.n;
    if (t.n > (old[t.key] || 0)) {
      drop(t.key);
      if (pops.size < MAX) pop(t);
    }
  }
  for (const [k] of pops) if (!(k in now)) drop(k);   // việc đã được xử lý xong thì gỡ thông báo
  keep(now);
}

function pop(t) {
  const el = document.createElement("div");
  el.className = "pop task" + (t.approve ? "" : " warn");
  el.setAttribute("role", "status");
  el.innerHTML = `<span class="sign" aria-hidden="true">${t.approve ? "✓" : "!"}</span>
    <div class="tx"><b>${esc(t.approve ? "Cần bạn duyệt" : "Việc cần xử lý")}</b><span>${esc(t.title)}</span>
      <small>${esc(t.where)}</small><button type="button" class="btn sm">Mở ngay</button><i class="bar" aria-hidden="true"></i></div>
    <button type="button" class="iconbtn" aria-label="Đóng">${icon("close")}</button>`;
  el.querySelector(".btn").onclick = () => { go(t); drop(t.key); };
  el.querySelector(".iconbtn").onclick = () => drop(t.key);
  el.tm = setTimeout(() => drop(t.key), SHOW);
  pops.set(t.key, el);
  document.getElementById("pops").append(el);
}

function drop(k) {
  const el = pops.get(k);
  if (!el) return;
  pops.delete(k);
  clearTimeout(el.tm);
  el.classList.add("out");
  setTimeout(() => el.remove(), 300);
}

// Gọi 1 lần sau khi đăng nhập (xem app.js)
export function mountTasks() {
  document.getElementById("sideTasks").onclick = (e) => {
    const b = e.target.closest("[data-k]"), t = b && list.find((x) => x.key === b.dataset.k);
    if (t) go(t);
  };
  document.addEventListener("visibilitychange", tick);   // quay lại tab thì hỏi ngay
  tick();
  setInterval(tick, EVERY);
}
