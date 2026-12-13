# Kế hoạch triển khai chuẩn bị giai đoạn 1–5

Phạm vi: chỉ chuẩn bị theo ủy quyền; PROPOSAL và PLAN vẫn là nguồn về nội dung khoa học.
Dùng Python trong .venv riêng của worktree, giao diện CSV có quy định kiểu và pipeline CLI nhỏ.
Các phương án trong EXPERIMENTAL_DESIGN là đề xuất, không phải phê duyệt quy trình thực nghiệm.

- [x] Giai đoạn 1: kiểm mã băm XLS gốc; bộ nạp và audit tổng hợp; từ điển dữ liệu và đầu vào Tables 3/4.
- [x] Giai đoạn 2: điền K01–K13 đề xuất, giữ RQ và mô hình/chỉ số bắt buộc; ghi chú nguồn và các điểm chủ sở hữu cần xem xét.
- [x] Giai đoạn 3: cấu trúc dữ liệu và ví dụ giả lập, cấu hình đề xuất/pilot có phiên bản, bản kê không ghi đè.
- [x] Giai đoạn 4: pipeline chia dữ liệu/tiền xử lý/huấn luyện/hiệu chuẩn/đánh giá/giải thích/độ ổn định/báo cáo đã kiểm và bàn giao vai trò.
- [x] Giai đoạn 5: kiểm tra nhanh giả lập, pilot CPU thực với hai mẫu lấy lại chỉ trên dữ liệu phát triển, ghi đầu ra và giới hạn.
- [ ] Kiểm toàn bộ bộ kiểm thử, xem sản phẩm lưu được theo dõi và mã băm gốc, mở PR và nhờ điều phối viên tổ chức rà soát độc lập.

Viết kiểm thử trước: sai schema/mã băm, rò rỉ ID/căn hàng, vai trò dữ liệu tách biệt,
phạm vi khớp phép biến đổi, mô hình gốc bất biến khi hiệu chuẩn, chọn xác suất lớp 1,
chỉ số trên ví dụ nhỏ, đồng hạng/tương quan thứ hạng không xác định, tính cộng SHAP trong
không gian xác suất và tính toàn vẹn sản phẩm lưu từ đầu đến cuối.
Trọng tâm rà soát: hồ sơ trùng, mã chưa có tài liệu, rò rỉ khi hiệu chuẩn/khớp lại, thang đo
SHAP nhất quán, bất định theo khách hàng so với theo lần chạy và không đánh giá test cuối.

Các đơn vị triển khai: src/credit_reliability/{data,preprocessing,split,models,
calibration,evaluation,explainability,stability,schema,reporting,pipeline}.py;
tests/test_contracts.py và tests/test_pipeline.py. Rà soát được điều phối bên ngoài;
người thực hiện này không tạo người rà soát hoặc merge trước rà soát đó.
