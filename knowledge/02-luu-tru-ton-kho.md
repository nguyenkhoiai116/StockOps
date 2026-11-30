# PHẦN 2. VỊ TRÍ NHÂN VIÊN LƯU TRỮ & KIỂM SOÁT TỒN KHO (STORAGE & INVENTORY)

> Trích từ tài liệu quy trình chính thức `StockOps_QuyTrinh_QuyDinh_QA_5ViTri-v5.docx`. Sửa tài liệu gốc rồi chạy lại scripts/docx_knowledge.py.

Mục tiêu chung: Đưa hàng hóa sau tiếp nhận lên đúng vị trí ô kệ (Bin) theo điều kiện bảo quản và tần suất xuất nhập; duy trì độ chính xác tồn kho tuyệt đối, giám sát nhiệt độ/độ ẩm 24/7 và chủ động cảnh báo hàng cận date hoặc tồn kho chậm luân chuyển (SLOB).
Bộ phận liên quan: Bộ phận Nhập hàng (Inbound), Bộ phận Soạn hàng (Picking), Bộ phận Bảo trì kỹ thuật kho lạnh và Quản lý kho.
Đầu vào / Chứng từ: Lệnh cất hàng (Put-away Task), sơ đồ vị trí kệ (Bin Location Map), dữ liệu mã lô (Batch ID), thông số cảm biến nhiệt độ/độ ẩm và kế hoạch kiểm kê định kỳ (Cycle Count).
KPI đánh giá: Tỷ lệ cất hàng đúng vị trí quy định (Put-away Accuracy); thời gian hoàn thành lệnh cất hàng; độ chính xác tồn kho thực tế so với hệ thống (Inventory Accuracy); tỷ lệ hủy hàng do hết hạn.

## Quy định bắt buộc

1. Hàng hóa sau khi hoàn tất nhận hàng tại Inbound phải được cất lên kệ chính thức trong vòng 60 phút (đối với hàng thường/khô) và tối đa 20 phút (đối với hàng mát/đông lạnh).
2. Cấm tuyệt đối việc xếp lẫn lộn các mã lô (Batch ID) có hạn sử dụng khác nhau vào cùng một vị trí lấy hàng trực tiếp nếu chưa phân tách rõ ràng; lô cũ hơn phải đặt phía ngoài/trên để lấy trước theo FEFO.
3. Khi nhiệt độ kho mát vượt ngưỡng 8°C hoặc kho đông vượt ngưỡng -18°C liên tục quá 15 phút, nhân viên Storage phải kích hoạt quy trình ứng cứu nhiệt độ và báo cáo ngay cho Quản lý kho.
4. Mọi lô hàng đã hết hạn sử dụng (số ngày còn lại ≤ 0) phải được dán nhãn đỏ và di dời khỏi kệ lưu trữ sang khu cách ly chờ hủy trong vòng 2 giờ kể từ khi hệ thống phát cảnh báo.

## CV 1: Tiếp nhận lệnh cất hàng (Put-away) và tối ưu hóa vị trí lưu trữ (Slotting)

1. Mục tiêu và Ý nghĩa vận hành: Phân bổ hàng hóa từ khu vực Staging/Quarantine lên các dãy kệ lưu trữ chính thức một cách khoa học, tối ưu không gian kệ và rút ngắn quãng đường di chuyển cho khâu lấy hàng sau này.
2. Dữ liệu đầu vào (Input): Danh sách các lô hàng đã hoàn tất kiểm đếm tại Inbound; sơ đồ sức chứa từng ô kệ (Bin); phân loại nhóm hàng ABC và điều kiện nhiệt độ của từng SKU.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI phân tích thuộc tính hàng và đề xuất ô kệ tối ưu: Ngay khi Inbound hoàn tất nhận hàng, AI Smart Assistant tự động tính toán thể tích/số thùng tiêu chuẩn và đối chiếu với sơ đồ kho luồng chữ U để chỉ định chính xác mã ô kệ (Bin ID) cho từng lô: hàng nhóm A (tần suất xuất cao) được gợi ý đặt ở tầng thấp gần khu vực Picking; hàng lạnh/đông được khóa chặt chỉ cho phép gán vào vùng nhiệt độ tương ứng; các lô mới có hạn sử dụng xa hơn sẽ được sắp xếp phía sau lô cũ theo nguyên tắc FEFO.
- Bước 2 – Cảnh báo xung đột nhiệt độ và tối ưu gom lô: Nếu nhân viên dự định đặt hàng vào sai phân khu nhiệt độ hoặc ô kệ không đủ tải trọng, hệ thống tự động chặn thao tác và báo lỗi. Trường hợp kho sắp đầy, AI gợi ý dồn các kiện lẻ cùng mã SKU và cùng hạn sử dụng vào chung một ô kệ để giải phóng diện tích.
- Bước 3 – Thực hiện cất hàng và Con người xác nhận: Nhân viên Storage dùng xe nâng vận chuyển hàng tới đúng mã kệ AI gợi ý, quét/đối chiếu mã vị trí và bấm "Xác nhận hoàn tất Put-away" trên giao diện Web để ghi nhận tồn kho chính thức.
4. Kết quả đầu ra (Output): Hàng hóa được sắp xếp ngăn nắp trên đúng ô kệ chuẩn nhiệt độ, cập nhật vị trí lưu trữ thời gian thực trên hệ thống StockOps.

