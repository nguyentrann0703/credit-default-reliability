<!-- Tiêu đề: <type>(<scope>): summary, ví dụ docs(repo): clarify workflow. -->
## Tóm tắt và lý do

<!-- Nêu một mục tiêu, đầu ra có thể nghiệm thu và giới hạn phạm vi. -->

## Issue và PLAN / RQ

**Issue GitHub chính** <!-- Điền đúng một issue. Dùng Closes #12 nếu merge PR hoàn tất issue, hoặc Refs #12 nếu PR chỉ hoàn tất một phần. Thay số ví dụ bằng số thật. -->

**Issue liên quan** <!-- Nếu có, dùng Refs với số issue thật. -->

<!-- Ghi Task/mục trong PLAN và RQ1/RQ2/RQ3; việc chung ghi không áp dụng và lý do. -->

## Thay đổi chính

<!-- Nêu các tệp/đầu ra chính trong phạm vi. -->

## Kích thước PR

<!-- Xem CONTRIBUTING.md, mục Kích thước PR. Ghi diff cuối từ merge base với nhánh đích, ví dụ git diff --numstat origin/main...HEAD. Phân loại theo nội dung, kể cả tệp hỗn hợp. Tính thêm + xóa của phần kỹ thuật, kể cả tests, cấu hình/schema/dependency khai báo viết tay và code cells notebook. -->

| Hạng mục | Đường dẫn hoặc phần nội dung | Thêm | Xóa | Tổng | Lý do loại trừ và nguồn/lệnh hoặc cách tái tạo nếu có |
|---|---|---:|---:|---:|---|
| Kỹ thuật được tính | <!-- Liệt kê các đường dẫn/phần được tính --> | | | | |
| Loại trừ | <!-- Liệt kê các đường dẫn/phần loại trừ, thêm hàng nếu cần --> | | | | <!-- Ghi lý do và nguồn/cách tái tạo. Với tệp không có số dòng, ghi không áp dụng. --> |

**Ngoại lệ vượt 400 dòng kỹ thuật** <!-- Ghi không áp dụng nếu tổng kỹ thuật tối đa 400. Nếu vượt, ghi lý do không thể tách thành các mục tiêu nghiệm thu độc lập và thứ tự đọc. -->

**Reviewer đồng ý ngoại lệ** <!-- Nếu cần ngoại lệ, ghi reviewer khác người viết và liên kết tới xác nhận đồng ý trước merge. Nếu không vượt 400, ghi không áp dụng. -->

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

- [ ] Đã ghi một issue GitHub chính và một mục tiêu. Đầu ra và phạm vi khớp issue, dùng đúng Closes hoặc Refs.
- [ ] Đã cập nhật số dòng kỹ thuật thêm + xóa theo diff cuối và khai báo các phần loại trừ kèm lý do, nguồn/cách tái tạo khi cần.
- [ ] Nếu vượt 400 dòng kỹ thuật, đã nêu lý do không thể tách và thứ tự đọc. Cần reviewer khác người viết đồng ý ngoại lệ trước merge.
- [ ] Đã ghi bằng chứng kiểm thực tế và giới hạn ở trên.
- [ ] Mã nguồn ML mới có kiểm thử logic quan trọng, hoặc đã giải thích không áp dụng (ví dụ chỉ tài liệu).
- [ ] Tài liệu/bàn giao và PROGRESS được cập nhật khi có mốc hoàn thành, hoặc đã nêu không áp dụng.
- [ ] Không đưa thông tin bí mật, `.env`, PDF gốc, bộ dữ liệu lớn hoặc trọng số vào commit.
- [ ] Đã nêu ảnh hưởng khoa học; phân biệt số giả lập/pilot với kết quả chính nếu liên quan.

<!-- Rà soát cả phần loại trừ về nội dung, phương pháp và nguồn gốc khi liên quan. Chờ reviewer khác người viết phê duyệt PR trước khi người có quyền squash merge. -->
