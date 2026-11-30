# PHẦN 4. VỊ TRÍ NHÂN VIÊN XUẤT HÀNG & GIAO NHẬN (SHIPPING – OUTBOUND)

> Trích từ tài liệu quy trình chính thức `StockOps_QuyTrinh_QuyDinh_QA_5ViTri-v5.docx`. Sửa tài liệu gốc rồi chạy lại scripts/docx_knowledge.py.

Mục tiêu chung: Tập kết đúng tuyến giao hàng, kiểm soát chặt chẽ điều kiện phương tiện vận tải (đặc biệt là xe lạnh), tối ưu hóa sơ đồ chất xếp hàng lên xe theo thứ tự giao hàng (LIFO) và bàn giao chứng từ xuất kho chính xác, đúng giờ.
Bộ phận liên quan: Bộ phận Đóng gói (Packing), Đội xe vận tải / Nhà vận chuyển, Kế toán kho, Khách hàng / Cửa hàng nhận hàng và Quản lý kho.
Đầu vào / Chứng từ: Kế hoạch điều phối chuyến xe (Load Plan), phiếu xuất kho, hóa đơn/biên bản bàn giao hàng hóa, danh sách kiện hàng đã đóng gói tại khu vực Staging Outbound.
KPI đánh giá: Tỷ lệ giao hàng đúng hạn và đầy đủ (OTIF – On-Time In-Full); thời gian bốc xếp lên xe; tỷ lệ sai sót nhầm tuyến giao; tỷ lệ tuân thủ kiểm tra nhiệt độ xe lạnh trước khi xuất.

## Quy định bắt buộc

1. Cấm tuyệt đối việc xếp hàng đông lạnh (≤ -18°C) hoặc hàng mát (2–8°C) lên xe tải thùng kín thông thường không có thiết bị làm lạnh đạt chuẩn.
2. Hàng hóa lên xe phải được chất xếp theo nguyên tắc vào sau ra trước (LIFO) tương ứng với lộ trình giao hàng: điểm giao cuối cùng xếp sâu bên trong đầu xe, điểm giao đầu tiên xếp sát cửa xe.
3. Không xếp chồng các kiện hàng nặng (nước đóng chai, dầu ăn, nước giặt) lên trên các kiện hàng dễ vỡ hoặc bao bì mềm (bánh mì tươi, mì gói, kem hộp).
4. Chỉ được phép bấm "Hoàn tất xuất kho" và cho xe rời cổng sau khi đã đếm đủ 100% số kiện lên xe và có chữ ký xác nhận của tài xế trên biên bản bàn giao.

## CV 1: Tập kết hàng theo tuyến giao (Staging) và kiểm tra điều kiện phương tiện vận tải

1. Mục tiêu và Ý nghĩa vận hành: Phân loại các kiện hàng đã đóng gói vào đúng ô tập kết của từng chuyến xe và đảm bảo phương tiện vận chuyển đáp ứng đủ tiêu chuẩn kỹ thuật, vệ sinh và nhiệt độ.
2. Dữ liệu đầu vào (Input): Danh sách các đơn hàng đã hoàn tất đóng gói; lịch phân tuyến xe giao hàng; thông tin loại xe (xe tải thùng kín, xe bảo ôn, xe đông lạnh) và nhiệt độ thực tế thùng xe.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI phân luồng tập kết theo tuyến xe: Ngay khi bộ phận Packing xác nhận hoàn tất đơn hàng, AI tự động nhóm các đơn hàng thuộc cùng một tuyến đường hoặc cùng một chuyến xe vào một ô tập kết (Outbound Staging Lane) cố định trên sơ đồ kho chữ U để tránh thất lạc hoặc xếp nhầm xe.
- Bước 2 – Kiểm tra điều kiện xe và Cơ chế chặn thông minh của AI: Khi xe vận chuyển cập cửa xuất (Outbound Dock), nhân viên Outbound kiểm tra tình trạng vệ sinh thùng xe và nhập thông số nhiệt độ thùng xe lên hệ thống. AI tự động đối chiếu loại hàng của chuyến với loại xe: nếu phát hiện đơn hàng có chứa thực phẩm đông lạnh/hàng mát nhưng lại điều động xe tải thường (hoặc thùng xe lạnh chưa đạt nhiệt độ quy định), AI lập tức kích hoạt cơ chế khóa giao dịch, hiển thị cảnh báo đỏ: "Chặn xuất hàng: Đơn có hàng lạnh/đông lạnh, bắt buộc sử dụng xe lạnh đạt chuẩn".
- Bước 3 – Con người xác nhận phương tiện đạt chuẩn: Chỉ khi phương tiện đáp ứng đầy đủ điều kiện nhiệt độ và vệ sinh, nhân viên Outbound mới bấm "Xác nhận xe đạt chuẩn" để mở khóa lệnh chất xếp hàng.
4. Kết quả đầu ra (Output): Toàn bộ kiện hàng của chuyến được gom gọn tại đúng cửa xuất; phương tiện vận chuyển được kiểm duyệt đạt chuẩn an toàn và nhiệt độ.

## CV 2: Đề xuất sơ đồ chất xếp hàng lên xe (LIFO) và giám sát bốc xếp

