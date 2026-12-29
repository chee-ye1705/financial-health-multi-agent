# Đồ án II | Đánh giá sức khỏe tài chính ngành ngân hàng

**Cập nhật ngày 29/12/2026** · Đồ án đang hoàn thiện · [Về trang chính](../README.md)

## Bài toán

Các nền tảng dữ liệu tài chính chuyển báo cáo tài chính (BCTC) của ngân hàng thành tỷ số và câu nhận định ngắn. Người đọc ít khi thấy khoản mục và quy tắc đứng sau kết luận. Đồ án tính lại các nhận định đó từ dữ liệu miễn phí của FireAnt, truy từng nhận định về khoản mục nguồn và xem xét khi nào có thể sử dụng kết quả.

## Dữ liệu

Mẫu gồm 30 mã trong nhóm ngành ngân hàng trên FireAnt, với 300 mã–năm và 1.290 mã–quý đến quý III/2026. Nhóm này có cả công ty tài chính, chiếm 27 mã–năm và 86 mã–quý.

| Bộ | Nguồn | Thời điểm | Vai trò |
| --- | --- | --- | --- |
| V0 | BCTC và công bố vốn dạng PDF, trích văn bản hoặc OCR | Chốt tài liệu 15/12/2026 | Đối chiếu số trích từ BCTC với FireAnt |
| V1 | FireAnt, quyền khách | 09/12/2026 | Đầu vào duy nhất khi tính nhãn |
| V2 | FireAnt, bản trả phí | 23–25/11/2026 | Đối chứng nhãn năm |

Mỗi mã có 53 kỳ và mỗi kỳ có 65 biến, tổng cộng **103.350 ô**. Mỗi ô nhận một trong năm trạng thái: có trực tiếp, tự tính được, bằng 0 suy ra từ đẳng thức kế toán, thiếu dữ liệu, không quan sát được. Nhờ vậy ô trống không bị tự động coi là 0.

## Phương pháp

Hệ thống tính 13 chỉ số, xếp mức từng chỉ số, gộp thành năm nhãn nhóm (vốn, chất lượng tài sản, quản trị, sinh lời, thanh khoản) rồi thành đánh giá chung. Độ nhạy với rủi ro thị trường, nhóm thứ sáu của CAMELS, nằm ngoài phạm vi.

- **Công thức** của 12 tỷ số, cách lấy bình quân và cách cộng bốn quý được xác định bằng cách so các công thức ứng viên với số liệu, có dùng hồi quy để kiểm tra. CAR lấy theo số công bố.
- **Ngưỡng và luật gộp nhãn** được chép lại từ giao diện web của FireAnt, không phải ước lượng từ dữ liệu. Bộ ngưỡng không được công bố trong kho mã này.
- Nhãn được tính theo hai cách: từ tỷ số FireAnt cấp sẵn (3A) và từ tỷ số tính lại từ khoản mục (3B). Khối tính nhãn không đọc nhãn của bản trả phí.

## Kết quả

### Tái lập công thức và nhãn

| Phép kiểm tra | Kết quả |
| --- | ---: |
| Công thức của 12 tỷ số, các kỳ từ năm 2023 | 6.357/6.360 (99,95%) |
| Nhãn nhóm theo năm, cách 3A | 1.452/1.452 |
| Đánh giá chung theo năm, cách 3A | 291/291 |
| Nhãn nhóm theo năm, cách 3B | 1.447/1.451 |
| Đánh giá chung theo năm, cách 3B | 290/291 |

Bốn nhãn nhóm bị lệch ở cách 3B đều có nguyên nhân cụ thể. Ba nhãn thuộc năm 2016 và thiếu số dư đầu kỳ. Nhãn còn lại do chi phí hoạt động trên FireAnt mang dấu khác quy ước thường gặp.

### Đối chiếu số trích từ BCTC dạng PDF

| Loại biến | Số ô trùng | Tỷ lệ |
| --- | ---: | ---: |
| 27 biến gốc | 29.878/35.440 | 84,31% |
| Toàn bộ 50 biến số | 50.371/65.790 | 76,56% |

