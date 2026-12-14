# Hướng dẫn cho agent trong credit-default-reliability

## Đọc trước khi làm

Đây là nghiên cứu DSAI “Beyond Discrimination”: so sánh khả năng phân biệt, hiệu chuẩn và độ ổn định giải thích SHAP trên UCI Default of Credit Card Clients với Logistic Regression, Shallow Decision Tree và XGBoost.

Đọc [README](./README.md), [PROPOSAL](./PROPOSAL.md), [PLAN](./PLAN.md), [PROGRESS](./PROGRESS.md) và [CONTRIBUTING](./CONTRIBUTING.md). Trạng thái ban đầu chỉ có tài liệu/HTML đã là lịch sử. Hiện có audit, pilot, CV570/dev v0.4 lịch sử và pipeline/kiểm dev v0.6 theo Item121 đã merge PR #12 và owner nghiệm thu Item116. Bộ chạy Item123 đã diễn tập dev và merge PR #14 sau rà soát Neon medium. [Bản khóa v0.6](docs/PROTOCOL_LOCK.md) ghi Phúc Lâm (A) và Đăng Khôi (B). Main/test thật chưa được phép chạy. Luôn kiểm tra manifest/trạng thái thực tế trước khi báo cáo; thư mục đề xuất trong PLAN không chứng minh đã có triển khai.

## Giữ đúng phạm vi nghiên cứu

- PROPOSAL chuyển dàn ý đã được chủ sở hữu xác nhận duyệt; không suy ra mọi diễn giải hoặc chi tiết triển khai đều đã được giảng viên duyệt riêng. Owner đã duyệt phương pháp K01–K13; xem EXPERIMENTAL_DESIGN v0.6: owner Item120 chốt onehot/uniform primary RQ1–RQ3 và balanced bổ sung RQ1/RQ2 tune riêng. Item121 đã triển khai selector/dev v0.6 riêng có kiểm tương thích CV570; giữ nguyên config/schema/evidence v0.4 và nhãn lịch sử. B128/E512/10 permutations đã duyệt, diagnostic30 đã chạy/review. Item116 đã nghiệm thu. CLI batch hỗ trợ diễn tập dev và yêu cầu bản ghi ủy quyền cho main/test. Phương pháp đã khóa nội bộ sau audit/CV/dev và trước main/test. Main/test thật chưa được ủy quyền hoặc thực thi. Không đồng nhất quyết định kỹ thuật của owner với duyệt riêng của giảng viên.
- Giữ RQ, bộ dữ liệu, ba mô hình và phương pháp đã duyệt. Thay đổi phạm vi cần trao đổi theo PLAN; lựa chọn triển khai trong phạm vi được giao có thể thực hiện và ghi lại, không cần hỏi lại từng thao tác.
- Không dùng tập kiểm tra để dò lại siêu tham số, chọn cấu hình, ngưỡng hoặc hiệu chuẩn. Khớp tiền xử lý bằng tập huấn luyện; khớp hàm hiệu chuẩn trên phân hoạch được quy trình thực nghiệm dành cho hiệu chuẩn, tách vai trò dò siêu tham số/lựa chọn và tập kiểm tra để tránh rò rỉ dữ liệu.
- Đánh giá dự báo tối thiểu 5 seeds; độ ổn định tối thiểu 5, khuyến khích 10 theo đề cương. Độ ổn định phải thay mẫu huấn luyện có kiểm soát, giữ tập tham chiếu cố định và thống nhất đơn vị đặc trưng, không gian đầu ra/tập nền SHAP theo quy trình thực nghiệm. Không tự chốt chia dữ liệu, seeds cụ thể, bộ giải thích hoặc cách tính CI khi chưa đủ căn cứ.
- Ghi thay đổi quy trình thực nghiệm, thời điểm, lý do và phần cần chạy lại. Không sửa thiết kế sau khi nhìn điểm tập kiểm tra để có kết quả thuận lợi.

## Thực hiện đúng đầu việc được giao

