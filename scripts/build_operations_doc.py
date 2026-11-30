"""Tạo tài liệu nghiệp vụ StockOps dạng Markdown và PDF.

Chạy: .venv/Scripts/python.exe scripts/build_operations_doc.py
"""
import html
import os
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "rule_doc"
NAME = "StockOps_NghiepVu_Va_PhanQuyen"

SECTIONS = [
    ("1. Mục đích và phạm vi", [
        ("Mục đích", "Tài liệu mô tả cách vận hành StockOps trong kho, trách nhiệm của từng vai trò, ý nghĩa của từng trang và các điểm kiểm soát dữ liệu. Đây là tài liệu hướng dẫn nghiệp vụ và đào tạo người dùng; không thay thế quy định pháp lý, quy trình an toàn lao động hoặc quyết định của quản lý kho."),
        ("Phạm vi hệ thống", "StockOps quản lý chuỗi từ đơn mua (PO) đến nhận hàng theo lô, đưa hàng vào vị trí, theo dõi tồn và hạn dùng, nhận đơn bán (SO), soạn theo FEFO, đóng gói, xuất kho, điều phối giao, xác nhận giao và xử lý hàng trả. Hệ thống cũng có KPI, cảnh báo nhiệt độ, sơ đồ kho, nhật ký phối hợp và trợ lý Kvis."),
        ("Nguyên tắc nền tảng", "Dữ liệu trong SQLite là nguồn sự thật của hệ thống. Mọi thay đổi tồn kho phải đi qua nghiệp vụ được kiểm soát; không sửa trực tiếp cơ sở dữ liệu, không ghi đè file dữ liệu mẫu để thay cho giao dịch và không dùng giao diện để vượt quyền."),
        ("Thuật ngữ chính", "SKU là mã sản phẩm; PO là đơn mua; SO là đơn bán; lô là đơn vị truy xuất có hạn dùng; FEFO là xuất lô hết hạn trước; ASN là báo trước chuyến hàng; QC là kiểm soát chất lượng; SLOB là hàng chậm luân chuyển hoặc có rủi ro tồn lâu."),
    ]),
    ("2. Mô hình dữ liệu và nguyên tắc kiểm soát", [
        ("Chuỗi dữ liệu", "Danh mục sản phẩm và khách hàng là dữ liệu nền. PO tạo nhu cầu nhập; nhận PO tạo lô; putaway gắn lô với vị trí; SO tạo nhu cầu xuất; pick giữ và trừ hàng theo lô; packing xác nhận đúng đơn; ship ghi nhận xuất; deliver hoàn tất vòng đời đơn."),
        ("Tồn khả dụng và tồn đang giữ", "Tồn kho không chỉ là con số tổng. Khi đơn được soạn hoặc giữ hàng, một phần tồn có thể không còn khả dụng cho đơn khác. Vì vậy khi thiếu hàng phải kiểm tra cả tồn thực tế, tồn đã giữ, lô cách ly và lô hết hạn."),
        ("Giao dịch và chống bấm đúp", "Các thao tác ghi quan trọng chạy trong giao dịch có khóa. Giao diện khóa nút trong lúc gửi, còn máy chủ kiểm tra trạng thái và ràng buộc dữ liệu để tránh nhận PO, tạo đơn hoặc xuất hàng trùng."),
        ("Nguồn số liệu sống", "Tồn, cảnh báo, KPI, trạng thái khu kho và dự báo phải được đọc từ API/tool hiện tại. FAQ và tài liệu chỉ giải thích quy trình, không được dùng thay cho số liệu vận hành tại thời điểm quyết định."),
    ]),
    ("3. Vai trò và trách nhiệm", [
        ("Quản trị (admin)", "Quản lý người dùng, phân quyền, danh mục và toàn bộ luồng nghiệp vụ. Admin được xem tổng quan và phân tích, phê duyệt điều chỉnh, duyệt yêu cầu đặt hàng, xử lý ngoại lệ và chịu trách nhiệm cấu hình hệ thống."),
        ("Nhập kho (inbound)", "Tiếp nhận PO, tải/kiểm tra chứng từ, lập ASN, chuẩn bị lịch nhận, kiểm đếm tại Dock, ghi nhận lệch, nhận hoặc từ chối hàng, phối hợp QC và chuyển hồ sơ cho lưu kho."),
        ("Lưu kho (storage)", "Quản lý vị trí và sức chứa, putaway, điều chuyển, chất lượng lô, kiểm kê, xử lý hàng cận date/SLOB, theo dõi nhiệt độ và đề xuất bổ sung hàng. Storage là vai trò chính xử lý cảnh báo kho."),
        ("Soạn hàng (picking)", "Nhận pick list, lấy đúng SKU/lô/vị trí theo FEFO, quét hoặc xác nhận điểm dừng, báo thiếu/hỏng, hoàn tất soạn và đóng gói theo đơn được giao."),
        ("Xuất kho (shipping)", "Tạo và theo dõi SO, kiểm tra đơn, đối chiếu trước xuất, điều phối chuyến, kiểm tra an toàn xe, xếp Dock, quét hàng lên xe, dispatch, xác nhận giao và xử lý cảnh báo giao vận."),
        ("Nguyên tắc giao việc", "Người tạo chứng từ không mặc nhiên được duyệt ngoại lệ. Người xử lý phải ghi số liệu thực tế; người phê duyệt kiểm tra bằng chứng và nguyên nhân. Khi nghiệp vụ liên phòng ban, dùng trang Phối hợp và nhật ký thay vì nhắn ngoài hệ thống."),
    ]),
    ("4. Ma trận quyền theo nhóm chức năng", [
        ("Quyền dùng chung", "Năm role đều được dùng nhiệt độ sống, chat Kvis, danh mục SKU ở chế độ xem, phối hợp nội bộ và quét SKU bằng CV theo quyền hiện hành."),
        ("Nhập hàng", "Admin, Inbound và Storage được xem PO; Admin và Inbound được tạo PO và thực hiện các bước nhận. Inbound là người thao tác chính; Storage tham gia tiếp nhận, chất lượng và putaway."),
        ("Tồn kho và mặt bằng", "Admin, Inbound, Storage và Picking được xem tồn kho/sơ đồ. Chỉ Admin và Storage được điều chỉnh, kiểm kê, QC, điều chuyển, xử lý SLOB và lập yêu cầu đặt hàng; Admin phê duyệt các bước cần duyệt."),
        ("Xuất hàng", "Admin, Picking và Shipping được xem SO/bảng xuất. Admin và Shipping tạo SO, đối chiếu xuất và điều phối; Admin và Picking soạn/đóng gói; Admin và Shipping xác nhận giao."),
        ("Báo cáo", "Trang Tổng quan chỉ dành cho Admin theo quyền hiện tại. Phân tích và xuất CSV tồn kho cũng bị giới hạn theo quyền, tránh biến báo cáo thành đường vòng xem dữ liệu nhạy cảm."),
        ("Cách đọc nút bị ẩn", "Nút bị ẩn nghĩa là tài khoản không có quyền thao tác, không phải lỗi cần tự sửa. Nếu cần quyền, yêu cầu Admin; không dùng DevTools hoặc gọi API trực tiếp để vượt guard ở máy chủ."),
    ]),
    ("5. Trang đăng nhập và Trang chính", [
        ("Đăng nhập", "Người dùng nhập tài khoản và mật khẩu. Phiên được kiểm tra ở máy chủ; khi hết phiên, giao diện đưa về đăng nhập. Mỗi người dùng một tài khoản để nhật ký đúng người."),
        ("Trang chính", "Trang chính hiển thị các ô chức năng mà role được phép mở. Menu bên trái chia theo Tổng quan, Nhập và lưu kho, Xuất kho, Phối hợp và Thông tin. Nút thu gọn menu chỉ thay đổi bố cục, không thay đổi quyền."),
        ("Thao tác chuẩn", "Trước khi làm việc: kiểm tra tài khoản và cảnh báo. Trong khi làm: dùng đúng trang, đúng chứng từ, kiểm tra lại mã trước khi lưu. Sau khi làm: đọc toast thành công, kiểm tra trạng thái và ghi chú ngoại lệ."),
    ]),
    ("6. Trang Danh mục SKU", [
        ("Mục đích", "Danh mục SKU là nền để nhập, tồn, soạn và báo cáo nhận diện cùng một mã hàng. Mỗi sản phẩm có mã, tên, nhóm, đơn vị và các thuộc tính phục vụ bảo quản."),
        ("Xem và tìm kiếm", "Tìm theo mã hoặc tên; kiểm tra đơn vị, khu bảo quản, ngưỡng tồn và thuộc tính liên quan trước khi tạo PO/SO. Không tạo mã mới chỉ vì không tìm thấy do gõ sai."),
        ("Thêm hoặc xóa SKU", "Chỉ Admin được sửa danh mục. Trước khi thêm phải kiểm tra trùng mã và tác động đến dữ liệu hiện có. Không xóa SKU đang được tham chiếu bởi lô, giao dịch hoặc đơn."),
        ("Điểm kiểm soát", "SKU trên chứng từ phải khớp danh mục. Nếu file PO/SO có mã lạ, dừng xử lý và xác nhận với Admin hoặc người phụ trách dữ liệu nền."),
    ]),
    ("7. Quy trình nhập hàng từ PO đến lô", [
        ("Bước 1 — tạo PO", "Admin hoặc Inbound nhập thủ công hoặc tải Excel/CSV. Kiểm tra nhà cung cấp, ngày dự kiến, SKU, số lượng, đơn vị, giá và hạn dùng dự kiến nếu có."),
        ("Bước 2 — kiểm tra file", "Dùng bản xem trước để phát hiện cột thiếu, mã SKU không tồn tại, số lượng âm/không phải số, ngày sai định dạng và dòng trùng. Chỉ xác nhận khi file sạch."),
        ("Bước 3 — ASN và lịch Dock", "Lập thông tin báo trước, gắn PO với xe/tài xế/thời gian, cấp thẻ cổng nếu quy trình yêu cầu và chuẩn bị khu tiếp nhận phù hợp với loại hàng."),
        ("Bước 4 — xe đến và kiểm tra", "Đối chiếu thẻ cổng, PO, nhà cung cấp, chứng từ và tình trạng niêm phong. Ghi nhận thời điểm xe đến; không nhập nhầm chuyến chỉ vì tài xế cung cấp mã gần giống."),
        ("Bước 5 — kiểm đếm và QC", "Đếm theo SKU/lô/đơn vị, kiểm tra bao bì, hạn dùng, nhiệt độ và tình trạng hàng. Hàng không đạt phải cách ly hoặc từ chối, không nhập vào tồn khả dụng."),
        ("Bước 6 — đối chiếu lệch", "Nếu thực tế khác PO, ghi số chứng từ và số thực tế, nguyên nhân, ảnh hoặc biên bản nếu có. Chênh lệch phải được người có quyền xem xét; không sửa PO để che lệch."),
        ("Bước 7 — nhận hoặc từ chối", "Nhận phần đạt điều kiện và tạo lô với hạn dùng, số lượng, chất lượng và khu dự kiến. Phần bị từ chối phải có lý do, chứng từ và hướng xử lý trả nhà cung cấp."),
        ("Bước 8 — putaway", "Storage nhận lô chờ xếp kệ, chọn vị trí phù hợp sức chứa/khu bảo quản, đưa hàng vào vị trí và xác nhận mã khu–dãy–ô–tầng. Chỉ sau bước này vị trí lô mới đáng tin để soạn."),
        ("Ngoại lệ nhập hàng", "Thiếu hàng: ghi nhận thiếu và giữ hồ sơ đối chiếu. Thừa hàng: không tự nhập thêm nếu chưa có phê duyệt. Hàng sai SKU: cách ly và báo. Hàng không rõ lô/HSD: không trộn vào lô đã xác minh."),
    ]),
    ("8. Quản lý tồn kho, lô và vị trí", [
        ("FEFO", "Khi soạn, ưu tiên lô có hạn dùng gần nhất trong các lô còn hợp lệ. Không phá FEFO để lấy lô dễ đi hơn nếu không có lý do và phê duyệt phù hợp."),
        ("Trạng thái chất lượng", "Lô có thể ở trạng thái khả dụng, cách ly hoặc không được xuất tùy kết quả QC. Storage phải cập nhật đúng trạng thái để Picking không lấy nhầm."),
        ("Điều chỉnh tồn", "Chỉ dùng khi có căn cứ như kiểm kê, hư hỏng, mất mát, sai lệch được duyệt. Ghi số lượng trước/sau, lý do và bằng chứng; hệ thống chặn tồn âm."),
        ("Điều chuyển", "Điều chuyển ghi rõ lô, số lượng, vị trí nguồn và vị trí đích. Người nguồn xác nhận xuất khỏi vị trí cũ, người đích xác nhận nhận vào vị trí mới; không để lô vừa ở hai nơi."),
        ("Kiểm kê", "Mở phiếu theo khu/lô, đếm thực tế, ghi số đếm và nguyên nhân chênh. Nếu lệch, kiểm đếm lại và lập RCA; điều chỉnh chỉ thực hiện sau bước kiểm soát/phê duyệt."),
        ("SLOB và cận date", "Theo dõi tuổi tồn, tốc độ luân chuyển và hạn dùng. Đề xuất ưu tiên bán/điều chuyển, giảm nhập hoặc xử lý hủy/RTV theo quy trình; không tự hủy hàng."),
        ("Yêu cầu đặt hàng", "Khi tồn thấp hoặc nhu cầu dự kiến tăng, Storage/Admin có thể lập phiếu yêu cầu. Admin phê duyệt trước khi chuyển thành kế hoạch mua; không dùng phiếu để tự tạo PO ngoài quy trình."),
        ("Sơ đồ kho 2D/3D", "Dùng tìm kiếm SKU/lô để định vị. Bản đồ hỗ trợ hình dung luồng và sức chứa, nhưng vị trí nghiệp vụ phải khớp dữ liệu lô; nếu thực tế khác bản đồ, dừng soạn và cập nhật đúng quy trình."),
    ]),
    ("9. Quy trình SO, soạn hàng và đóng gói", [
        ("Tạo SO", "Shipping hoặc Admin nhập đơn bán hoặc tải file. Kiểm tra khách hàng, địa chỉ, hạn giao, điều kiện nhiệt độ, SKU và số lượng trước khi xác nhận."),
        ("Phân tích đáp ứng", "Kiểm tra tồn khả dụng và các đơn đang giữ. Nếu thiếu, không hứa giao đủ khi chưa có phương án; báo người phụ trách để điều chỉnh lịch hoặc bổ sung."),
        ("Tạo pick list", "Picking tạo danh sách theo đơn, lô, khu hoặc batch. Hệ thống đề xuất FEFO; người soạn vẫn phải đối chiếu nhãn thực tế tại kệ."),
        ("Soạn tại kệ", "Đi đến đúng khu–dãy–ô–tầng, kiểm mã SKU, lô, hạn dùng và số lượng. Quét/xác nhận điểm dừng để ghi nhận thao tác; báo ngay nếu thiếu, hỏng, sai vị trí hoặc sai nhãn."),
        ("Không đủ hàng", "Không tự thay SKU hoặc lấy lô cách ly. Ghi sự cố, để người có quyền xử lý thiếu, phân bổ lại hoặc tạo phương án thay thế được duyệt."),
        ("Đóng gói", "Scan-to-Verify kiểm tra SKU và số lượng so với đơn, trừ vật tư đóng gói nếu có, hoàn tất kiện và in nhãn. Dừng đóng gói khi có sai khác chưa giải quyết."),
        ("Hủy hoặc trả pick", "Đơn chưa xuất có thể hủy theo quyền; hàng đã giữ phải được trả về trạng thái khả dụng đúng cách. Không xóa pick thủ công làm mất dấu lịch sử."),
        ("Kết quả đầu ra", "SO chuyển sang Đã soạn khi toàn bộ phần cần soạn hoàn tất và đóng gói hợp lệ. Hồ sơ phải liên kết được với lô đã lấy và người thao tác."),
    ]),
    ("10. Xuất kho, điều phối và giao hàng", [
        ("Đối chiếu trước xuất", "Shipping kiểm tra SO, pick/pack, số kiện, khách hàng, tuyến và chứng từ. Sai khác phải được sửa hoặc phê duyệt trước khi xuất."),
        ("Đối chiếu ba chiều", "So sánh chứng từ đơn, hàng đã soạn/đóng gói và hàng thực tế chuẩn bị xuất. Mục tiêu là không giao thiếu, thừa, sai SKU hoặc sai lô."),
        ("Ghép chuyến", "Ghép đơn vào chuyến theo tuyến, thời gian và điều kiện bảo quản. Khi xếp nhiều đơn, áp dụng thứ tự điều phối đã cấu hình; không trộn hàng khác điều kiện nếu không phù hợp."),
        ("Kiểm tra an toàn xe", "Kiểm tra xe, khu vực hàng, nhiệt độ mô phỏng hoặc cảm biến, niêm phong và giấy tờ. Lỗi an toàn phải được ghi nhận trước khi start load."),
        ("Xếp Dock và scan lên xe", "Đưa đúng kiện vào đúng chuyến, quét/xác nhận mã đơn khi lên xe. Nếu quét nhầm, dừng và sửa trước khi dispatch."),
        ("Dispatch", "Chỉ dispatch khi các kiểm tra bắt buộc hoàn tất. Từ thời điểm này, trách nhiệm chuyển sang luồng giao; mọi sự cố phải ghi theo chuyến/đơn."),
        ("Xác nhận giao", "Shipping xác nhận e-POD hoặc trạng thái đã giao khi có bằng chứng. Giao thất bại, thiếu, hỏng hoặc nhiệt độ bất thường phải ghi cảnh báo và hướng xử lý."),
        ("LIFO khi ghép chuyến", "Khi quy trình yêu cầu xếp theo LIFO, đơn giao sau được xếp trước để lấy ra sau cùng. Mục tiêu là giảm dỡ nhầm khi đi tuyến nhiều điểm."),
    ]),
    ("11. Trả hàng, hàng hỏng và ngoại lệ", [
        ("Khách trả hàng", "Tiếp nhận theo chứng từ, kiểm đếm, kiểm QC và quyết định tái nhập, cách ly hoặc loại bỏ. Không cộng lại tồn khả dụng trước khi QC hoàn tất."),
        ("Trả nhà cung cấp", "Lập hồ sơ hàng trả gồm PO/lô, số lượng, lý do, biên bản và trạng thái vận chuyển. Xuất trả phải được đối chiếu với tồn thực tế."),
        ("Hàng hư hỏng", "Cách ly ngay, chụp/ghi bằng chứng, xác định lô và nguyên nhân sơ bộ. Chỉ điều chỉnh hoặc hủy sau khi có quyền/phê duyệt phù hợp."),
        ("Đơn giao thất bại", "Không tự đưa hàng về tồn khả dụng. Xác định tình trạng kiện, nhiệt độ, niêm phong và QC trước khi tái nhập hoặc xử lý trả."),
        ("Nguyên tắc ngoại lệ", "Ngoại lệ phải có người chịu trách nhiệm, bằng chứng, trạng thái, thời hạn xử lý và kết quả cuối. Không đóng cảnh báo chỉ để làm sạch màn hình."),
    ]),
    ("12. Nhiệt độ, cảnh báo và giám sát", [
        ("Theo dõi nhiệt độ", "Thanh bên hiển thị nhiệt độ sống theo khu và tự cập nhật nhanh. Dashboard/cảnh báo dùng trạng thái do máy chủ tính, không nên suy đoán từ số cũ."),
        ("Vượt ngưỡng", "Kiểm tra khu và thiết bị đo, cô lập rủi ro hàng, báo Storage/Admin và thực hiện quy trình an toàn. Ghi thời điểm, khu, nhiệt độ, nguyên nhân và hành động."),
        ("Sắp vượt ngưỡng", "Cảnh báo xu hướng cho biết nếu tiếp tục tốc độ hiện tại, khu có thể vượt ngưỡng trong thời gian ngắn. Xử lý trước khi thành cảnh báo cao."),
        ("Mất tín hiệu", "Giá trị thay thế ổn định trên giao diện không chứng minh nhiệt độ thật ổn định. Kiểm tra cảm biến, kết nối và đo thực tế."),
        ("Cảnh báo nổi", "Cảnh báo mức cao có thể hiện dạng popup ngắn rồi lưu ở thanh bên. Người dùng phải mở lại danh sách nếu cần xem đầy đủ chi tiết."),
    ]),
    ("13. Phân tích, phối hợp và Kvis", [
        ("Phân tích", "Admin dùng KPI, biểu đồ theo nhóm hàng/SKU/trạng thái đơn/khu để nhìn xu hướng. Luôn đọc đúng kỳ báo cáo và hiểu rằng KPI thay đổi theo giao dịch mới."),
        ("Phối hợp nội bộ", "Dùng tin nhắn và nhật ký để bàn giao giữa Inbound, Storage, Picking và Shipping. Tin nhắn nên ghi mã chứng từ, vấn đề, người phụ trách và hạn xử lý."),
        ("Kvis", "Kvis có thể đọc tồn, cảnh báo, KPI, khu kho, dự báo và tài liệu tùy tool/quyền. Kvis không được tự sửa tồn hoặc gọi endpoint ghi trực tiếp."),
        ("Câu hỏi có số liệu", "Hỏi rõ mã SKU, khu, đơn, lô hoặc khoảng thời gian. Nếu Kvis không gọi được tool, coi câu trả lời là tham khảo và kiểm tra lại màn hình nghiệp vụ."),
        ("Đề xuất AI", "Đề xuất PO/điều chỉnh chỉ là đề xuất. Người có quyền phải kiểm tra lý do, số liệu và bằng chứng rồi mới xác nhận; mọi xác nhận phải đi qua API nghiệp vụ."),
        ("FAQ và rule document", "FAQ trả lời khái niệm/quy trình phổ biến; rule document là tài liệu đào tạo. Cả hai không thay thế số liệu live và không được dùng để bỏ qua guard hoặc phê duyệt."),
    ]),
    ("14. Quy trình làm việc theo role", [
        ("Admin — đầu ngày", "Kiểm tra đăng nhập, cảnh báo cao, nhiệt độ, KPI bất thường, PO/SO chờ xử lý, đề xuất cần duyệt và nhật ký ngoại lệ. Phân công người xử lý và theo dõi đến khi đóng."),
        ("Admin — cuối ngày", "Đối chiếu PO nhận, SO giao, đơn chưa hoàn tất, tồn cận date, kiểm kê mở, cảnh báo chưa xử lý và thay đổi quyền. Xuất báo cáo nếu cần và bàn giao rõ việc tồn."),
        ("Inbound — một ca nhận hàng", "Kiểm tra lịch PO/ASN, chuẩn bị Dock, xác minh xe, kiểm đếm/QC, ghi lệch, nhận hoặc từ chối, tạo lô và bàn giao putaway cho Storage."),
        ("Storage — một ca lưu kho", "Kiểm tra nhiệt độ/cảnh báo, nhận lô chờ putaway, kiểm vị trí/sức chứa, xử lý điều chuyển/QC, kiểm kê và theo dõi cận date/SLOB."),
        ("Picking — một ca soạn", "Nhận pick list, ưu tiên đơn theo SLA, soạn đúng FEFO, xác nhận điểm dừng, báo sự cố, scan-to-verify, đóng gói và bàn giao Shipping."),
        ("Shipping — một ca xuất", "Kiểm đơn mới, tạo/điều chỉnh SO hợp lệ, đối chiếu 3 chiều, ghép chuyến, kiểm xe, load/scan, dispatch, theo dõi giao và cập nhật e-POD/cảnh báo."),
    ]),
    ("15. Checklist kiểm soát hằng ngày", [
        ("Kiểm soát hệ thống", "[ ] Máy chủ hoạt động; [ ] đăng nhập đúng tài khoản; [ ] không có lỗi kết nối; [ ] cảnh báo cao đã được đọc; [ ] không dùng chung tài khoản."),
        ("Kiểm soát nhập", "[ ] PO hôm nay đã kiểm; [ ] ASN/lịch Dock khớp; [ ] xe/chứng từ đúng; [ ] số lượng và lô đã đếm; [ ] hàng lỗi đã cách ly; [ ] lệch đã lập hồ sơ."),
        ("Kiểm soát tồn", "[ ] Lô chờ putaway không bị tồn lâu; [ ] vị trí thực tế khớp hệ thống; [ ] nhiệt độ trong ngưỡng; [ ] cận date/SLOB có kế hoạch; [ ] điều chỉnh có bằng chứng."),
        ("Kiểm soát xuất", "[ ] SO có đủ hàng; [ ] pick đúng FEFO; [ ] đóng gói đã verify; [ ] đối chiếu 3 chiều đạt; [ ] xe/chuyến an toàn; [ ] kiện đã scan; [ ] giao có bằng chứng."),
        ("Bàn giao", "[ ] Việc chưa xong có người phụ trách; [ ] tin nhắn có mã chứng từ; [ ] cảnh báo chưa đóng có lý do; [ ] nhật ký phản ánh đúng thao tác; [ ] báo cáo cuối ca đã gửi."),
    ]),
    ("16. Xử lý lỗi và nguyên tắc an toàn dữ liệu", [
        ("Lỗi 401", "Phiên hết hạn hoặc chưa đăng nhập. Đăng nhập lại; không gửi mật khẩu cho người hỗ trợ qua chat."),
        ("Lỗi 403", "Tài khoản không có quyền hoặc cổng tích hợp bị khóa. Liên hệ Admin, không cố gọi API bằng công cụ ngoài."),
        ("Lỗi không tải dữ liệu", "Kiểm tra mạng/máy chủ, thử lại, ghi thời điểm và màn hình lỗi. Không tự reset database hoặc xóa file dữ liệu."),
        ("Sai số liệu", "Dừng thao tác dây chuyền có thể làm sai thêm; xác định mã chứng từ/lô, đối chiếu nhật ký, báo người có quyền và xử lý bằng nghiệp vụ điều chỉnh/kiểm kê."),
        ("Bảo mật", "Không commit API key, mật khẩu, hash, thông tin khách hàng nhạy cảm hoặc dữ liệu thật vào mã nguồn/tài liệu. Chỉ chia sẻ tài liệu với người được phép."),
    ]),
    ("17. Tiêu chí hoàn thành nghiệp vụ", [
        ("Nhập hàng hoàn tất", "PO có trạng thái nhận phù hợp; lô có SKU, số lượng, HSD, chất lượng; chênh lệch có hồ sơ; hàng đạt đã có vị trí hoặc bàn giao putaway rõ ràng."),
        ("Lưu kho hoàn tất", "Lô ở đúng vị trí, sức chứa được cập nhật, chất lượng rõ, không còn lô chờ xử lý không có người phụ trách."),
        ("Soạn/đóng gói hoàn tất", "Đủ SKU và số lượng, đúng lô FEFO, sự cố đã xử lý, verify đạt, vật tư/kiện/nhãn khớp đơn."),
        ("Xuất/giao hoàn tất", "Đối chiếu đạt, chuyến an toàn, kiện đã scan, dispatch đúng, giao có bằng chứng hoặc thất bại có cảnh báo và hướng xử lý."),
        ("Ca làm việc hoàn tất", "Không còn việc không người phụ trách; số liệu và nhật ký khớp; cảnh báo quan trọng đã xử lý hoặc bàn giao có hạn."),
    ]),
]


