# Hướng dẫn đóng góp code cho StockOps

Tài liệu này dành cho người **kéo repo về để sửa code**. Đọc hết 1 lần trước khi viết dòng code đầu tiên.
Cách cài đặt và chạy app: xem [README.md](README.md). Kiến trúc và lý do của từng quyết định: [docs/architecture.md](docs/architecture.md).
Bản rút gọn các luật (cũng là luật cho trợ lý AI viết code): [CLAUDE.md](CLAUDE.md) / [AGENTS.md](AGENTS.md).

> Nguyên tắc chung: **làm đơn giản nhất mà chạy đúng**. Không thêm công nghệ, thư viện hay tầng mới nếu nó không giải quyết một vấn đề đang có thật hôm nay.

---

## 1. Chuẩn bị môi trường dev

```bash
git clone https://github.com/nguyenkhoiai116/StockOps.git
cd StockOps
python -m venv .venv
.venv\Scripts\activate              # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env              # macOS/Linux: cp .env.example .env
python database.py reset            # tạo wms.db từ data/*.csv + đặt mật khẩu demo
python app.py
```

- Máy dev nên đặt `PORT=5001` và `FLASK_DEBUG=1` trong `.env` (cổng 5000 dành cho bản chạy thật nếu cùng máy).
- Không có `LLM_API_KEY` thì mọi thứ vẫn chạy, chỉ trợ lý Kvis báo chưa cấu hình.
- Windows: đặt `set PYTHONUTF8=1` (PowerShell: `$env:PYTHONUTF8=1`) để console in được tiếng Việt.

### Kiểm tra trước khi bắt đầu

```bash
python -m unittest discover tests
```

Dòng cuối phải là `OK`. Nếu chưa sửa gì mà đã lỗi, báo lại cho chủ dự án trước khi làm tiếp.

---

## 2. Bức tranh tổng thể (công nghệ được phép)

| Phần | Dùng | Ở đâu |
|---|---|---|
| Backend | Flask (1 app duy nhất), mỗi chức năng 1 Blueprint | `wms/features/<tên>.py` |
| Database | SQLite `wms.db`, chế độ WAL | migration trong `wms/migrations/` |
| Dữ liệu mẫu | CSV, mỗi bảng 1 file | `data/*.csv` |
| Frontend hiện tại | HTML/CSS + JavaScript thuần (ES modules), không build | `static/` |
| Frontend mới (nếu cần) | React + Next.js + TypeScript | chỉ trong `web/` (chưa tạo) |
| Kho 3D | Three.js (phiên bản cố định, import map CDN) | `static/js/wh3d.js` |
| Mô phỏng | Flask app riêng, chỉ nói chuyện qua HTTP | `sims/` |
| Trợ lý Kvis | 1 LLM + tool calling, vòng lặp tự viết | `wms/ai/` |
| ML (dự kiến) | scikit-learn + pandas, train offline, phục vụ bằng joblib | `ml/` |
| Realtime | Polling 3–5 giây (nhiệt độ sống: 1 giây) | frontend |

### Tuyệt đối KHÔNG thêm

- FastAPI, Django, PostgreSQL, MySQL, Docker, Redis, Celery, Kafka, MQTT
- WebSocket / SSE (dùng polling)
- Vite, Create React App, Vue, Svelte, Angular (chỉ Next.js, chỉ trong `web/`)
- LangChain, LlamaIndex, CrewAI, AutoGen, bất kỳ dịch vụ vector database nào
- Thư viện `openai` (gọi LLM bằng `requests`)

Muốn thêm một trong những thứ trên: đọc mục **"Thêm Sau"** trong [docs/architecture.md](docs/architecture.md). Chỉ được thêm khi điều kiện kích hoạt ở đó đã xảy ra **và** chủ dự án đồng ý, kèm một ADR mới.

---

## 3. Luật bắt buộc — Backend

### 3.1. Mỗi chức năng 1 file

1. Tạo `wms/features/ten_moi.py` có `bp = Blueprint("ten_moi", __name__)`.
2. Import và thêm vào danh sách `FEATURES` trong [wms/__init__.py](wms/__init__.py).
3. Route API luôn bắt đầu bằng `/api/`.

### 3.2. Luật nghiệp vụ tồn kho nằm trong `wms/core.py`

