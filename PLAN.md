# DSAI — Kế hoạch triển khai bám sát mô tả đã duyệt

> Dành cho người triển khai: đọc [PROPOSAL.md](./PROPOSAL.md) và kế hoạch này trước khi thực hiện từng đầu việc. Các ô checkbox dưới đây là việc cần làm, chưa phải việc đã hoàn thành.

**Goal:** Thực hiện nghiên cứu và hoàn thiện báo cáo đúng dàn ý được chuyển sang [PROPOSAL.md](./PROPOSAL.md), từ chuẩn bị dữ liệu đến trả lời RQ1–RQ3 và thảo luận tích hợp.

**Architecture:** Dùng một quy trình thực nghiệm có lưu phân hoạch, cấu hình và kết quả theo từng lần chạy. Ba mô hình được so sánh trên cùng phân hoạch của mỗi lần chạy; các kết quả dự báo, calibration và SHAP/stability được nối bằng mã lần chạy để tổng hợp vào đúng bảng/hình của dàn ý.

**Tech Stack:** Python, scikit-learn, XGBoost và SHAP theo mục 3.8 của PDF. Phiên bản, thư viện đọc dữ liệu/vẽ hình, cấu trúc module và lệnh chạy cụ thể được ghi nhận khi thiết lập môi trường; PDF không ấn định các phiên bản hoặc framework bổ sung.

**Spec:** [PROPOSAL.md](./PROPOSAL.md), bản Markdown độc lập chuyển nội dung từ dàn ý PDF 12 trang. Chủ sở hữu xác nhận dàn ý PDF đã được chủ sở hữu và giảng viên chốt; xác nhận này không có nghĩa giảng viên đã duyệt riêng mọi diễn giải trong Markdown. PDF gốc `02_Mo_ta.pdf` chỉ giữ local làm nguồn đối chiếu, không cần có trên GitHub để đọc bộ tài liệu. Các tham chiếu mục/trang PDF dưới đây ghi nguồn gốc yêu cầu; số mục tương ứng được giữ trong PROPOSAL.

**Ngày lập:** 12/12/2026. **Cập nhật tài liệu:** 13/12/2026. **Trạng thái:** đã chuẩn bị bộ tài liệu; chưa có mã hoặc artifacts thực nghiệm trong thư mục. Xem [PROGRESS.md](./PROGRESS.md) để theo dõi bằng chứng tiến độ.

## 1. Cách hiểu và sử dụng bản plan mới

Bản này thay thế bản `DSAI-research-plan-vi.md` trước đó **về hướng dẫn triển khai**. Các nguồn nghiên cứu đã thu thập trước có thể dùng để đọc thêm, nhưng lựa chọn phương pháp trong bản cũ không tự động trở thành yêu cầu.

Ba nhãn được dùng xuyên suốt:

- **[ĐÃ DUYỆT]:** nội dung có trong PDF; giữ nguyên yêu cầu và phạm vi.
- **[TỔ CHỨC THỰC HIỆN]:** chia nhỏ công việc, đặt tên file, lưu kết quả, kiểm tra logic để thực hiện yêu cầu; đây là cách tổ chức do plan đề xuất.
- **[CHI TIẾT CÒN MỞ]:** PDF yêu cầu nhóm xác định hoặc chưa ghi giá trị cụ thể. Đầu việc của nhóm là ghi thành quyết định kỹ thuật trước giai đoạn liên quan; không coi giá trị của bản plan cũ là đã được duyệt.

Các chi tiết còn mở không đồng nghĩa phải làm lại đề cương hoặc xin duyệt từng dòng code. Nhóm tự quyết các lựa chọn triển khai trong phạm vi đã duyệt và ghi lý do. Nếu lựa chọn làm thay đổi dataset, mô hình, RQ, chỉ số chính, phương pháp calibration hoặc sản phẩm được yêu cầu, cần trao đổi với giảng viên trước khi áp dụng.

## 2. Global Constraints — những gì giữ nguyên

### 2.1 Đề tài và câu hỏi nghiên cứu

**[ĐÃ DUYỆT] Tên đề tài:**

*Beyond Discrimination: An Empirical Evaluation of Predictive Performance, Probability Calibration, and Explanation Stability in Credit Default Prediction.*

Giữ nguyên ba câu hỏi tại mục 1.3, trang 2–3:

1. **RQ1:** How do Logistic Regression, Shallow Decision Tree, and XGBoost compare in terms of predictive discrimination?
2. **RQ2:** Do models with stronger predictive discrimination also provide better-calibrated probabilities, and how do post-hoc calibration techniques affect probability reliability?
3. **RQ3:** How stable are SHAP-based global feature explanations across repeated training samples, and how does explanation stability differ among the evaluated models?

### 2.2 Phạm vi và phương pháp bắt buộc

| Thành phần | Yêu cầu theo PDF | Vị trí |
|---|---|---|
| Dataset | Default of Credit Card Clients từ UCI; đối chiếu 30.000 quan sát, 23 biến dự báo | §3.2, trang 5; Appendix, trang 11–12 |
| Target | `default payment next month`; 1=default, 0=non-default | Appendix, trang 12 |
| Mô hình | Logistic Regression, Shallow Decision Tree, XGBoost | §3.3, trang 5–6 |
| Discrimination | ROC-AUC, Average Precision; ROC và Precision-Recall curves | §3.4, trang 6 |
| Lặp đánh giá dự báo | Tối thiểu 5 random seeds; mean, SD và CI phù hợp | §3.4, trang 6 |
| Calibration | Brier Score, ECE, reliability diagrams; trước/sau Platt Scaling và Isotonic Regression | §3.5, trang 6–7 |
| Test | Không dùng Testing để huấn luyện hoặc lựa chọn phương pháp calibration | §3.5, trang 7 |
| SHAP | Phương pháp phù hợp từng model; thống nhất output space/background; mean absolute SHAP; Top-10 và plots | §3.6, trang 7 |
| Stability | Thay mẫu Training có kiểm soát; huấn luyện lại; cố định reference panel; Spearman, Top-5/Top-10 Jaccard | §3.7, trang 7–8 |
| Lặp stability | Tối thiểu 5 seeds, khuyến khích 10 seeds | §3.7, trang 7 |
| Biến mã hóa | Điều chỉnh k theo feature thực tế và tổng hợp biến mã hóa nhất quán | §3.7, trang 8 |
| Related Work | Khoảng 15–25 bài phù hợp, ưu tiên 2021–2026 và bài nền tảng | §2.5, trang 4 |
| So sánh tích hợp | Một dataset; Integrated Comparative Discussion | §4.5, trang 9 |
| Tái lập | Môi trường, phiên bản, split, tuning, seeds, calibration, SHAP, metric, mã và config | §3.8, trang 8 |

