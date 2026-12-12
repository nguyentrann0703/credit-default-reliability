# Hướng dẫn cho agent trong credit-default-reliability

## Đọc trước khi làm

Đây là nghiên cứu DSAI “Beyond Discrimination”: so sánh discrimination, calibration và độ ổn định giải thích SHAP trên UCI Default of Credit Card Clients với Logistic Regression, Shallow Decision Tree và XGBoost.

Đọc [README](./README.md), [PROPOSAL](./PROPOSAL.md), [PLAN](./PLAN.md), [PROGRESS](./PROGRESS.md) và [CONTRIBUTING](./CONTRIBUTING.md). Tại thời điểm thêm hướng dẫn này, repo chỉ có tài liệu và HTML học khái niệm, chưa có dữ liệu, code ML, cấu hình huấn luyện hoặc kết quả thực nghiệm. Luôn kiểm tra trạng thái thực tế trước khi báo cáo; thư mục đề xuất trong PLAN không chứng minh đã có implementation.

## Giữ đúng phạm vi nghiên cứu

- PROPOSAL chuyển dàn ý đã được chủ sở hữu xác nhận duyệt; không suy ra mọi diễn giải hoặc chi tiết triển khai đều đã được giảng viên duyệt riêng. K01–K13 trong PLAN còn mở: ghi lựa chọn có lý do khi đến giai đoạn liên quan, không tự gắn nhãn đã duyệt hoặc đã khóa.
- Giữ RQ, dataset, ba mô hình và phương pháp đã duyệt. Thay đổi phạm vi cần trao đổi theo PLAN; lựa chọn triển khai trong phạm vi được giao có thể thực hiện và ghi lại, không cần hỏi lại từng thao tác.
- Không dùng Testing để retune, chọn cấu hình, ngưỡng hoặc calibration. Fit preprocessing bằng Training; fit calibrator trên partition được protocol dành cho calibration, tách vai trò tuning/selection và test để tránh leakage.
- Đánh giá dự báo tối thiểu 5 seeds; stability tối thiểu 5, khuyến khích 10 theo đề cương. Stability phải thay mẫu Training có kiểm soát, giữ reference panel cố định và thống nhất đơn vị feature, output space/background SHAP theo protocol. Không tự chốt split, seeds cụ thể, explainer hoặc cách tính CI khi chưa đủ căn cứ.
- Ghi thay đổi protocol, thời điểm, lý do và phần cần chạy lại. Không sửa thiết kế sau khi nhìn điểm test để có kết quả thuận lợi.

## Thực hiện đúng đầu việc được giao

- Hoàn tất các bước chuẩn bị, tải/audit dữ liệu, thiết kế, schema, pipeline hoặc pilot khi đã nằm trong yêu cầu được ủy quyền; không hỏi lại chỉ vì bước đó chưa từng có trong repo.
- Không tự mở rộng sang training, full batch, tải weights, tài nguyên cloud, publish hoặc merge PR khi chưa được giao. Khi task có pilot hoặc training, thực hiện đúng giới hạn tài nguyên và phạm vi đã được giao.
- Với chạy thực nghiệm, ghi nguồn/checksum dữ liệu, schema/mapping, split, seeds, config, commit, run ID, phiên bản môi trường, artifact và kiểm đầu ra phù hợp. Phân biệt dữ liệu giả lập, pilot và thực nghiệm chính; không biến kế hoạch thành bằng chứng kết quả.
- Cập nhật PROGRESS khi có milestone thật, gồm việc đã làm, kết quả kiểm, giới hạn/blocker và bước tiếp theo. Không đánh dấu toàn bộ Task xong chỉ vì một job hoàn tất.

## Git và kiểm tra

- Theo CONTRIBUTING: một đầu việc có đầu ra/nghiệm thu, người phụ trách và người nhận tiếp; làm nhánh từ `main` mới nhất, mở PR, không push trực tiếp `main`.
- Commit và tiêu đề PR dùng `<type>(<scope>): summary` với scope DSAI. Cần reviewer khác người viết trước khi người có quyền squash merge; không tự approve hoặc tự merge khi chưa được giao. Đây là quy ước nhóm, không khẳng định protection/approval tự động đã bật.
- Không thêm ghi công AI vào commit, PR, tài liệu hoặc code; không dùng footer `Co-Authored-By` cho AI hoặc dòng “Generated with Claude Code”.
- Hiện chưa có lệnh lint/test hay CI chuẩn. Kiểm tài liệu bằng đọc bản render, liên kết, YAML khi liên quan và `git diff --check`; không bịa `make lint`, `make test`, CI xanh hoặc số test đã pass. Với code ML mới, kiểm logic quan trọng và ca biên bằng test phù hợp. Ghi lệnh thực chạy, kết quả và phần chưa kiểm; docs-only không cần test ML.
- Không tự cấu hình GitHub Actions, settings/rulesets, quyền truy cập hoặc hạ tầng ngoài đầu việc được giao. Nếu sau này có CI, các check thực sự được cấu hình phải pass theo CONTRIBUTING.

## File và bảo mật

- `02_Mo_ta.pdf` là nguồn gốc local, đã ignore: không stage/commit và không thay thế nguồn bằng diễn giải mới. `DSAI-concepts.html` là tài liệu học có số giả lập, không phải kết quả RQ.
- Không commit dataset lớn, weights hoặc artifact lớn; lưu nguồn/checksum và mapping tới vị trí lưu phù hợp. CSV hoặc kết quả nhỏ có thể đưa vào Git khi phù hợp với đầu việc và được review.
- Không đọc/in/chèn secrets vào báo cáo; không commit token, mật khẩu hoặc `.env`. File ví dụ chỉ dùng giá trị giả. Chỉ stage file thuộc phạm vi và kiểm index trước commit.
