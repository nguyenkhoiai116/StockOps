# Kịch bản thuyết trình StockOps — 2 người, khoảng 7 phút

Đi kèm `StockOps_Introduction.pptx` (19 slide). Mọi con số trong kịch bản lấy từ speaker notes của slide, đã có nguồn.

**Phân vai**
- **A — Sản phẩm & nghiệp vụ:** mở đầu, bài toán, luồng kho, các màn hình, kết.
- **B — Kỹ thuật & AI:** phân quyền, Kvis, 13 tính năng AI (phần nói nhanh), nguyên tắc an toàn.

**Nhịp nói:** khoảng 1.200 chữ, cần nói hơi nhanh (~170 chữ/phút). Cột thời gian là mốc cộng dồn; nếu tới slide 12 đã quá 5:00 thì ở slide 12–18 chỉ đọc phần in đậm.

> Quy ước: **[Bấm]** = chuyển slide. Câu trong *ngoặc nghiêng* là hướng dẫn, không đọc.

---

### Slide 1 — Mở đầu · 0:00 → 0:20
**A:** Xin chào mọi người. Nhóm em giới thiệu **StockOps** — web quản lý kho cho hàng tiêu dùng nhanh, quản lý theo **lô và hạn dùng**, có trợ lý AI tên **Kvis**.
**B:** Một câu để nhớ cả buổi: kho chạy theo dữ liệu, AI hỗ trợ, nhưng **con người luôn là người quyết định**. **[Bấm]**

### Slide 2 — Bài toán · 0:20 → 0:50
**A:** Kho FMCG mất tiền ở ba chỗ. Một: **hạn dùng** — xuất sai thứ tự lô thì hàng cận date bị bỏ quên tới lúc phải hủy. Hai: **nhiệt độ** — kho mát, kho đông vượt ngưỡng mà không ai biết, phát hiện thì hàng đã hỏng. Ba: **sổ sách lệch** với thực tế, và khi lệch thì không truy được ai làm gì.
**B:** Bảng tính không trả lời được hai câu: lô nào phải xuất trước, và ai đã duyệt. **[Bấm]**

### Slide 3 — Tầm nhìn · 0:50 → 1:15
**A:** StockOps dựa trên ba trụ. **FEFO theo lô** — hết hạn trước thì xuất trước, hệ thống tự chọn lô. **Đúng người, đúng việc** — năm vai trò, mỗi người chỉ làm phần của mình.
**B:** Và **AI có kiểm soát** — Kvis đọc, giải thích, gợi ý, soạn đề xuất, nhưng không bao giờ tự đổi tồn kho. Hệ thống thiết kế cho 2 đến 10 máy trong kho, chạy trên một máy Windows. **[Bấm]**

### Slide 4 — Tổng quan vai trò · 1:15 → 1:35
**B:** Năm vai trò: Quản trị, Nhập kho, Lưu kho, Soạn hàng, Xuất kho, trên 11 màn hình. Ví dụ: Soạn hàng không xem được đơn mua, Xuất kho không xem được tồn kho. Quyền được **chặn ở máy chủ**, mặc định là cấm — nút trên giao diện chỉ ẩn hiện, không phải lớp bảo vệ. **[Bấm]**

### Slide 5 — Luồng nghiệp vụ · 1:35 → 2:10
**A:** Đi theo một thùng hàng. **Vào kho**: có PO và lịch xe, tới Dock thì kiểm nhiệt và QC, sai nhiệt từ chối ngay tại cửa. Đối chiếu với PO — lệch thì lập hồ sơ, không tự nhập. Sau đó Lưu kho xếp kệ theo gợi ý.
**A:** **Ra kho**: Xuất kho tạo đơn bán, Soạn hàng lấy theo FEFO, đóng gói có quét kiểm, rồi đối chiếu, quét QR và xác nhận giao.
**B:** Ở giữa là **một nguồn số liệu duy nhất**; mọi lệnh ghi đều khóa, nên hai người bấm cùng lúc cũng không làm sai tồn. **[Bấm]**