**Lưu ý đúng mức ràng buộc:** tỷ lệ **60% Training, 20% Validation/Calibration, 20% Testing là định hướng ban đầu** trong §3.2. PDF cho phép bố trí phù hợp hoặc sử dụng CV để tránh dùng chung dữ liệu cho các quyết định không độc lập. Bản plan này giữ nguyên tính chất định hướng đó, không biến thành tỷ lệ bắt buộc bất kể thiết kế cụ thể.

### 2.3 Những điều bản plan này không mặc định

- Không thay yêu cầu lặp đánh giá dự báo bằng một lần fit tham chiếu duy nhất.
- Không tự ấn định 20 bootstrap hoặc đổi mức tối thiểu/khuyến khích về seeds của PDF.
- Không bắt buộc bật hoặc tắt early stopping.
- Không bắt buộc dùng một loại explainer duy nhất cho cả ba model.
- Không tự chốt probability hay log-odds là output SHAP; yêu cầu là phải thống nhất và giải thích được lựa chọn.
- Không tự chốt SHAP trước hay sau calibration; nhóm cần ghi đối tượng giải thích để thực hiện §3.6 nhất quán.
- Không thêm dataset/mô hình hoặc chuyển fairness, drift, cost thành thực nghiệm chính; các phần này vẫn thuộc giới hạn/hướng phát triển như §5.3–5.4.
- Không thay đổi nội dung đóng góp đã duyệt; khi viết bài, diễn đạt mức đóng góp dựa trên bằng chứng và tài liệu thực sự đối chiếu.

## 3. Bản đồ dàn ý → công việc → sản phẩm

| Mục PDF | Công việc triển khai | Sản phẩm/điều kiện hoàn thành |
|---|---|---|
| Abstract, trang 1 | Hoàn thiện sau khi có kết quả; giữ chủ đề và ba trục đánh giá | Abstract khớp phương pháp/số liệu thực sự thực hiện |
| 1.1 Background and Motivation | Viết bối cảnh default prediction, discrimination, calibration và nhu cầu explanation stability | Phần mở đầu có nguồn dẫn và dẫn tới ba RQ |
| 1.2 Research Problem and Gap | Tổng hợp bằng chứng liên quan, làm rõ nhu cầu đánh giá đồng thời | Nhận định gắn với tài liệu đã đọc |
| 1.3 Objectives and RQs | Giữ nguyên ba câu hỏi | Mỗi RQ có kết quả và phần trả lời tương ứng |
| 1.4 Contributions | Mô tả đúng ba đóng góp dự kiến trong PDF | Phần đóng góp nhất quán với phần thực nghiệm |
| 1.5 Organization | Mô tả đúng bố cục 2–5 đã duyệt | Không thêm một cấu trúc bài mới |
| 2.1 ML for Credit Default | Đọc và tổng hợp LR, cây quyết định và XGBoost | Cơ sở lựa chọn ba model |
| 2.2 Performance and Calibration | Tổng hợp ROC-AUC/AP, Brier/ECE, diagrams, Platt/Isotonic | Cơ sở đánh giá xác suất và discrimination |
| 2.3 XAI in Credit Scoring | Giới thiệu SHAP, local/global, mean absolute SHAP và hạn chế | Cơ sở diễn giải global importance |
| 2.4 Global Explanation Stability | Phân biệt prediction/explanation stability; trình bày Spearman/Jaccard | Cơ sở đo stability khi train thay đổi |
| 2.5 Gap and Comparative Analysis | Tổng hợp khoảng 15–25 bài, lập bảng đối chiếu | **Table 2** |
| 3.1 Overall Framework | Thể hiện toàn bộ luồng và ba nhánh RQ | **Figure 1** |
| 3.2 Dataset and Preprocessing | Tải, audit, dictionary, loại ID, kiểm leakage, preprocessing và stratified split | **Table 3**, **Table 4**, **Data Audit Report** |
| 3.3 Models | Triển khai/tune/fit/lưu cấu hình ba model | Mô hình và config theo lần chạy |
| 3.4 Predictive Evaluation | Tối thiểu 5 seeds; AUC/AP, mean/SD, CI và curves | **Table 5**, **Figure 2** |
| 3.5 Calibration | Đánh giá trước/sau cả Platt và Isotonic; giữ test ngoài fit/selection | **Table 6**, **Figure 3** |
| 3.6 SHAP Analysis | Tính SHAP, mean absolute SHAP, Top-10, summary và importance plots | **Table 7**, **Figure 4**, importance plots |
| 3.7 Stability | Tối thiểu 5 seeds, khuyến khích 10; giữ reference cố định; Spearman/Jaccard | **Table 8**, **Figure 5** |
| 3.8 Experimental Protocol | Ghi tất cả quyết định thực nghiệm và thông tin môi trường | Protocol, config và run manifests |
| 4.1 Setup | Báo dữ liệu sau preprocess, class balance, cấu hình và số lần chạy | Experimental Setup từ artifacts |
| 4.2 RQ1 | So sánh AUC/AP và biến thiên | Câu trả lời RQ1 có số liệu |
| 4.3 RQ2 | So sánh calibration trước/sau và với discrimination | Câu trả lời RQ2 có bảng/diagram |
| 4.4 RQ3 | So sánh stability, Top-10 và feature biến thiên lớn | Câu trả lời RQ3 có số liệu |
| 4.5 Integrated Discussion | Đối chiếu thứ hạng các model theo cả ba chiều | Thảo luận tích hợp trên một dataset |
| 4.6 Implications | So sánh với literature, ý nghĩa và giới hạn ứng dụng | Thảo luận có dẫn chứng |
| 5.1–5.4 | Kết luận từng RQ, đóng góp, giới hạn và future work | Conclusion đúng bố cục đã duyệt |
| References | Xác minh metadata và liên kết citation trong bài | Bibliography hoàn chỉnh |
| Appendix 1 | Đối chiếu nguồn, schema, class và nhóm feature | Giữ **Table 1** của phụ lục theo PDF |

