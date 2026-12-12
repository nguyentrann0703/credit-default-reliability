# Beyond Discrimination (DSAI)

Nghiên cứu dự kiến đánh giá đồng thời khả năng phân biệt, chất lượng xác suất và độ ổn định của giải thích SHAP trong dự báo vỡ nợ tín dụng. Phạm vi là một dataset UCI Default of Credit Card Clients và ba mô hình: Logistic Regression, Shallow Decision Tree, XGBoost.

**Trạng thái ngày 13/12/2026:** đã chuẩn bị audit dữ liệu gốc, candidate protocol K01–K13, schema/config, bàn giao và pipeline CPU có pilot nhỏ. Protocol vẫn **proposed**, chưa khóa; chưa chạy thực nghiệm chính hoặc score final test. Trang HTML học khái niệm dùng số liệu giả lập, không phải kết quả nghiên cứu.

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
| [EXPERIMENTAL_DESIGN.md](./EXPERIMENTAL_DESIGN.md) | Thiết kế candidate K01–K13 để owner review trước giai đoạn 6 |
| [Audit dữ liệu](./docs/data_audit_report.md) | Thống kê đo từ bytes gốc; dictionary và input Table 3/4 |
| [Hướng dẫn pipeline](./docs/pipeline_guide.md) | Môi trường thực chạy, tests, lệnh pilot và artifacts |
| [Bàn giao](./docs/handoff.md) | Vai trò đề xuất cho coordinator và hai thành viên; chưa gửi phân công |
| [Bằng chứng pilot CPU](./results/evidence/pilot-20261213-03/report.md) | Aggregate feasibility diagnostics, không phải kết quả thực nghiệm chính |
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
  EXPERIMENTAL_DESIGN.md # proposed, chưa khóa
  configs/              # candidate main và executable pilot
  data/manifest.json    # raw XLS ignored, chỉ local
  docs/                 # audit, dictionary, schema guide, handoff
  schemas/              # hợp đồng artifacts
  examples/             # chỉ ví dụ SYNTHETIC
  src/credit_reliability/
  tests/
  results/              # runs khách hàng ignored; evidence aggregate có thể commit
  pyproject.toml
  requirements.lock
  .gitignore
  DSAI-concepts.html
  02_Mo_ta.pdf           # chỉ local, được ignore
```

PDF là nguồn gốc dàn ý được chủ sở hữu xác nhận đã duyệt; Markdown chuyển nội dung để đọc độc lập và không ngụ ý mọi diễn giải đã được giảng viên duyệt riêng. Không cần có PDF trên GitHub để hiểu bộ tài liệu.

Các thư mục ở trên đã có đầu ra chuẩn bị; notebook và bản thảo `report/` vẫn là công việc tương lai. Dữ liệu raw và môi trường `.venv` chỉ có local, không nằm trong Git.

Bước tiếp theo là review candidate protocol và pipeline trước khi owner quyết định giai đoạn 6. Task 2 xây Related Work khoảng 15–25 bài vẫn chưa hoàn tất; source notes hiện chỉ là đọc phương pháp có giới hạn. Main tuning/CV, batch ≥5 seeds, final test và kết luận RQ chưa chạy.

Repo GitHub: [nguyentrann0703/credit-default-reliability](https://github.com/nguyentrann0703/credit-default-reliability), visibility **private**. Dữ liệu/model/venv và PDF gốc chỉ giữ local. Chưa thêm software license hoặc triển khai GitHub Pages.