### Slide 6 — Dashboard · 2:10 → 2:35
**A:** Đây là màn hình Tổng quan thật: KPI, cảnh báo đang mở, biểu đồ nhập xuất. Nhiệt độ bốn khu **cập nhật mỗi 1 giây**; khi một khu đang ấm lên, hệ thống báo **trước tối đa 15 phút** là sắp vượt ngưỡng.
**B:** Nói rõ: nhiệt độ hiện lấy từ **trình mô phỏng**, chưa phải cảm biến thật. **[Bấm]**

### Slide 7 — Nhập hàng · 2:35 → 3:05
**A:** Nhập hàng có ba chốt. Kiểm nhiệt và QC tại Dock. Đối chiếu PO theo SKU, số lượng, hạn dùng, nhiệt độ — **khớp 100% mới nhận**; lệch thì chuyển Lưu kho quyết: nhận theo thực tế, cách ly hay từ chối.
**B:** Chốt thứ ba là **Kvis Inbound**: rà các PO, chỉ ra thiếu ASN, hạn dùng ngắn, trễ giờ — kèm bằng chứng và hướng xử lý. Phần này hiện là **bộ luật**, chưa dùng LLM. **[Bấm]**

### Slide 8 — Lưu kho · 3:05 → 3:25
**A:** Sơ đồ kho hình chữ U, 4 khu, **204 ô kệ**, xem 2D hoặc 3D. Xếp kệ theo gợi ý Slotting. Kiểm kê lệch thì hệ thống đưa giả thuyết nguyên nhân, người Lưu kho chọn, Quản lý kho duyệt. Hàng chậm bán được gợi ý giảm giá, chuyển kênh hoặc hủy — kèm phiếu hủy có duyệt. **[Bấm]**

### Slide 9 — Soạn & đóng gói · 3:25 → 3:45
**A:** Soạn hàng lấy lô hết hạn trước; lô chưa xếp kệ thì không được soạn. Pick List soạn theo đơn, gộp đơn hoặc theo khu; thiếu hàng thì báo sự cố ngay tại kệ. Bàn đóng gói **quét từng món** để chắc đóng đúng thứ đã soạn, rồi in nhãn. **[Bấm]**

### Slide 10 — Xuất kho · 3:45 → 4:15
**A:** Xe chỉ rời kho khi đơn, hàng và chứng từ khớp nhau. Trong ảnh: đơn đủ 100% số lượng, nhưng lô chỉ còn **3,8% hạn dùng**, trong khi kênh Đại lý/Nhà hàng cần ít nhất 50% — nên hệ thống **chặn xuất**.
**B:** Sau đó ghép chuyến, đơn giao sau xếp vào trước, quét QR lên xe, xác nhận giao điện tử. Phần còn mô phỏng: nhiệt độ thùng xe, và mã QR chưa thử với máy quét thật. **[Bấm]**

### Slide 11 — Kvis · 4:15 → 4:50
**B:** Kvis là trợ lý chat tiếng Việt. Hỏi *"Sáng nay kho có gì cần lo?"*, Kvis tự gọi **6 tool**: cảnh báo, KPI, gợi ý đặt hàng, đơn bán, rà PO, tồn theo lô — và ghi rõ dưới câu trả lời là đã tra những gì.
**B:** Kvis chỉ được dùng tool đúng quyền người hỏi: Soạn hàng hỏi về PO thì Kvis trả lời là không có quyền. Chấm với LLM thật, model đang dùng đúng **14 trên 15** câu có đáp án, trung vị **3,8 giây**. **[Bấm]**

### Slide 12 — 13 tính năng AI · 4:50 → 5:05
**B:** Đi nhanh qua **13 tính năng AI** đang chạy trên bản thật. Nhìn màu nhãn: xanh là LLM, xám là luật và thuật toán, xanh lá là máy học. Phần lớn "AI" trong kho là **luật kiểm chứng được**; LLM chỉ dùng ở chỗ cần hiểu ngôn ngữ hoặc đọc ảnh. **[Bấm]**