def font_name():
    candidates = [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "segoeui.ttf",
                  Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "arial.ttf",
                  Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    for path in candidates:
        if path.exists():
            pdfmetrics.registerFont(TTFont("StockSans", str(path)))
            return "StockSans"
    return "Helvetica"


def make_markdown():
    lines = ["# StockOps — Tài liệu nghiệp vụ, phân quyền và vận hành kho", "", "> Phiên bản 1.0 · 30/11/2026", "", "## Cách sử dụng tài liệu", "", "Tài liệu này mô tả nghiệp vụ đang có trong ứng dụng và cách các role phối hợp. Các mục có thể phụ thuộc cấu hình kho, dữ liệu thật hoặc phê duyệt nội bộ cần được xác nhận với Admin trước khi áp dụng.", ""]
    for heading, blocks in SECTIONS:
        lines += [f"## {heading}", ""]
        for sub, body in blocks:
            lines += [f"### {sub}", "", body, ""]
    return "\n".join(lines) + "\n"


def make_pdf():
    font = font_name()
    path = OUT / f"{NAME}.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
                            topMargin=20 * mm, bottomMargin=18 * mm, title="StockOps - Tài liệu nghiệp vụ và phân quyền", author="StockOps")
    base = getSampleStyleSheet()
    cover = ParagraphStyle("cover", parent=base["Title"], fontName=font, fontSize=25, leading=33,
                           alignment=TA_CENTER, textColor=colors.HexColor("#123a7a"), spaceAfter=8 * mm)
    lead = ParagraphStyle("lead", parent=base["Normal"], fontName=font, fontSize=11, leading=17,
                          alignment=TA_CENTER, textColor=colors.HexColor("#4d4d52"))
    h1 = ParagraphStyle("h1", parent=base["Heading1"], fontName=font, fontSize=16, leading=21,
                        textColor=colors.HexColor("#123a7a"), spaceBefore=6 * mm, spaceAfter=3 * mm)
    h2 = ParagraphStyle("h2", parent=base["Heading2"], fontName=font, fontSize=10.5, leading=14,
                        textColor=colors.HexColor("#171717"), spaceBefore=3 * mm, spaceAfter=1.5 * mm)
    body = ParagraphStyle("body", parent=base["BodyText"], fontName=font, fontSize=9.1, leading=13.2,
                          textColor=colors.HexColor("#4d4d52"), spaceAfter=2.2 * mm)
    foot = ParagraphStyle("foot", parent=base["Normal"], fontName=font, fontSize=8, leading=10,
                          alignment=TA_CENTER, textColor=colors.HexColor("#66666c"))
    story = [Spacer(1, 34 * mm), Paragraph("StockOps", cover), Paragraph("Tài liệu nghiệp vụ, phân quyền và vận hành kho", cover),
             Spacer(1, 8 * mm), Paragraph("Hướng dẫn đầy đủ cho các trang web, 5 role và chuỗi nghiệp vụ từ nhập đến giao hàng", lead),
             Spacer(1, 18 * mm), Paragraph("Phiên bản 1.0 · 30/11/2026", foot), PageBreak(),
             Paragraph("Mục lục nội dung", h1)]
    for heading, _ in SECTIONS:
        story.append(Paragraph(heading, body))
    story.append(PageBreak())
    for heading, blocks in SECTIONS:
        story.append(Paragraph(heading, h1))
        for sub, text in blocks:
            story.append(Paragraph(sub, h2))
            story.append(Paragraph(html.escape(text).replace("\n", "<br/>"), body))

    def decorate(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d5d9e0"))
        canvas.setLineWidth(.5)
        canvas.line(18 * mm, 13 * mm, 192 * mm, 13 * mm)
        canvas.setFont(font, 8)
        canvas.setFillColor(colors.HexColor("#66666c"))
        canvas.drawString(18 * mm, 8 * mm, "StockOps · Nghiệp vụ & phân quyền")
        canvas.drawRightString(192 * mm, 8 * mm, f"Trang {doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=decorate, onLaterPages=decorate)
    return path


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / f"{NAME}.md").write_text(make_markdown(), encoding="utf-8")
    pdf = make_pdf()
    print(f"Da tao tai lieu: {OUT / (NAME + '.md')}")
    print(f"Da tao PDF: {pdf}")
    print(f"So muc: {len(SECTIONS)}")


if __name__ == "__main__":
    main()
