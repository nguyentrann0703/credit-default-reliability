# DSAI — Nhật ký tiến độ

**Cập nhật đến:** 13/12/2026. Đây là nhật ký thực tế; kế hoạch chi tiết và tiêu chí nghiệm thu nằm trong [PLAN.md](./PLAN.md), nội dung nghiên cứu nằm trong [PROPOSAL.md](./PROPOSAL.md).

Thông tin từ trao đổi được phân biệt với bằng chứng file tại thời điểm kiểm kê. Không suy ra việc đã làm ngoài thư mục chỉ vì có ghi trong kế hoạch.

| Hạng mục | Trạng thái có thể xác nhận | Bằng chứng/phạm vi |
|---|---|---|
| Đọc/review đề cương | Đã thực hiện theo trao đổi trước; lần chuẩn bị này đối chiếu bản trích xuất đủ 12 trang | Dàn ý, RQ, chỉ số, seeds, Table/Figure được dùng làm nguồn tài liệu |
| PLAN hiện hành | Đã có trước lần cập nhật này | PLAN lập ngày 12/12/2026, giữ 12 task và K01–K13 |
| Trang khái niệm | Đã có | DSAI-concepts.html dùng số liệu giả lập; không phải results |
| Học workflow FaceTrace | Đã xem theo thông tin trao đổi | Chỉ học cách tổ chức; không đồng nghĩa đã áp dụng pipeline hoặc license vào DSAI |
| Bộ tài liệu GitHub | Đã chuẩn bị trong lần cập nhật 13/12/2026 | PROPOSAL, PLAN, PROGRESS, README và .gitignore |
| Related Work | Mới có danh mục nguồn tham khảo ban đầu từ đề cương | Chưa có bằng chứng tổng hợp/đọc đủ 15–25 bài và Table 2 hoàn chỉnh |
| Dữ liệu và data audit | Chưa có artifacts trong thư mục được kiểm kê | Không thấy dataset, dictionary, audit report hoặc data manifest; chưa có bằng chứng tải/audit dữ liệu |
| Protocol/preregistration | Chưa có bằng chứng đã khóa hoặc đăng ký trước | K01–K13 vẫn là quyết định cần ghi theo giai đoạn; PLAN không thay thế protocol đã khóa |
| Huấn luyện, calibration, SHAP, stability | Chưa có mã hoặc artifacts trong thư mục | Chưa có bằng chứng fit model, batch seeds, kết quả hay tests ML |
| Repo GitHub mới | Đã tạo private và push bộ tài liệu | `nguyentrann0703/credit-default-reliability`, nhánh `main`; GitHub xác nhận commit/tree gồm đúng sáu file |

## Ghi nhận 13/12/2026 — Chuẩn bị tài liệu

**Đầu vào:** PDF gốc, PLAN hiện hành, HTML khái niệm và bản trích xuất nội dung đề cương đã có. Kiểm kê ban đầu chỉ thấy ba file PDF/PLAN/HTML. Trong quá trình làm, đường dẫn folder DSAI không còn tồn tại; tìm thấy cùng ba file ở folder `credit-default-reliability` với cả ba SHA256 khớp trước khi tiếp tục. Không thay tên folder hoặc metadata dự án trong lần chuẩn bị tài liệu này; việc folder đổi tên không chứng minh đã tạo repo GitHub.

**Đầu ra:** PROPOSAL tiếng Việt đọc độc lập, README làm điểm vào, nhật ký này, PLAN cập nhật Spec/liên kết/trạng thái và .gitignore giữ riêng PDF local. PLAN vẫn giữ nguyên 12 task, phân biệt yêu cầu dàn ý/cách tổ chức/chi tiết còn mở. Chưa đánh dấu hoàn thành các task thực nghiệm.

**Kiểm tra:** đối chiếu nguyên văn ba RQ với nguồn, kiểm các mô hình/metrics/seeds và Table 1–8/Figure 1–5; kiểm liên kết local, quy tắc ignore và hash PDF/HTML. Đây là kiểm tài liệu, không phải kiểm chứng pipeline hay kết quả ML. Chi tiết verification lưu ngoài thư mục dự án để không lẫn với artifacts nghiên cứu.

**Giới hạn/blocker:** chưa có kết quả khoa học để báo cáo; metadata references chưa audit đủ. Không có timeline, người phụ trách hoặc ngày giảng viên duyệt chính xác được cung cấp để ghi thêm.

**Tiếp theo:** bắt đầu Task 1 và Task 3 trong PLAN: lập hồ sơ yêu cầu/đầu ra, ghi các quyết định khi đủ căn cứ, rồi tải nguồn UCI và audit dữ liệu. Đồng thời phát triển Task 2 từ danh mục tham khảo thành bảng tổng hợp các bài đã đọc. Lần cập nhật này chưa thực hiện các bước đó.

## Ghi nhận 13/12/2026 — Thiết lập GitHub

**Đã thực hiện:** theo yêu cầu chủ sở hữu, khởi tạo Git tại thư mục `credit-default-reliability`, tạo repo private [nguyentrann0703/credit-default-reliability](https://github.com/nguyentrann0703/credit-default-reliability) và nối `origin`; nhánh local là `main`. Bản ghi chuẩn bị tài liệu phía trên là lịch sử trước khi có Git.

**Phạm vi:** chỉ đưa README.md, PROPOSAL.md, PLAN.md, PROGRESS.md, .gitignore và DSAI-concepts.html vào phiên bản. PDF gốc được ignore và giữ nguyên local; không tải dữ liệu hoặc chạy thực nghiệm ML.

**Push và kiểm tra:** đã commit và push bộ sáu file lên `origin/main`; GitHub API xác nhận commit và root tree khớp, không có PDF. Trước commit đã kiểm tra index đúng allowlist, PDF được ignore, các liên kết Markdown local hợp lệ, hash PDF/HTML và nội dung PLAN/PROPOSAL không đổi. Bằng chứng kiểm tra được lưu ngoài dự án tại `../reports/DSAI-github-2026-12-13/`; cập nhật nhật ký này sẽ được commit và push tiếp theo.

## Mẫu ghi nhận tiếp theo

Sao chép mẫu ngắn sau khi có việc thực sự hoàn tất; ghi cả kiểm tra thất bại hoặc blocker, không chuyển dự định thành kết quả.

```text
Ngày:
Task trong PLAN:
Output (file/artifact thực có):
Check (cách kiểm, kết quả và giới hạn):
Blocker:
Next:
```
