# Bàn giao nhóm — đã chuẩn bị, chưa gửi

Chưa được cung cấp tên thành viên. Các phân vai này là đề xuất để điều phối viên
xác nhận; chưa gửi email, điều phối agent hoặc tin nhắn cho hai thành viên.

| Vai trò | Đối chiếu PLAN | Đầu vào / phụ thuộc | Đầu ra / nghiệm thu |
|---|---|---|---|
| Điều phối viên / chủ sở hữu | Task 1, 2, 3, 10–12 | PROPOSAL, audit, thiết kế đề xuất, rà soát độc lập về mã nguồn/khoa học | Phê duyệt/điều chỉnh K01–K13 trước giai đoạn 6; duy trì mã băm chung của dữ liệu/phân hoạch/cấu hình; tổng quan tài liệu Table 2, các bảng tích hợp và dàn ý trung thực. Chưa bắt đầu chạy lô chính. |
| Thành viên A — mô hình/khả năng phân biệt/hiệu chuẩn | Task 4–7, 10A | Bản kê XLS đã kiểm; vai trò dữ liệu/không gian dò tham số sẽ được duyệt; pipeline + cấu trúc dữ liệu | CV chỉ học trên phần huấn luyện; mô hình đã khớp/tham số/lượt lấy mẫu; dự báo, ROC-AUC/AP/Brier/ECE/biểu đồ độ tin cậy cho mọi biến thể. Không dò tham số trên test; cố định mô hình gốc khi hiệu chuẩn; cùng đầy đủ ID hàng và bằng chứng phiên bản/lần chạy thực tế. |
| Thành viên B — SHAP/độ ổn định | Task 8–9, 10A | Pipeline/hàm gọi mô hình đã cố định từ A; ID B/E và đơn vị đặc trưng cố định; quy tắc SHAP đề xuất để rà soát | Giá trị phi có dấu/giá trị nền lưu cục bộ; mức quan trọng/thứ hạng tổng hợp, Top-10 và độ ổn định từng cặp. Xác suất lớp=1; cùng B/E và 23 cột gốc; kiểm sai số cộng tính và đánh giá hội tụ sau này; không tính CI coi các cặp là độc lập. |
| Điều phối viên + hai thành viên | Task 10B–12, sau khi được cho phép chạy chính trong tương lai | Sản phẩm lưu từ A/B đã rà soát, ít nhất năm seeds chính (đề xuất mười), tài liệu nghiên cứu | Tái tạo bảng/hình và nguồn gốc lần chạy→khách hàng→chỉ số; rà soát nhận định khoa học và bất định. Không tuyên bố mô hình thắng từ pilot. |

Giao diện nằm trong [sản phẩm lưu.json](../schemas/artifacts.json), kèm
[ví dụ được ghi rõ là giả lập](../examples/schema_examples.json). A/B có thể viết phần xử lý
phân tích theo giao diện trước khi chốt quyết định khoa học. Ghép dự báo với nhãn bằng
`row_id` gốc; ghép giữa các lần chạy cần `model`, `run_id`, `variant`, `class_id`
và `partition`. Không bao giờ ghép theo vị trí hàng CSV. `seed` là seed mẫu huấn luyện,
không phải seed mô hình hoặc bộ giải thích. Danh sách mẫu bootstrap có `draw_index` để
phân biệt các lượt lặp ID khách hàng. Bản kê cục bộ ghi tập mẫu cố định theo thứ tự và mã băm nội dung.

Pipeline thực thi cấu hình pilot cố định, không dò tham số cho phương án chạy chính.
Thành viên A cần triển khai và kiểm CV/dò tham số/ghi kết quả test cuối được duyệt sau
giai đoạn 6. Thành viên B cần đánh giá ngân sách/hội tụ SHAP và thiết kế bất định xấp xỉ
trước khi chạy chính. Giữ phiên bản cấu trúc dữ liệu hoặc chuyển đổi rõ các phần sử dụng nếu giao diện thay đổi.