Số thứ tự Table/Figure được giữ theo mô tả gốc. Table 1 ở phụ lục và Table 3 trong phương pháp có thể cùng mô tả dataset nhưng có vai trò theo bố cục; không tự gộp hoặc đánh lại số trong bản plan.

## 4. Các chi tiết kỹ thuật cần ghi rõ trước giai đoạn tương ứng

**[CHI TIẾT CÒN MỞ]** Bảng này là danh sách quyết định phải hoàn tất khi triển khai §3.8, không phải danh sách thay đổi đề cương. Không phải trả lời hết trước khi tải và audit dữ liệu.

| Mã | Cần xác định | Mốc cần hoàn tất | Điều kiện lựa chọn bám PDF |
|---|---|---|---|
| K01 | Split cụ thể; phần dùng tuning và phần fit calibration | Trước tuning chính | Stratified; tham chiếu định hướng 60/20/20; tách các vai trò lựa chọn và test |
| K02 | Số seeds và danh sách seed; seed nào đổi split/train/model | Trước batch đánh giá | §3.4 ≥5; §3.7 ≥5, khuyến khích 10; cùng partition giữa model trong mỗi run |
| K03 | Chuẩn hóa/encoding, xử lý missing/duplicate/outlier/mã lạ | Sau audit, trước fit | Dựa trên dữ liệu và ý nghĩa biến; loại ID; tránh leakage |
| K04 | Search space, ngân sách tuning, metric chọn cấu hình | Trước tuning | LR regularization; tree depth/leaf; XGB depth/rate/trees đúng §3.3 |
| K05 | Có dùng early stopping hay không và dữ liệu giám sát nếu dùng | Trước fit XGB | Không lấy test làm dữ liệu chọn số cây; không làm lẫn vai trò calibration |
| K06 | Quy trình Platt/Isotonic, score đầu vào và phần dữ liệu fit | Trước calibration | Có cả hai phương pháp; không fit/chọn bằng test |
| K07 | Cách tính ECE: binning, số bin, boundaries, empty bins | Trước tổng hợp calibration | Dùng cùng quy ước cho các điều kiện so sánh; ghi rõ trong Methods |
| K08 | Mô hình/pipeline được giải thích, lớp đích và output space SHAP | Trước SHAP chính | Thống nhất scale, background và ý nghĩa giải thích giữa model |
| K09 | Explainer phù hợp từng model và thông số tính | Trước SHAP chính | Đáp ứng K08; kiểm output/độ chính xác kỹ thuật trong môi trường thực tế |
| K10 | Background data và fixed reference panel, kích thước/row IDs | Trước stability | Lưu và giữ nhất quán; reference cố định qua các run stability |
| K11 | Cách thay mẫu Training: split lại, bootstrap hoặc subsample | Trước stability | Phải làm mẫu train thực sự thay đổi có kiểm soát; chỉ đổi seed model là chưa đủ mô tả §3.7 |
| K12 | Đơn vị feature sau encoding, cách gom và xử lý ties/Top-k | Trước ranking stability | Cùng quy tắc; Top-5/10 hoặc điều chỉnh có lý do như §3.7 |
| K13 | Đơn vị bất định, cách tính CI, cách tổng hợp các lần chạy | Trước phân tích chính | Có mean/SD và CI phù hợp cho §3.4; không coi các cặp stability dùng chung run là độc lập |

**[TỔ CHỨC THỰC HIỆN]** Lưu quyết định tại `docs/experimental_protocol.md` với các cột: mã K, giá trị/cách làm được chọn, lý do, liên hệ mục PDF, người ghi nhận và ngày. Sau khi khóa để chạy chính, thay đổi phải có nhật ký và chỉ rõ cần chạy lại phần nào. Không dùng điểm test để chọn phương án có kết quả thuận lợi.

Không bắt buộc một cách xử lý duy nhất cho những gì PDF để mở. Bản plan vẫn quy định rõ **việc phải quyết định, thời điểm, ràng buộc và đầu ra**, thay vì điền thêm phương pháp chưa được thống nhất.

## 5. Cấu trúc file đề xuất

**[TỔ CHỨC THỰC HIỆN]** Chỉ là cách tổ chức để quản lý các đầu việc; không phải cấu trúc do giảng viên quy định. Hiện có README, PROPOSAL, PLAN, PROGRESS, .gitignore, HTML khái niệm và PDF local. Các thư mục và artifacts thực nghiệm trong cây dưới đây là đề xuất tương lai, chưa được tạo.

```text
credit-default-reliability/
  02_Mo_ta.pdf                 # local, được ignore
  .gitignore
  PROPOSAL.md
  PROGRESS.md
  DSAI-concepts.html           # số liệu giả lập
  PLAN.md
  README.md
  docs/
    experimental_protocol.md
    data_dictionary.csv
    data_audit_report.md
    related_work_matrix.csv
    outline_to_artifacts.csv
  configs/
    experiment.json
  data/
    raw/
    processed/
    manifest.json
  src/
    data.py
    preprocessing.py
    models.py
    calibration.py
    explainability.py
    evaluation.py
    stability.py
    reporting.py
  notebooks/
    01_data_audit.ipynb
    02_results_analysis.ipynb
  tests/
  results/
    runs/
    tables/
    figures/
  report/
```

Tách phần logic tái sử dụng khỏi notebook trình bày là đề xuất quản lý công việc, không bắt buộc framework/package mới. File môi trường ghi phiên bản thực sự chạy; không chép phiên bản từ nguồn online khi chưa kiểm tra cục bộ.

Hợp đồng dữ liệu tối thiểu giữa các bước:

