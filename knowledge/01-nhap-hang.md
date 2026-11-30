# PHẦN 1. VỊ TRÍ NHÂN VIÊN TIẾP NHẬN / NHẬP HÀNG (RECEIVING – INBOUND)

> Trích từ tài liệu quy trình chính thức `StockOps_QuyTrinh_QuyDinh_QA_5ViTri-v5.docx`. Sửa tài liệu gốc rồi chạy lại scripts/docx_knowledge.py.

Mục tiêu chung: Tổ chức tiếp nhận hàng hóa vào kho chính xác, đúng tiến độ, kiểm soát chặt chẽ điều kiện nhiệt độ, độ ẩm và hạn sử dụng ngay từ cổng kho, tránh ùn tắc khu vực hạ hàng và thiết lập dữ liệu nền cho quy tắc FEFO/FIFO.
Bộ phận liên quan: Phòng Mua hàng, Kế toán kho, Bộ phận Kiểm soát chất lượng (QC), Bộ phận Lưu trữ (Storage) và Quản lý kho.
Đầu vào / Chứng từ: Đơn đặt hàng (PO), Thông báo giao hàng trước (ASN), hợp đồng, lịch xe nhà vận chuyển, tiêu chuẩn nhiệt độ, độ ẩm bảo quản và quy định kiểm định lô hàng.
KPI đánh giá: Tỷ lệ xe vào cổng đúng khung giờ (Time-slot); tỷ lệ PO có ASN đầy đủ; thời gian giải phóng xe tại cửa nhập (Dock-to-Stock time); tỷ lệ phát hiện sớm sai lệch chứng từ/nhiệt độ/độ ẩm.

## Quy định bắt buộc

1. Không tiếp nhận xe chở hàng vào cửa nhập (Dock) nếu chưa có PO được duyệt hoặc chưa đăng ký khung giờ (Time-slot) hợp lệ trên hệ thống.
2. Bắt buộc đo và ghi nhận nhiệt độ, độ ẩm thùng xe lạnh/mát trước khi mở cửa dỡ hàng. Nếu nhiệt độ hoặc độ ẩm vượt ngưỡng cho phép của SKU, phải dừng dỡ hàng ngay lập tức và báo Quản lý kho.
3. Mọi kiện hàng nhập kho bắt buộc phải được dán tem mã lô (Batch ID) gắn ngày nhập kho (phục vụ FIFO), ngày sản xuất và hạn sử dụng (phục vụ FEFO), đồng thời phân luồng dỡ hàng từ xe xuống khu Staging theo trình tự hợp lý (LIFO) trước khi bàn giao cho bộ phận Lưu trữ.
4. Các lô hàng thuộc danh mục yêu cầu kiểm định chất lượng (QC = Có) phải được đưa vào khu cách ly (Quarantine), tuyệt đối không đưa thẳng lên kệ bán hàng.

## CV 1: Tiếp nhận, rà soát, chuẩn hóa và phân loại chứng từ (PO / ASN)

