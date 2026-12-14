# Điểm vào hồ sơ thực nghiệm

Nguồn thiết kế duy nhất là [EXPERIMENTAL_DESIGN.md](../EXPERIMENTAL_DESIGN.md),
**phiên bản 0.5** ngày 14/12/2026: owner LinkedItem119 chốt onehot chung sáu PAY cho ba họ, [bảng phụ TRAIN-CV matched weight so hybrid](pay_encoding_cv.md); trọng số chính còn pending. Quyết định sau khi đã xem CV/dev, trước test; không mở preregistration/main/test. Owner đã duyệt phương pháp K01–K13, B128/E512/10 permutations và bổ sung
diagnostic chia nhóm hồ sơ trùng trong phát triển ngày 13/12/2026. Diagnostic
30 base fits đã chạy/review trong bằng chứng riêng; pipeline v0.4 đã chạy CV train-only570
và kiểm tích hợp dev1101/1102 theo ủy quyền14/12/2026. Preregistration chưa khóa,
main/test chưa mở. Phê duyệt phạm vi đề
cương của giảng viên không đồng nghĩa duyệt riêng các thông số kỹ thuật này.

[experiment.json](../configs/experiment.json) vẫn là executable spec v0.4 lịch sử cho driver dev,
được [dev.json](../configs/dev.json) đọc để kiểm pipeline; code/config không triển khai v0.5 và CLI hiện chỉ chấp nhận protocol_version0.4. Giữ bytes config để không phá driver và provenance. Cần cập nhật selector/code, đối chiếu vai trò K06 và dev check mới sau weight decision trước main; cập nhật này không triển khai main CLI. Không đưa vào CLI pilot
hoặc coi các status lịch sử trong spec là trạng thái run đã đo. [pilot.json](../configs/pilot.json) và bằng
chứng cũ giữ nguyên phiên bản của chính lần chạy đó.
Xem lịch sử quyết định trong thiết kế, [PROGRESS](../PROGRESS.md),
[bàn giao](handoff.md) và [hướng dẫn pipeline](pipeline_guide.md).
