# Cách đóng góp cho Beyond Discrimination (DSAI)

Quy ước này giúp nhóm ba người chia việc, kiểm tra và bàn giao nghiên cứu qua GitHub. Bắt đầu bằng [README](./README.md), [PROPOSAL](./PROPOSAL.md), [PLAN](./PLAN.md) và [PROGRESS](./PROGRESS.md): đề cương xác định phạm vi, PLAN chia việc, PROGRESS ghi bằng chứng đã làm.

## 1. Từ đầu việc đến bàn giao

- Tạo một issue GitHub theo mẫu **Task** trước khi bắt đầu, với một đầu ra có thể nghiệm thu. Mỗi PR có đúng một issue chính và một mục tiêu. Tách việc độc lập thành PR riêng. Nếu issue lớn, chia thành các issue con có đầu ra kiểm được độc lập.
- Ghi Task/mục trong PLAN và RQ liên quan. Việc chung như tài liệu dùng “Chung / không áp dụng”.
- Mỗi issue có một người phụ trách chính và một người nhận tiếp đầu ra hoặc rà soát. Nhóm thống nhất hai vai trò trước khi bắt đầu; có thể ghi tên trong nội dung issue, không cần chờ cấu hình assignee.
- Ghi đầu vào/phụ thuộc, tệp hoặc cấu trúc dữ liệu (schema) đầu ra, danh sách kiểm tra “Hoàn thành khi” (Done when) và cách kiểm. Nếu thiếu quyết định hoặc bị chặn, ghi rõ thay vì tự coi giả định là đã duyệt.
- Khi có mốc hoàn thành thực sự, cập nhật PROGRESS với đầu ra, kiểm tra, giới hạn và bước tiếp theo. Một tác vụ chạy xong chưa đủ để đánh dấu Task nghiên cứu hoàn tất.

## 2. Nhánh và commit

Lấy `main` mới nhất rồi làm trên nhánh ngắn theo công việc. Đặt tên theo mẫu `<type>/<issue>-<short-desc>`, dùng số issue chính, ví dụ `docs/12-data-dictionary` hoặc `fix/18-calibration-split`. Push nhánh công việc và mở PR vào `main`. Không push trực tiếp lên `main`. Mỗi nhánh phục vụ một mục tiêu.

Commit theo Conventional Commits: `<type>(<scope>): summary`. Dùng `docs`, `feat`, `fix`, `test`, `refactor`, `chore` tùy thay đổi; scope theo phần dự án như `repo`, `data`, `protocol`, `models`, `calibration`, `shap`, `report`.

```text
docs(repo): add contribution guide
feat(data): add schema audit
fix(calibration): isolate calibration fit partition
```

Tiêu đề PR dùng cùng định dạng vì sẽ trở thành commit khi squash. Phần tóm tắt ngắn, nói rõ thay đổi. Chỉ dùng ví dụ kiểm tra hoặc lệnh của chức năng đã tồn tại trong kho mã.

Ví dụ cho một thay đổi tài liệu sau khi đã tạo issue. Chạy khi cây làm việc sạch và thay số issue, tên nhánh và tệp theo việc thật.

```bash
git switch main
git pull --ff-only origin main
git switch -c docs/12-update-contribution-guide
# Sửa file và thực hiện các kiểm tra phù hợp trước khi stage.
git diff --check
git diff -- CONTRIBUTING.md
git add CONTRIBUTING.md
git diff --cached
git commit -m "docs(repo): clarify contribution workflow"
git push -u origin docs/12-update-contribution-guide
gh pr create --base main --title "docs(repo): clarify contribution workflow"
```

Cũng có thể mở PR trên GitHub sau khi push. Kiểm tra diff đã stage, chỉ add tệp thuộc đầu việc; không dùng ví dụ trên để đưa thay đổi chưa kiểm tra vào PR.

## 3. PR và rà soát

