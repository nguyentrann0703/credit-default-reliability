<!-- Tiêu đề: <type>(<scope>): summary, ví dụ docs(repo): clarify workflow. -->
## Tóm tắt và lý do

<!-- Vấn đề cần giải quyết, hành vi/đầu ra sau thay đổi và giới hạn phạm vi. -->

## Issue và PLAN / RQ

<!-- Chỉ dùng “Closes #12” khi PR hoàn tất issue; dùng “Refs #12” nếu chỉ đóng góp một phần. Xóa ví dụ và thay bằng tham chiếu thật, hoặc ghi không có issue. -->
<!-- Ghi Task/mục trong PLAN và RQ1/RQ2/RQ3; việc chung ghi không áp dụng và lý do. -->

## Thay đổi chính

<!-- File/đầu ra quan trọng, hướng dẫn reviewer đọc; giải thích nếu PR dài hơn khoảng 400 dòng. -->

## Đầu vào, đầu ra và bằng chứng

<!-- Docs-only: nêu tài liệu liên quan, không cần dataset hoặc run ID.
Nếu có dữ liệu/thực nghiệm: nguồn/checksum, config/seeds, run IDs, artifact/mapping và phiên bản môi trường để tái lập.
Ghi rõ synthetic/giả lập, pilot hay thực nghiệm chính; không coi job chạy xong là kết quả đã kiểm. -->

## Kiểm tra đã thực hiện

<!-- Ghi lệnh hoặc thao tác thực chạy, kết quả và giới hạn. Nêu kiểm chưa chạy và lý do; không ghi CI xanh nếu chưa có CI. -->

| Kiểm tra | Kết quả / giới hạn |
|---|---|
| <!-- Lệnh hoặc thao tác --> | <!-- Kết quả thực tế --> |

## Ảnh hưởng khoa học

<!-- Có đổi split/protocol, mô hình, metric, calibration, SHAP hoặc cách diễn giải RQ không?
Nếu có: lý do, quyết định liên quan và phần phải chạy lại; thay đổi phạm vi đã duyệt cần trao đổi theo PLAN.
Docs-only không ảnh hưởng phương pháp: ghi rõ không áp dụng. -->

## Checklist trước khi xin review

- [ ] Đầu ra và phạm vi khớp issue/mục tiêu; đã nêu phần chưa hoàn thành.
- [ ] Đã ghi bằng chứng kiểm thực tế và giới hạn ở trên.
- [ ] Code ML mới có test logic quan trọng, hoặc đã giải thích không áp dụng (ví dụ docs-only).
- [ ] Tài liệu/bàn giao và PROGRESS được cập nhật khi có milestone, hoặc đã nêu không áp dụng.
- [ ] Không đưa secrets, `.env`, PDF gốc, dataset lớn hoặc weights vào commit.
- [ ] Đã nêu ảnh hưởng khoa học; phân biệt số giả lập/pilot với kết quả chính nếu liên quan.

<!-- Nhờ ít nhất một reviewer khác người viết. Chờ review và merge bởi người có quyền theo CONTRIBUTING; checklist này không thay approval. -->
