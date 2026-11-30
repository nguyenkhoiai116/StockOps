# PHẦN 3. VỊ TRÍ NHÂN VIÊN SOẠN HÀNG & ĐÓNG GÓI (PICKING & PACKING)

> Trích từ tài liệu quy trình chính thức `StockOps_QuyTrinh_QuyDinh_QA_5ViTri-v5.docx`. Sửa tài liệu gốc rồi chạy lại scripts/docx_knowledge.py.

Mục tiêu chung: Thực hiện lấy hàng đúng mã SKU, đúng lô hàng có hạn sử dụng gần nhất (FEFO), rút ngắn tối đa quãng đường di chuyển trong kho và đóng gói đúng quy cách bảo quản trước khi đưa ra khu vực xuất hàng.
Bộ phận liên quan: Bộ phận Lưu trữ (Storage), Bộ phận Xuất hàng (Shipping – Outbound), Bộ phận Kinh doanh/Điều phối đơn hàng và Quản lý kho.
Đầu vào / Chứng từ: Đơn đặt hàng của khách/cửa hàng (Sales Order / DO), phiếu soạn hàng (Pick List), sơ đồ lộ trình lấy hàng, quy cách đóng gói và vật tư bao bì.
KPI đánh giá: Thời gian trung bình hoàn thành một đơn hàng (Order Picking Time); tỷ lệ lấy hàng chính xác (Picking Accuracy); quãng đường di chuyển tiết kiệm được; tỷ lệ tuân thủ xuất hàng chuẩn FEFO.

## Quy định bắt buộc

1. Nhân viên soạn hàng bắt buộc lấy đúng mã lô (Batch ID) và vị trí ô kệ (Bin) được chỉ định trên phiếu soạn hàng điện tử; nghiêm cấm tự ý lấy lô có hạn sử dụng xa hơn vì tiện tay.
2. Đối với đơn hàng hỗn hợp nhiều vùng nhiệt độ, bắt buộc tuân thủ thứ tự lấy hàng: Hàng khô/thường trước → Hàng mát (2–8°C) → Hàng đông lạnh (≤ -18°C) ở bước cuối cùng trước khi đóng gói giữ nhiệt.
3. Tuyệt đối không đóng gói chung kiện giữa nhóm hàng Hóa mỹ phẩm (nước giặt, dầu gội, nước rửa chén) với Thực phẩm, sữa hoặc bánh kẹo để phòng ngừa nhiễm mùi và rò rỉ hóa chất.
4. Mọi kiện hàng sau đóng gói phải được đối chiếu đủ 100% số lượng so với đơn hàng gốc và dán đủ nhãn vận chuyển (Shipping Label) trước khi đẩy sang khu vực Outbound.

## CV 1: Tiếp nhận đơn hàng, kiểm tra khả dụng và phân bổ lô tự động theo chuẩn FEFO

1. Mục tiêu và Ý nghĩa vận hành: Đảm bảo mọi đơn hàng đều được kiểm tra đủ lượng tồn kho an toàn và tự động chỉ định chính xác lô hàng (Batch ID) cần lấy theo nguyên tắc hết hạn trước xuất trước.
2. Dữ liệu đầu vào (Input): Danh sách đơn hàng xuất kho (DO) đổ về hệ thống; dữ liệu tồn kho khả dụng theo từng lô hàng và hạn sử dụng của từng lô.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – Tiếp nhận và kiểm tra tồn kho khả dụng: Nhân viên Picking đăng nhập phân hệ Soạn hàng. Khi đơn hàng mới xuất hiện, hệ thống tự động kiểm tra tổng tồn kho hợp lệ (đã loại trừ các lô hết hạn hoặc đang cách ly QC). Nếu đơn hàng vượt quá lượng tồn khả dụng, hệ thống lập tức chặn đơn và báo rõ: "Không đủ hàng khả dụng: cần X thùng, chỉ còn Y thùng".
- Bước 2 – AI phân bổ lô tự động theo quy tắc FEFO (kể cả chia lô): Với các đơn hợp lệ, AI tự động quét tất cả các lô của mã SKU đó và chọn lô có hạn sử dụng gần nhất. Trường hợp lô cũ nhất không đủ số lượng cho cả đơn (ví dụ: đơn cần 100 thùng, lô A hết hạn sớm hơn còn 60 thùng, lô B còn 80 thùng), AI tự động thực hiện thuật toán chia lô thông minh: chỉ định lấy hết 60 thùng ở lô A và lấy tiếp 40 thùng ở lô B.
- Bước 3 – Xếp thứ tự ưu tiên đơn hàng và Con người xác nhận: AI sắp xếp danh sách đơn cần soạn theo độ khẩn cấp của giờ xe chạy và đặc tính hàng lạnh/đông lạnh. Nhân viên bấm "Nhận lệnh soạn hàng" để bắt đầu quy trình lấy hàng.
4. Kết quả đầu ra (Output): Phiếu soạn hàng điện tử (Pick List) đã khóa rõ từng mã lô (Batch ID), vị trí ô kệ (Bin) và số lượng thùng cần lấy tại mỗi điểm.

