# Cách đóng góp cho Beyond Discrimination (DSAI)

Quy ước này giúp nhóm ba người chia việc, kiểm tra và bàn giao nghiên cứu qua GitHub. Bắt đầu bằng [README](./README.md), [PROPOSAL](./PROPOSAL.md), [PLAN](./PLAN.md) và [PROGRESS](./PROGRESS.md): đề cương xác định phạm vi, PLAN chia việc, PROGRESS ghi bằng chứng đã làm.

## 1. Từ đầu việc đến bàn giao

- Tạo một issue theo mẫu **Task** cho một đầu ra có thể nghiệm thu. Ghi Task/mục trong PLAN và RQ liên quan; việc chung như tài liệu dùng “Chung / không áp dụng”. Việc nhỏ không có issue vẫn cần nêu mục tiêu và tiêu chí kiểm trong PR.
- Mỗi issue có một người phụ trách chính và một người nhận tiếp đầu ra hoặc review. Nhóm thống nhất hai vai trò trước khi bắt đầu; có thể ghi tên trong nội dung issue, không cần chờ cấu hình assignee.
- Ghi đầu vào/phụ thuộc, file hoặc schema đầu ra, checklist “Done when” và cách kiểm. Nếu thiếu quyết định hoặc bị chặn, ghi rõ thay vì tự coi giả định là đã duyệt.
- Khi có milestone thực sự, cập nhật PROGRESS với output, check, giới hạn và bước tiếp theo. Một job chạy xong chưa đủ để đánh dấu Task nghiên cứu hoàn tất.

## 2. Nhánh và commit

Lấy `main` mới nhất rồi làm trên nhánh ngắn theo công việc; không push trực tiếp lên `main`. Tên nhánh: `<type>/<issue>-<short-desc>`, hoặc `<type>/<short-desc>` khi chưa có issue. Ví dụ: `docs/12-data-dictionary`, `fix/calibration-split`. Không dùng một nhánh dài cho toàn bộ phần việc của một người.

Commit theo Conventional Commits: `<type>(<scope>): summary`. Dùng `docs`, `feat`, `fix`, `test`, `refactor`, `chore` tùy thay đổi; scope theo phần dự án như `repo`, `data`, `protocol`, `models`, `calibration`, `shap`, `report`.

```text
docs(repo): add contribution guide
feat(data): add schema audit
fix(calibration): isolate calibration fit partition
```

Tiêu đề PR dùng cùng định dạng vì sẽ trở thành commit khi squash. Summary ngắn, nói rõ thay đổi. Chỉ dùng ví dụ kiểm tra hoặc lệnh của chức năng đã tồn tại trong repo.

Ví dụ cho một thay đổi tài liệu (chạy khi working tree sạch; thay tên nhánh/file theo việc thật):

```bash
git switch main
git pull --ff-only origin main
git switch -c docs/update-contribution-guide
# Sửa file và thực hiện các kiểm tra phù hợp trước khi stage.
git diff --check
git diff -- CONTRIBUTING.md
git add CONTRIBUTING.md
git diff --cached
git commit -m "docs(repo): clarify contribution workflow"
git push -u origin docs/update-contribution-guide
gh pr create --base main --title "docs(repo): clarify contribution workflow"
```

Cũng có thể mở PR trên GitHub sau khi push. Kiểm tra diff staged, chỉ add file thuộc đầu việc; không dùng ví dụ trên để đưa thay đổi chưa kiểm tra vào PR.

## 3. PR và review