## CV 2: Giám sát điều kiện môi trường bảo quản (Nhiệt độ / Độ ẩm) và xử lý sự cố

1. Mục tiêu và Ý nghĩa vận hành: Bảo vệ chất lượng các lô hàng FMCG nhạy cảm (sữa, thực phẩm tươi sống, hàng đông lạnh), ngăn ngừa hư hỏng hàng loạt do sự cố thiết bị làm lạnh hoặc biến động nhiệt độ.
2. Dữ liệu đầu vào (Input): Dữ liệu nhiệt độ/độ ẩm theo thời gian thực từ các phân khu kho mát (2–8°C), kho đông (≤ -18°C), kho thường (18–28°C) và ngưỡng an toàn của từng nhóm SKU.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI theo dõi liên tục và phát hiện bất thường: Hệ thống đối chiếu liên tục thông số môi trường thực tế với dải nhiệt độ tiêu chuẩn của hàng hóa đang lưu trữ trong từng phân khu.
- Bước 2 – Kích hoạt cảnh báo đa cấp và đề xuất ứng phó: Khi nhiệt độ vượt ngưỡng an toàn (ví dụ: kho mát tăng lên 9,1°C vượt ngưỡng 2–8°C), Thanh trợ lý AI lập tức phát tín hiệu cảnh báo đỏ trên màn hình của nhân viên Storage và Quản lý kho, liệt kê danh sách các lô hàng đang chịu rủi ro trong khu vực đó và đề xuất phương án di dời khẩn cấp sang kho dự phòng.
- Bước 3 – Xử lý hiện trường và Con người xác nhận: Nhân viên Storage phối hợp kỹ thuật kiểm tra cửa kho/dàn lạnh, thực hiện di dời hàng nếu cần thiết, ghi nhận nguyên nhân và bấm "Xác nhận đã xử lý sự cố" để lưu vào nhật ký vận hành.
4. Kết quả đầu ra (Output): Nhiệt độ các phân khu được duy trì ổn định trong ngưỡng an toàn; mọi biến động đều được phản hồi và xử lý tức thời.

## CV 3: Kiểm soát vòng đời hạn sử dụng (FEFO) và xử lý hàng tồn chậm luân chuyển (SLOB)

1. Mục tiêu và Ý nghĩa vận hành: Chủ động nhận diện sớm các lô hàng sắp chạm ngưỡng cận date hoặc tồn đọng lâu ngày để có biện pháp đẩy hàng kịp thời, giảm thiểu tối đa chi phí hủy hàng.
2. Dữ liệu đầu vào (Input): Dữ liệu ngày sản xuất, hạn sử dụng của toàn bộ các lô hàng đang tồn kho; tốc độ xuất kho trung bình của từng SKU và ngưỡng cảnh báo FEFO đã thiết lập.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI quét hạn sử dụng và dự báo khả năng tiêu thụ: Hàng ngày, AI tự động tính toán số ngày sử dụng còn lại của từng lô hàng và so sánh với tốc độ bán ra thực tế để đánh giá xác suất tiêu thụ hết trước khi hết hạn.
- Bước 2 – Phân loại mức độ rủi ro và đề xuất hành động: AI chia danh sách hàng hóa thành 3 nhóm: (1) Nhóm Cận date (màu vàng) – tự động đẩy lên đầu danh sách ưu tiên xuất kho và thông báo cho bộ phận Kinh doanh/Quản lý để chạy chương trình khuyến mãi xả hàng; (2) Nhóm Tồn chậm SLOB – gợi ý chuyển vị trí sang khu vực lưu trữ phụ để nhường kệ chính cho hàng bán chạy; (3) Nhóm Đã hết hạn (màu đỏ) – tự động khóa trạng thái lô hàng, cấm tuyệt đối mọi lệnh xuất bán.
- Bước 3 – Cách ly vật lý và Con người xác nhận hủy/xử lý: Với các lô đã hết hạn bị hệ thống khóa, nhân viên Storage tiến hành dán nhãn đỏ, di dời ngay lô hàng ra khỏi kệ chính vào khu vực cách ly chờ hủy (Defect/Expired Zone) và lập phiếu đề nghị hủy lô trình Quản lý kho phê duyệt.
4. Kết quả đầu ra (Output): Danh sách cảnh báo lô cận date được cập nhật liên tục; các lô hết hạn được cách ly an toàn, không bao giờ lọt vào đơn hàng xuất cho khách.

