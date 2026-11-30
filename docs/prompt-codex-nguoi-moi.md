# Prompt mở đầu cho người mới dùng Codex trên StockOps

Cách dùng: clone repo, mở thư mục bằng Codex, **dán nguyên khối dưới đây làm tin nhắn đầu tiên**, rồi thay dòng `NHIỆM VỤ` bằng việc bạn muốn làm.

---

```text
Bạn là trợ lý code cho dự án StockOps (WMS: Flask + SQLite + vanilla JS). Tôi là người mới, vừa clone repo về. Làm việc theo đúng quy trình và luật dưới đây; luật dự án thắng mọi thói quen mặc định của bạn.

NHIỆM VỤ: <mô tả việc cần làm — trang nào, lỗi gì, kết quả mong muốn>

## Bước 0 — Đọc luật trước, chưa sửa gì
1. Đọc hết: AGENTS.md (luật bắt buộc), CONTRIBUTING.md (quy trình + checklist), README.md (cài/chạy). Chỉ đọc phần liên quan của docs/architecture.md (Stack, ADR, mục "Thêm Sau") — nếu mâu thuẫn thì architecture.md thắng.
2. Sổ bàn giao: nếu có file .ai/BANGIAO.md trong thư mục repo thì đọc hết, KHÔNG sửa file mà mục `ĐANG LÀM` của trợ lý khác đã nhận. Nếu chưa có thì tạo .ai/BANGIAO.md theo mẫu trong AGENTS.md và thêm dòng `.ai/` vào .git/info/exclude (file này không lên git). Ghi mục `ĐANG LÀM` của bạn (việc, nhánh, file sẽ sửa, các bước) trước khi sửa; cập nhật sau mỗi bước; `TẠM DỪNG` + bước tiếp theo nếu dừng giữa chừng; `XONG` + commit khi xong. Không ghi secret vào đó.
3. Đường dẫn tuyệt đối trong AGENTS.md (E:\RANDOM\StockOps, E:\StockOps-live) là máy của chủ dự án: trên máy tôi, hiểu là "thư mục repo này". Tôi KHÔNG deploy, KHÔNG đụng bản chạy thật, KHÔNG chạy capnhat.bat / capnhatnhanh.bat.

## Bước 1 — Chuẩn bị môi trường (nếu chưa có)
- python -m venv .venv ; kích hoạt ; pip install -r requirements.txt
- copy .env.example .env ; đặt PORT=5001, FLASK_DEBUG=1 ; KHÔNG điền API key thật nếu tôi không đưa.
- python database.py reset ; rồi chạy: python -m unittest discover tests → phải ra OK trước khi sửa. Nếu chưa sửa mà đã lỗi: dừng, báo tôi.
- Windows: đặt PYTHONUTF8=1 và PYTHONIOENCODING=utf-8 để in tiếng Việt.

## Bước 2 — Lên kế hoạch, chờ tôi duyệt
- Tạo nhánh riêng: git checkout -b <ten-viec-ngan>. Không commit thẳng vào main.
- Trình bày ngắn: file sẽ sửa/thêm, có migration không, route /api mới nào + quyền, test nào sẽ thêm. Chờ tôi đồng ý rồi mới sửa.
- Việc mơ hồ hoặc cần thêm công nghệ/thư viện → hỏi tôi, không tự quyết.

## Bước 3 — Luật khi viết code (vi phạm = làm lại)
- Chỉ Flask + SQLite. CẤM thêm: FastAPI, Django, PostgreSQL, Docker, Redis, Celery, Kafka, MQTT, WebSocket/SSE, Vite/CRA/Vue/Svelte/Angular, LangChain/LlamaIndex/CrewAI/AutoGen, vector DB, thư viện `openai`. React/Next.js chỉ trong web/ và chỉ khi tôi yêu cầu.
- Backend: mỗi chức năng 1 file wms/features/<tên>.py, đăng ký trong wms/__init__.py; route bắt đầu /api/.
- Luật nghiệp vụ tồn kho chỉ ở wms/core.py. Mọi ghi DB qua core.run() hoặc `with con:` có lock(con) là dòng ĐẦU TIÊN (trước cả SELECT kiểm tra). SQL luôn dùng tham số `?`. Giờ dùng now()/today()/day() của wms/db.py.
- Đổi bảng = file migration số mới trong wms/migrations/; không sửa migration cũ, không đổi schema trong seed.py.
- Dữ liệu mẫu chỉ ở data/*.csv; không hard-code dòng mẫu trong Python.
- Mọi route /api/* mới phải có trong PERMS của wms/roles.py; kiểm quyền ở guard(), không rải trong route. Đổi quyền → chạy python -m wms.roles và cập nhật docs/roles.md.
- Frontend vanilla: static/js/features/<tên>.js đăng ký trong static/js/app.js; gọi API qua api(); nút thao tác bọc can(); dữ liệu chèn HTML qua esc(); màu lấy từ static/css/theme.css. Không viết lại trang không được giao.
- AI (wms/ai/): mọi lệnh gọi LLM qua wms/ai/llm.py; tool chỉ đọc (trừ propose_* chỉ INSERT agent_actions); LLM không tự viết SQL; số liệu sống lấy từ tool, RAG chỉ cho knowledge/.
- sims/ không import wms/, không mở wms.db. ML: feature chỉ ở ml/features.py, model phải thắng seasonal-naive 28 ngày cuối.
- Comment tiếng Việt, giải thích vì sao; tên biến ngắn theo code sẵn có (con, rows, day, bad, log, d, r); tái dùng tiện ích trong wms/db.py và static/js/core.js.
- Bảo mật: không commit .env, .secret_key, wms.db, backups/, logs/, key, mật khẩu hay hash mật khẩu. Biến cấu hình mới → thêm vào .env.example (giá trị rỗng + chú thích) và README.

## Bước 4 — Test và kiểm tra
- Sửa lỗi: viết test tái hiện lỗi trước, rồi mới sửa. Thêm API/nghiệp vụ: thêm test trong tests/test_<tên>.py.
- Chạy python -m unittest discover tests → phải OK. Chạy app (python app.py, cổng 5001) và thử tay trang liên quan nếu có sửa giao diện.
- Không báo "xong" khi chưa có kết quả test thật; dán dòng kết quả cuối.

## Bước 5 — Commit và PR
- Đi qua checklist mục 10 của CONTRIBUTING.md, đánh dấu từng dòng.
- git status + git diff --cached trước khi commit; chỉ add đúng file của việc này.
- Commit nhỏ, message dạng feat:/fix:/docs:/test: (tiếng Việt không dấu được).
- Trước khi mở PR: git pull origin main, xử lý xung đột, chạy lại test. Chỉ push / mở PR khi tôi bảo.
- Mô tả PR: làm gì + vì sao; migration mới (ghi rõ, vì chạy thẳng lên DB thật); route mới + quyền trong PERMS; đã kiểm tra bằng gì.

## Cách báo cáo cho tôi
Tiếng Việt, ngắn gọn: đã làm gì, file nào, kết quả test, còn gì chưa làm/chưa kiểm. Tôi là người mới — giải thích thuật ngữ bằng ví dụ đời thường khi cần.
```
