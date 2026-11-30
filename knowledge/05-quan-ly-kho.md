# PHẦN 5. VỊ TRÍ QUẢN LÝ VẬN HÀNH KHO (WAREHOUSE MANAGEMENT / SUPERVISOR)

> Trích từ tài liệu quy trình chính thức `StockOps_QuyTrinh_QuyDinh_QA_5ViTri-v5.docx`. Sửa tài liệu gốc rồi chạy lại scripts/docx_knowledge.py.

Mục tiêu chung: Giám sát toàn cảnh hoạt động của cả 4 phân khu kho theo thời gian thực; chủ động điều phối nhân sự, giải tỏa điểm nghẽn dây chuyền, phê duyệt các nghiệp vụ ngoại lệ quan trọng và tối ưu hóa chi phí vận hành kho.
Bộ phận liên quan: Toàn bộ 4 phân khu vận hành (Inbound, Storage, Picking/Packing, Outbound), Ban Giám đốc, Phòng Mua hàng, Phòng Kinh doanh và Kế toán.
Đầu vào / Chứng từ: Dashboard điều hành tổng quan, báo cáo KPI thời gian thực, dữ liệu dự báo nhu cầu xuất nhập, nhật ký cảnh báo rủi ro từ AI và các phiếu trình phê duyệt ngoại lệ.
KPI đánh giá: Tổng chi phí vận hành kho trên mỗi đơn hàng; tỷ lệ hoàn thành đơn hàng đúng hạn (SLA); tỷ lệ hủy hàng cận date/hư hỏng; hiệu suất sử dụng diện tích kho và năng suất lao động bình quân.

## Quy định bắt buộc

1. Quản lý kho là cấp thẩm quyền duy nhất được phê duyệt các thao tác làm thay đổi dữ liệu gốc: hủy lô hàng hết hạn, điều chỉnh chênh lệch tồn kho sau kiểm kê và duyệt đơn đặt hàng bổ sung (Reorder).
2. Mọi quyết định phê duyệt ngoại lệ đều phải dựa trên đối chiếu dữ liệu thực tế và lưu vết kiểm toán (Audit Trail) ghi rõ lý do phê duyệt.
3. Khi hệ thống phát cảnh báo điểm nghẽn dây chuyền (tỷ lệ lấp đầy khu Staging vượt 85% hoặc tồn đọng đơn hàng quá ngưỡng SLA), Quản lý kho phải thực hiện điều phối nhân sự chéo trong vòng 30 phút.
4. Trường hợp mất kết nối mạng hoặc dịch vụ AI gián đoạn, Quản lý kho chịu trách nhiệm kích hoạt quy trình vận hành dự phòng thủ công theo biểu mẫu chuẩn và cập nhật bù dữ liệu ngay khi hệ thống khôi phục.

## CV 1: Giám sát toàn cảnh vận hành theo thời gian thực và xử lý điểm nghẽn liên phòng ban

1. Mục tiêu và Ý nghĩa vận hành: Nắm bắt tức thời tiến độ công việc tại mọi mắt xích trong kho, phát hiện sớm các khu vực bị ùn tắc để chỉ đạo điều phối kịp thời trước khi xảy ra trễ chuyến xuất hàng.
2. Dữ liệu đầu vào (Input): Dữ liệu tổng hợp trực tiếp từ 4 phân khu trên Dashboard của Quản lý kho; các tín hiệu cảnh báo từ AI Smart Assistant.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – Theo dõi Dashboard điều hành tổng quan: Quản lý kho đăng nhập vào giao diện quản trị để theo dõi các chỉ số sống: tiến độ xe nhập tại Dock, tỷ lệ lấp đầy của từng vùng nhiệt độ, số lượng đơn hàng đang chờ soạn, tiến độ đóng gói và lịch xe xuất bến trong ngày.
- Bước 2 – AI nhận diện điểm nghẽn dây chuyền và gợi ý giải pháp: Khi phát hiện sự mất cân đối giữa các khâu (ví dụ: lượng đơn hàng xuất buổi chiều tăng đột biến khiến khâu Picking quá tải trong khi khâu Inbound đã hoàn thành xong việc buổi sáng, hoặc khu vực Staging đang đầy 90% làm chậm tốc độ dỡ hàng), AI tự động gửi cảnh báo kèm đề xuất giải pháp điều phối cụ thể lên màn hình của Quản lý kho.
- Bước 3 – Ra quyết định điều hành: Quản lý kho xem xét đề xuất của AI và phát lệnh chỉ đạo trực tiếp cho trưởng nhóm các phân khu thực hiện giải tỏa điểm nghẽn.
4. Kết quả đầu ra (Output): Các phân khu vận hành nhịp nhàng, thông suốt; các điểm nghẽn cục bộ được giải quyết ngay từ khi mới phát sinh.

