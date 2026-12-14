# Cách đóng góp cho Beyond Discrimination (DSAI)

Quy ước này giúp nhóm ba người chia việc, kiểm tra và bàn giao nghiên cứu qua GitHub. Bắt đầu bằng [README](./README.md), [PROPOSAL](./PROPOSAL.md), [PLAN](./PLAN.md) và [PROGRESS](./PROGRESS.md): đề cương xác định phạm vi, PLAN chia việc, PROGRESS ghi bằng chứng đã làm.

## 1. Từ đầu việc đến bàn giao

- Tạo một issue theo mẫu **Task** cho một đầu ra có thể nghiệm thu. Ghi Task/mục trong PLAN và RQ liên quan; việc chung như tài liệu dùng “Chung / không áp dụng”. Việc nhỏ không có issue vẫn cần nêu mục tiêu và tiêu chí kiểm trong PR.
- Mỗi issue có một người phụ trách chính và một người nhận tiếp đầu ra hoặc rà soát. Nhóm thống nhất hai vai trò trước khi bắt đầu; có thể ghi tên trong nội dung issue, không cần chờ cấu hình assignee.
- Ghi đầu vào/phụ thuộc, tệp hoặc cấu trúc dữ liệu (schema) đầu ra, danh sách kiểm tra “Hoàn thành khi” (Done when) và cách kiểm. Nếu thiếu quyết định hoặc bị chặn, ghi rõ thay vì tự coi giả định là đã duyệt.
- Khi có mốc hoàn thành thực sự, cập nhật PROGRESS với đầu ra, kiểm tra, giới hạn và bước tiếp theo. Một tác vụ chạy xong chưa đủ để đánh dấu Task nghiên cứu hoàn tất.

## 2. Nhánh và commit

Lấy `main` mới nhất rồi làm trên nhánh ngắn theo công việc; không push trực tiếp lên `main`. Tên nhánh: `<type>/<issue>-<short-desc>`, hoặc `<type>/<short-desc>` khi chưa có issue. Ví dụ: `docs/12-data-dictionary`, `fix/calibration-split`. Không dùng một nhánh dài cho toàn bộ phần việc của một người.

Commit theo Conventional Commits: `<type>(<scope>): summary`. Dùng `docs`, `feat`, `fix`, `test`, `refactor`, `chore` tùy thay đổi; scope theo phần dự án như `repo`, `data`, `protocol`, `models`, `calibration`, `shap`, `report`.

```text
docs(repo): add contribution guide
feat(data): add schema audit
fix(calibration): isolate calibration fit partition
```

Tiêu đề PR dùng cùng định dạng vì sẽ trở thành commit khi squash. Phần tóm tắt ngắn, nói rõ thay đổi. Chỉ dùng ví dụ kiểm tra hoặc lệnh của chức năng đã tồn tại trong kho mã.

Ví dụ cho một thay đổi tài liệu (chạy khi cây làm việc sạch; thay tên nhánh/tệp theo việc thật):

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

Cũng có thể mở PR trên GitHub sau khi push. Kiểm tra diff đã stage, chỉ add tệp thuộc đầu việc; không dùng ví dụ trên để đưa thay đổi chưa kiểm tra vào PR.

## 3. PR và rà soát

- Dùng [mẫu PR](./.github/pull_request_template.md), giải thích mục tiêu, phạm vi, Task/RQ, kết quả kiểm và phần chưa kiểm. Chỉ dùng `Closes #12` khi merge PR thực sự hoàn tất issue; nếu còn phần khác dùng `Refs #12`.
- Ưu tiên PR dễ đọc, khoảng 400 dòng thay đổi hoặc ít hơn là hướng dẫn mềm. Proposal, notebook hoặc tài liệu dài có thể lớn hơn: giải thích lý do và chỉ điểm người rà soát nên đọc; tách phần không liên quan.
- Theo quy ước nhóm, cần ít nhất **một người rà soát khác người viết** phê duyệt trước merge; không tự phê duyệt. Người rà soát dùng `[blocking]` cho vấn đề phải sửa và `[nit]` cho gợi ý nhỏ. Người viết xử lý hoặc trao đổi rõ từng trở ngại.
- Đây là quy ước làm việc, không phải xác nhận GitHub đã bật bảo vệ nhánh, đủ cộng tác viên hay tự bắt buộc phê duyệt. Nhóm cần thống nhất ai có quyền merge và bố trí quyền rà soát phù hợp; không bỏ qua rà soát khi chưa bố trí được người.
- Người có quyền merge dùng **Squash and merge** sau rà soát và các kiểm tra phù hợp; có thể xóa nhánh sau khi merge. Không tự merge chỉ vì hoàn thành phần viết.

## 4. Tự kiểm theo loại thay đổi