- **Dataset:** X chứa predictors, y chứa nhãn, row ID giữ riêng; cùng thứ tự hàng và không lẫn target/ID vào X.
- **Split manifest:** run ID, seed, row ID, vai trò dữ liệu (train/tuning/calibration/test/reference/background khi liên quan).
- **Fit manifest:** model, run ID, preprocess config, hyperparameters, dữ liệu fit/chọn cấu hình và trạng thái/cảnh báo.
- **Prediction artifact:** run ID, model, calibration condition, row ID, partition, y_true, p_default; mỗi model cùng row IDs ở tập được so sánh.
- **SHAP artifact:** run ID, model, đối tượng/output được giải thích, background/reference IDs, feature mapping, phi và mean absolute SHAP.
- **Stability artifact:** model, hai run được so sánh, Spearman, Jaccard theo từng k, số feature, ties/NA và lý do.

Tên file có thể thay khi triển khai, nhưng quan hệ giữa run/model/khách hàng/feature phải được lưu để truy ra từng số trong báo cáo.

## 6. Kế hoạch thực hiện theo thứ tự

Các task sau là thứ tự công việc; khi viết báo cáo vẫn dùng nguyên bố cục mục 1–5 của PDF.

### Task 1 — Chuẩn bị hồ sơ thực nghiệm và bảng đối chiếu

**Bám PDF:** §1.3–1.5, §3.8. **Files đề xuất:** `docs/experimental_protocol.md`, `docs/outline_to_artifacts.csv`, `configs/experiment.json`.

**Đầu vào:** PROPOSAL chuyển nội dung dàn ý đã duyệt; PDF local dùng đối chiếu provenance nếu có. **Đầu ra:** checklist yêu cầu, hồ sơ quyết định K01–K13 và danh mục sản phẩm.

- [ ] Chép đúng RQ1–RQ3, ba model, dataset và chỉ số bắt buộc vào hồ sơ, kèm mục/trang PDF.
- [ ] Lập danh sách Table 1–8, Figure 1–5 và các sản phẩm không đánh số như Data Audit Report/SHAP Feature Importance Plot.
- [ ] Ghi rõ mức tối thiểu của số seeds; chưa điền 20 bootstrap hoặc các giá trị từ plan cũ như yêu cầu đã duyệt.
- [ ] Ghi các quyết định K còn mở và mốc cần chốt. Hoàn tất K01/K02/K04/K05 trước tuning chính, các K khác theo task liên quan.
- [ ] Mô tả môi trường, cách lưu kết quả và quy tắc không dùng test cho lựa chọn.

**Nghiệm thu:** không thiếu RQ/metric/sản phẩm; yêu cầu PDF và lựa chọn kỹ thuật được phân biệt. Task này không đòi phải quyết định xử lý mã dữ liệu trước khi audit.

### Task 2 — Xây dựng Related Work đúng các nhóm đã duyệt

**Bám PDF:** §1.1–1.2, §2.1–2.5. **Files:** `docs/related_work_matrix.csv`, bản nháp phần Introduction/Related Work.

**Đầu vào:** danh mục References trong PROPOSAL (chuyển từ PDF, chưa audit đủ metadata) và tài liệu tìm thêm phù hợp. **Đầu ra:** khoảng 15–25 bài đối chiếu và Table 2.

- [ ] Thu thập các bài theo năm nhóm: credit prediction/LR/tree/XGB; performance/calibration; SHAP/XAI; global stability; đánh giá tích hợp.
- [ ] Ưu tiên giai đoạn 2021–2026, bổ sung công trình nền tảng theo yêu cầu §2.5; không biến mốc ưu tiên thành cấm bài cũ.
- [ ] Với mỗi bài, ghi tác giả/năm/nguồn, dataset, models, metrics, calibration, explainability, stability và ghi chú giới hạn.
- [ ] Xác minh tên/DOI/metadata trước trích dẫn. Đánh dấu phần nào mới đọc abstract, phần nào đã đọc phương pháp/toàn văn.
- [ ] Viết cơ sở lựa chọn ba model và giải thích vì sao ba trục đánh giá trả lời ba RQ; giữ nguyên định hướng đã duyệt.
- [ ] Tạo **Table 2. Comparative Summary of Related Studies** và gắn nguồn cho các nhận định trong thân bài.

**Nghiệm thu:** có bảng khoảng 15–25 bài phù hợp, đủ cột PDF yêu cầu; các claim có nguồn. Việc đọc thêm không tự tạo yêu cầu đổi đề tài hoặc thêm thực nghiệm.

Task 2 có thể làm song song về tiến độ với chuẩn bị dữ liệu.

### Task 3 — Tải dữ liệu, đọc đúng schema và lập audit report

**Bám PDF:** §3.2; Appendix 1. **Files:** `data/raw/`, `data/manifest.json`, `docs/data_dictionary.csv`, `docs/data_audit_report.md`, notebook audit.

**Đầu vào:** bộ gốc UCI được chỉ định tại Appendix 1 của PROPOSAL, chuyển từ PDF. **Đầu ra:** dữ liệu đọc đúng, dictionary, audit, Table 3 và số liệu Appendix.

- [ ] Tải file gốc từ UCI theo đường dẫn trong Appendix; lưu URL, tên file, ngày tải và checksum để định vị phiên bản dữ liệu.
- [ ] Kiểm sheet/header và cách đọc file XLS thực tế; không dùng tên cột suy đoán hoặc coi một mirror là dữ liệu gốc mà không ghi nhận.
- [ ] Đối chiếu 30.000 quan sát và 23 predictors; tách ID/target; kiểm nhãn 1=default và 0=non-default.
- [ ] Lập Data Dictionary: tên, ý nghĩa, kiểu, miền/mã giá trị, nhóm feature và ghi chú chưa rõ nghĩa.
- [ ] Kiểm missing values, duplicate records/ID và outliers; kiểm mã EDUCATION, MARRIAGE và PAY. Ghi phát hiện trước khi chọn cách xử lý.
- [ ] Tính tỷ lệ hai lớp từ file thực tế, đối chiếu tỷ lệ khoảng 22,12% trong Appendix; giải thích chênh lệch nếu có.
- [ ] Soạn **Table 3. Dataset Characteristics**, **Data Audit Report** và số liệu phục vụ **Table 1** trong Appendix.