1. Mục tiêu và Ý nghĩa vận hành: Đảm bảo mọi dữ liệu về đơn đặt hàng (PO) và thông báo giao hàng trước (ASN) đều minh bạch, khớp đúng về chủng loại SKU, đơn vị tính (UOM), quy cách đóng gói, số lượng và yêu cầu bảo quản đặc thù trước khi hàng hóa tiếp cận cổng kho.
2. Dữ liệu đầu vào (Input): Dữ liệu PO đã duyệt từ Phòng Mua hàng; thông tin ASN từ nhà cung cấp (mã lô sản xuất, ngày sản xuất, hạn sử dụng, số lượng kiện/pallet); danh mục thuộc tính sản phẩm chuẩn trên StockOps.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – Khởi tạo và tiếp nhận dữ liệu: Nhân viên Inbound đăng nhập vào phân hệ Receiving – Inbound trên giao diện Web StockOps. Hệ thống tự động hiển thị danh sách các PO đang ở trạng thái "Chờ lập kế hoạch".
- Bước 2 – AI quét, đối chiếu và phát hiện bất thường: Ngay khi có PO/ASN mới, AI Smart Assistant tự động kiểm tra tính toàn vẹn dữ liệu giữa PO và ASN. Nếu phát hiện PO thiếu ASN, thiếu thông tin hạn sử dụng dự kiến, hoặc sai lệch đơn vị tính (ví dụ: PO đặt theo Thùng nhưng ASN khai báo theo Lốc/Hộp), AI lập tức bật cảnh báo và liệt kê các trường dữ liệu thiếu. Đồng thời, AI gắn cờ ưu tiên xử lý: Cờ Đỏ (khẩn cấp) cho hàng đông lạnh, hàng mát (2–8°C) hoặc thực phẩm vòng đời ngắn (30–45 ngày); Cờ Xanh (tiêu chuẩn) cho hàng khô và hóa mỹ phẩm.
- Bước 3 – Xử lý ngoại lệ và Con người xác nhận: Nhân viên Inbound rà soát các cảnh báo từ AI, chủ động liên hệ Phòng Mua hàng hoặc nhà cung cấp để bổ sung chứng từ còn thiếu trực tiếp trên biểu mẫu Web. Sau khi kiểm tra đầy đủ, nhân viên bấm nút "Xác nhận PO hợp lệ" để hệ thống khóa dữ liệu chứng từ và chuyển đơn sang trạng thái "Sẵn sàng xếp lịch".
4. Kết quả đầu ra (Output): Bộ dữ liệu PO/ASN sạch, đã được gắn mã phân loại điều kiện bảo quản và mức độ ưu tiên FEFO, làm cơ sở đầu vào cho việc điều phối cửa nhập.

## CV 2: Điều phối lịch xe (Time-slot) và phân bổ nguồn lực (Dock, nhân sự, xe nâng)

1. Mục tiêu và Ý nghĩa vận hành: Tối ưu hóa tần suất xe ra vào cổng theo từng khung giờ, cân bằng tải công việc cho đội ngũ bốc xếp và thiết bị nâng hạ, ngăn chặn triệt để hiện tượng dồn ứ xe tại cổng hoặc quá tải cục bộ tại khu vực tiếp nhận.
2. Dữ liệu đầu vào (Input): Danh sách PO đã xác nhận hợp lệ (kèm tổng số thùng tiêu chuẩn); biểu đồ công suất cửa nhập (Dock Capacity) theo giờ; lịch phân ca nhân sự bốc xếp và trạng thái xe nâng.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI tính toán tải trọng và đề xuất phương án tối ưu: Khi nhân viên chọn các PO để lên lịch, AI phân tích đồng thời sức chứa cửa nhập và năng lực xử lý để đề xuất: (1) Khung giờ trống có mật độ xe thấp nhất; (2) Cửa nhập (Dock) nằm gần nhất với phân khu lưu trữ tương ứng theo luồng chữ U (ví dụ: xe hàng lạnh xếp vào Dock sát cửa đệm kho lạnh); (3) Định mức nhân sự bốc xếp và số lượng xe nâng cần điều động dựa trên tổng số kiện hàng.
- Bước 2 – Xử lý tình huống phát sinh (Trễ lịch / Đến dồn dập): Nếu nhà vận chuyển báo trễ giờ hoặc nhiều xe đến cùng lúc vào giờ cao điểm, AI tự động tính toán lại thứ tự ưu tiên: giữ nguyên hoặc đẩy lên trước đối với xe chở hàng nhạy cảm nhiệt độ/cận date, đồng thời gợi ý dời slot của xe hàng khô sang khung giờ trống kế tiếp và cảnh báo nếu ca làm việc thiếu nhân sự.
- Bước 3 – Con người chốt lịch và Đồng bộ liên phòng ban: Nhân viên Inbound chọn phương án tối ưu từ gợi ý của AI và bấm "Xác nhận Time-slot". Hệ thống tự động cập nhật biểu đồ công suất Dock, phát sinh nhiệm vụ nhận hàng trên lịch đội bốc xếp, gửi thông báo sang bộ phận Storage và xuất mã lịch hẹn cho nhà vận chuyển.
4. Kết quả đầu ra (Output): Lịch tiếp nhận xe chi tiết theo khung giờ – số Dock – nhân sự – thiết bị phụ trách, kèm mã xác nhận lịch hẹn gửi cho nhà vận chuyển.