FEFO, tồn không âm, sức chứa, xuất kho, điều chỉnh tồn, gợi ý đặt hàng, cảnh báo, KPI… đều ở [wms/core.py](wms/core.py). File trong `wms/features/` chỉ nhận request, kiểm dữ liệu đầu vào, gọi `core`, trả JSON. **Không** viết lại luật nghiệp vụ trong route hay ở frontend.

### 3.3. Mọi thao tác ghi phải nằm trong transaction và khóa trước

Cách 1 — dùng `core.run()` (ưu tiên cho nghiệp vụ):

```python
from .. import core

@bp.post("/api/vi-du")
def api_vi_du():
    return core.run(core.lam_gi_do, body())   # tự khóa, tự rollback, ValueError -> lỗi 400
```

Cách 2 — tự mở `with con:`, **dòng đầu tiên phải là `lock(con)`**, trước cả câu SELECT dùng để kiểm tra:

```python
con = db()
try:
    with con:
        lock(con)   # BEGIN IMMEDIATE: 2 request cùng lúc phải xếp hàng
        ton = con.execute("SELECT qty FROM batches WHERE id=?", (bid,)).fetchone()[0]
        if ton < sl:
            raise ValueError("Không đủ tồn")
        con.execute("UPDATE batches SET qty=qty-? WHERE id=?", (sl, bid))
except ValueError as e:
    return bad(str(e))
finally:
    con.close()
```

Thiếu `lock(con)` thì 2 người bấm cùng lúc sẽ cùng đọc số cũ → tồn âm hoặc trừ 2 lần (`tests/test_race.py` kiểm chuyện này).

- Lỗi nghiệp vụ: `raise ValueError("thông báo tiếng Việt cho người dùng")`, trả về bằng `bad()`.
- Luôn dùng tham số `?` trong SQL, **không** ghép chuỗi giá trị người dùng vào câu SQL.
- Dùng giờ kho `now()`, `today()`, `day()` trong [wms/db.py](wms/db.py), **không** dùng `datetime.now()` của máy.

### 3.4. Đổi cấu trúc bảng = thêm migration mới

- Thêm file số tiếp theo trong `wms/migrations/` (vd `017_ten_ngan.sql`). Server tự chạy khi khởi động.
- **Không** sửa file migration cũ đã có trên `main`. **Không** tạo/sửa bảng trong `seed.py`.
- Nhớ: migration chạy lên database thật ngay khi deploy và **không lùi được** — viết cẩn thận, thử với `python database.py reset` trước.

### 3.5. Dữ liệu mẫu chỉ ở `data/*.csv`

- Mỗi bảng 1 file CSV, nạp bởi `wms/csvdb.py`. **Không** viết cứng dòng dữ liệu mẫu trong Python.
- Sửa bằng Excel → lưu **CSV UTF-8** → `python database.py reset`. Chi tiết cột: [data/README.md](data/README.md).
- CSV chỉ để nạp và xem; app chỉ đọc/ghi SQLite.

### 3.6. Quyền: khai báo ở `wms/roles.py`, chặn ở `guard()`

- **Mọi route `/api/*` mới phải có trong `PERMS`** của [wms/roles.py](wms/roles.py). Thiếu là `tests/test_roles.py` báo lỗi và `guard()` trả 403 (mặc định là chặn).
- Không tự kiểm quyền rải rác trong route; việc chặn nằm ở `guard()` trong [wms/features/auth.py](wms/features/auth.py).
- Đổi quyền xong chạy `python -m wms.roles` để in lại bảng và cập nhật [docs/roles.md](docs/roles.md).
- **Không** commit mật khẩu hay hash mật khẩu của tài khoản mẫu.

---

## 4. Luật bắt buộc — Frontend

### 4.1. Trang vanilla JS (`static/`)

1. Tạo `static/js/features/ten_moi.js` (trùng tên với file backend), export `page = { perm: [...], id, name, render, ... }`.
2. Import và thêm vào mảng `ALL` trong [static/js/app.js](static/js/app.js).
3. Gọi API bằng `api()` trong [static/js/core.js](static/js/core.js), không tự `fetch` lung tung.
4. **Mọi nút thao tác mới phải bọc `can("quyen")`** để ẩn với người không có quyền. Nhớ: `can()` chỉ để ẩn nút, **không phải bảo mật** — backend mới là nơi chặn.
5. Dữ liệu chèn vào HTML phải qua `esc()` để tránh XSS.
6. Màu, bóng, bo góc: dùng biến trong [static/css/theme.css](static/css/theme.css), không tự đặt mã màu mới.
7. Không sửa/viết lại trang đang có nếu nhiệm vụ không yêu cầu trang đó.