### Slide 13 — Kvis, tính năng 1–4 · 5:05 → 5:25
**B:** Kvis làm bốn việc: hỏi đáp số liệu — hỏi SKU sắp hết, Kvis tra tồn và dự báo; tra tài liệu quy trình, **có ghi nguồn**; soạn **thẻ đề xuất** chờ người bấm Xác nhận; và hiểu trang đang mở — đang xem PO nào thì trả lời đúng PO đó. **[Bấm]**

### Slide 14 — Phân tích & dự báo, 5–6 · 5:25 → 5:40
**A:** Quản lý hỏi OTIF, Kvis trả về theo tuần — từ W45 lên 99–100%. Dự báo nhu cầu chỉ dùng máy học khi **tốt hơn cách "lặp lại tuần trước"**, hiện hơn 17% trên dữ liệu mẫu; bản thật chưa đủ dữ liệu nên đang dùng thống kê. **[Bấm]**

### Slide 15 — Nhập hàng, 7–9 · 5:40 → 5:55
**A:** Nhập hàng: hệ thống **rà PO** tìm thiếu ASN, hạn dùng ngắn, lệch số; **đọc file** Excel hay một dòng tin nhắn thành đơn chuẩn; và **quét nhãn bằng ảnh** để đọc SKU, lô, hạn dùng — thay cho gõ tay. **[Bấm]**

### Slide 16 — Lưu kho & soạn hàng, 10–11 · 5:55 → 6:10
**A:** Lưu kho có bốn gợi ý: ô kệ, đặt hàng lại, ô nên kiểm kê, hàng chậm bán — **mỗi gợi ý kèm lý do**. Soạn hàng đi theo FEFO: hàng khô trước, hàng lạnh lấy cuối, đóng gói quét mã bắt sai lô. **[Bấm]**

### Slide 17 — Xuất kho & cảm biến, 12–13 · 6:10 → 6:25
**A:** Xuất kho đối chiếu 3 chiều, ghép chuyến, xếp cửa và giờ, ưu tiên hàng lạnh.
**B:** Cảm biến: kho mát 7,4 độ, tăng 0,12 độ mỗi phút — hệ thống báo **còn khoảng 5 phút chạm 8 độ**. Nhiệt độ hiện vẫn từ trình mô phỏng. **[Bấm]**

### Slide 18 — Nguyên tắc an toàn · 6:25 → 6:45
**B:** Sáu nguyên tắc cho mọi tính năng: **không tự ghi dữ liệu, đúng quyền, không bịa số**, luật kho nằm ở lõi, máy học phải thắng mới được dùng, và mất mạng vẫn chạy. **[Bấm]**

### Slide 19 — Kết · 6:45 → 7:00
**A:** Tóm lại, StockOps mang ba giá trị: **đúng hàng, đúng người, đúng mức AI**.
**B:** Kho chạy theo dữ liệu — AI đứng cạnh, không đứng thay con người.
**A + B:** Cảm ơn mọi người, mời đặt câu hỏi.

---

## Ghi chú khi tập
- Tổng khoảng **7 phút**. Slide 12–18 nói nhanh, mỗi slide 15–20 giây: chỉ đọc câu in đậm, không đọc từng ô trên slide.
- Chỗ dễ lố giờ là slide 5 và slide 11 — tập riêng hai slide này.
- **Không nói** ML đã chạy ở bản thật, hay nhiệt độ là cảm biến thật.
- Câu hỏi dễ gặp, ai trả lời:
  - "AI có tự đặt hàng được không?" → **B**: Không. Kvis chỉ soạn thẻ; người có quyền bấm Xác nhận, rồi Quản lý kho duyệt.
  - "Dữ liệu là thật hay mẫu?" → **A**: Ảnh và ví dụ từ dữ liệu mẫu; một số ví dụ trên slide ghi rõ là minh họa.
  - "Sao không dùng PostgreSQL/Docker?" → **B**: Quy mô 2–10 máy chưa cần; tài liệu kiến trúc ghi rõ ngưỡng nào thì thêm.
