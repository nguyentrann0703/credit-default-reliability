# Beyond Discrimination (DSAI)

Nghiên cứu dự kiến đánh giá đồng thời khả năng phân biệt, chất lượng xác suất và độ ổn định của giải thích SHAP trong dự báo vỡ nợ tín dụng. Phạm vi là một bộ dữ liệu UCI Default of Credit Card Clients và ba mô hình: Logistic Regression, Shallow Decision Tree, XGBoost.

**Trạng thái ngày 14/12/2026:** pipeline v0.6 đã kiểm dev1101/1102 đầy đủ:12 base fits độc lập,24 calibrators,6 SHAP uniform,0 CV mới; 77 tests và23.071 kiểm độc lập đạt, đã qua Neon medium review và merge PR #12. Chủ sở hữu đã nghiệm thu Item116. [Bằng chứng v0.6](results/evidence/pipeline-v06-20261214/report.md), [hướng dẫn](docs/pipeline_guide.md) và [nhật ký](PROGRESS.md) ghi source/phạm vi thực chạy. CV570/dev v0.4 và diagnostic30 giữ nguyên lịch sử; B128/E512/10 permutations đã duyệt. Item123 đã diễn tập dev và merge PR #14 sau rà soát của Neon medium. Chủ sở hữu đã [khóa phương pháp v0.6 nội bộ](docs/PROTOCOL_LOCK.md) và phân công Phúc Lâm (A), Đăng Khôi (B). Main 2101–2110 và test cuối vẫn chờ ủy quyền. HTML dùng số giả lập; hai dev seeds không là kết quả RQ.

**Quyết định thiết kế v0.6 ngày 14/12 (owner Item120):** one-hot chung sáu PAY; uniform (w=1) primary cho LR/tree/XGB đủ RQ1–RQ3; balanced bổ sung RQ1/RQ2, params tune riêng từng model/onehot/weight từ saved CV, cố định10seed theo thiết kế chưa chạy chính. Không SHAP phụ. Quyết định sau CV/dev trước test, không claim preregistered hoặc giảng viên duyệt chi tiết riêng. [Bảng PAY TRAIN-CV](docs/pay_encoding_cv.md) giữ nguyên bytes/provenance. Config/schema/selector/dev v0.6 riêng đã triển khai theo Item121; config/schema/evidence v0.4 giữ nguyên.