Kho mã hiện có audit, pilot CPU, CV570/dev v0.4 lịch sử pipeline/kiểm dev v0.6 và CLI batch Item123. Main/test thật chưa được duyệt. Kho vẫn chưa có lint/CI chuẩn. Lệnh hiện có nằm trong docs/pipeline_guide.md. Không ghi `make test`, `make lint` hoặc “CI xanh” nếu chưa có và chưa chạy.

| Loại thay đổi | Bằng chứng nên ghi trong PR |
|---|---|
| Markdown/template | Đọc bản hiển thị, kiểm liên kết, `git diff --check`; phân tích cú pháp YAML nếu sửa biểu mẫu Issue Form |
| Dữ liệu/cấu trúc dữ liệu (schema) | Nguồn, checksum, cấu trúc dữ liệu (schema)/nhãn/thiếu dữ liệu/rò rỉ dữ liệu và cách kiểm tương ứng |
| Mã nguồn ML mới | Kiểm tra logic quan trọng và ca biên, nhất là phân hoạch, tiền xử lý, hiệu chuẩn và chỉ số; ghi lệnh, kết quả và môi trường thực chạy |
| Thực nghiệm | Quy trình thực nghiệm/cấu hình, seeds, mã lần chạy, phiên bản, sản phẩm lưu và kiểm đầu ra; phân biệt pilot với chạy chính |

Ghi rõ kiểm nào đã chạy, kết quả, kiểm nào chưa chạy và vì sao; chỉ tài liệu có thể ghi kiểm thử ML “không áp dụng”. Chưa đặt ngưỡng độ bao phủ kiểm thử khi chưa có môi trường. Nếu tương lai có CI, các kiểm tra thực sự được cấu hình phải đạt trước merge.

## 5. Giữ tính đúng đắn và khả năng tái lập

- Giữ phạm vi và RQ đã duyệt trong PROPOSAL. Owner đã duyệt phương pháp K01–K13; thiết kế hiện hành EXPERIMENTAL_DESIGN v0.6 ghi Item120 ngày14/12 chốt onehot/uniform primary RQ1–RQ3 và balanced bổ sung RQ1/RQ2 tune riêng, sau CV/dev trước test. Selector/config/schema/dev v0.6 riêng đã triển khai và kiểm theo Item121, PR #12 đã merge sau Neon medium review và Item116 đã nghiệm thu. Giữ bytes/provenance v0.4, B128/E512/10 permutations đã owner duyệt và bằng chứng diagnostic30. Bộ chạy Item123 có hướng dẫn bàn giao tại docs/main_run_guide.md. Chủ sở hữu đã [khóa phương pháp v0.6 nội bộ](docs/PROTOCOL_LOCK.md). Main và test thật chờ các quyết định ủy quyền riêng. Ghi lựa chọn, lý do, người quyết định và thời điểm, không suy ra giảng viên đã duyệt riêng mọi thông số kỹ thuật. Thay đổi phạm vi đã duyệt cần trao đổi với giảng viên theo PLAN.
- Không dùng tập kiểm tra để dò siêu tham số/chọn mô hình hoặc hiệu chuẩn. Khớp tiền xử lý trên tập huấn luyện; khớp hàm hiệu chuẩn trên phần được quy trình thực nghiệm dành riêng; giữ tập tham chiếu cố định trong độ ổn định. Ghi thay đổi chia dữ liệu/quy trình thực nghiệm và phần cần chạy lại, không đổi sau khi xem kết quả để chọn số đẹp.
- Phân biệt số giả lập, pilot và kết quả thực nghiệm chính. HTML khái niệm dùng số giả lập, không phải bằng chứng cho RQ. Lưu nguồn dữ liệu, cấu hình, seeds, phiên bản, ánh xạ tệp/mã lần chạy để người nhận tiếp tái lập được.
- Không đưa bộ dữ liệu lớn hoặc trọng số vào Git: ghi nguồn tải, checksum và ánh xạ tới sản phẩm lưu. CSV hoặc bảng kết quả nhỏ phù hợp vẫn có thể commit sau rà soát; không mặc định ignore mọi CSV/kết quả.
- `02_Mo_ta.pdf` chỉ giữ cục bộ theo `.gitignore`, không stage/commit. Không commit thông tin bí mật, token hoặc `.env`; ví dụ cấu hình chỉ dùng giá trị giả.

## 6. Khi nào được coi là xong?

Đầu ra đáp ứng tiêu chí issue, các kiểm tra phù hợp có bằng chứng, tài liệu/bàn giao đã cập nhật và PR đã được người khác phê duyệt rồi merge. PR đang chờ rà soát là **Đang rà soát (In review)**, chưa phải Hoàn tất (Done); tác vụ hoàn tất hoặc mở PR không đồng nghĩa hoàn tất Task trong PLAN.