**Kiểm tra có ý nghĩa:** số dòng/cột, ID/nhãn hợp lệ, mapping cột không bị lệch header; không lẫn ID hoặc target vào predictors. Nếu hiện vật khác mô tả, báo rõ sai khác trước khi fit, không tự sửa mô tả để khớp.

**Nghiệm thu:** mọi số trong Table 3 truy ra audit; các mã lạ được thống kê, không bị xóa/đổi tùy ý.

### Task 4 — Chốt split/preprocessing và protocol cho các lần chạy

**Bám PDF:** §3.1–3.2, §3.8. **Files:** `preprocessing.py`, split manifest, `docs/experimental_protocol.md`, Table 4, Figure 1.

**Đầu vào:** audit và quyết định K01–K05. **Đầu ra:** pipeline nhất quán, phân hoạch từng run và framework.

- [ ] Chọn/ghi cách xử lý missing/duplicate/outlier/mã category dựa trên audit; ghi rõ quy tắc giữ, gộp hoặc loại và lý do. Loại ID khỏi đầu vào mô hình.
- [ ] Xác định chuẩn hóa cho LR khi cần và encoding phù hợp; lưu feature mapping để nối sang SHAP/stability.
- [ ] Bố trí train/tuning/calibration/test có phân tầng; lấy 60/20/20 làm định hướng ban đầu như PDF, ghi thiết kế cụ thể và vị trí CV nếu dùng.
- [ ] Khóa số run/seeds đáp ứng §3.4 và §3.7; lưu seed map và danh sách hàng. Các model trong một run dùng cùng partition.
- [ ] Làm rõ seed thay đổi yếu tố nào. Nếu các lần đánh giá dùng split khác nhau, lưu test IDs riêng từng run; nếu test cố định, giải thích yếu tố nào được lặp và giữ nguyên.
- [ ] Kiểm train/calibration/test theo thiết kế không giao nhau ngoài những tái sử dụng được mô tả trong CV. Nếu nguồn có nhiều hàng cùng khách hàng, xử lý theo đơn vị khách hàng thay vì để rò qua partition.
- [ ] Tạo **Table 4. Data Preprocessing Summary** và **Figure 1. Proposed Research Framework** đủ các giai đoạn/ba nhánh trong §3.1.

**Làm rõ cách thực thi, không sửa dàn ý:** PDF nêu Data Preprocessing trước Data Splitting ở sơ đồ và cũng yêu cầu kiểm Data Leakage. Giữ các giai đoạn trong framework; khi chạy, thao tác học tham số từ dữ liệu (scaler/imputer/feature selection nếu có) chỉ fit trên phần train thích hợp, rồi transform phần khác. Audit schema/quy tắc miền được phân biệt với phép biến đổi cần fit.

**Kiểm tra:** dùng ví dụ validation có outlier/category mới để xác nhận preprocessor không học từ validation/test; xác nhận target không được dùng trong biến đầu vào; bảo đảm cùng input cho các model trong run.

**Nghiệm thu:** có partition manifest và protocol rõ vai trò dữ liệu; pipeline và Table 4 khớp nhau; Figure 1 không che giấu sự khác biệt giữa audit, fit transform và evaluation.

### Task 5 — Triển khai và tune đúng ba mô hình

**Bám PDF:** §3.3, §3.8. **Files:** `models.py`, config, model artifacts và tuning logs.

**Đầu vào:** train/tuning theo protocol, pipeline và K04/K05. **Đầu ra:** fitted models và cấu hình từng lần chạy.

- [ ] LR: xây baseline, chuẩn hóa khi cần, điều chỉnh regularization, fit và lưu model.
- [ ] Shallow Decision Tree: giới hạn độ sâu, thử `max_depth` và `min_samples_leaf`, kiểm overfitting, lưu cấu hình.
- [ ] XGBoost: tune `max_depth`, `learning_rate`, `n_estimators`, kiểm overfitting, lưu config/kết quả fit.
- [ ] Chốt search space, ngân sách, metric lựa chọn và quy tắc xử lý hòa theo K04; không lấy search space bản cũ làm yêu cầu giảng viên.
- [ ] Nếu dùng early stopping, ghi tập giám sát và quy trình refit; nếu không dùng, ghi cách chọn số cây. Không mặc định một trong hai chỉ vì plan cũ từng đề xuất.
- [ ] Tuning/preprocessing chỉ dùng phần dữ liệu được protocol cho phép; không dùng Testing để điều chỉnh mô hình.
- [ ] Mỗi run lưu cấu hình, seed, row IDs và trạng thái. Nếu tune một lần rồi giữ cấu hình hoặc tune lại mỗi run, phải ghi rõ thiết kế trước khi so sánh.

**Kiểm tra:** xác suất hữu hạn trong [0,1], mapping lớp đúng, prediction nối đúng ID; cả ba model dùng cùng partition trong run; tuning logs không chứa test như dữ liệu chọn cấu hình.

**Nghiệm thu:** đủ ba model có cấu hình truy lại được; chưa kết luận model thắng từ điểm train.

### Task 6 — Đánh giá dự báo qua tối thiểu 5 seeds

**Bám PDF:** §3.4; §4.1–4.2. **Files:** `evaluation.py`, predictions và metric tables, Table 5/Figure 2.

**Đầu vào:** models/partitions theo từng run, K02/K13. **Đầu ra:** kết quả RQ1 có lặp, mean/SD, CI và curves.

- [ ] Thực hiện đủ tối thiểu 5 seeds đã ghi trước, với cùng partition cho ba model trong từng run.
- [ ] Lưu p_default và nhãn/ID của tập đánh giá theo đúng protocol; tính ROC-AUC và Average Precision từng model/run.
- [ ] Tổng hợp mean và SD theo model, ghi số run thực tế và cách tính SD.
- [ ] Báo khoảng tin cậy phù hợp; xác định rõ CI phản ánh biến thiên nào và lấy mẫu ở đơn vị nào. SD không được tự đổi nhãn thành CI.
- [ ] Vẽ ROC và PR curves; ghi rõ là đường của run nào, hoặc cách tổng hợp nếu dùng đường trung bình. Không chọn run đẹp nhất rồi trình bày như đại diện toàn bộ.
- [ ] Tạo **Table 5. Predictive Performance Comparison** và **Figure 2. ROC and Precision-Recall Curves**.
- [ ] Viết nháp §4.2 trả lời RQ1 bằng điểm số và biến thiên giữa các lần chạy.