- Hoàn tất các bước chuẩn bị, tải/audit dữ liệu, thiết kế, cấu trúc dữ liệu (schema), pipeline hoặc pilot khi đã nằm trong yêu cầu được ủy quyền; không hỏi lại chỉ vì bước đó chưa từng có trong kho mã.
- Không tự mở rộng sang huấn luyện, toàn bộ lô chạy, tải trọng số, tài nguyên đám mây, công bố hoặc merge PR khi chưa được giao. Khi đầu việc có pilot hoặc huấn luyện, thực hiện đúng giới hạn tài nguyên và phạm vi đã được giao.
- Với chạy thực nghiệm, ghi nguồn/checksum dữ liệu, cấu trúc dữ liệu (schema)/ánh xạ, chia dữ liệu, seeds, cấu hình, commit, mã lần chạy, phiên bản môi trường, sản phẩm lưu và kiểm đầu ra phù hợp. Phân biệt dữ liệu giả lập, pilot và thực nghiệm chính; không biến kế hoạch thành bằng chứng kết quả.
- Cập nhật PROGRESS khi có mốc hoàn thành thật, gồm việc đã làm, kết quả kiểm, giới hạn/trở ngại và bước tiếp theo. Không đánh dấu toàn bộ Task xong chỉ vì một tác vụ hoàn tất.

## Git và kiểm tra

- Theo [CONTRIBUTING](./CONTRIBUTING.md), tạo GitHub Task issue trước khi làm. Mỗi PR có một issue chính và một mục tiêu có đầu ra/nghiệm thu, người phụ trách và người nhận tiếp. Tách các mục tiêu độc lập. Tạo nhánh `<type>/<issue>-<short-desc>` từ `main` mới nhất và mở PR vào `main`. Không push trực tiếp lên `main`. Dùng `Closes` cho issue chính nếu PR hoàn tất issue, dùng `Refs` nếu chỉ hoàn tất một phần hoặc để dẫn issue liên quan.
- [Kích thước PR](./CONTRIBUTING.md#kích-thước-pr) tối đa 400 dòng kỹ thuật thêm + xóa trong diff cuối từ merge base với nhánh đích. Tính source, scripts, tests, cấu hình/schema/dependency khai báo viết tay và code cells notebook theo nội dung. Khai báo phần loại trừ và lý do, kèm nguồn/cách tái tạo khi có. Phần loại trừ vẫn cần rà soát nội dung, phương pháp và nguồn gốc. Nếu vượt 400, tìm cách tách trước. Nếu cần giữ một PR, ghi lý do, đường dẫn, thứ tự đọc và sự đồng ý ngoại lệ của reviewer khác người viết trước merge. Giữ đủ kiểm thử và mã dễ đọc.
- Commit và tiêu đề PR dùng `<type>(<scope>): summary` với phạm vi (scope) DSAI. Cần người rà soát khác người viết phê duyệt trước khi người có quyền squash merge. Không tự phê duyệt hoặc tự merge khi chưa được giao. Nhóm kiểm kích thước thủ công và thực hiện phê duyệt theo quy ước nhóm.
- Không thêm ghi công AI vào commit, PR, tài liệu hoặc mã nguồn; không dùng dòng cuối `Co-Authored-By` cho AI hoặc dòng “Generated with Claude Code”.
- Có bộ kiểm thử pilot/v0.4/v0.6 (lệnh trong docs/pipeline_guide.md) và verifier độc lập saved-artifact/reload; chưa có lint/CI chuẩn hoặc lần chạy main/test đã duyệt. Kiểm tài liệu bằng đọc bản hiển thị, liên kết, YAML khi liên quan và `git diff --check`; không bịa `make lint`, `make test`, CI xanh hoặc số kiểm thử đã đạt. Với mã nguồn ML mới, kiểm logic quan trọng và ca biên bằng kiểm thử phù hợp. Ghi lệnh thực chạy, kết quả và phần chưa kiểm; chỉ tài liệu không cần kiểm thử ML.
- Không tự cấu hình GitHub Actions, cài đặt/bộ quy tắc, quyền truy cập hoặc hạ tầng ngoài đầu việc được giao. Nếu sau này có CI, các kiểm tra thực sự được cấu hình phải đạt theo CONTRIBUTING.

## Tệp và bảo mật

- `02_Mo_ta.pdf` là nguồn gốc cục bộ, đã ignore: không stage/commit và không thay thế nguồn bằng diễn giải mới. `DSAI-concepts.html` là tài liệu học có số giả lập, không phải kết quả RQ.
- Không commit bộ dữ liệu lớn, trọng số hoặc sản phẩm lưu lớn; lưu nguồn/checksum và ánh xạ tới vị trí lưu phù hợp. CSV hoặc kết quả nhỏ có thể đưa vào Git khi phù hợp với đầu việc và được rà soát.
- Không đọc/in/chèn thông tin bí mật vào báo cáo; không commit token, mật khẩu hoặc `.env`. Tệp ví dụ chỉ dùng giá trị giả. Chỉ stage tệp thuộc phạm vi và kiểm index trước commit.
