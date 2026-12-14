# Hợp đồng triển khai Item123

CLI: `python -m credit_reliability.batch <plan|train|explain|evaluate|report>`.
Mọi lệnh nhận `--config PATH --data XLS --selection JSON --output DIR` và tùy chọn `--cv DIR` để đổi vị trí đọc bản CV570 lịch sử.
`train`, `explain`, `evaluate` nhận tùy chọn `--authorization JSON`; main cần bản ghi approved tương ứng, rehearsal dev không cần.
`explain`, `evaluate`, `report` bắt buộc `--models DIR`; `report` thêm `--explanations DIR --evaluation DIR`.
`evaluate` bắt buộc `--partition dev_eval|test`; không mặc định test.
`plan` chỉ kiểm nguồn/CV/config và xuất `protocol-draft.json`; không fit/predict, không mở quyền.

API tương ứng: `plan(config, frame, selection, source_hash, output)`, `train(...)`,
`explain(..., models, authorization=None)`, `evaluate(..., models, partition, authorization=None)`,
`report(..., models, explanations, evaluation)`. Config được đọc bằng `BatchConfig.read`.
Mỗi output là stage riêng; context khóa config/source/selection/pool/B/E/environment/code và upstream manifest.
Complete manifest bao phủ toàn bộ tệp không có thành phần đường dẫn bắt đầu bằng dấu chấm; từ chối symlink/tệp lạ/tệp lỗi.
Resume chỉ nhận checkpoint complete cùng context; lỗi giữ nguyên và dùng runID mới sau chẩn đoán.

Config main giữ scientific spec v0.6 bất biến, seeds2101–2110, representative2101 chọn trước để trình bày;
config rehearsal seeds1101/1102 representative1101, scope development_only.
Authorization là JSON operator xác nhận sau owner quyết định: status approved, protocol_status locked,
bindings đúng draft, actions gồm train/explain/evaluate_test tương ứng, approved_by và approved_at có giá trị. Chấm test yêu cầu thêm model_manifest_sha256 ràng buộc gói models đã nghiệm thu. Cấu hình main chỉ đánh giá test và rehearsal chỉ đánh giá dev_eval.
CLI tiếp tục xuất draft `pending` / `unlocked` theo hợp đồng Item123. [Bản khóa phương pháp](PROTOCOL_LOCK.md) lưu cùng bindings và có `actions: []`. Phúc Lâm phụ trách A (train) và Đăng Khôi phụ trách B (SHAP). Cả hai chờ quyết định thực thi riêng của chủ sở hữu.
