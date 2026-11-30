// Feature: Câu hỏi thường gặp, đọc cùng nguồn rule_doc với file PDF.
import { esc, plain } from "../core.js";

let rows = [];
let loaded = null;

async function getRows() {
  if (!loaded) loaded = fetch("/rule_doc/faq_100.json").then((r) => {
    if (!r.ok) throw new Error("Không tải được bộ câu hỏi");
    return r.json();
  });
  rows = await loaded;
  return rows;
}

function score(row, words, raw) {
  const q = plain(row.question), a = plain(row.answer);
  let n = q === raw ? 100 : q.includes(raw) ? 30 : 0;
  for (const word of words) {
    if (q.includes(word)) n += 8;
    else if (a.includes(word)) n += 2;
  }
  return n;
}

function cards(items) {
  let cat = "";
  return items.map((row) => {
    const heading = row.category !== cat ? (cat = row.category, `<h2>${esc(cat)}</h2>`) : "";
    return `${heading}<details class="faq-item"><summary>${esc(row.question)}<span aria-hidden="true">+</span></summary><p>${esc(row.answer)}</p></details>`;
  }).join("");
}

function search(view, value) {
  const raw = plain(value).trim();
  const box = view.querySelector(".faq-results");
  if (!raw) {
    box.innerHTML = `<p class="faq-result-meta">Đang hiển thị toàn bộ 100 câu hỏi.</p><div class="faq-list">${cards(rows)}</div>`;
    return;
  }
  const words = raw.split(/\s+/).filter((x) => x.length > 1);
  const found = rows.map((row, i) => ({ row, i, n: score(row, words, raw) })).filter((x) => x.n > 0).sort((a, b) => b.n - a.n || a.i - b.i);
  if (!found.length) {
    box.innerHTML = `<div class="faq-answer"><b>Chưa tìm thấy câu trả lời trong 100 câu hỏi.</b><p>Hãy thử từ khóa khác, hoặc hỏi Kvis ở khung chat để tra cứu tài liệu và số liệu hiện tại.</p></div>`;
    return;
  }
  const best = found[0].row;
  box.innerHTML = `<div class="faq-answer"><span class="tag info">Câu trả lời phù hợp nhất</span><h2>${esc(best.question)}</h2><p>${esc(best.answer)}</p></div>
    <p class="faq-result-meta">Tìm thấy ${found.length} câu liên quan · Các kết quả khác</p><div class="faq-list faq-search-list">${cards(found.slice(1, 9).map((x) => x.row))}</div>`;
}

async function render() {
  await getRows();
  return `<div class="head"><div><h1>Câu hỏi thường gặp</h1><p class="sub">100 câu trả lời nhanh cho các tình huống thường gặp trong StockOps</p></div></div>
    <div class="faq-note"><span class="faq-note-mark">?</span><div><b>Nhập câu hỏi để được trả lời ngay</b><p>Nội dung được lấy từ bộ rule document. Câu hỏi về tồn kho, cảnh báo hoặc KPI hiện tại nên hỏi thêm Kvis để lấy số liệu sống.</p></div></div>
    <div class="faq-search"><label for="faqQuery">Bạn muốn biết điều gì?</label><div><input id="faqQuery" type="search" placeholder="Ví dụ: FEFO là gì? Vì sao PO bị lệch?" autocomplete="off"><button class="btn" type="button" id="faqAsk">Tìm câu trả lời</button></div></div>
    <div class="faq-results"><p class="faq-result-meta">Đang hiển thị toàn bộ 100 câu hỏi.</p><div class="faq-list">${cards(rows)}</div></div>`;
}

function after(view) {
  const input = view.querySelector("#faqQuery"), ask = view.querySelector("#faqAsk");
  const run = () => search(view, input.value);
  ask.onclick = run;
  input.onkeydown = (e) => { if (e.key === "Enter") run(); };
  input.oninput = () => { if (!input.value.trim()) search(view, ""); };
}

export const page = { perm: ["chat.use"], id: "faq", name: "Câu hỏi thường gặp", desc: "100 Q&A và trả lời tự động", icon: "logo", render, after };