Mẫu số là mọi ô FireAnt có số, nên ô không trích được từ PDF cũng tính là không trùng. Chênh lệch được phân loại theo nguyên nhân như làm tròn, quy ước dấu, phiên bản báo cáo và cách cộng bốn quý. Còn 2.235 cặp chưa rõ nguyên nhân.

### So sánh hệ luật với cây quyết định

Các phương pháp dùng nhãn đến năm 2022 để xây dựng và nhãn từ năm 2023 để kiểm tra.

| Phương pháp | Số nhãn trùng, từ năm 2023 |
| --- | ---: |
| Hệ luật, biết trước ngưỡng | 435/435 (100%) |
| Cây quyết định | 405/435 (93,10%) |
| Luôn chọn lớp phổ biến nhất | 214/435 (49,20%) |

Hệ luật biết trước ngưỡng đã sinh ra nhãn, nên bảng này chưa cho phép kết luận hệ luật tốt hơn học máy. Đồ án chọn hệ luật vì dễ giải thích và dễ cập nhật khi ngưỡng thay đổi.

## Tranh biện đa tác tử

Bên bảo vệ, bên phản biện và trọng tài cùng xem một hồ sơ có số liệu và nhãn cố định. Các vai tranh luận về căn cứ và phạm vi sử dụng của nhận định, không được sửa kết quả của hệ luật. Các khoản mục chính của sáu hồ sơ đã được đối chiếu với trang BCTC gốc.

Một phép thử ban đầu trên MBB và STB cho hai cách, một tác tử và nhiều tác tử, cùng đạt điểm tối đa nên không phân biệt được. Phép so sánh mới chưa có điểm của người chấm độc lập. Đồ án vì vậy chưa kết luận tranh biện tốt hơn một tác tử.

## Giới hạn

- FireAnt vừa cung cấp đầu vào vừa cung cấp nhãn đối chứng. Mức trùng khớp cho biết quy tắc của nền tảng đã được tái lập, chưa xác nhận sức khỏe thực tế của ngân hàng.
- Một phần số trích từ PDF được chọn nhờ đối chiếu với FireAnt, nên tỷ lệ trùng không đo độ chính xác trích xuất độc lập.
- Các kỳ từ năm 2023 đã xuất hiện trong báo cáo trước của đồ án, nên phép kiểm tra theo thời gian là kiểm tra lặp lại.
- FireAnt không có nhãn quý, nên kết quả quý chỉ được so giữa hai cách tính của đồ án.

## Bản đối chiếu ngày 13/12/2026

Bản này đo ảnh hưởng của việc chuẩn hóa dấu, kỳ tính và phiên bản báo cáo đến mức khớp của các giá trị ước lượng. Tập ô và dung sai khác với các bảng ở trên, nên không so trực tiếp hai nhóm tỷ lệ.

| Trạng thái trước khi chuẩn hóa, từ năm 2023 | Sau đó khớp | Sau đó chưa khớp | Tổng |
| --- | ---: | ---: | ---: |
| Khớp | 10.230 | 62 | 10.292 |
| Chưa khớp | 1.081 | 1.220 | 2.301 |
| Tổng | 11.311 | 1.282 | 12.593 |

Tỷ lệ khớp tăng từ 81,7% lên 89,8%. Có 62 trường hợp từ khớp chuyển thành lệch.

Để tính lại, chạy `python research/reconcile.py` từ thư mục gốc. [Bảng tổng hợp](agreement.csv) lưu số lượng theo năm, loại tham chiếu và cặp trạng thái trước/sau. Chương trình cộng số lượng trước khi chia để tránh lấy trung bình các tỷ lệ có mẫu số khác nhau.

Với tệp đánh giá gốc, chạy `python research/reconcile.py --input chuyen_v0_sang_v1_ket_qua.csv --csv` để tạo lại bảng tổng hợp. Mã SHA-256 của tệp đó là `b9f2b6cbcb4dc86fa3a4a04818f93a2d63269851a644641139eee310beb99848`.

## Phạm vi công bố

Kho mã này công bố số tổng hợp, chương trình tính lại bản đối chiếu ngày 13/12 và ứng dụng Streamlit của nguyên mẫu năm doanh nghiệp. Dữ liệu FireAnt, tệp BCTC, hệ luật của nghiên cứu 30 mã, nhật ký và đáp án chấm được giữ ngoài kho mã.