## CV 2: Dự báo tải công việc và điều phối, cân bằng tải nhân sự theo ca làm việc

1. Mục tiêu và Ý nghĩa vận hành: Chủ động bố trí đủ nhân lực và thiết bị cho các khung giờ cao điểm hoặc mùa vụ khuyến mãi, tránh tình trạng nơi thừa người nơi thiếu việc.
2. Dữ liệu đầu vào (Input): Kế hoạch nhập hàng (PO) và kế hoạch đơn hàng xuất (DO) dự kiến trong ca/ngày/tuần; dữ liệu dự báo nhu cầu SKU từ mô hình AI; danh sách nhân sự trực ca và định mức năng suất.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI dự báo khối lượng công việc và nhu cầu nhân lực: Dựa trên dữ liệu đơn hàng đã lên lịch và thuật toán dự báo nhu cầu, AI tính toán tổng khối lượng công việc (số thùng cần nhập, số dòng đơn cần soạn, số chuyến xe cần xuất) theo từng khung giờ và đối chiếu với số nhân sự hiện có ở mỗi tổ.
- Bước 2 – Đề xuất phương án điều chuyển nhân sự chéo: Nếu dự báo cho thấy tổ Picking & Packing bị thiếu hụt 30% năng lực xử lý trong khung giờ 14h00–17h00, AI đề xuất điều chuyển tạm thời 2 nhân sự từ tổ Inbound sang hỗ trợ soạn hàng sau khi hoàn tất lịch xe nhập đầu giờ chiều.
- Bước 3 – Con người phê duyệt phân ca: Quản lý kho kiểm tra tình hình thực tế, duyệt phương án điều chuyển nhân sự trên hệ thống để cập nhật quyền truy cập màn hình nghiệp vụ tạm thời cho nhân viên được điều động.
4. Kết quả đầu ra (Output): Kế hoạch phân bổ nhân lực linh hoạt, tối ưu hóa chi phí làm thêm giờ và đảm bảo 100% đơn hàng hoàn thành đúng cam kết SLA.

## CV 3: Phê duyệt các nghiệp vụ trọng yếu và kiểm soát ngoại lệ (Human-in-the-Loop)

1. Mục tiêu và Ý nghĩa vận hành: Thiết lập hàng rào kiểm soát trách nhiệm chặt chẽ đối với các thao tác làm thay đổi tài sản, tồn kho hoặc tiềm ẩn rủi ro chất lượng hàng hóa.
2. Dữ liệu đầu vào (Input): Các yêu cầu phê duyệt do nhân viên các bộ phận gửi lên: phiếu đề nghị hủy lô hàng hết hạn, biên bản điều chỉnh chênh lệch tồn kho sau kiểm kê, đề xuất đặt hàng bổ sung (Reorder) và báo cáo sự cố nhiệt độ.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – Tiếp nhận danh sách chờ phê duyệt kèm phân tích của AI: Mọi yêu cầu tác động đến dữ liệu gốc đều được hệ thống chuyển vào hàng đợi phê duyệt của Quản lý kho. AI đính kèm bằng chứng dữ liệu liên quan (lịch sử giao dịch, mức độ rủi ro tài chính, số lượng tồn hiện tại) để hỗ trợ quản lý ra quyết định nhanh.
- Bước 2 – Thẩm định và Phê duyệt / Từ chối: Quản lý kho kiểm tra tính hợp lý của từng yêu cầu: ký duyệt hủy các lô đã hết hạn để thanh lý đúng quy định; phê duyệt điều chỉnh tồn kho sau kiểm kê; duyệt đề xuất đặt hàng mới khi tồn kho chạm điểm đặt hàng lại (Reorder Point) do AI tính toán.
- Bước 3 – Lưu vết kiểm toán (Audit Trail): Hệ thống tự động ghi nhận danh tính người phê duyệt, thời gian và lý do phê duyệt vào cơ sở dữ liệu để phục vụ công tác đối chiếu kế toán và kiểm toán nội bộ.
4. Kết quả đầu ra (Output): Mọi biến động bất thường về hàng hóa và tài chính đều được kiểm soát chặt chẽ, minh bạch và có người chịu trách nhiệm rõ ràng.

## CV 4: Phân tích hiệu quả vận hành, báo cáo KPI và tối ưu hóa chiến lược kho

