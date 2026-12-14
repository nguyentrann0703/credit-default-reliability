# Khóa nội bộ protocol v0.6

Chủ sở hữu dự án xác nhận trực tiếp trong chat ngày **14/12/2026**, múi giờ
**Asia/Ho_Chi_Minh**, và phân công Phúc Lâm huấn luyện, Đăng Khôi làm SHAP.
Phương pháp được khóa sau khi đã quan sát audit, CV và dev, trước lô chính và
chấm test. Đây là hồ sơ nội bộ trước lô chính. Phạm vi xác nhận chỉ gồm quyết
định của chủ sở hữu, không có đăng ký OSF/công khai, xác nhận trước toàn bộ
nghiên cứu hay phê duyệt riêng của giảng viên. Item116 đã được chủ sở hữu
nghiệm thu. Neon medium đã rà soát Item123 và kiểm lại ba Minor trước khi
[PR #14](https://github.com/nguyentrann0703/credit-default-reliability/pull/14) merge.
[Bằng chứng diễn tập Item123](../results/evidence/main-toolkit-20261214/report.md).

## Phương pháp và phân vai

Giữ [thiết kế v0.6 và K01–K13](../EXPERIMENTAL_DESIGN.md). Ba mô hình dùng
onehot sáu PAY và uniform cho RQ1–RQ3; balanced chỉ bổ sung RQ1/RQ2. Cố định
sáu candidates chọn riêng từ CV570 đã lưu, seeds 2101–2110 và seed trình bày
2101. Khi chấm test được phép, dùng 6.000 khách cố định và 1.000 lượt bootstrap
khách dùng chung cho 18 panels. [Hướng dẫn bộ chạy chính](main_run_guide.md).

| Người phụ trách | Phạm vi sau khi có ủy quyền thực thi |
|---|---|
| **A · Phúc Lâm** | Huấn luyện 30 fit uniform và 30 fit balanced, khớp 120 calibrators Platt/isotonic. Bàn giao nguyên thư mục `models/` gồm pipeline, calibrators, ordered draws và manifest. |
| **B · Đăng Khôi** | Kiểm và nạp đúng gói A. Chạy 30 SHAP raw uniform lớp 1 trên 23 đặc trưng gốc, B128/E512 cố định, 10 lượt hoán vị. Tổng hợp độ ổn định trên 45 cặp danh định mỗi mô hình. Phạm vi có 0 refit và 0 SHAP balanced. |
| **Chủ sở hữu** | Giữ quyết định chấm test và tổng hợp. Khi chấm test, ủy quyền riêng phải gắn đúng manifest gói A đã nghiệm thu. |

## Đối chiếu bản khóa

[Bản ghi JSON](protocol/lock-v06-20261214.json) lưu thời điểm khóa, commit sạch
`plan_source_commit`, toàn bộ `bindings`, `candidates` và `plans` do
`batch plan` xuất. Commit này chứa văn bản thiết kế cuối và có mã nguồn từ
PR #14. Bản ghi được thêm ở commit kế tiếp để tránh tự tham chiếu. Khi squash
merge, xác minh code, văn bản thiết kế, spec và config tại merge commit có
cùng hash; SHA của commit sau squash có thể khác.

`protocol_sha256` và `dataset_manifest_sha256` băm bytes của tệp.
`spec_sha256` băm object spec và `config_sha256` băm object config đã đọc
kèm spec theo API, bằng SHA256 của JSON chuẩn hóa bởi `object_hash`.
`selection_sha256` dùng cùng API và bỏ trường đường dẫn cục bộ
`cv_directory`. `code_sha256` băm bảng SHA256 của `src/**/*.py`,
`requirements.lock` và `pyproject.toml` (`source_files` trong `provenance`).
`python` và `versions` là các trường riêng trong `bindings`. `platform`
nằm trong `provenance`. Các mã `ordered_id_sha256` băm dãy ID theo thứ tự
dưới dạng bytes `<i8` C-order. Bản ghi chỉ mang hash, không mang dãy ID.

Trước bàn giao, A và B dùng commit sạch đã merge bản khóa, XLS chỉ đọc, CV570
và selection đã lưu, rồi chạy `batch plan` theo hướng dẫn. Đối chiếu toàn bộ
`bindings`, `candidates` và `plans` với bản ghi. Khi giao gói A, kèm commit,
SHA256 tệp bản ghi khóa và `manifest_sha256` của gói để B đối chiếu. Báo chủ
sở hữu nếu các giá trị không khớp. Giữ draft cũ ở bằng chứng Item123 với
`pending` / `unlocked` và hash tại thời điểm đo.

## Ủy quyền và sửa đổi

Bản ghi có `protocol_status: locked`, `actions: []` và hai cờ ủy quyền
`false`. Config main giữ `status: pending` theo hợp đồng CLI. `plan`
tiếp tục xuất draft `pending` / `unlocked` để đối chiếu đầu vào. A và B
chỉ thực thi khi chủ sở hữu giao riêng và có bản ghi ủy quyền cục bộ theo
hướng dẫn. Test cần quyết định riêng sau khi gói mô hình đã được nghiệm thu.
[Hướng dẫn ủy quyền và thực thi](main_run_guide.md#khi-chủ-sở-hữu-ủy-quyền-thực-thi).

Mọi thay đổi sau khóa cần amendment riêng trước khi xem điểm test. Ghi ngày
giờ, người quyết định, lý do, phạm vi và bindings bị ảnh hưởng, cùng đầu ra
cần chạy lại. Giữ nguyên bản ghi khóa này. Nếu đã xem điểm test, ghi rõ lịch
sử và không dùng điểm đó để thay đổi phương pháp hoặc chọn cấu hình.

Tổng quan Related Work 15–25 bài và Table 2 vẫn mở. [Nhật ký tiến độ](../PROGRESS.md).