## CV 2: Tối ưu hóa lộ trình di chuyển lấy hàng (Route Optimization) và gom đơn (Batch Picking)

1. Mục tiêu và Ý nghĩa vận hành: Giảm thiểu quãng đường đi bộ/lái xe nâng thừa thãi trong kho luồng chữ U, nâng cao năng suất soạn hàng của nhân viên đặc biệt trong các khung giờ cao điểm.
2. Dữ liệu đầu vào (Input): Danh sách các vị trí ô kệ (Bin) trên các phiếu soạn hàng; sơ đồ khoảng cách các dãy kệ trong kho và đặc tính nhiệt độ của từng mặt hàng.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI tính toán tuyến đường ngắn nhất và gom đơn thông minh: Thay vì để nhân viên tự đi tìm hàng theo thứ tự dòng trên hóa đơn, AI áp dụng thuật toán tối ưu lộ trình để sắp xếp lại thứ tự các ô kệ theo một vòng khép kín một chiều dọc theo sơ đồ kho chữ U. Nếu có nhiều đơn hàng nhỏ cùng tuyến, AI gợi ý gom thành một lượt lấy hàng chung (Batch Picking) để nhân viên chỉ cần đi qua dãy kệ một lần.
- Bước 2 – Tối ưu thứ tự lấy hàng theo vùng nhiệt độ: Đối với đơn hàng hỗn hợp (gồm cả hàng khô, hàng mát và hàng đông lạnh), AI luôn sắp xếp lộ trình lấy hàng khô trước, sau đó đến hàng mát và lấy hàng đông lạnh ở chặng cuối cùng ngay sát khu vực đóng gói lạnh để tránh hiện tượng hàng bị rã đông hoặc sốc nhiệt.
- Bước 3 – Thực hiện lấy hàng và xác nhận từng điểm dừng: Nhân viên di chuyển theo chỉ dẫn từng bước trên màn hình, đối chiếu đúng mã SKU và mã lô (Batch ID) trên tem thùng hàng, sau đó bấm xác nhận đã lấy đủ số lượng tại từng ô kệ.
4. Kết quả đầu ra (Output): Toàn bộ hàng hóa của đơn hàng được thu gom đầy đủ, đúng lô FEFO trong thời gian ngắn nhất và đảm bảo nguyên vẹn điều kiện nhiệt độ.

## CV 3: Kiểm tra chéo, đóng gói (Packing) và dán nhãn vận chuyển