1. Mục tiêu và Ý nghĩa vận hành: Sắp xếp hàng hóa lên thùng xe khoa học theo nguyên tắc vào sau ra trước (LIFO – Last-In, First-Out) kết hợp phân bổ tải trọng, giúp tài xế dỡ hàng nhanh tại từng điểm giao mà không làm hư hỏng hàng hóa.
2. Dữ liệu đầu vào (Input): Danh sách các đơn hàng trên cùng một chuyến xe kèm thứ tự các điểm giao hàng trên tuyến; số lượng kiện, kích thước và đặc tính chịu lực của từng kiện hàng.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI tính toán sơ đồ chất xếp tối ưu (Load Plan): Dựa trên lộ trình giao hàng từ điểm đầu đến điểm cuối, AI tự động tạo sơ đồ hướng dẫn thứ tự bốc xếp lên xe theo nguyên tắc LIFO: các đơn hàng giao ở điểm cuối cùng của tuyến sẽ được xếp vào sâu phía trong đầu thùng xe trước; các đơn hàng giao ở điểm đầu tiên sẽ được xếp ở ngoài cùng ngay sát cửa xe. Đồng thời, AI nhắc nhở nguyên tắc xếp hàng nặng/cứng ở dưới đáy và hàng nhẹ/dễ vỡ ở phía trên.
- Bước 2 – Quét kiểm soát từng kiện khi đưa lên xe: Đội bốc xếp đưa hàng lên xe theo thứ tự hiển thị trên màn hình của nhân viên Outbound. Nhân viên đối chiếu mã kiện hàng khi bốc lên xe để đảm bảo không bỏ sót kiện nào tại kho và không xếp nhầm kiện của chuyến xe khác.
- Bước 3 – Con người xác nhận hoàn tất bốc xếp: Sau khi kiện hàng cuối cùng được đưa lên xe và niêm phong/khóa cửa thùng xe, nhân viên Outbound bấm "Xác nhận đủ hàng lên xe" trên hệ thống.
4. Kết quả đầu ra (Output): Hàng hóa được chất xếp an toàn, tối ưu không gian thùng xe và đúng thứ tự dỡ hàng tại các điểm giao.

## CV 3: Phát hành chứng từ xuất kho, đối chiếu bàn giao và trừ tồn kho chính thức

1. Mục tiêu và Ý nghĩa vận hành: Hoàn tất thủ tục pháp lý và kế toán cho lô hàng xuất xưởng, đồng bộ dữ liệu trừ tồn kho chính thức trên hệ thống và giải phóng xe rời cổng đúng giờ.
2. Dữ liệu đầu vào (Input): Xác nhận hoàn tất bốc xếp; thông tin tài xế, biển số xe và hệ thống chứng từ điện tử trên StockOps.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – Tự động tổng hợp chứng từ xuất kho: Hệ thống tự động trích xuất Phiếu xuất kho, Biên bản bàn giao hàng hóa và Bảng kê chi tiết mã lô (Batch ID) đã xuất cho từng đơn hàng.
- Bước 2 – Bàn giao và ký xác nhận với tài xế: Nhân viên Outbound in chứng từ, kiểm tra lần cuối thông tin biển số xe, số lượng tổng kiện giao nhận và cùng tài xế ký xác nhận trên biên bản bàn giao.
- Bước 3 – Xác nhận xuất kho và Cập nhật sổ cái tồn kho: Nhân viên bấm nút "Hoàn tất xuất kho (Confirm Outbound)". Tại thời điểm này, lớp xử lý nghiệp vụ (Backend Flask) chính thức ghi nhận giao dịch xuất kho vào cơ sở dữ liệu, thực hiện trừ số lượng tồn kho thực tế của từng mã lô và gửi thông báo cập nhật trạng thái đơn hàng sang bộ phận Kế toán kho và Quản lý kho.
4. Kết quả đầu ra (Output): Xe rời cổng đúng giờ với đầy đủ chứng từ hợp lệ; dữ liệu tồn kho trên hệ thống StockOps được khấu trừ chính xác theo từng mã lô.

## Hỏi đáp thường gặp

**Q1 (Outbound): Chuyến xe giao hàng hôm nay có 3 điểm dừng (Điểm A → Điểm B → Điểm C), tôi phải xếp hàng lên xe theo thứ tự nào?**
A1: Bạn phải xếp theo sơ đồ LIFO (vào sau ra trước) do AI đề xuất: đưa toàn bộ hàng của Điểm C (giao cuối cùng) vào sâu bên trong đầu thùng xe trước, tiếp theo là hàng của Điểm B ở giữa, và xếp hàng của Điểm A (giao đầu tiên) ở ngoài cùng sát cửa xe để tài xế dỡ hàng nhanh nhất.

**Q2 (Outbound): Đơn hàng có thùng gà đông lạnh nhưng nhà vận chuyển điều xe tải thùng kín thường tới nhận hàng thì có được xuất không?**
A2: Không được phép xuất. Khi bạn nhập thông tin xe thường lên hệ thống, StockOps sẽ tự động chặn giao dịch và báo đỏ yêu cầu đổi sang xe đông lạnh đạt chuẩn (≤ -18°C). Bạn cần liên hệ điều phối vận tải đổi xe ngay.

**Q3 (Outbound): Dữ liệu tồn kho trên hệ thống bị trừ đi vào thời điểm nào? Khi nhân viên Picking lấy hàng hay khi xe rời kho?**
A3: Khi nhân viên Picking lấy hàng, số lượng đó mới được chuyển sang trạng thái "Đã giữ chỗ cho đơn hàng" (Reserved). Tồn kho thực tế chỉ bị khấu trừ chính thức trên sổ cái khi nhân viên Outbound bấm nút "Hoàn tất xuất kho (Confirm Outbound)" sau khi bốc hàng lên xe và ký bàn giao xong.

**Q4 (Outbound): Nếu phát hiện thiếu 1 kiện hàng tại cửa xuất khi đang bốc lên xe thì xử lý thế nào?**
A4: Tạm dừng xác nhận hoàn tất bốc xếp, kiểm tra lại mã kiện trên sơ đồ khu vực Staging Outbound và bàn đóng gói Packing. Tuyệt đối không cho xe xuất bến khi số kiện thực tế chưa khớp với biên bản bàn giao.