**Kiểm tra:** metric trên ví dụ nhỏ biết trước; nhận diện nhãn một lớp/NA thay vì tự đặt score; cùng row IDs khi so sánh ghép cặp. Nếu test dùng lặp giữa các run, CI phải giải thích sự phụ thuộc đó; không gọi các run là dataset độc lập.

**Nghiệm thu:** đủ ≥5 seeds cho cả ba model, có mean/SD/CI phù hợp, bảng/curves truy ra predictions. Một lần fit tham chiếu không thay thế task này.

### Task 7 — Đánh giá calibration trước và sau hai phương pháp

**Bám PDF:** §3.5; §4.3. **Files:** `calibration.py`, `evaluation.py`, calibrator artifacts, Table 6/Figure 3.

**Đầu vào:** fitted models của các run, calibration partitions và K06/K07/K13. **Đầu ra:** so sánh raw/Platt/Isotonic nhất quán.

- [ ] Ghi cách fit Platt Scaling và Isotonic Regression, score đầu vào, tập fit và quy trình lựa chọn nếu có.
- [ ] Fit calibrator bằng dữ liệu được phép; không dùng Testing để fit hoặc lựa chọn phương pháp calibration như PDF đã cấm.
- [ ] Với từng model/run của batch đánh giá, lưu xác suất trước calibration, sau Platt và sau Isotonic trên cùng tập test của run đó.
- [ ] Tính Brier Score và ECE trước/sau theo cùng quy ước; lưu số bin/boundaries và cách xử lý bin rỗng.
- [ ] Vẽ reliability diagrams cho ba model và các trạng thái trước/sau, ghi số mẫu hoặc thông tin hỗ trợ đọc bin khi cần.
- [ ] Tổng hợp **Table 6. Probability Calibration Results** và **Figure 3. Reliability Diagrams**. Cách dùng lặp theo batch dự báo là tổ chức thực hiện để ba nhánh so sánh nhất quán, không tạo ngưỡng số run mới ngoài PDF.
- [ ] Viết §4.3: so sánh Platt/Isotonic, đối chiếu model AUC cao nhất với chất lượng calibration, nêu cả trường hợp calibration không cải thiện.

**Kiểm tra:** base model không bị fit lại ngoài thiết kế khi hiệu chuẩn; calibrator không chạm test để fit/chọn; p_default đúng lớp và ID; Brier/ECE đúng trên ví dụ nhỏ. Không đọc Brier như chỉ chứa calibration, cần diễn giải cùng reliability/ECE.

**Nghiệm thu:** đủ raw/Platt/Isotonic cho ba model theo batch đã định; không thiếu trường hợp bất lợi; kết quả trả lời đúng RQ2.

### Task 8 — Tính SHAP và giải thích toàn cục

**Bám PDF:** §3.6; phần Top-10 trong §4.4. **Files:** `explainability.py`, SHAP artifacts, Table 7/Figure 4 và importance plots.

**Đầu vào:** fitted model/pipeline được chọn theo K08, background/reference theo K10 và feature mapping. **Đầu ra:** SHAP/importance so sánh được giữa model.

- [ ] Chốt K08/K09: giải thích đối tượng nào, lớp nào, output space nào và explainer phù hợp cho từng model.
- [ ] Thống nhất output space và background như PDF yêu cầu; nếu dùng khác thuật toán cho từng model, kiểm các output vẫn trả lời cùng câu hỏi.
- [ ] Chọn/lưu background và panel mẫu được giải thích. Không buộc background/reference sizes của bản plan cũ.
- [ ] Chạy thử trên ít mẫu để kiểm SHAP shape, feature order, additivity khi áp dụng và chi phí thực tế. Nếu explainer xấp xỉ/ngẫu nhiên, kiểm nhiễu kỹ thuật trước khi gán mọi biến thiên cho mẫu train.
- [ ] Tính SHAP và Mean Absolute SHAP Values; định nghĩa rõ tập mẫu được lấy trung bình.
- [ ] Xác định Top-10 theo đơn vị feature đã thống nhất; gom biến encoded nếu thiết kế chọn gom và ghi công thức.
- [ ] Tạo **Table 7. SHAP Feature Importance**, **Figure 4. SHAP Summary Plots** và **SHAP Feature Importance Plot** cho ba model; phân tích khác biệt.

**Kiểm tra:** không nhầm trục class với feature; không so log-odds của model này với probability của model khác mà gọi cùng scale; feature names nối đúng phi; việc gom biến nhất quán giữa bảng/plot/stability.

**Nghiệm thu:** có Top-10 và đủ hai loại plots theo PDF; cách tính/đối tượng SHAP có hồ sơ rõ, chưa coi importance là quan hệ nhân quả.

### Task 9 — Đo stability khi mẫu Training thay đổi

**Bám PDF:** §3.7; §4.4. **Files:** `stability.py`, training-sample manifests, per-run SHAP/ranks, Table 8/Figure 5.

**Đầu vào:** K02/K08–K13 và pipeline đã kiểm kỹ thuật. **Đầu ra:** so sánh stability toàn cục giữa ba model.

- [ ] Ghi rõ cơ chế thay đổi mẫu train có kiểm soát và danh sách seeds; dùng tối thiểu 5, khuyến khích 10 theo PDF. Không tự thay bằng yêu cầu 20 bootstrap.
- [ ] Ghi yếu tố giữ nguyên/thay đổi: hyperparameters, tuning, preprocessing, model seed, background, explainer randomness. Phân biệt seed lấy mẫu với seed thuật toán.
- [ ] Tạo các mẫu train theo cách đã chọn và lưu row IDs; cùng mẫu/partition phù hợp cho các model trong một run.
- [ ] Huấn luyện lại từng model. **Giữ cố định reference panel để tính SHAP** qua các lần chạy stability.
- [ ] Tính Mean Absolute SHAP Values từng run và xếp hạng trên cùng đơn vị feature.
- [ ] Tính Spearman giữa các run; tính Jaccard Top-5 và Top-10. Nếu feature thực tế sau preprocessing cần điều chỉnh k, ghi lý do đúng §3.7 và giữ nhất quán.
- [ ] Xử lý ties/zero/undefined rank theo quy tắc ghi trước; không âm thầm biến NA thành 0 hoặc 1.
- [ ] Tổng hợp mean và mức độ biến thiên; so sánh cả ba model, feature thường xuyên ở Top-10 và feature có thứ hạng thay đổi lớn.
- [ ] Tạo **Table 8. Global Explanation Stability Results**, **Figure 5. Explanation Stability Comparison** và nháp trả lời RQ3.