## CV 4: Tổ chức kiểm kê tuần hoàn (Cycle Count) và đối soát sai lệch tồn kho

1. Mục tiêu và Ý nghĩa vận hành: Duy trì sự khớp đúng 100% giữa số lượng tồn kho trên phần mềm và số lượng vật lý trên kệ mà không cần phải dừng hoạt động toàn kho để tổng kiểm kê.
2. Dữ liệu đầu vào (Input): Sổ cái tồn kho theo từng ô kệ (Bin); lịch sử biến động giao dịch nhập/xuất; danh sách các vị trí có tần suất giao dịch cao hoặc từng phát sinh chênh lệch.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI lập danh sách kiểm kê thông minh hàng ngày: Thay vì kiểm kê dàn trải, AI phân tích dữ liệu giao dịch để chọn ra 10–15 vị trí kệ có rủi ro sai lệch cao nhất (các mã hàng nhóm A luân chuyển nhanh, các ô kệ vừa có thao tác chia lô FEFO hoặc các vị trí sắp chạm mức tồn tối thiểu) để giao nhiệm vụ kiểm kê đầu ca cho nhân viên Storage.
- Bước 2 – Thực hiện kiểm đếm và AI đối chiếu sai lệch: Nhân viên tới các ô kệ được chỉ định, đếm số lượng thùng thực tế và nhập kết quả lên Web. AI tự động so sánh số thực đếm với số sổ sách: nếu khớp 100%, hệ thống ghi nhận đạt chuẩn; nếu phát sinh chênh lệch (thừa hoặc thiếu), AI truy xuất ngược lịch sử giao dịch gần nhất của ô kệ đó để gợi ý nguyên nhân (ví dụ: lấy nhầm từ kệ bên cạnh).
- Bước 3 – Con người xác nhận điều chỉnh tồn kho: Nhân viên Storage kiểm tra lại hiện trường theo gợi ý truy vết của AI, lập biên bản giải trình chênh lệch và gửi yêu cầu để Quản lý kho phê duyệt điều chỉnh số liệu tồn kho.
4. Kết quả đầu ra (Output): Dữ liệu tồn kho luôn sạch và chính xác theo thời gian thực, ngăn ngừa tình trạng "tồn ảo" gây thiếu hàng khi soạn đơn.

## Hỏi đáp thường gặp

**Q1 (Storage): Lô hàng mới nhập nên xếp vào ô kệ nào để tối ưu vận hành?**
A1: Bạn hãy tuân theo chỉ định mã ô kệ (Bin ID) của AI trên lệnh Put-away: hàng nhóm A (tần suất xuất cao) đặt ở tầng thấp gần khu vực Picking; hàng lạnh/đông bắt buộc đưa vào đúng vùng nhiệt độ (2–8°C hoặc ≤ -18°C); nếu ô kệ đã có lô cũ cùng mã SKU, hãy xếp lô mới phía sau để lô cũ xuất trước theo chuẩn FEFO.

**Q2 (Storage): Nhiệt độ kho mát đang báo 9,1°C (vượt ngưỡng 2–8°C), hệ thống yêu cầu làm gì?**
A2: Đây là cảnh báo mức độ cao. Bạn cần kiểm tra ngay cửa kho mát và hệ thống làm lạnh, báo bộ phận kỹ thuật xử lý. Nếu sau 15 phút nhiệt độ không giảm về dưới 8°C, hãy di dời khẩn cấp các lô sữa và thực phẩm lạnh (được liệt kê trong cảnh báo AI) sang kho lạnh dự phòng và xác nhận xử lý sự cố trên Web.

**Q3 (Storage): Tôi phát hiện một lô hàng đã hết hạn sử dụng trên kệ, tôi có thể tự xóa số liệu tồn kho của lô đó trên Web không?**
A3: Không. Hệ thống đã tự động khóa lô hàng này để chặn xuất bán. Bạn không có quyền tự xóa tồn kho; hãy dán nhãn đỏ, chuyển lô hàng sang khu vực cách ly chờ hủy (Defect/Expired Zone) và lập phiếu đề nghị hủy lô gửi Quản lý kho phê duyệt.

**Q4 (Storage): Khi kiểm kê tuần hoàn (Cycle Count) thấy số thực tế lệch so với sổ sách thì xử lý ra sao?**
A4: Bạn nhập chính xác số thùng thực đếm lên Web. AI sẽ tự động truy xuất lịch sử giao dịch gần nhất của ô kệ đó để gợi ý nguyên nhân (như lấy nhầm kệ kế bên hoặc nhập sai mã lô). Sau khi kiểm tra lại hiện trường, bạn gửi biên bản giải trình để Quản lý kho duyệt điều chỉnh tồn kho.