### 4.2. Kho 3D

Mọi code vẽ 3D nằm trong `static/js/wh3d.js`, chỉ tải khi mở chế độ 3D, và phải tự lùi về sơ đồ 2D khi không tải được Three.js. Không đổi phiên bản Three.js trong import map nếu không có lý do.

### 4.3. Trang React / Next.js (`web/`, khi có)

- Chỉ Next.js, chỉ trong `web/`, TypeScript + npm.
- Lấy và ghi dữ liệu **chỉ qua Flask `/api/*`**. Route handler, server action, server component của Next **không được** mở `wms.db`, chứa luật tồn kho hay gọi LLM.
- Dev: `web/` chạy :3000, proxy `/api/*` sang Flask. Production: `next build` ra static export do Flask phục vụ — không chạy Node server.
- Dùng lại token màu trong `static/css/theme.css`, không tạo bảng màu thứ hai.
- **Mỗi trang chỉ sống ở 1 frontend**: chuyển trang sang `web/` thì xóa bản vanilla trong cùng 1 commit/PR.
- Không đặt bí mật vào biến `NEXT_PUBLIC_*`. Commit `package-lock.json`; **không** commit `node_modules/`, `.next/`, `out/`.

---

## 5. Luật bắt buộc — AI (Kvis), mô phỏng, ML

### Trợ lý Kvis (`wms/ai/`)

- Mọi lệnh gọi LLM **phải** đi qua [wms/ai/llm.py](wms/ai/llm.py).
- Tool của agent chỉ được **đọc**. Ngoại lệ duy nhất: tool `propose_*` chỉ được INSERT vào bảng `agent_actions` (đề xuất để người duyệt). LLM **không bao giờ** gọi trực tiếp API ghi.
- **Không** cho LLM tự viết SQL. Mỗi tool là 1 hàm Python có tham số được kiểm (`clean()` trong `tools.py`).
- Tool phải lọc dữ liệu theo quyền của người hỏi (ADR-022).
- Số liệu sống (tồn, cảnh báo, KPI, dự báo) phải lấy từ tool. RAG (`search_docs`) chỉ dùng cho tài liệu trong `knowledge/`.
- Test tự động không gọi LLM thật. Muốn chấm bằng LLM thật: `python scripts/eval_agent.py` (xem README).

### Mô phỏng (`sims/`)

- **Không** import gì từ `wms/`, **không** mở `wms.db`. Chỉ gửi HTTP tới `/api/ingest/*` hoặc `/api/orders`.
- Chế độ backfill chỉ được ghi `sensor_readings`, `store_traffic`, `store_sales`; không tạo đơn, không đụng `batches`.

### ML (`ml/`, khi có)

- Feature engineering chỉ nằm trong `ml/features.py`, dùng chung cho train và dự báo.
- Model chỉ được đưa vào dùng khi **thắng baseline seasonal-naive** trên tập holdout 28 ngày cuối.

---

## 6. Bảo mật — không có ngoại lệ

- **Không** commit `.env`, `.secret_key`, `wms.db`, `backups/`, `logs/` (đã có trong `.gitignore` — đừng gỡ ra).
- **Không** đặt API key trong code frontend.
- Thêm biến cấu hình mới: thêm vào `.env.example` với giá trị mẫu rỗng + 1 dòng chú thích, và ghi vào bảng cấu hình trong README.
- Thêm thư viện Python: ghi vào `requirements.txt` và giải thích lý do trong PR.

---

## 7. Phong cách code

- **Comment và docstring viết bằng tiếng Việt**, giải thích *vì sao*, không chỉ *làm gì*.
- Tên biến ngắn, theo thói quen sẵn có: `con`, `rows`, `day`, `bad`, `log`, `d` (body request), `r` (kết quả).
- Thông báo lỗi cho người dùng: tiếng Việt, nói rõ cần làm gì.
- Dùng lại tiện ích sẵn có trong `wms/db.py` (`db`, `lock`, `rows`, `bad`, `body`, `text`, `as_int`, `as_day`…) và `static/js/core.js` (`api`, `can`, `table`, `form`, `confirmBox`, `esc`, `num`…) thay vì viết lại.
- Mỗi hàm có docstring/comment 1 dòng nói nó làm gì.

