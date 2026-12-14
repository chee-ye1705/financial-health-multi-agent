# Đồ án 2 | Đối chiếu dữ liệu và kiểm chứng phân tích ngân hàng

**Cập nhật ngày 14/12/2026** · Kết quả đối chiếu ngày 13/12/2026 · [Về trang chính](../README.md)

## Khi nào chênh lệch dữ liệu làm thay đổi đánh giá?

Trong **287 cặp đánh giá tổng thể theo năm** có thể so sánh giữa số liệu tính từ công bố của ngân hàng và FireAnt Pro, 281 cặp trùng nhau. Năm trong sáu cặp còn lại khác nhau do thiếu chỉ số đầu vào, một cặp do dùng phiên bản báo cáo khác nhau. Vì vậy, khi thấy đánh giá thay đổi, người phân tích nên kiểm tra dữ liệu thiếu và ngày phát hành báo cáo trước khi kết luận rủi ro đã thay đổi.

## Thiết kế dữ liệu

Đồ án chuyển từ nguyên mẫu phân tích năm doanh nghiệp sang nghiên cứu riêng cho ngân hàng. Các chỉ số như tỷ lệ nợ xấu, biên lãi ròng và tỷ lệ an toàn vốn phản ánh những khía cạnh khác nhau của sức khỏe ngân hàng. Nhóm sử dụng các chỉ số công khai theo hướng tiếp cận CAMELS. Phạm vi này chưa bao quát mọi thông tin mà cơ quan giám sát có thể sử dụng.

| Nguồn | Cách sử dụng | Điểm cần kiểm tra |
| --- | --- | --- |
| V0 · Báo cáo tài chính, thuyết minh và công bố của ngân hàng | Trích văn bản hoặc OCR, lưu căn cứ theo tài liệu, trang và vị trí | Đơn vị tiền, dấu âm, cột so sánh, kỳ riêng và lũy kế |
| V1 · FireAnt Free | Đối chiếu khoản mục và tính lại các chỉ số | Bình quân đầu và cuối kỳ, tổng bốn quý gần nhất, làm tròn |
| V2 · FireAnt Pro | So sánh nhãn theo nhóm và đánh giá tổng thể | Phạm vi chỉ số hiện có và thời điểm cập nhật |

Khóa ghép gồm mã ngân hàng, kỳ báo cáo và mã biến. Danh mục có **103.350 khóa thuộc 30 ngân hàng**. V0 có 103.285 dòng, còn 65 khóa của NAB quý I/2026 đang chờ tài liệu tại thời điểm đối chiếu. Một dòng có thể thiếu giá trị. Không tự thay dữ liệu thiếu bằng số 0.

Trong 58.591 cặp V0 và V1 cùng có số, 20.163 cặp lệch khi so ở ngưỡng 10⁻⁹. Trong đó 11.443 cặp chỉ khác do làm tròn tỷ lệ đến năm chữ số thập phân. Sau khi loại nhóm này, còn 8.720 cặp cần giải thích.

## Kiểm tra quy tắc chuẩn hóa

Nhóm dùng đẳng thức kế toán, hồi quy bình phương tối thiểu và đối chiếu theo kỳ để kiểm tra các giả thuyết về công thức. Ví dụ, chi phí có thể được lưu với dấu âm, còn chỉ số quý có thể dùng tổng bốn quý gần nhất. Nhóm chọn thứ tự ưu tiên phiên bản báo cáo trên các kỳ đến hết 2022 và kiểm tra lại trên các kỳ từ 2023.

### Mẫu số và chỉ tiêu

Chỉ giữ dòng V0 mang trạng thái `UOC_LUONG` có kết quả so sánh trước và sau trên cùng một tham chiếu. Trong 12.593 dòng từ năm 2023 có 9.637 giá trị số V1, 2.429 nhãn tính từ chỉ số V1 và 527 nhãn V2. Mức khớp của số phụ thuộc vào dung sai từng biến, còn nhãn phải trùng nhau. Ví dụ, dung sai của tỷ lệ thông thường là 10⁻⁵ cộng 10⁻⁹, riêng CAR là 10⁻⁴ cộng 10⁻⁹.

