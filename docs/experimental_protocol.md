# Điểm vào hồ sơ thực nghiệm

Nguồn thiết kế duy nhất là [EXPERIMENTAL_DESIGN.md](../EXPERIMENTAL_DESIGN.md),
**phiên bản 0.4** ngày 13/12/2026. Owner đã duyệt phương pháp K01–K13, B128/E512/10 permutations và bổ sung
diagnostic chia nhóm hồ sơ trùng trong phát triển ngày 13/12/2026. Diagnostic
30 base fits đã chạy/review trong bằng chứng riêng; pipeline v0.4 đã chạy CV train-only570
và kiểm tích hợp dev1101/1102 theo ủy quyền14/12/2026. Preregistration chưa khóa,
main/test chưa mở. Phê duyệt phạm vi đề
cương của giảng viên không đồng nghĩa duyệt riêng các thông số kỹ thuật này.

[experiment.json](../configs/experiment.json) là đặc tả main declarative v0.4,
được [dev.json](../configs/dev.json) đọc để kiểm pipeline; không đưa vào CLI pilot
hoặc coi các status lịch sử trong spec là trạng thái run đã đo. [pilot.json](../configs/pilot.json) và bằng
chứng cũ giữ nguyên phiên bản của chính lần chạy đó.
Xem lịch sử quyết định trong thiết kế, [PROGRESS](../PROGRESS.md),
[bàn giao](handoff.md) và [hướng dẫn pipeline](pipeline_guide.md).