1. Mục tiêu và Ý nghĩa vận hành: Đánh giá định kỳ hiệu suất toàn diện của trung tâm phân phối dựa trên dữ liệu thực tế, từ đó đưa ra các cải tiến về bố trí mặt bằng, chính sách tồn kho và quy trình vận hành.
2. Dữ liệu đầu vào (Input): Dữ liệu lịch sử giao dịch xuất/nhập, báo cáo tỷ lệ lấp đầy kho, báo cáo tỷ lệ hàng cận date/hủy hàng, thời gian xử lý đơn hàng và độ chính xác gợi ý của AI.
3. Luồng thao tác chi tiết (Nhân viên ↔ AI Smart Assistant):
- Bước 1 – AI tổng hợp báo cáo phân tích đa chiều: Cuối ngày/tuần/tháng, AI tự động tổng hợp dữ liệu vận hành thành các báo cáo trực quan: phân tích nhóm hàng bán chạy/bán chậm (ABC-XYZ), đánh giá mức độ tiết kiệm quãng đường soạn hàng, thống kê tỷ lệ hao hụt và tỷ lệ cảnh báo chính xác.
- Bước 2 – Đề xuất cải tiến quy hoạch kho: Dựa trên xu hướng biến động nhu cầu, AI gợi ý tái bố trí lại vị trí các mặt hàng (Re-slotting) – ví dụ: đưa các mặt hàng nước giải khát mùa hè ra khu vực gần cửa xuất hơn, hoặc điều chỉnh lại ngưỡng tồn kho an toàn (Safety Stock) cho các mặt hàng có thời gian giao hàng của nhà cung cấp biến động.
- Bước 3 – Họp giao ban và Cập nhật tham số hệ thống: Quản lý kho sử dụng báo cáo để đánh giá KPI từng bộ phận, họp rút kinh nghiệm định kỳ và cập nhật các tham số định mức mới lên hệ thống StockOps.
4. Kết quả đầu ra (Output): Báo cáo quản trị toàn diện dựa trên dữ liệu (Data-driven), giúp trung tâm phân phối liên tục nâng cao năng suất và cắt giảm chi phí vận hành.

## Hỏi đáp thường gặp

**Q1 (Quản lý kho): Khu vực kho nào đang có nguy cơ quá tải hoặc điểm nghẽn trong ca làm việc hôm nay?**
A1: Theo dữ liệu thời gian thực trên Dashboard, bạn có thể xem ngay các phân khu vượt ngưỡng lấp đầy 85% (cảnh báo đỏ) và số lượng đơn hàng đang dồn ứ tại khâu Picking. AI đề xuất điều chuyển tạm nhân sự từ tổ đã hoàn thành định mức sang hỗ trợ tổ đang quá tải để đảm bảo tiến độ xuất bến.

**Q2 (Quản lý kho): Làm sao tôi biết mặt hàng nào sắp chạm ngưỡng hết hàng để đặt mua bổ sung kịp thời?**
A2: Mô hình AI tự động tính toán điểm đặt hàng lại (Reorder Point) dựa trên tốc độ xuất kho trung bình, tồn kho an toàn (Safety Stock) và thời gian giao hàng của nhà cung cấp. Khi tồn khả dụng chạm ngưỡng này, hệ thống sẽ gửi đề xuất đặt hàng bổ sung vào hàng đợi phê duyệt của bạn.

**Q3 (Quản lý kho): Tại sao Chatbot lại từ chối khi nhân viên yêu cầu tự động sửa số liệu tồn kho hoặc hỏi thông tin ngoài kho?**
A3: Đây là cơ chế kiểm soát an toàn của StockOps: (1) AI chỉ có quyền đọc dữ liệu và đề xuất, mọi thay đổi tồn kho phải qua quy trình kiểm kê và được Quản lý kho phê duyệt; (2) Chatbot được giới hạn phạm vi chỉ trả lời dựa trên dữ liệu vận hành kho, từ chối các câu hỏi ngoài phạm vi để tránh bịa đặt thông tin.

**Q4 (Quản lý kho): Nếu mạng Internet hoặc dịch vụ AI gặp sự cố giữa ca làm việc thì kho vận hành như thế nào?**
A4: Hệ thống sẽ tự động chuyển sang chế độ vận hành dự phòng theo quy trình chuẩn: nhân viên sử dụng phiếu kiểm đếm, phiếu soạn hàng in sẵn theo nguyên tắc FEFO và ghi nhận giao dịch cục bộ trên máy chủ nội bộ (Localhost), sau đó đồng bộ lại dữ liệu ngay khi kết nối phục hồi.