Ba câu hỏi nghiên cứu (bản dịch tiếng Việt; [nguyên văn tiếng Anh](./PROPOSAL.md#rq-original-english) để đối chiếu, không phải cách đặt câu hỏi mới được phê duyệt):

1. **RQ1:** Logistic Regression, Shallow Decision Tree và XGBoost có khả năng phân biệt trong dự báo như thế nào khi so sánh với nhau?
2. **RQ2:** Các mô hình có khả năng phân biệt trong dự báo tốt hơn có đồng thời đưa ra xác suất được hiệu chuẩn tốt hơn không, và các kỹ thuật hiệu chuẩn sau huấn luyện ảnh hưởng như thế nào đến độ tin cậy của xác suất?
3. **RQ3:** Giải thích đặc trưng toàn cục bằng SHAP ổn định đến mức nào qua các mẫu huấn luyện lặp lại, và độ ổn định giải thích khác nhau như thế nào giữa các mô hình được đánh giá?

| Tài liệu | Vai trò |
|---|---|
| [PROPOSAL.md](./PROPOSAL.md) | Đề cương tiếng Việt độc lập, nguyên văn ba RQ, phạm vi và sản phẩm dự kiến |
| [PLAN.md](./PLAN.md) | 12 đầu việc triển khai và yêu cầu cần giữ; trạng thái K xem thiết kế hiện hành |
| [PROGRESS.md](./PROGRESS.md) | Nhật ký thực tế, bằng chứng tiến độ và bước tiếp theo |
| [CONTRIBUTING.md](./CONTRIBUTING.md) | Cách chia Task, làm nhánh, kiểm tra và rà soát PR trong nhóm |
| [AGENTS.md](./AGENTS.md) / [CLAUDE.md](./CLAUDE.md) | Hướng dẫn agent theo phạm vi và trạng thái thực tế của dự án |
| [EXPERIMENTAL_DESIGN.md](./EXPERIMENTAL_DESIGN.md) | Thiết kế v0.6, onehot/uniform chính, balanced bổ sung, phương pháp đã khóa nội bộ; chạy thật chờ ủy quyền |
| [Audit dữ liệu](./docs/data_audit_report.md) | Thống kê đo từ bytes gốc; từ điển dữ liệu và đầu vào Table 3/4 |
| [Hướng dẫn pipeline](./docs/pipeline_guide.md) | Môi trường thực chạy, kiểm thử, lệnh pilot và sản phẩm lưu |
| [Bàn giao](./docs/handoff.md) | Phúc Lâm huấn luyện và hiệu chuẩn, Đăng Khôi làm SHAP và độ ổn định |
| [Bằng chứng pilot CPU](./results/evidence/pilot-20261213-03/report.md) | Chẩn đoán tổng hợp về tính khả thi, không phải kết quả thực nghiệm chính |
| [DSAI-concepts.html](./DSAI-concepts.html) | Trang học khái niệm có số liệu giả lập; mở tệp bằng trình duyệt |
| [.gitignore](./.gitignore) | Giữ PDF gốc và các tệp môi trường cục bộ ngoài phiên bản Git |

Đọc PROPOSAL để hiểu nghiên cứu, PLAN để triển khai, PROGRESS để biết việc đã làm. HTML dùng hỗ trợ học; không lấy số minh họa làm bằng chứng cho RQ.

Cấu trúc **hiện có**:

```text
credit-default-reliability/
  README.md
  PROPOSAL.md
  PLAN.md
  PROGRESS.md
  EXPERIMENTAL_DESIGN.md # v0.6, onehot/uniform chính, balanced phụ; phương pháp đã khóa nội bộ
  configs/              # đặc tả main chưa thực thi và pilot thực thi được
  data/manifest.json    # XLS gốc được ignore, chỉ cục bộ
  docs/                 # audit, từ điển dữ liệu, hướng dẫn schema, bàn giao
  schemas/              # hợp đồng sản phẩm lưu
  examples/             # chỉ ví dụ giả lập (SYNTHETIC)
  src/credit_reliability/
  tests/
  results/              # lần chạy có dữ liệu khách hàng được ignore; bằng chứng tổng hợp có thể commit
  pyproject.toml
  requirements.lock
  .gitignore
  DSAI-concepts.html
  02_Mo_ta.pdf           # chỉ cục bộ, được ignore
```

PDF là nguồn gốc dàn ý được chủ sở hữu xác nhận đã duyệt; Markdown chuyển nội dung để đọc độc lập và không ngụ ý mọi diễn giải đã được giảng viên duyệt riêng. Không cần có PDF trên GitHub để hiểu bộ tài liệu.

Các thư mục ở trên đã có đầu ra chuẩn bị; notebook và bản thảo `report/` vẫn là công việc tương lai. Dữ liệu gốc và môi trường `.venv` chỉ có cục bộ, không nằm trong Git.

Lượt chạy chính và chấm test cần quyết định thực thi riêng của chủ sở hữu theo [hướng dẫn bàn giao](docs/main_run_guide.md). Phê duyệt kỹ thuật của owner khác với phê duyệt phạm vi đề cương của giảng viên. Task 2 (15–25 bài và Table 2), lô đánh giá ≥5 seeds, test cuối và kết luận RQ chưa hoàn tất. CV train-only đã chạy; điểm CV dùng lựa chọn, không thay cho hiệu năng test.

Kho mã GitHub: [nguyentrann0703/credit-default-reliability](https://github.com/nguyentrann0703/credit-default-reliability), chế độ hiển thị **riêng tư**. Dữ liệu/mô hình/venv và PDF gốc chỉ giữ cục bộ. Chưa thêm giấy phép phần mềm hoặc triển khai GitHub Pages.
