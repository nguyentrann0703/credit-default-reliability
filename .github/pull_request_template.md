<!-- Tiêu đề: <type>(<scope>): summary, ví dụ docs(repo): clarify workflow. -->
## Tóm tắt và lý do

<!-- Vấn đề cần giải quyết, hành vi/đầu ra sau thay đổi và giới hạn phạm vi. -->

## Issue và PLAN / RQ

<!-- Chỉ dùng “Closes #12” khi PR hoàn tất issue; dùng “Refs #12” nếu chỉ đóng góp một phần. Xóa ví dụ và thay bằng tham chiếu thật, hoặc ghi không có issue. -->
<!-- Ghi Task/mục trong PLAN và RQ1/RQ2/RQ3; việc chung ghi không áp dụng và lý do. -->

## Thay đổi chính

<!-- Tệp/đầu ra quan trọng, hướng dẫn người rà soát đọc; giải thích nếu PR dài hơn khoảng 400 dòng. -->

## Đầu vào, đầu ra và bằng chứng

<!-- Chỉ tài liệu: nêu tài liệu liên quan, không cần bộ dữ liệu hoặc mã lần chạy.
Nếu có dữ liệu/thực nghiệm: nguồn/checksum, cấu hình/seeds, mã lần chạy, sản phẩm lưu/ánh xạ và phiên bản môi trường để tái lập.
Ghi rõ giả lập, pilot hay thực nghiệm chính; không coi tác vụ chạy xong là kết quả đã kiểm. -->

## Kiểm tra đã thực hiện

<!-- Ghi lệnh hoặc thao tác thực chạy, kết quả và giới hạn. Nêu kiểm chưa chạy và lý do; không ghi CI xanh nếu chưa có CI. -->

| Kiểm tra | Kết quả / giới hạn |
|---|---|
| <!-- Lệnh hoặc thao tác --> | <!-- Kết quả thực tế --> |

## Ảnh hưởng khoa học

<!-- Có đổi chia dữ liệu/quy trình thực nghiệm, mô hình, chỉ số, hiệu chuẩn, SHAP hoặc cách diễn giải RQ không?
Nếu có: lý do, quyết định liên quan và phần phải chạy lại; thay đổi phạm vi đã duyệt cần trao đổi theo PLAN.
Chỉ tài liệu không ảnh hưởng phương pháp: ghi rõ không áp dụng. -->

## Danh sách kiểm tra trước khi xin rà soát

- [ ] Đầu ra và phạm vi khớp issue/mục tiêu; đã nêu phần chưa hoàn thành.
- [ ] Đã ghi bằng chứng kiểm thực tế và giới hạn ở trên.
- [ ] Mã nguồn ML mới có kiểm thử logic quan trọng, hoặc đã giải thích không áp dụng (ví dụ chỉ tài liệu).
- [ ] Tài liệu/bàn giao và PROGRESS được cập nhật khi có mốc hoàn thành, hoặc đã nêu không áp dụng.
- [ ] Không đưa thông tin bí mật, `.env`, PDF gốc, bộ dữ liệu lớn hoặc trọng số vào commit.
- [ ] Đã nêu ảnh hưởng khoa học; phân biệt số giả lập/pilot với kết quả chính nếu liên quan.

<!-- Nhờ ít nhất một người rà soát khác người viết. Chờ rà soát và merge bởi người có quyền theo CONTRIBUTING; danh sách kiểm tra này không thay phê duyệt. -->
