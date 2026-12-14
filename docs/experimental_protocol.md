# Điểm vào hồ sơ thực nghiệm

[Thiết kế v0.6](../EXPERIMENTAL_DESIGN.md) ghi đầy đủ K01–K13. Chủ sở hữu đã
[khóa phương pháp nội bộ](PROTOCOL_LOCK.md) ngày 14/12/2026 sau audit/CV/dev,
trước main/test. Phúc Lâm phụ trách huấn luyện và hiệu chuẩn; Đăng Khôi phụ
trách SHAP và độ ổn định. Thực thi main và chấm test chờ các quyết định riêng
của chủ sở hữu. [Bàn giao bộ chạy](main_run_guide.md).

[Đặc tả chạy v0.6](../configs/experiment-v06.json) dùng onehot sáu PAY,
uniform chính cho RQ1–RQ3 và balanced bổ sung RQ1/RQ2. Mỗi nhánh dùng tham số
được chọn riêng từ CV570 đã lưu. Chủ sở hữu đã duyệt B128/E512/10 lượt hoán vị.
[Bảng PAY TRAIN-CV](pay_encoding_cv.md).

[experiment.json](../configs/experiment.json) là đặc tả v0.4 cho driver dev
lịch sử. [pilot.json](../configs/pilot.json), CV570, diagnostic30 và các bằng
chứng dev giữ phiên bản và trạng thái tại thời điểm đo. Xem
[nhật ký tiến độ](../PROGRESS.md) và [hướng dẫn pipeline](pipeline_guide.md).