## CV 3: Chuẩn bị mặt bằng tiếp nhận, khu cách ly (QC) và vùng lưu trữ dự kiến

1. Mục tiêu và Ý nghĩa vận hành: Đảm bảo không gian vật lý bên trong kho (khu hạ hàng tạm, khu kiểm tra chất lượng và các dãy kệ lưu trữ chính thức) luôn sẵn sàng tiếp nhận đúng khối lượng và đúng điều kiện môi trường trước khi mở cửa thùng xe.
2. Dữ liệu đầu vào (Input): Sơ đồ mặt bằng kho luồng chữ U; sức chứa tối đa từng phân khu (tính theo thùng tiêu chuẩn); dữ liệu tồn kho thời gian thực và yêu cầu kiểm định chất lượng (QC) của lô hàng sắp nhập.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI tính toán sức chứa trống và quy hoạch vùng đệm: Dựa trên lịch xe đã chốt, AI tự động kiểm tra quỹ diện tích trống tại 3 khu vực: Khu Receiving & Staging (đủ diện tích sàn đặt tạm hàng để kiểm đếm), Khu Quarantine (tự động giữ chỗ cho các lô hàng bắt buộc kiểm định chất lượng QC), và Khu Storage Zone (xác nhận các dãy kệ đúng vùng nhiệt độ thường, mát hoặc đông lạnh còn đủ sức chứa).
- Bước 2 – AI cảnh báo điểm nghẽn mặt bằng và gợi ý giải phóng: Nếu khu Staging đang bị chiếm dụng bởi hàng cũ chưa kịp cất lên kệ, hoặc kho lạnh đạt mức tải trên 70%, Thanh trợ lý AI bật cảnh báo và chủ động gửi tín hiệu nhắc bộ phận Storage ưu tiên hoàn tất các lệnh cất hàng (Put-away) tồn đọng hoặc gợi ý dồn lô.
- Bước 3 – Kiểm tra thực địa và Con người xác nhận: Nhân viên Inbound kiểm tra thực tế hiện trạng mặt bằng, đảm bảo lối đi xe nâng thông thoáng và nhiệt độ, độ ẩm phòng đệm/kho lạnh đạt chuẩn, sau đó tích chọn "Xác nhận sẵn sàng mặt bằng" trên hệ thống.
4. Kết quả đầu ra (Output): Khu vực hạ hàng, khu cách ly QC và các vị trí kệ mục tiêu được giải phóng sạch sẽ, đúng điều kiện nhiệt độ và độ ẩm, sẵn sàng đón hàng.

## CV 4: Khởi tạo biểu mẫu kiểm đếm, tem nhãn tạm, kiểm tra thực tế và thủ tục cổng