| Trạng thái trước khi chuẩn hóa | Sau đó khớp | Sau đó chưa khớp | Tổng |
| --- | ---: | ---: | ---: |
| Khớp | 10.230 | 62 | 10.292 |
| Chưa khớp | 1.081 | 1.220 | 2.301 |
| Tổng | 11.311 | 1.282 | 12.593 |

Tỷ lệ khớp tăng từ **81,7% lên 89,8%**, tương đương **8,1 điểm phần trăm**. Có 62 trường hợp từ khớp chuyển thành lệch. Cần xem lại các trường hợp này trước khi áp dụng quy tắc tự động. Việc dùng phiên bản báo cáo công bố sau kỳ gốc phù hợp cho đối chiếu hồi cứu nhưng có thể gây sai lệch khi kiểm thử dự báo theo thời gian thực.

Một phần dữ liệu V0 từng được kiểm tra bằng FireAnt. Tỷ lệ khớp vì vậy đo mức nhất quán với nguồn tham chiếu. Muốn đánh giá độ chính xác độc lập cần kiểm tra trên tài liệu chưa dùng FireAnt để xác nhận.

### Tính lại kết quả

Chạy `python research/reconcile.py` từ thư mục gốc. [Bảng tổng hợp](agreement.csv) lưu số lượng theo năm, loại tham chiếu và cặp trạng thái trước/sau. Mỗi cờ bằng 1 nếu khớp và 0 nếu lệch. Chương trình cộng số lượng trước khi chia để tránh lấy trung bình các tỷ lệ có mẫu số khác nhau.

Với tệp đánh giá gốc, chạy `python research/reconcile.py --input chuyen_v0_sang_v1_ket_qua.csv --csv` để tạo lại bảng tổng hợp. Tệp đầu vào cần có `ma_nh`, `ma_ky`, `ma_bien`, `v0_tt`, `nguon_dich`, `khop_truoc` và `khop_sau`. Mã SHA-256 của bản đánh giá dùng trong lần tổng hợp này là `b9f2b6cbcb4dc86fa3a4a04818f93a2d63269851a644641139eee310beb99848`.

## Kiểm chứng đầu ra của AI

Thử nghiệm ngày 22–23/11/2026 dùng hai ngân hàng MBB và STB. Cấu hình A viết báo cáo trực tiếp. Cấu hình B tạo hai lập luận theo hướng tích cực và thận trọng rồi tổng hợp. Mỗi cấu hình chạy một lần cho từng ngân hàng, tổng cộng tám lượt gọi và bốn báo cáo cuối.

Trong 102 số liệu được kiểm tra, 94 số khớp trực tiếp. Ba số là hiệu của các giá trị có sẵn và năm số bị tách sai do dấu phân cách hàng nghìn. Cả tám trường hợp đều truy được nguồn sau khi soát thủ công. Mẫu nhỏ, bảng kiểm đã có trong đầu vào và người chấm có thể nhận ra cấu hình. Kết quả chỉ xác nhận quy trình kiểm tra hoạt động, chưa đủ để xếp hạng hai cách tạo báo cáo.

## Trạng thái và phạm vi công bố

Bản cập nhật này công bố số tổng hợp và mã tính lại tỷ lệ. Ứng dụng Streamlit ở thư mục gốc vẫn dùng bộ dữ liệu mẫu năm doanh nghiệp. Các thay đổi trích xuất PDF thử trên bản sao ngày 14/12 chưa được tính vào kết quả. Tệp nguồn thương mại, nhật ký hệ thống, thông tin tài khoản và đáp án chấm riêng được giữ ngoài kho mã.