1. Mục tiêu và Ý nghĩa vận hành: Loại bỏ hoàn toàn sai sót lấy nhầm mã SKU hoặc sai số lượng trước khi xuất xưởng, đồng thời đóng gói đảm bảo an toàn cơ học và nhiệt độ cho từng loại hàng FMCG.
2. Dữ liệu đầu vào (Input): Hàng hóa đã tập kết tại bàn đóng gói (Packing Zone); chi tiết đơn hàng gốc trên hệ thống; vật tư đóng gói (thùng carton, màng quấn PE, thùng giữ nhiệt/đá gel cho hàng lạnh).
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – Kiểm tra đối chiếu 100% trước khi đóng gói: Tại khu vực Packing, nhân viên thực hiện quét/đối chiếu lại toàn bộ mã SKU và số lượng thực tế với đơn hàng gốc trên màn hình Web. Nếu phát hiện thiếu hoặc thừa hàng so với phiếu soạn, AI lập tức phát âm thanh/màu sắc cảnh báo và khóa nút hoàn tất đóng gói cho đến khi xử lý xong sai lệch.
- Bước 2 – AI gợi ý quy cách đóng gói và phân tách nhóm hàng: AI tự động hiển thị hướng dẫn đóng gói phù hợp trên thanh trợ lý: nhắc nhở tách riêng hóa mỹ phẩm (xà phòng, nước tẩy rửa) tuyệt đối không đóng chung kiện với thực phẩm/bánh kẹo để tránh nhiễm mùi; gợi ý kích cỡ thùng ghép tối ưu và nhắc bổ sung đá gel/thùng xốp cách nhiệt cho hàng mát/đông lạnh.
- Bước 3 – Dán nhãn kiện hàng và Con người xác nhận hoàn tất: Nhân viên đóng gói hoàn chỉnh, in và dán nhãn vận chuyển (Shipping Label) ghi rõ mã đơn hàng, tuyến giao, số thứ tự kiện (ví dụ: Kiện 1/5) và bấm "Xác nhận hoàn tất đóng gói".
4. Kết quả đầu ra (Output): Các kiện hàng/pallet đã được đóng gói chắc chắn, đúng chuẩn an toàn vệ sinh thực phẩm, dán đủ nhãn vận chuyển và sẵn sàng bàn giao cho bộ phận Outbound.

## Hỏi đáp thường gặp

**Q1 (Picking): Đơn hàng yêu cầu 100 thùng sữa tươi nhưng lô A hết hạn sớm nhất chỉ còn 60 thùng, lô B còn 80 thùng thì lấy thế nào?**
A1: Hệ thống tự động áp dụng quy tắc chia lô FEFO: bạn lấy hết 60 thùng ở lô A (hạn dùng gần nhất) trước, sau đó lấy tiếp 40 thùng ở lô B. Phiếu soạn hàng điện tử sẽ hiển thị rõ vị trí kệ và số lượng của cả hai lô để bạn xác nhận.

**Q2 (Picking): Tại sao đơn hàng có cả mì gói, sữa chua và kem đông lạnh lại không lấy kem trước vì kệ kem ở gần cửa?**
A2: Để đảm bảo chuỗi cung ứng lạnh và tránh rã đông, lộ trình của AI luôn sắp xếp lấy hàng khô (mì gói) trước, tiếp đến hàng mát (sữa chua) và lấy hàng đông lạnh (kem) ở chặng cuối cùng ngay sát khu vực đóng gói giữ nhiệt.

**Q3 (Picking): Khi đi đến kệ lấy hàng nhưng phát hiện lô chỉ định trên phiếu bị thiếu 2 thùng thực tế, tôi có được tự lấy bù từ lô kế bên không?**
A3: Không được tự ý lấy bù từ lô khác vì sẽ làm sai lệch dữ liệu hạn sử dụng và tồn kho. Bạn hãy nhập số lượng thực lấy lên hệ thống để AI ghi nhận thiếu hàng tại vị trí đó, tự động phân bổ lại lô bù hợp lệ và gửi cảnh báo kiểm kê cho bộ phận Storage.

**Q4 (Packing): Khách hàng đặt chung nước giặt OMO và bánh quy bơ Danisa trong cùng một đơn hàng thì có đóng chung vào một thùng carton lớn được không?**
A4: Tuyệt đối không. Theo quy định an toàn vệ sinh thực phẩm của StockOps, nhóm hàng Hóa mỹ phẩm (nước giặt, dầu gội, nước rửa chén) phải được đóng tách riêng kiện hoàn toàn khỏi thực phẩm và bánh kẹo để tránh nhiễm mùi hóa chất.