---

## 8. Test

- Chạy toàn bộ: `python -m unittest discover tests` — phải `OK` trước khi commit.
- Sửa nghiệp vụ hoặc thêm API → thêm/sửa test tương ứng trong `tests/test_<tên>.py`.
- Sửa lỗi → viết test tái hiện lỗi trước, rồi mới sửa.
- Các test đáng chú ý: `test_roles.py` (route nào cũng có quyền), `test_race.py` (khóa ghi), `test_migrate.py` (migration), `test_core.py` (luật tồn kho).

---

## 9. Git và quy trình đưa code lên

### Nhánh và commit

- Không commit thẳng vào `main`. Tạo nhánh riêng: `git checkout -b ten-viec-ngan`.
- Commit nhỏ, mỗi commit 1 ý. Message theo kiểu đang dùng: `feat: ...`, `fix: ...`, `docs: ...`, `test: ...`, `merge: ...` (tiếng Việt không dấu được chấp nhận).
- Trước khi mở PR: `git pull origin main`, giải quyết xung đột, chạy lại test.

### Pull request

Mô tả PR cần có:
1. Làm gì và vì sao.
2. File migration mới (nếu có) — ghi rõ, vì nó chạy thẳng lên database thật.
3. Route API mới và quyền tương ứng trong `PERMS`.
4. Cách đã kiểm tra (test nào, thử tay ở trang nào).

### Bản chạy thật (chỉ chủ dự án)

Hệ thống thật chạy ở một bản clone riêng (`E:\StockOps-live`, cổng 5000). **Không ai được sửa file, chạy `database.py reset` hay đổi nhánh ở đó.** Code đi theo đường: thư mục dev → nhánh → PR → `main` → chủ dự án chạy `capnhatnhanh.bat` (sửa giao diện, thêm/xóa chức năng) hoặc `capnhat.bat` (Cập nhật tổng: có migration, thư viện mới, dữ liệu mẫu) trên máy chủ. PR có migration hoặc thư viện mới phải ghi rõ để người deploy dùng Cập nhật tổng.

---

## 10. Checklist trước khi mở PR

- [ ] `python -m unittest discover tests` ra `OK`
- [ ] Không thêm công nghệ/thư viện nằm trong danh sách cấm (mục 2)
- [ ] Route `/api/*` mới đã có trong `PERMS`; `docs/roles.md` đã cập nhật nếu quyền đổi
- [ ] Mọi khối ghi dùng `core.run()` hoặc `with con:` + `lock(con)` ở dòng đầu
- [ ] Luật tồn kho nằm trong `wms/core.py`, không nằm ở route hay frontend
- [ ] Đổi bảng bằng file migration mới, không sửa migration cũ hay `seed.py`
- [ ] Dữ liệu mẫu chỉ trong `data/*.csv`
- [ ] Nút thao tác mới có `can()`; dữ liệu hiển thị qua `esc()`; màu lấy từ `theme.css`
- [ ] Mọi lệnh gọi LLM qua `wms/ai/llm.py`; tool mới chỉ đọc (hoặc `propose_*`)
- [ ] Không có `.env`, key, mật khẩu, `wms.db` trong commit (`git status` / `git diff --cached` trước khi commit)
- [ ] Comment tiếng Việt, tên biến ngắn theo quy ước
- [ ] Nếu thay đổi quyết định kiến trúc: thêm ADR vào `docs/architecture.md`

---

## 11. Muốn sửa gì thì vào đâu

| Muốn sửa | File |
|---|---|
| Màu sắc, hiệu ứng | `static/css/theme.css` |
| Giao diện 1 chức năng | `static/js/features/<tên>.js` |
| API của 1 chức năng | `wms/features/<tên>.py` |
| Luật nghiệp vụ tồn kho | `wms/core.py` |
| Quyền từng vai trò | `wms/roles.py` → `docs/roles.md` |
| Cấu trúc bảng | file mới trong `wms/migrations/` |
| Dữ liệu mẫu | `data/*.csv` |
| Trợ lý Kvis | `wms/ai/` (`llm.py`, `tools.py`, `agent.py`, `prompts.py`) |
| Kiến trúc, quyết định | `docs/architecture.md` |

Có điều gì chưa rõ hoặc tài liệu này mâu thuẫn với `docs/architecture.md` thì **architecture.md thắng** — và hãy báo để sửa tài liệu này.
