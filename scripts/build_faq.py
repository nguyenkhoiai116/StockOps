"""Tạo nguồn FAQ 100 câu và PDF hướng dẫn cho StockOps.

Chạy: python scripts/build_faq.py
Đầu ra: rule_doc/faq_100.json và rule_doc/StockOps_FAQ_100.pdf
"""
import json
import os
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "rule_doc"


def q(cat, question, answer):
    return {"category": cat, "question": question, "answer": answer}


FAQ = [
    # Bắt đầu sử dụng (12)
    q("Bắt đầu sử dụng", "StockOps là gì?", "StockOps là hệ thống quản lý kho theo lô và hạn dùng, kết nối nhập hàng, lưu kho, soạn hàng, giao hàng, cảnh báo và báo cáo trong một giao diện.") ,
    q("Bắt đầu sử dụng", "StockOps phù hợp với ai?", "Hệ thống dành cho quản trị viên, nhân viên nhập kho, lưu kho, soạn hàng và xuất kho; mỗi vai trò được nhìn thấy đúng phần việc của mình."),
    q("Bắt đầu sử dụng", "Tôi đăng nhập StockOps ở đâu?", "Mở địa chỉ StockOps do quản trị viên cung cấp, nhập tài khoản và mật khẩu, rồi chọn Đăng nhập. Không chia sẻ thông tin đăng nhập cho người khác."),
    q("Bắt đầu sử dụng", "Sau khi đăng nhập tôi nên làm gì?", "Bắt đầu ở Trang chính, đọc cảnh báo đang mở, sau đó chọn nhóm chức năng phù hợp: Nhập và lưu kho, Xuất kho, Phối hợp hoặc Thông tin."),
    q("Bắt đầu sử dụng", "Vì sao tôi không nhìn thấy tất cả các trang?", "StockOps ẩn trang và nút ngoài quyền được cấp. Đây là thiết kế bảo mật theo vai trò, không phải lỗi giao diện."),
    q("Bắt đầu sử dụng", "Tôi đổi mật khẩu ở đâu?", "Bấm vào tên tài khoản ở thanh bên, chọn đổi mật khẩu và hoàn thành biểu mẫu. Mật khẩu mới không nên trùng mật khẩu cũ."),
    q("Bắt đầu sử dụng", "Quên mật khẩu thì làm thế nào?", "Liên hệ quản trị viên để được đặt lại mật khẩu. Không gửi mật khẩu qua chat nội bộ, email nhóm hoặc tài liệu chung."),
    q("Bắt đầu sử dụng", "Có thể dùng StockOps trên điện thoại không?", "Có thể mở trên trình duyệt điện thoại; thanh menu sẽ thu gọn thành nút mở menu. Với thao tác bảng dài, màn hình máy tính sẽ dễ dùng hơn."),
    q("Bắt đầu sử dụng", "Tôi có thể mở StockOps trên nhiều máy không?", "Có, nếu các máy cùng được cấp quyền truy cập máy chủ hoặc mạng LAN. Mỗi người nên dùng tài khoản riêng để nhật ký thao tác chính xác."),
    q("Bắt đầu sử dụng", "Dữ liệu trên Trang chính lấy từ đâu?", "Các chỉ số được đọc từ cơ sở dữ liệu StockOps và các tool nghiệp vụ; giao diện không tự bịa hoặc lưu một bản tồn kho riêng."),
    q("Bắt đầu sử dụng", "Tại sao phải tải lại trang?", "Một số trang tự làm mới theo chu kỳ. Khi mạng chập chờn hoặc phiên đăng nhập thay đổi, tải lại trang giúp lấy lại trạng thái mới nhất."),
    q("Bắt đầu sử dụng", "Làm sao biết thao tác đã được lưu?", "Hãy chờ thông báo thành công trên màn hình và kiểm tra lại dòng dữ liệu. Nếu có lỗi, StockOps hiển thị thông báo đỏ và không coi thao tác là hoàn tất."),
    # Nhập hàng (14)
    q("Nhập hàng", "PO là gì?", "PO là đơn mua hàng, dùng để ghi nhận kế hoạch hàng sẽ nhận từ nhà cung cấp."),
    q("Nhập hàng", "Ai được tạo PO?", "Quyền tạo PO thuộc quản trị viên và nhân viên nhập kho theo phân quyền hiện tại."),
    q("Nhập hàng", "Có thể nhập PO từ Excel hoặc CSV không?", "Có. Dùng chức năng tải file tại trang Nhập hàng và kiểm tra bản xem trước trước khi xác nhận."),
    q("Nhập hàng", "Vì sao file PO bị từ chối?", "Thường do thiếu cột bắt buộc, mã SKU không tồn tại, số lượng không hợp lệ hoặc định dạng ngày không đúng. Sửa file rồi tải lại."),
    q("Nhập hàng", "ASN dùng để làm gì?", "ASN là thông tin báo trước chuyến hàng, giúp kho chuẩn bị khu vực, thời gian nhận và hồ sơ đi kèm."),
    q("Nhập hàng", "Thẻ cổng dùng để làm gì?", "Thẻ cổng xác định chuyến xe và PO khi xe đến kho, giúp tránh nhận nhầm hàng hoặc nhầm nhà cung cấp."),
    q("Nhập hàng", "Hàng đến kho nhưng chưa kiểm tra thì có tăng tồn không?", "Không. Hàng chỉ tăng tồn khả dụng sau khi quy trình nhận và kiểm tra hoàn tất."),
    q("Nhập hàng", "Nếu số lượng thực tế khác PO thì làm gì?", "Ghi nhận số lượng thực tế, lập đối chiếu lệch và chờ xử lý theo quy trình. Không tự sửa số liệu chứng từ để làm cho khớp."),
    q("Nhập hàng", "Nếu hàng bị hỏng hoặc không đạt QC thì sao?", "Đưa hàng vào trạng thái cách ly hoặc từ chối theo hướng dẫn của kho; không đưa hàng chưa đạt vào tồn khả dụng."),
    q("Nhập hàng", "Có thể nhận một phần PO không?", "Có, nếu quy trình và quyền của bạn cho phép. Phần đã nhận và phần còn thiếu phải được ghi nhận riêng để đối chiếu."),
    q("Nhập hàng", "Hàng đang về có được tính vào tồn không?", "Không. Hàng đang về chỉ là số liệu tham khảo; tồn kho chỉ tăng sau khi nhận hoàn tất."),
    q("Nhập hàng", "Làm sao biết PO đang ở bước nào?", "Theo dõi trạng thái PO và các bước trong bàn làm việc Nhập hàng; mỗi bước hoàn thành sẽ cập nhật trên hồ sơ."),
    q("Nhập hàng", "Có thể nhận trùng một PO không?", "Không. Hệ thống khóa thao tác ghi và kiểm tra trạng thái để ngăn nhận trùng khi nhiều người bấm đồng thời."),
    q("Nhập hàng", "Ai xử lý khi PO có chênh lệch?", "Nhân viên nhập kho ghi nhận thực tế; người có quyền đối chiếu hoặc quản lý xử lý theo mức lệch và chứng từ liên quan."),
    # Lô, hạn dùng, lưu kho (14)
    q("Lô, hạn dùng và lưu kho", "Vì sao StockOps quản lý theo lô?", "Quản lý theo lô giúp truy xuất nguồn hàng, theo dõi hạn dùng, kiểm soát chất lượng và chọn đúng hàng khi xuất."),
    q("Lô, hạn dùng và lưu kho", "FEFO là gì?", "FEFO là xuất lô có hạn sử dụng gần nhất trước, giúp giảm hàng quá hạn."),
    q("Lô, hạn dùng và lưu kho", "StockOps có tự chọn lô FEFO không?", "Có, khi nghiệp vụ soạn hàng sử dụng danh sách lô hợp lệ và ưu tiên hạn dùng gần nhất."),
    q("Lô, hạn dùng và lưu kho", "Nếu hai lô có cùng hạn dùng thì sao?", "Hệ thống tiếp tục dùng thứ tự ổn định theo dữ liệu lô; nhân viên vẫn cần kiểm tra vị trí và tình trạng thực tế."),
    q("Lô, hạn dùng và lưu kho", "Hàng cận date được nhận biết thế nào?", "Hệ thống gắn nhãn Cận date theo ngưỡng cấu hình và đưa vào cảnh báo hoặc báo cáo liên quan."),
    q("Lô, hạn dùng và lưu kho", "Hàng hết hạn có được xuất không?", "Không nên xuất hàng hết hạn. Hãy cách ly, báo lưu kho và xử lý theo quy trình hủy hoặc trả hàng."),
    q("Lô, hạn dùng và lưu kho", "Vị trí kho được hiển thị như thế nào?", "Vị trí thường gồm khu, dãy, ô và tầng; mã hiển thị trên thẻ lô và các màn hình tồn kho."),
    q("Lô, hạn dùng và lưu kho", "Putaway là gì?", "Putaway là thao tác đưa hàng đã nhận vào vị trí lưu kho phù hợp và ghi nhận vị trí đó trên hệ thống."),
    q("Lô, hạn dùng và lưu kho", "Tôi có được đổi vị trí lô không?", "Chỉ người có quyền điều chỉnh hoặc lưu kho mới được thực hiện. Mọi thay đổi cần ghi đúng vị trí thực tế."),
    q("Lô, hạn dùng và lưu kho", "Vì sao không thể điều chỉnh tồn âm?", "Đây là luật bảo vệ dữ liệu: hệ thống không cho tồn kho xuống dưới 0 để tránh sai lệch dây chuyền."),
    q("Lô, hạn dùng và lưu kho", "Khi kiểm kê lệch thì phải làm gì?", "Kiểm đếm lại, ghi nguyên nhân có thể xảy ra và gửi phiếu kiểm kê theo quy trình; không tự sửa trực tiếp ngoài luồng."),
    q("Lô, hạn dùng và lưu kho", "Chất lượng lô có thể bị cách ly không?", "Có. Lô có vấn đề chất lượng nên được chuyển sang trạng thái cách ly để không bị chọn nhầm khi soạn hàng."),
    q("Lô, hạn dùng và lưu kho", "Làm sao xem hàng sắp hết hạn?", "Mở trang tồn kho hoặc cảnh báo, lọc theo nhãn Cận date và Hết hạn để xem danh sách lô cần xử lý."),
    q("Lô, hạn dùng và lưu kho", "Sức chứa khu kho được tính thế nào?", "Sức chứa được tính từ số lượng đang chứa so với sức chứa cấu hình của khu, hiển thị theo phần trăm."),
    # Xuất hàng và giao hàng (12)
    q("Xuất hàng và giao hàng", "SO là gì?", "SO là đơn bán, chứa yêu cầu xuất hàng cho khách hoặc cửa hàng."),
    q("Xuất hàng và giao hàng", "Ai được tạo SO?", "Quyền tạo đơn bán thuộc quản trị viên và nhân viên xuất kho theo phân quyền."),
    q("Xuất hàng và giao hàng", "Một SO đi qua những bước nào?", "Thông thường là Mới, Đã soạn, Đang giao, Đã giao hoặc Đã hủy; từng bước có thao tác và quyền riêng."),
    q("Xuất hàng và giao hàng", "Vì sao SO không đủ hàng để soạn?", "Có thể do tồn khả dụng không đủ, lô bị cách ly, hàng hết hạn hoặc hàng đang bị giữ cho đơn khác."),
    q("Xuất hàng và giao hàng", "Có được xuất quá số lượng tồn không?", "Không. Hệ thống chặn tồn âm và yêu cầu xử lý lại số lượng hoặc nguồn hàng."),
    q("Xuất hàng và giao hàng", "Pick list là gì?", "Pick list là danh sách nhiệm vụ soạn hàng, chỉ rõ SKU, số lượng, lô và vị trí cần lấy."),
    q("Xuất hàng và giao hàng", "Tại sao cần quét hoặc xác nhận tại vị trí?", "Bước xác nhận giúp giảm lấy nhầm SKU, nhầm vị trí và nhầm số lượng trước khi đóng gói."),
    q("Xuất hàng và giao hàng", "Có thể hủy SO sau khi đã giao không?", "Không theo luồng hủy đơn thông thường. Sau khi giao cần dùng quy trình trả hàng hoặc xử lý hậu giao phù hợp."),
    q("Xuất hàng và giao hàng", "Khi nào đơn được coi là đã giao?", "Đơn chỉ được coi là đã giao sau khi người có quyền xác nhận giao hàng hoặc e-POD theo quy trình."),
    q("Xuất hàng và giao hàng", "Đơn giao trễ được theo dõi ở đâu?", "Theo dõi tại bảng xuất hàng, chỉ số SLA hoặc cảnh báo giao vận tùy quyền của tài khoản."),
    q("Xuất hàng và giao hàng", "Khi xe có sự cố nhiệt độ thì sao?", "Tạm dừng hoặc báo cảnh báo theo quy trình an toàn, kiểm tra hàng và chỉ tiếp tục khi người phụ trách cho phép."),
    q("Xuất hàng và giao hàng", "Có thể in chứng từ xuất hàng không?", "Các màn hình có nút in hoặc xuất dữ liệu sẽ hiển thị theo quyền; hãy kiểm tra lại chứng từ trước khi ký hoặc gửi."),
    # Dashboard, KPI, báo cáo (12)
    q("Dashboard, KPI và báo cáo", "Dashboard hiển thị những gì?", "Dashboard tóm tắt KPI, cảnh báo, tồn kho và tình trạng vận hành để người quản lý nhìn nhanh toàn kho."),
    q("Dashboard, KPI và báo cáo", "KPI OTIF là gì?", "OTIF là tỷ lệ đơn được giao đúng hạn và đầy đủ theo kỳ báo cáo."),
    q("Dashboard, KPI và báo cáo", "Tỷ lệ đáp ứng là gì?", "Tỷ lệ đáp ứng phản ánh mức độ các đơn bán được cung cấp đủ hàng so với tổng số đơn trong kỳ."),
    q("Dashboard, KPI và báo cáo", "Sức chứa kho hiển thị theo phần trăm nghĩa là gì?", "Đó là tỷ lệ lượng hàng đang chứa so với sức chứa tối đa được cấu hình."),
    q("Dashboard, KPI và báo cáo", "Giá trị hàng hết hạn là gì?", "Đây là giá trị ước tính của hàng đã hết hạn, dùng để nhận biết rủi ro tổn thất cần xử lý."),
    q("Dashboard, KPI và báo cáo", "Có thể đổi kỳ báo cáo không?", "Có. Trang Phân tích cho phép chọn các kỳ như 7 ngày, 30 ngày hoặc tháng hiện tại tùy phiên bản."),
    q("Dashboard, KPI và báo cáo", "Tại sao KPI thay đổi sau khi tôi cập nhật đơn?", "KPI được tính lại từ dữ liệu giao dịch mới; thay đổi là bình thường nếu giao dịch đã làm thay đổi trạng thái hoặc số lượng."),
    q("Dashboard, KPI và báo cáo", "Có thể xuất tồn kho ra CSV không?", "Người có quyền xuất tồn kho có thể dùng nút Xuất CSV trên trang Phân tích hoặc tồn kho."),
    q("Dashboard, KPI và báo cáo", "Tôi nên xem cảnh báo ở đâu?", "Cảnh báo quan trọng xuất hiện ở thanh bên và có thể hiện dạng thông báo nổi; mở phần cảnh báo để xem chi tiết."),
    q("Dashboard, KPI và báo cáo", "Cảnh báo đã hết lỗi có tự mất không?", "Các cảnh báo được lấy lại theo trạng thái hiện tại; khi điều kiện không còn, cảnh báo sẽ không còn trong danh sách đang mở."),
    q("Dashboard, KPI và báo cáo", "Vì sao số liệu báo cáo không giống file Excel cũ?", "StockOps dùng dữ liệu giao dịch trong hệ thống làm nguồn sự thật. Cần đối chiếu kỳ, bộ lọc và thời điểm cập nhật trước khi kết luận lệch."),
    q("Dashboard, KPI và báo cáo", "Có thể xem báo cáo theo SKU không?", "Có. Trang Phân tích và Tồn kho cung cấp các phân tích theo SKU hoặc nhóm hàng tùy quyền."),
    # Nhiệt độ và cảnh báo (12)
    q("Nhiệt độ và cảnh báo", "Ô nhiệt độ trên thanh bên cập nhật bao lâu một lần?", "Nhiệt độ sống được cập nhật khoảng mỗi giây để phát hiện sớm thay đổi bất thường."),
    q("Nhiệt độ và cảnh báo", "Kho mát vượt ngưỡng thì làm gì?", "Kiểm tra thiết bị và khu kho ngay, báo người phụ trách, đồng thời thực hiện quy trình xử lý nhiệt độ của kho."),
    q("Nhiệt độ và cảnh báo", "Cảnh báo sắp vượt ngưỡng nghĩa là gì?", "Đó là cảnh báo xu hướng hiện tại cho thấy khu kho có thể vượt giới hạn trong thời gian ngắn nếu không xử lý."),
    q("Nhiệt độ và cảnh báo", "Vì sao nhiệt độ về mức ổn định khi cảm biến mất tín hiệu?", "Hệ thống dùng giá trị ổn định tạm thời để tránh giữ mãi số cũ, đồng thời phát cảnh báo mất tín hiệu để người vận hành kiểm tra."),
    q("Nhiệt độ và cảnh báo", "Cảm biến mất tín hiệu có nghĩa là nhiệt độ thật đã ổn định không?", "Không. Đây chỉ là giá trị thay thế trên giao diện; cần kiểm tra cảm biến hoặc đo thực tế trước khi kết luận."),
    q("Nhiệt độ và cảnh báo", "Tôi có thể tắt cảnh báo nhiệt độ không?", "Không nên tắt để che lỗi. Hãy xử lý nguyên nhân và chỉ xác nhận theo quyền, quy trình của kho."),
    q("Nhiệt độ và cảnh báo", "Cảnh báo mức cao nổi trong bao lâu?", "Thông báo nổi chỉ hiển thị trong thời gian ngắn để không che màn hình; cảnh báo vẫn có thể được xem lại ở thanh bên."),
    q("Nhiệt độ và cảnh báo", "Nhiệt độ nào được coi là bất thường?", "Ngưỡng phụ thuộc khu kho và cấu hình bảo quản. Hãy xem mức cảnh báo do hệ thống hiển thị thay vì tự áp một ngưỡng chung."),
    q("Nhiệt độ và cảnh báo", "Có thể xem khu nào đang có vấn đề không?", "Có. Mỗi cảnh báo ghi rõ khu và loại vấn đề; bấm vào cảnh báo để xem phần chi tiết liên quan."),
    q("Nhiệt độ và cảnh báo", "Mất mạng có làm mất số nhiệt độ không?", "Giao diện có thể giữ số cuối trong thời gian ngắn, nhưng cần kiểm tra trạng thái tín hiệu để phân biệt số mới và số cũ."),
    q("Nhiệt độ và cảnh báo", "Ai được xem cảnh báo nổi?", "Quyền cảnh báo hiện dành cho quản trị viên và vai trò lưu kho; các vai trò khác vẫn có thể báo sự cố theo quy trình nội bộ."),
    q("Nhiệt độ và cảnh báo", "Tôi cần báo gì khi cảnh báo nhiệt độ xảy ra?", "Báo khu, thời điểm, nhiệt độ hiển thị, tình trạng thiết bị và hành động tạm thời đã thực hiện để người phụ trách xử lý nhanh."),
    # Kvis và FAQ (12)
    q("Kvis và trợ giúp", "Kvis là gì?", "Kvis là trợ lý AI trong StockOps, có thể tra số liệu qua tool được phép và giải thích tài liệu hướng dẫn."),
    q("Kvis và trợ giúp", "Kvis có tự sửa tồn kho không?", "Không. Kvis không được gọi trực tiếp endpoint ghi dữ liệu; các đề xuất cần người có quyền xem xét và xác nhận."),
    q("Kvis và trợ giúp", "Tôi nên hỏi Kvis câu gì?", "Hỏi bằng ngôn ngữ tự nhiên, ví dụ: tồn kho SKU, cảnh báo đang mở, KPI, tình trạng khu kho hoặc quy trình xử lý một nghiệp vụ."),
    q("Kvis và trợ giúp", "Kvis có trả lời số liệu thời gian thực không?", "Với câu hỏi số liệu, Kvis phải gọi tool đọc dữ liệu hiện tại. Nếu không lấy được dữ liệu, hãy kiểm tra thông báo và không dùng câu trả lời như số liệu chính thức."),
    q("Kvis và trợ giúp", "Kvis có đọc được tài liệu không?", "Có, Kvis có thể tìm trong tài liệu hướng dẫn đã được lập chỉ mục và trả lời kèm nguồn khi tính năng RAG được bật."),
    q("Kvis và trợ giúp", "Tại sao Kvis trả lời không đủ ý?", "Câu hỏi càng cụ thể càng dễ trả lời đúng. Hãy thêm mã SKU, khu kho, khoảng thời gian hoặc trạng thái cần xem."),
    q("Kvis và trợ giúp", "Tại sao Kvis không trả lời một câu hỏi?", "Có thể câu hỏi nằm ngoài tài liệu, tài khoản không có quyền xem số liệu, hoặc dịch vụ AI tạm thời không khả dụng. Hãy thử hỏi lại ngắn và cụ thể hơn."),
    q("Kvis và trợ giúp", "Có nên đưa mật khẩu vào câu hỏi cho Kvis không?", "Không. Không đưa mật khẩu, API key, thông tin cá nhân nhạy cảm hoặc bí mật kinh doanh vào chat."),
    q("Kvis và trợ giúp", "Kvis có thay thế người quản lý kho không?", "Không. Kvis hỗ trợ tra cứu và gợi ý; người có trách nhiệm vẫn quyết định và chịu trách nhiệm về nghiệp vụ."),
    q("Kvis và trợ giúp", "FAQ tự trả lời câu hỏi như thế nào?", "Trang FAQ tìm các câu hỏi gần nhất trong bộ 100 Q&A, sau đó hiển thị câu trả lời tương ứng. Nếu không đủ khớp, trang gợi ý dùng Kvis."),
    q("Kvis và trợ giúp", "Tôi có thể đề xuất thêm câu hỏi FAQ không?", "Có. Gửi câu hỏi, câu trả lời chuẩn và nhóm nghiệp vụ cho quản trị viên để cập nhật tài liệu chung."),
    q("Kvis và trợ giúp", "Câu trả lời FAQ có phải số liệu sống không?", "Không. FAQ là hướng dẫn tĩnh; các con số tồn, cảnh báo và KPI phải lấy từ màn hình hoặc tool dữ liệu hiện tại."),
    # Phân quyền, nhật ký, lỗi (12)
    q("Phân quyền, nhật ký và xử lý lỗi", "Các vai trò trong StockOps gồm những gì?", "Hệ thống hiện có Quản trị, Nhập kho, Lưu kho, Soạn hàng và Xuất kho."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Phân quyền được kiểm tra ở đâu?", "Backend kiểm tra quyền ở guard; giao diện chỉ ẩn nút cho dễ dùng và không được coi là lớp bảo mật duy nhất."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Vì sao hai người không nên dùng chung tài khoản?", "Dùng chung tài khoản làm mất dấu người thao tác, khó truy trách nhiệm và có thể gây xung đột khi cùng chỉnh một nghiệp vụ."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Nhật ký thao tác dùng để làm gì?", "Nhật ký giúp kiểm tra ai đã làm gì, ở thời điểm nào và hỗ trợ truy nguyên khi có sai lệch."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Nếu bấm nút hai lần thì có tạo trùng không?", "Giao diện chặn bấm đúp và backend dùng khóa giao dịch hoặc ràng buộc để giảm nguy cơ ghi trùng."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Lỗi 401 nghĩa là gì?", "Phiên đăng nhập đã hết hoặc chưa đăng nhập. Hãy đăng nhập lại và thử lại thao tác."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Lỗi 403 nghĩa là gì?", "Tài khoản không có quyền thực hiện thao tác đó hoặc cổng tích hợp đang bị khóa."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Lỗi 404 nghĩa là gì?", "Địa chỉ hoặc dữ liệu được yêu cầu không tồn tại. Kiểm tra lại đường dẫn, mã đơn hoặc tải lại trang."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Không kết nối được máy chủ thì sao?", "Kiểm tra máy chủ StockOps, kết nối mạng và địa chỉ truy cập; sau đó bấm Thử lại. Nếu vẫn lỗi, báo quản trị viên kèm thời điểm xảy ra."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Thông báo lỗi đỏ có nghĩa là dữ liệu đã bị hỏng không?", "Không nhất thiết. Thông báo đỏ cho biết thao tác chưa hoàn tất; hãy kiểm tra lại dữ liệu và trạng thái trước khi thử lại."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Tôi phát hiện sai dữ liệu thì báo ai?", "Báo người phụ trách quy trình và quản trị viên, kèm mã SKU/đơn/lô, thời điểm và ảnh màn hình nếu có."),
    q("Phân quyền, nhật ký và xử lý lỗi", "Khi nâng cấp hệ thống có cần xóa dữ liệu không?", "Không tự xóa hoặc reset cơ sở dữ liệu. Việc cập nhật phải dùng quy trình triển khai đã quy định và có sao lưu phù hợp."),
]


