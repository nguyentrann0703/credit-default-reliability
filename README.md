# Beyond Discrimination (DSAI)

Nghiên cứu dự kiến đánh giá đồng thời khả năng phân biệt, chất lượng xác suất và độ ổn định của giải thích SHAP trong dự báo vỡ nợ tín dụng. Phạm vi là một dataset UCI Default of Credit Card Clients và ba mô hình: Logistic Regression, Shallow Decision Tree, XGBoost.

**Trạng thái ngày 13/12/2026:** đang chuẩn bị tài liệu và quy trình. Thư mục hiện chưa có dữ liệu, mã huấn luyện hoặc kết quả ML; chưa có lệnh chạy model để hướng dẫn. Trang HTML học khái niệm dùng số liệu giả lập, không phải kết quả nghiên cứu.

Ba câu hỏi nghiên cứu:

1. **RQ1:** How do Logistic Regression, Shallow Decision Tree, and XGBoost compare in terms of predictive discrimination?
2. **RQ2:** Do models with stronger predictive discrimination also provide better-calibrated probabilities, and how do post-hoc calibration techniques affect probability reliability?
3. **RQ3:** How stable are SHAP-based global feature explanations across repeated training samples, and how does explanation stability differ among the evaluated models?

| Tài liệu | Vai trò |
|---|---|
| [PROPOSAL.md](./PROPOSAL.md) | Đề cương tiếng Việt độc lập, nguyên văn ba RQ, phạm vi và sản phẩm dự kiến |
| [PLAN.md](./PLAN.md) | 12 task triển khai, yêu cầu cần giữ và K01–K13 còn mở |
| [PROGRESS.md](./PROGRESS.md) | Nhật ký thực tế, bằng chứng tiến độ và bước tiếp theo |
| [CONTRIBUTING.md](./CONTRIBUTING.md) | Cách chia Task, làm nhánh, kiểm tra và review PR trong nhóm |
| [AGENTS.md](./AGENTS.md) / [CLAUDE.md](./CLAUDE.md) | Hướng dẫn agent theo phạm vi và trạng thái thực tế của dự án |
| [DSAI-concepts.html](./DSAI-concepts.html) | Trang học khái niệm có số liệu giả lập; mở file bằng trình duyệt |
| [.gitignore](./.gitignore) | Giữ PDF gốc và các file môi trường local ngoài phiên bản Git |

Đọc PROPOSAL để hiểu nghiên cứu, PLAN để triển khai, PROGRESS để biết việc đã làm. HTML dùng hỗ trợ học; không lấy số minh họa làm bằng chứng cho RQ.

Cấu trúc **hiện có**:

```text
credit-default-reliability/
  README.md
  PROPOSAL.md
  PLAN.md
  PROGRESS.md
  .gitignore
  DSAI-concepts.html
  02_Mo_ta.pdf           # chỉ local, được ignore
```

PDF là nguồn gốc dàn ý được chủ sở hữu xác nhận đã duyệt; Markdown chuyển nội dung để đọc độc lập và không ngụ ý mọi diễn giải đã được giảng viên duyệt riêng. Không cần có PDF trên GitHub để hiểu bộ tài liệu.

Các thư mục `docs/`, `configs/`, `data/`, `src/`, `notebooks/`, `tests/`, `results/`, `report/` trong PLAN là **đề xuất tương lai**, chưa tồn tại trong dự án.

Bước tiếp theo là Task 1 (hồ sơ yêu cầu và protocol còn mở) và Task 3 (tải dữ liệu gốc, Data Dictionary, audit schema/nhãn/missing/mã giá trị/leakage). Task 2 xây Related Work khoảng 15–25 bài; danh mục nguồn ban đầu chưa tương đương tổng quan đã hoàn tất. Chưa chọn thay nhóm nghiên cứu các chi tiết kỹ thuật còn mở.

Repo GitHub đã tạo theo yêu cầu chủ sở hữu: [nguyentrann0703/credit-default-reliability](https://github.com/nguyentrann0703/credit-default-reliability), visibility **private**, nhánh `main`. Thư mục local là `credit-default-reliability` (trước đây tên `DSAI`); `origin` đã nối tới repo này. Bộ phiên bản gồm năm file Markdown/.gitignore và `DSAI-concepts.html`; PDF gốc chỉ giữ local. Chưa thêm license hoặc triển khai GitHub Pages.