1. Mục tiêu và Ý nghĩa vận hành: Chuẩn bị sẵn công cụ định danh vật lý gắn dữ liệu FEFO/FIFO, thực hiện kiểm đếm, đo nhiệt độ và độ ẩm thực tế khi xe cập bến và hoàn tất thủ tục nhập kho chính thức.
2. Dữ liệu đầu vào (Input): Thông tin chi tiết các PO trong khung giờ tiếp nhận; quy tắc mã hóa lô hàng (Batch ID); thông số nhiệt độ, độ ẩm đo thực tế trên thùng xe và biên bản kiểm đếm tại Dock.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI tự động khởi tạo dữ liệu định danh (Pre-labeling) và Checklist: Trước giờ xe cập bến 30 phút, AI tự động ghép nối Mã SKU + Ngày nhập + Hạn sử dụng để tạo lập sẵn Mã lô (Batch ID) chuẩn FEFO/FIFO, thiết kế nhãn cảnh báo trực quan (ký hiệu kho lạnh, nhãn cách ly QC) và hiển thị Checklist hành động nhanh cho nhân viên Inbound.
- Bước 2 – Đo nhiệt độ, độ ẩm và kiểm đếm tại Dock: Khi xe tới cổng, nhân viên đối chiếu mã lịch hẹn, cấp thẻ an toàn và in phiếu kiểm đếm cùng tem nhãn tạm. Trước khi dỡ hàng, nhân viên đo nhiệt độ và độ ẩm thùng xe lạnh/mát và nhập lên Web. Nếu nhiệt độ hoặc độ ẩm vượt ngưỡng cho phép, AI lập tức phát cảnh báo đỏ và khuyến nghị từ chối nhận hàng hoặc chuyển khu cách ly chờ xử lý.
- Bước 3 – Đối chiếu sai lệch và Xác nhận nhập kho: Nhân viên tiến hành kiểm đếm số lượng và tình trạng ngoại quan thực tế tại khu vực hạ hàng. Nếu hàng hóa đạt yêu cầu (đủ số lượng, đúng chủng loại và nguyên vẹn quy cách), nhân viên dán tem Batch ID lên từng kiện/pallet và bấm "Hoàn tất nhận hàng" để hệ thống ghi nhận tồn kho tạm, đồng thời tự động chuyển giao sang khâu Lưu trữ (Storage). Ngược lại, nếu phát hiện thiếu hàng, sai mã SKU hoặc hư hỏng so với PO/ASN, AI tự động khoanh vùng sai lệch, lập phiếu ghi nhận bất thường và trả lại (từ chối nhập kho) đối với phần hàng sai lệch để đối soát với nhà cung cấp.
4. Kết quả đầu ra (Output): Hàng hóa đạt chuẩn đã được dán tem định danh FEFO/FIFO, biên bản kiểm đếm/kiểm tra nhiệt độ – độ ẩm được lưu trữ và lệnh cất hàng (Put-away) được kích hoạt tự động.

## Hỏi đáp thường gặp

**Q1 (Inbound): Hôm nay có những PO nào cần ưu tiên xử lý trước?**
A1: Hệ thống tự động gắn Cờ Đỏ ưu tiên cho các PO chứa hàng đông lạnh (≤ -18°C), hàng mát (2–8°C) và thực phẩm vòng đời ngắn (30–45 ngày). Bạn hãy kiểm tra danh sách PO Cờ Đỏ trên đầu màn hình Inbound, rà soát thông tin ASN và xếp lịch Time-slot sớm nhất cho các đơn này.

**Q2 (Inbound): Xe chở hàng lạnh đến nơi nhưng đo nhiệt độ thùng xe là 11°C (vượt ngưỡng 2–8°C) hoặc độ ẩm vượt chuẩn, tôi phải xử lý thế nào?**
A2: Tuyệt đối không dỡ hàng đưa vào kho mát. Bạn hãy nhập thông số nhiệt độ và độ ẩm thực tế lên hệ thống để AI kích hoạt cảnh báo đỏ và lập biên bản bất thường, đồng thời giữ nguyên hàng trên xe hoặc chuyển tạm vào khu cách ly (Quarantine) và báo ngay cho Quản lý kho cùng bộ phận QC quyết định từ chối nhận hay xử lý ngoại lệ.

**Q3 (Inbound): Nhà cung cấp gửi PO nhưng thiếu thông báo giao hàng trước (ASN) và thiếu hạn sử dụng thì có được nhận hàng không?**
A3: Không được xác nhận hợp lệ ngay. Hệ thống sẽ bật cảnh báo vàng liệt kê trường dữ liệu thiếu. Bạn cần liên hệ Phòng Mua hàng hoặc nhà cung cấp để bổ sung đầy đủ ngày sản xuất, hạn sử dụng và đơn vị tính chuẩn (Thùng) lên Web thì mới có thể khởi tạo mã lô FEFO/FIFO và mở lịch tiếp nhận.

**Q4 (Inbound): Hai xe hàng đến cổng cùng lúc vào khung giờ cao điểm thì xếp xe nào vào Dock trước?**
A4: Theo thuật toán điều phối của StockOps, xe chở hàng nhạy cảm nhiệt độ, độ ẩm (kho đông, kho mát) hoặc hàng cận date luôn được ưu tiên vào Dock sát cửa đệm kho lạnh trước. Xe chở hàng khô hoặc hóa mỹ phẩm sẽ được AI gợi ý dời sang khung giờ trống kế tiếp để tránh ùn tắc khu vực Staging.