- Dùng [mẫu PR](./.github/pull_request_template.md) để nêu issue chính, mục tiêu, phạm vi, Task/RQ, kích thước diff, kết quả kiểm và phần chưa kiểm. Chỉ dùng `Closes #12` khi merge PR thực sự hoàn tất issue chính. Dùng `Refs #12` nếu PR chỉ hoàn tất một phần, và dùng `Refs` cho các issue liên quan khác.
- Theo quy ước nhóm, cần ít nhất **một người rà soát khác người viết** phê duyệt trước merge; không tự phê duyệt. Người rà soát dùng `[blocking]` cho vấn đề phải sửa và `[nit]` cho gợi ý nhỏ. Người viết xử lý hoặc trao đổi rõ từng trở ngại.
- Nhóm thực hiện quy ước rà soát và kiểm kích thước thủ công. GitHub chưa tự động thực thi quy định kích thước này. Nhóm cần thống nhất ai có quyền merge và bố trí quyền rà soát phù hợp. Chờ người rà soát trước khi merge.
- Người có quyền merge dùng **Squash and merge** sau rà soát và các kiểm tra phù hợp; có thể xóa nhánh sau khi merge. Không tự merge chỉ vì hoàn thành phần viết.

### Kích thước PR

Mỗi PR tối đa **400 dòng thay đổi kỹ thuật**, trừ khi được duyệt ngoại lệ. Đếm tổng dòng **thêm + xóa** trong diff cuối từ điểm chung gần nhất (merge base) với nhánh đích tới head của PR. Với nhánh đích `main`, lấy bản mới nhất bằng `git fetch origin main` rồi xem `git diff --numstat origin/main...HEAD`. Đọc diff để phân loại theo nội dung. Cập nhật số đếm nếu diff đổi trước merge. Không cộng số dòng của từng commit.

Thêm 250 và xóa 100 dòng kỹ thuật tính 350. Thay 200 dòng kỹ thuật bằng 200 dòng mới tính 400. Dòng trống và comment trong phần diff kỹ thuật cũng tính. Giữ mã dễ đọc và đủ kiểm thử, không nén mã hoặc bớt kiểm thử để qua ngưỡng.

| Nội dung thay đổi | Cách tính |
|---|---|
| Mã nguồn, scripts và mã kiểm thử | Tính cả phần thêm và xóa, kể cả test fixtures viết tay có ảnh hưởng đến hành vi kiểm thử. |
| Cấu hình chạy/thực nghiệm viết tay, schema, khai báo dependency viết tay | Tính theo nội dung. Cấu hình JSON/YAML hoặc bảng CSV viết tay ảnh hưởng hành vi hay phương pháp vẫn tính. |
| Notebook | Tính các dòng thay đổi trong code cells. Loại trừ văn bản diễn giải, outputs và phần cấu trúc JSON dùng để lưu notebook. |
| Tài liệu Markdown và văn bản diễn giải | Loại trừ phần văn bản. Vẫn tính phần mã, logic hoặc cấu hình kỹ thuật thực sự thay đổi trong tệp. |
| Hình, bảng, CSV, JSON và outputs sinh bằng chương trình, gồm outputs notebook | Loại trừ phần được sinh. Ghi nguồn và lệnh hoặc cách tái tạo. Tính phần chỉnh tay ảnh hưởng hành vi hoặc phương pháp. |
| Lockfile dependency được công cụ sinh | Loại trừ phần được sinh. Ghi nguồn khai báo và lệnh hoặc cách tái tạo. Phần khai báo dependency viết tay vẫn tính. |
| Đổi tên hoặc di chuyển | Loại trừ phần nội dung giữ nguyên. Nếu vừa di chuyển vừa sửa, phân loại phần sửa theo nội dung. |

Không miễn cả tệp theo đuôi hoặc nhãn generated. Ghi trong PR tổng dòng kỹ thuật, các đường dẫn được tính và các đường dẫn hoặc phần nội dung loại trừ, kèm số dòng nếu đo được, lý do và nguồn/cách tái tạo khi có. Phần loại trừ vẫn cần rà soát nội dung, phương pháp và nguồn gốc theo phạm vi áp dụng. Với hình và dữ liệu nhị phân, kiểm sản phẩm hiển thị và nguồn gốc dù không có số dòng. Chỉ đưa hiện vật phù hợp vào Git theo mục giữ khả năng tái lập bên dưới.

Nếu vượt 400, trước hết tìm cách chia thành các mục tiêu có thể nghiệm thu độc lập. Khi việc tách làm mất tính hoàn chỉnh, ghi lý do, các đường dẫn được tính/loại trừ và thứ tự đọc trong PR. Cần một reviewer khác người viết ghi rõ đồng ý ngoại lệ kích thước trước merge. Sự đồng ý đó không thay cho phê duyệt PR. Áp dụng cùng tiêu chí cho phần kỹ thuật của PR về tài liệu hoặc phương pháp.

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
