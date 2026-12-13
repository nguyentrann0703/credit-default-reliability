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
| Dữ liệu và data audit | Đã audit bytes gốc UCI ở worktree chuẩn bị | Manifest/checksum, dictionary 25 cột, aggregate audit và inputs Table 3/4; raw ignored |
| Protocol/preregistration | Candidate v0.1 proposed, chưa khóa/đăng ký | EXPERIMENTAL_DESIGN điền K01–K13 để owner review trước stage 6 |
| Huấn luyện, calibration, SHAP, stability | Có pipeline và pilot CPU giới hạn | Hai resample train nhỏ × ba model × ba variants; final test không score; không phải batch chính |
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

## Ghi nhận 13/12/2026 — Chuẩn bị nghiên cứu giai đoạn 1–5

**Task trong PLAN:** Task 1/3 chuẩn bị hồ sơ và audit; Task 4–9 dựng interfaces và kiểm nhỏ;
Task 10A pilot tích hợp. Không đánh dấu 12 task nghiên cứu đã hoàn thành. Related Work
Task 2, main batch, Tables/Figures khoa học, bản thảo và khóa protocol vẫn chưa làm.

**Output:** [audit](docs/data_audit_report.md), dictionary, Tables 3/4 input CSV;
[candidate design](EXPERIMENTAL_DESIGN.md) v0.1 với K01–K13 cụ thể nhưng proposed;
schema/config/synthetic examples; [handoff](docs/handoff.md) cho vai trò chưa biết tên,
chưa gửi phân công; code load/audit/preprocess/split/train/calibrate/evaluate/explain/
stability/report, môi trường local có requirements.lock và tests.

**Audit:** 30.000 × 25, 23 predictors; 6.636 default (22,12%); không missing/trùng ID.
Có 56 predictor duplicate extra rows, 35 predictor+label extra rows và 21 profile groups
có cả hai nhãn. Giá trị âm/0/cực trị và mã chưa rõ nghĩa giữ nguyên; cross-role profile
overlap được báo cáo, không tự xóa. Hash XLS khớp `30c6be3a…700933`.

**Pilot:** config `configs/pilot.json`; train 1200, calibration 800, dev_eval 240;
hai training resample seeds 1101/1102; B=8, E=16 cố định; một permutation SHAP;
LR/tree/XGB với raw/Platt/isotonic. Final test 6000 khách hàng chỉ dùng cho audit/
stratification, không predict/tune/SHAP. Chỉ số pilot là diagnostics, không chọn winner.
Run và verification thực tế được ghi trong `results/evidence/` và report ngoài repo.

**Check/giới hạn:** suite `.venv/bin/python -m pytest -q`: 13 tests pass. Run cuối
`pilot-20261213-03` chạy từ code commit sạch `56dd3d0`, 2,576 giây, peak process RSS
359.514.112 bytes, 0 warnings; 4.320 predictions development, 18 metric rows,
2.208 signed phi rows, 138 importance rows và 3 stability pairs. Artifact/schema/hash/
ID/metric/SHAP/strict-JSON checks pass; [evidence](results/evidence/pilot-20261213-03/report.md).
Lỗi metadata XGBoost `NaN` ở pilot trước được test tái hiện rồi sửa thành strict JSON;
ba lần chạy pilot kỹ thuật đều nhỏ, không phải batch chính. Python 3.11.15/macOS arm64
đã chạy; không hứa hỗ trợ OS/Python chưa test.
Main mode bị CLI chặn; pilot ≤2 seeds và ≤4 CPU threads. SHAP cộng tính không chứng
minh hội tụ thứ hạng; calibration nhỏ, PAY numeric spacing và repeated profiles cần
owner review. Không tạo PREREGISTRATION locked, không liên hệ thành viên, không cloud.

**Next:** review độc lập PR chuẩn bị; owner review/amend K01–K13 trước stage 6.
Không lấy điểm pilot hoặc final test để đổi RQ/model/dataset hay viết kết luận khoa học.

## Ghi nhận 13/12/2026 — Việt hóa thiết kế thực nghiệm

**Output:** chuyển [EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md) sang tiếng Việt theo
yêu cầu chủ sở hữu; diễn giải ba RQ và giữ liên kết tới nguyên văn trong PROPOSAL.
Giữ các lựa chọn K01–K13, thông số và giới hạn pilot; thiết kế vẫn là đề xuất v0.1,
chưa khóa hoặc phê duyệt. Đây là thay đổi tài liệu, không chạy lại ML hoặc mở giai đoạn 6.

**Check:** kiểm đủ 13 mã K theo thứ tự, cấu trúc bảng, liên kết local, các thông số chính
và `git diff --check`. Kiểm hiển thị Markdown và review tương đương nội dung được ghi trong PR.

## Mẫu ghi nhận tiếp theo (mẫu trống)

Sao chép mẫu ngắn sau khi có việc thực sự hoàn tất; ghi cả kiểm tra thất bại hoặc blocker, không chuyển dự định thành kết quả.

```text
Ngày:
Task trong PLAN:
Output (file/artifact thực có):
Check (cách kiểm, kết quả và giới hạn):
Blocker:
Next:
```