**Kiểm tra:** mẫu train thực sự đổi; reference IDs cố định; rank/Top-k dùng cùng feature mapping; các cặp so sánh không bị đếm lặp. Với R runs hợp lệ, có R(R−1)/2 cặp; các cặp dùng chung run không phải các quan sát độc lập cho suy luận thống kê.

**Nghiệm thu:** đủ số seeds theo PDF, có Spearman và cả Top-5/Top-10 Jaccard (hoặc điều chỉnh k có giải trình như PDF cho phép), mean/biến thiên và câu trả lời RQ3. Chỉ đổi random_state của model mà giữ nguyên train không tự đáp ứng task này.

### Task 10 — Chạy smoke tích hợp trước batch chính, rồi kiểm bộ kết quả

**Bám PDF:** §3.8 và tính nhất quán ba nhánh. **Files:** integration tests, run manifest và bảng đối chiếu artifacts.

**Thời điểm:** viết logic/kiểm riêng của Task 3–9 trước; thực hiện phần A dưới đây **trước các batch chạy chính tốn thời gian của Task 6–9**. Phần B làm sau khi đủ kết quả. Thứ tự task trong tài liệu không có nghĩa chờ chạy xong mới kiểm tích hợp.

**A. Trước batch chính:**

- [ ] Chạy một cấu hình nhỏ để kiểm luồng dữ liệu → preprocess → ba model → metric → calibration → SHAP → stability → xuất bảng.
- [ ] Xác nhận run/model/row ID/feature mapping khớp xuyên suốt, calibrator không dùng nhầm dữ liệu và prediction không bị đảo lớp.
- [ ] Smoke ưu tiên synthetic fixture hoặc dữ liệu phát triển theo protocol; không dùng final test để điều chỉnh phương pháp. Smoke không được tính thay số seeds của thực nghiệm chính.
- [ ] Kiểm log lỗi/cảnh báo, runtime/RAM và đường lưu. Chốt các K liên quan trước batch tương ứng.

**B. Sau batch chính:**

- [ ] Kiểm số runs thực tế của từng model/nhánh so với kế hoạch; run fail phải được ghi và xử lý, không chỉ giữ những run có điểm đẹp.
- [ ] Kiểm Table 5–8/Figure 2–5 lấy dữ liệu từ đúng manifest và đúng protocol version.
- [ ] Ghi các sai khác so với thiết kế ban đầu và ảnh hưởng tới so sánh; chạy lại phần cần thiết nếu phát hiện lỗi logic.

**Nghiệm thu:** có bằng chứng kiểm tích hợp trước main run và audit đầy đủ sau main run; không tuyên bố mô hình/metric đúng chỉ vì file được tạo thành công.

### Task 11 — Hoàn thiện Results and Discussion đúng mục 4.1–4.6

**Bám PDF:** toàn bộ mục 4. **Files:** bản thảo phần Results/Discussion, bảng/hình từ artifacts.

- [ ] **4.1:** mô tả phần cứng/phần mềm, dữ liệu sau preprocessing, phân bố lớp, cấu hình model, số run và cách đánh giá thực tế.
- [ ] **4.2:** trả lời RQ1 bằng ROC-AUC/AP và biến thiên; nêu model tốt nhất theo từng tiêu chí khi tiêu chí không đồng thuận.
- [ ] **4.3:** trả lời RQ2 bằng Brier/ECE/diagrams trước–sau Platt/Isotonic; nêu trường hợp không cải thiện.
- [ ] **4.4:** trả lời RQ3 bằng Top-10, Spearman/Jaccard và feature biến động; giải thích đúng loại stability đã đo.
- [ ] **4.5:** đối chiếu thứ hạng model theo ROC-AUC, AP, Brier, ECE và stability; phân tích cả sự đồng thuận và đánh đổi. Giữ tên/ý nghĩa **Integrated Comparative Discussion**, không viết như có nhiều dataset.
- [ ] **4.6:** đối chiếu literature, ý nghĩa calibration/stability và giới hạn áp dụng thực tế; gắn phát hiện với bảng/hình cụ thể.

**Nghiệm thu:** mọi nhận định có số liệu/nguồn tương ứng; không suy ra quan hệ tổng quát của mọi model từ ba model trên một dataset; không tạo kết quả chỉ để lấp dàn ý.

### Task 12 — Hoàn thiện Conclusion, Abstract, References và bàn giao

**Bám PDF:** Abstract, §1.4–1.5, §5.1–5.4, References, Appendix 1. **Files:** bản báo cáo cuối, README, environment/config/archive.

- [ ] **5.1:** tóm tắt riêng kết quả RQ1, RQ2, RQ3 và phát hiện chung.
- [ ] **5.2:** làm rõ đóng góp đánh giá ba chiều và ý nghĩa của calibration/stability như dàn ý, dựa trên việc thực sự làm.
- [ ] **5.3:** giữ các giới hạn: một dataset, ba model, nhóm khách hàng/giai đoạn cụ thể, chưa kiểm chứng dữ liệu độc lập, fairness/drift/cost chưa đầy đủ.
- [ ] **5.4:** giữ các hướng mở rộng trong PDF; không biến chúng thành điều kiện hoàn thành thực nghiệm chính.
- [ ] Hoàn thiện Abstract sau Results, kiểm sự thống nhất với mục tiêu/phương pháp và những gì đã đo.
- [ ] Hoàn thiện Introduction/organization, kiểm references/citation, Appendix và Table 1; giữ bố cục đã duyệt.
- [ ] Bổ sung README hiện có bằng môi trường, dữ liệu, protocol, cách chạy từng phần và cách tạo lại bảng/hình sau khi có triển khai thực tế. Lưu mã nguồn/config theo §3.8.
- [ ] Chạy lại một cấu hình kiểm chứng và tạo lại ít nhất một bảng từ artifacts; ghi rõ phần nào đã kiểm, phần nào chưa.

