# Kiểm tra dữ liệu từ bytes gốc — 2026-12-13

Đây là kiểm tra dữ liệu (audit) dựa trên số đo thực tế, không phải bằng chứng về hiệu quả
mô hình hoặc phân tích nhân quả. Tái lập bằng `PYTHONPATH=src .venv/bin/python -m credit_reliability.audit_cli`.

## Nguồn gốc và cấu trúc dữ liệu

Bytes XLS chính thức của UCI 350 được dùng lại từ bản tải của điều phối viên, sao chép vào
`data/raw/uci_credit_default.xls` đã được ignore, không tải lại. SHA256
`30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933`, 5,539,328 bytes.
Bộ nạp kiểm SHA256 độc lập trước khi đọc trang tính `Data`, `header=1` bằng xlrd.
Đúng 30,000 hàng × 25 cột: ID, 23 biến dự báo, `default payment next month`.
Mọi trường trong tệp gốc đều là số nguyên; nhãn đích 1 nghĩa là vỡ nợ. ID không bao giờ thuộc X.
Nguồn gốc/ghi công/giấy phép dữ liệu: [bản kê dữ liệu](../data/manifest.json),
[UCI](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients).
Nguồn ghi CC BY 4.0; giấy phép mã nguồn là vấn đề riêng, không thay đổi ở đây.

## Thống kê tổng hợp thực đo

| Nội dung kiểm tra | Kết quả |
|---|---:|
| Ô thiếu dữ liệu | 0 |
| Hàng trùng ID ngoài lần xuất hiện đầu | 0 |
| Hàng trùng toàn bộ, kể cả ID | 0 |
| Hàng trùng biến dự báo ngoài lần đầu, bỏ qua ID và nhãn đích | 56 |
| Hàng trùng biến dự báo+nhãn đích ngoài lần đầu, bỏ qua ID | 35 |
| Nhóm hồ sơ biến dự báo chứa cả hai nhãn | 21 |
| Không vỡ nợ | 23,364 |
| Vỡ nợ | 6,636 (22.12%) |
| AGE nhỏ nhất / trung vị / lớn nhất | 21 / 34 / 79 |
| LIMIT_BAL nhỏ nhất / trung vị / lớn nhất (NTD) | 10,000 / 140,000 / 1,000,000 |

Số đếm dùng pandas duplicated với quy tắc giữ lần đầu; đây là số hàng thừa, không phải số nhóm.
Biến dự báo giống nhau không nhất thiết thuộc cùng một người; ID gốc duy nhất được giữ nguyên.
Với seed chia dữ liệu đề xuất 271828, có 15 hồ sơ biến dự báo giống hệt xuất hiện ở cả train và test;
8 ở train/calibration và 5 ở train/dev_eval. Xem [kiểm tra trùng hồ sơ](profile_overlap_audit.csv).
Chẩn đoán này không xem dự báo hoặc hiệu quả trên test. Giữ các hồ sơ làm hạn chế tính độc lập
của đánh giá; đề xuất chủ sở hữu quyết định kiểm độ nhạy theo nhóm trước khi chạy chính.

SEX có mã 1 (11,888) và 2 (18,112). EDUCATION có 0 (14), 5 (280), 6 (51),
ngoài các mã 1–4 được nguồn mô tả. MARRIAGE có 0 (54), ngoài các mã 1–3 được nguồn mô tả.
Cả sáu cột trạng thái PAY đều có -2 và 0, chưa được giải nghĩa trong mô tả biến chính thức
đã đọc ở đây; không âm thầm gắn nhãn đã thanh toán/không tiêu dùng cho chúng.
Khoảng PAY quan sát được là -2 đến 8; không phải tháng nào cũng có mọi số nguyên trong khoảng.
Số đếm chi tiết nằm trong [data_audit.json](data_audit.json), định nghĩa trường nằm trong
[data_dictionary.csv](data_dictionary.csv). Không đổi nhãn hoặc loại mã khi chưa có căn cứ.

Mọi tháng đều có hóa đơn âm (590–688 mỗi cột); giá trị nhỏ nhất trên các cột hóa đơn là
-339,603 NTD. Hóa đơn lớn nhất là 1,664,089 NTD (BILL_AMT3), khoản thanh toán trước đó
lớn nhất là 1,684,259 NTD (PAY_AMT2). Thanh toán trước đó không có giá trị âm;
số khách hàng thanh toán bằng 0 dao động từ 5,249 đến 7,173 mỗi tháng. Số hóa đơn bằng 0
dao động từ 2,008 đến 4,020. Các giá trị này chỉ ra đuôi phân phối và câu hỏi về kế toán,
chưa chứng minh lỗi dữ liệu. Không chặn hoặc xóa giá trị. Các thống kê theo cột gồm
nhỏ nhất/phân vị 1/25/trung vị/75/99/lớn nhất, trung bình/SD, số âm và số 0:
[kiểm tra biến số](numeric_audit.csv). Phân vị dùng nội suy tuyến tính mặc định của pandas;
không diễn giải trung bình của mã định danh nhóm.

## Tiền xử lý đề xuất và giới hạn

**Nhãn lịch sử Table4:** CSV `table4_preprocessing_summary.csv` bên dưới giữ nguyên bytes của đề xuất v0.4 cũ (kể cả status/ba PAY candidates/diagnostic chưa chạy tại thời điểm ấy), không phải current main spec hoặc trạng thái triển khai hiện nay. Thiết kế hiện hành [v0.6](../EXPERIMENTAL_DESIGN.md) đã chốt onehot/uniform chung primary, balanced bổ sung RQ1/RQ2; runtime vẫn v0.4. Đoạn đề xuất bên dưới là lịch sử audit, không ghi đè scientific evidence để hợp thiết kế mới.

[Đầu vào Table 3](table3_dataset_characteristics.csv) chứa đặc điểm thực đo của dữ liệu gốc;
[đầu vào Table 4](table4_preprocessing_summary.csv) liệt kê các phép biến đổi **đề xuất**,
chưa được duyệt. Pilot chuẩn hóa các trường số và mã hóa one-hot ba cột định danh nhóm
trong pipeline huấn luyện tương ứng. Mã PAY vẫn là số trong phương án cơ sở minh bạch,
nhưng khoảng cách giữa các mã còn đáng nghi; giai đoạn 6 cần xem xét kiểm độ nhạy mã hóa trước khi chạy chính.
Dữ liệu không hữu hạn ngoài dự kiến sẽ bị từ chối khi kiểm tra, thay vì âm thầm điền giá trị tạo bằng chứng mới.

Bộ dữ liệu lịch sử về khách hàng Đài Loan này hỗ trợ so sánh dự báo trong phạm vi giới hạn.
Audit không thể xác lập hiệu quả đại diện cho cho vay hiện nay, tính công bằng, tính hợp lệ
theo thời gian hoặc nguyên nhân vỡ nợ. Hồ sơ lặp và các biến theo tháng tương quan là giới hạn
được nêu rõ của đánh giá chia ngẫu nhiên và SHAP dùng phép che độc lập.
Chỉ báo cáo tổng hợp được commit; không công bố ví dụ từng hàng khách hàng.