- Dùng [PR template](./.github/pull_request_template.md), giải thích mục tiêu, phạm vi, Task/RQ, kết quả kiểm và phần chưa kiểm. Chỉ dùng `Closes #12` khi merge PR thực sự hoàn tất issue; nếu còn phần khác dùng `Refs #12`.
- Ưu tiên PR dễ đọc, khoảng 400 dòng thay đổi hoặc ít hơn là hướng dẫn mềm. Proposal, notebook hoặc tài liệu dài có thể lớn hơn: giải thích lý do và chỉ điểm reviewer nên đọc; tách phần không liên quan.
- Theo quy ước nhóm, cần ít nhất **một reviewer khác người viết** approve trước merge; không tự approve. Reviewer dùng `[blocking]` cho vấn đề phải sửa và `[nit]` cho gợi ý nhỏ. Người viết xử lý hoặc trao đổi rõ từng blocker.
- Đây là quy ước làm việc, không phải xác nhận GitHub đã bật branch protection, đủ collaborators hay tự bắt buộc approval. Nhóm cần thống nhất ai có quyền merge và bố trí quyền review phù hợp; không bỏ qua review khi chưa bố trí được người.
- Người có quyền merge dùng **Squash and merge** sau review và các kiểm tra phù hợp; có thể xóa nhánh sau khi merge. Không tự merge chỉ vì hoàn thành phần viết.

## 4. Tự kiểm theo loại thay đổi

Repo hiện chỉ có tài liệu và HTML học khái niệm, chưa có pipeline ML hay lệnh lint/test chuẩn. Không ghi `make test`, `make lint` hoặc “CI xanh” nếu chưa có và chưa chạy.

| Loại thay đổi | Bằng chứng nên ghi trong PR |
|---|---|
| Markdown/template | Đọc bản render, kiểm liên kết, `git diff --check`; parse YAML nếu sửa Issue Form |
| Dữ liệu/schema | Nguồn, checksum, schema/nhãn/missing/leakage và cách kiểm tương ứng |
| Code ML mới | Test logic quan trọng và ca biên, nhất là phân hoạch, preprocessing, calibration và metric; ghi lệnh, kết quả và môi trường thực chạy |
| Thực nghiệm | Protocol/config, seeds, run IDs, phiên bản, artifact và kiểm đầu ra; phân biệt pilot với chạy chính |

Ghi rõ kiểm nào đã chạy, kết quả, kiểm nào chưa chạy và vì sao; docs-only có thể ghi test ML “không áp dụng”. Chưa đặt ngưỡng coverage khi chưa có môi trường. Nếu tương lai có CI, các check thực sự được cấu hình phải pass trước merge.

## 5. Giữ tính đúng đắn và khả năng tái lập

- Giữ phạm vi và RQ đã duyệt trong PROPOSAL. K01–K13 trong PLAN còn mở: ghi lựa chọn, lý do và thời điểm trong protocol khi triển khai, không âm thầm chốt hoặc gọi là đã duyệt. Thay đổi phạm vi đã duyệt cần trao đổi với giảng viên theo PLAN.
- Không dùng test để tuning/chọn mô hình hoặc calibration. Fit preprocessing trên Training; fit calibrator trên phần được protocol dành riêng; giữ reference panel cố định trong stability. Ghi thay đổi split/protocol và phần cần chạy lại, không đổi sau khi xem kết quả để chọn số đẹp.
- Phân biệt số giả lập, pilot và kết quả thực nghiệm chính. HTML khái niệm dùng số giả lập, không phải bằng chứng cho RQ. Lưu nguồn dữ liệu, cấu hình, seeds, phiên bản, mapping file/run ID để người nhận tiếp tái lập được.
- Không đưa dataset lớn hoặc weights vào Git: ghi nguồn tải, checksum và mapping tới artifact. CSV hoặc bảng kết quả nhỏ phù hợp vẫn có thể commit sau review; không mặc định ignore mọi CSV/kết quả.
- `02_Mo_ta.pdf` chỉ giữ local theo `.gitignore`, không stage/commit. Không commit secrets, token hoặc `.env`; ví dụ cấu hình chỉ dùng giá trị giả.

## 6. Khi nào được coi là xong?

Đầu ra đáp ứng tiêu chí issue, các kiểm tra phù hợp có bằng chứng, tài liệu/bàn giao đã cập nhật và PR đã được người khác approve rồi merge. PR đang chờ review là **In review**, chưa phải Done; job hoàn tất hoặc mở PR không đồng nghĩa hoàn tất Task trong PLAN.