def register_font():
    candidates = [
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "segoeui.ttf",
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "arial.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            pdfmetrics.registerFont(TTFont("StockSans", str(path)))
            return "StockSans"
    return "Helvetica"


def make_pdf(rows):
    font = register_font()
    out = OUT / "StockOps_FAQ_100.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
                            topMargin=22 * mm, bottomMargin=18 * mm, title="StockOps - 100 câu hỏi thường gặp",
                            author="StockOps")
    styles = getSampleStyleSheet()
    title = ParagraphStyle("cover-title", parent=styles["Title"], fontName=font, fontSize=29, leading=36,
                           textColor=colors.HexColor("#123a7a"), alignment=TA_CENTER, spaceAfter=9 * mm)
    lead = ParagraphStyle("lead", parent=styles["Normal"], fontName=font, fontSize=12, leading=19,
                          textColor=colors.HexColor("#4d4d52"), alignment=TA_CENTER)
    h1 = ParagraphStyle("cat", parent=styles["Heading1"], fontName=font, fontSize=17, leading=22,
                        textColor=colors.HexColor("#123a7a"), spaceBefore=5 * mm, spaceAfter=4 * mm)
    qstyle = ParagraphStyle("question", parent=styles["Normal"], fontName=font, fontSize=10.2, leading=14,
                            textColor=colors.HexColor("#171717"), spaceAfter=2)
    astyle = ParagraphStyle("answer", parent=styles["Normal"], fontName=font, fontSize=9.3, leading=13,
                            textColor=colors.HexColor("#4d4d52"))
    small = ParagraphStyle("small", parent=styles["Normal"], fontName=font, fontSize=8.3, leading=11,
                           textColor=colors.HexColor("#66666c"), alignment=TA_CENTER)

    story = [Spacer(1, 35 * mm), Paragraph("StockOps", title), Paragraph("100 câu hỏi thường gặp", title),
             Paragraph("Cẩm nang nhanh cho vận hành kho theo lô và hạn dùng", lead), Spacer(1, 16 * mm),
             Paragraph("Phiên bản 1.0 · 30/11/2026", small), PageBreak()]
    current = None
    for i, row in enumerate(rows, 1):
        if row["category"] != current:
            current = row["category"]
            story.append(Paragraph(current, h1))
        card = Table([[Paragraph(f"<b>{i:02d}. {row['question']}</b>", qstyle)],
                      [Paragraph(row["answer"], astyle)]], colWidths=[174 * mm])
        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eaf0fc")),
            ("BACKGROUND", (0, 1), (-1, 1), colors.white),
            ("BOX", (0, 0), (-1, -1), .45, colors.HexColor("#d5d9e0")),
            ("LINEBELOW", (0, 0), (-1, 0), .35, colors.HexColor("#c1cbe2")),
            ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        story.extend([KeepTogether(card), Spacer(1, 3 * mm)])

    def decorate(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d5d9e0"))
        canvas.setLineWidth(.5)
        canvas.line(18 * mm, 13 * mm, 192 * mm, 13 * mm)
        canvas.setFont(font, 8)
        canvas.setFillColor(colors.HexColor("#66666c"))
        canvas.drawString(18 * mm, 8 * mm, "StockOps · Rule document")
        canvas.drawRightString(192 * mm, 8 * mm, f"Trang {doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=decorate, onLaterPages=decorate)
    return out


def main():
    if len(FAQ) != 100:
        raise RuntimeError(f"Bộ FAQ phải có đúng 100 câu, hiện có {len(FAQ)}")
    OUT.mkdir(exist_ok=True)
    (OUT / "faq_100.json").write_text(json.dumps(FAQ, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pdf = make_pdf(FAQ)
    print(f"Da tao {len(FAQ)} cau: {OUT / 'faq_100.json'}")
    print(f"Da tao PDF: {pdf}")


if __name__ == "__main__":
    main()