**Nghiệm thu:** người đọc truy được từ RQ → phương pháp → run → bảng/hình → kết luận; không cần đoán cách chia dữ liệu hoặc cách chọn calibrator. Các lỗi trình bày được sửa khi hoàn thiện bài, không thay nội dung khoa học đã chốt một cách ngầm định.

## 7. Review Focus — năm điểm kiểm quan trọng

| Điểm dễ sai | Task chịu trách nhiệm | Kiểm chứng cần có |
|---|---|---|
| XLS header/ID/target bị đọc sai hoặc lệch hàng | Task 3, 4, 10 | Schema, class mapping, row IDs và predictor list đúng |
| Leakage hoặc trộn dữ liệu tuning/calibration/test | Task 4, 5, 7, 10 | Partition manifest; fit transforms đúng train; calibrator không fit/chọn bằng test |
| Thiếu số seeds/mean/SD/CI của dự báo | Task 1, 6, 10 | ≥5 seeds, per-run metrics, mean/SD và CI giải thích đơn vị bất định |
| SHAP khác output space hoặc ranking khác đơn vị feature | Task 8, 9 | Output/background/reference/feature mapping có hồ sơ và kiểm kỹ thuật |
| Stability chỉ đổi model seed hoặc đổi luôn reference panel | Task 9, 10 | Train samples thực sự đổi, reference cố định, Spearman và Top-k hợp lệ |

Đây là các tiêu chí nghiệm thu gắn với nội dung PDF, không phải kết quả test hiện đã pass.

## 8. Lộ trình và checkpoint

Không ấn định deadline/ngày chạy vì chưa có lịch và tài nguyên thực tế. Tiến độ theo đầu ra:

| Chặng | Task | Checkpoint trước khi đi tiếp |
|---|---|---|
| A. Chuẩn bị | 1–3; Task 2 tiếp tục theo tiến độ đọc | Có checklist, dữ liệu/audit/dictionary và bảng literature đang hoàn thiện |
| B. Dựng quy trình | 4–5, phần code/kiểm nhỏ của 6–9 | Split và vai trò dữ liệu rõ, đủ ba model, các K liên quan được ghi |
| C. Kiểm tích hợp | Task 10A | Smoke đạt, đủ logging và chi phí pilot phù hợp |
| D. Thực nghiệm chính | Batch của 6–9 | Dự báo ≥5 seeds; stability ≥5, khuyến khích 10; đủ calibration/SHAP artifacts |
| E. Tổng hợp | Task 10B, Task 11 | Đủ Table 2–8/Figure 1–5 và câu trả lời ba RQ |
| F. Hoàn thiện | Task 12 | Abstract/Conclusion/References/Appendix/README khớp kết quả |

Sau chặng A có thể trình bày được dataset và việc cần làm, chưa cần kết luận mô hình nào tốt nhất. Sau chặng C mới chạy batch chính để tránh tốn thời gian với pipeline sai.

## 9. Checklist bộ bàn giao theo PDF

- [ ] Dàn ý mục 1–5 được giữ nguyên; RQ1–RQ3 đúng nội dung đã duyệt.
- [ ] Khoảng 15–25 bài Related Work phù hợp và **Table 2**.
- [ ] Dataset/audit/dictionary, **Table 3**, **Table 4**, **Data Audit Report**.
- [ ] **Figure 1** thể hiện framework và ba nhánh đánh giá.
- [ ] Ba model có mã, config, tuning/fit logs và cùng partition trong mỗi run.
- [ ] Dự báo ≥5 seeds, ROC-AUC/AP, mean/SD/CI, **Table 5**, **Figure 2**.
- [ ] Platt và Isotonic, Brier/ECE trước–sau, **Table 6**, **Figure 3**; không dùng test để fit/chọn calibration.
- [ ] SHAP phù hợp từng model, output/background thống nhất, Top-10, **Table 7**, **Figure 4** và Feature Importance Plots.
- [ ] Stability ≥5 seeds, khuyến khích 10; đổi train có kiểm soát; reference cố định; Spearman/Top-5/Top-10 Jaccard, **Table 8**, **Figure 5**.
- [ ] §4.1–4.6 trả lời ba RQ và so sánh tích hợp trên một dataset.
- [ ] §5.1–5.4, Abstract, References, Appendix 1 và **Table 1** hoàn chỉnh.
- [ ] Môi trường/phiên bản, seeds, protocol, toàn bộ code/config và cách chạy lại được lưu.

## 10. Việc bắt đầu ngay khi triển khai

Thực hiện Task 1 và Task 3: lập checklist theo PDF, tải đúng dữ liệu UCI, đọc đúng header/nhãn, lập Data Dictionary và Data Audit Report. Đồng thời bắt đầu Task 2 với references có sẵn trong PDF.

Sau audit mới chốt cách xử lý dữ liệu và thiết kế split/tuning/calibration cụ thể. Không cần làm lại đề cương; cũng chưa cần áp dụng các lựa chọn thêm của plan cũ.

## 11. Ghi nhận phạm vi bản plan

Bản này được viết từ bản trích xuất đủ 12 trang của PDF đã review trước đó, đối chiếu từng mục và các sản phẩm dự kiến. Không phải một vòng sửa đề cương hoặc xác lập hướng nghiên cứu mới.

**Ghi chú lịch sử 12/12/2026:** lần lập kế hoạch chỉ tạo PLAN; không sửa PDF, tạo module, tải dữ liệu, cài môi trường hoặc chạy mô hình.

**Cập nhật 13/12/2026:** bổ sung PROPOSAL, PROGRESS, README và ignore; cập nhật liên kết và trạng thái PLAN. PDF và HTML được giữ nguyên. Các module/cấu trúc thực nghiệm vẫn là đề xuất; những câu “kiểm tra”, “tính”, “vẽ”, “chạy” trong checklist là công việc tương lai, không phải kết quả đã có.
