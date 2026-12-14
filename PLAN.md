# DSAI — Kế hoạch triển khai bám sát mô tả đã duyệt

> Dành cho người triển khai: đọc [PROPOSAL.md](./PROPOSAL.md) và kế hoạch này trước khi thực hiện từng đầu việc. Các ô checkbox dưới đây là việc cần làm, chưa phải việc đã hoàn thành.

**Mục tiêu:** Thực hiện nghiên cứu và hoàn thiện báo cáo đúng dàn ý được chuyển sang [PROPOSAL.md](./PROPOSAL.md), từ chuẩn bị dữ liệu đến trả lời RQ1–RQ3 và thảo luận tích hợp.

**Kiến trúc:** Dùng một quy trình thực nghiệm có lưu phân hoạch, cấu hình và kết quả theo từng lần chạy. Ba mô hình được so sánh trên cùng phân hoạch của mỗi lần chạy; các kết quả dự báo, hiệu chuẩn và SHAP/độ ổn định được nối bằng mã lần chạy để tổng hợp vào đúng bảng/hình của dàn ý.

**Công nghệ:** Python, scikit-learn, XGBoost và SHAP theo mục 3.8 của PDF. Phiên bản, thư viện đọc dữ liệu/vẽ hình, cấu trúc mô-đun và lệnh chạy cụ thể được ghi nhận khi thiết lập môi trường; PDF không ấn định các phiên bản hoặc khung phần mềm bổ sung.

**Đặc tả:** [PROPOSAL.md](./PROPOSAL.md), bản Markdown độc lập chuyển nội dung từ dàn ý PDF 12 trang. Chủ sở hữu xác nhận dàn ý PDF đã được chủ sở hữu và giảng viên chốt; xác nhận này không có nghĩa giảng viên đã duyệt riêng mọi diễn giải trong Markdown. PDF gốc `02_Mo_ta.pdf` chỉ giữ cục bộ làm nguồn đối chiếu, không cần có trên GitHub để đọc bộ tài liệu. Các tham chiếu mục/trang PDF dưới đây ghi nguồn gốc yêu cầu; số mục tương ứng được giữ trong PROPOSAL.

**Ngày lập:** 12/12/2026. **Cập nhật triển khai:** 14/12/2026. **Trạng thái:** đã có audit/CV570 và kiểm dev; phương pháp v0.6 đã [khóa nội bộ](docs/PROTOCOL_LOCK.md), main10 và test cuối chưa được ủy quyền. Xem [PROGRESS.md](./PROGRESS.md) để theo dõi bằng chứng tiến độ. Các checkbox nghiên cứu chưa được đánh dấu chỉ bởi hoàn tất implementation.

## 1. Cách hiểu và sử dụng bản kế hoạch mới

Bản này thay thế bản `DSAI-research-plan-vi.md` trước đó **về hướng dẫn triển khai**. Các nguồn nghiên cứu đã thu thập trước có thể dùng để đọc thêm, nhưng lựa chọn phương pháp trong bản cũ không tự động trở thành yêu cầu.

Ba nhãn được dùng xuyên suốt:

- **[ĐÃ DUYỆT]:** nội dung có trong PDF; giữ nguyên yêu cầu và phạm vi.
- **[TỔ CHỨC THỰC HIỆN]:** chia nhỏ công việc, đặt tên tệp, lưu kết quả, kiểm tra logic để thực hiện yêu cầu; đây là cách tổ chức do kế hoạch đề xuất.
- **[CHI TIẾT CÒN MỞ]:** PDF yêu cầu nhóm xác định hoặc chưa ghi giá trị cụ thể. Đầu việc của nhóm là ghi thành quyết định kỹ thuật trước giai đoạn liên quan; không coi giá trị của bản kế hoạch cũ là đã được duyệt.

Các chi tiết còn mở không đồng nghĩa phải làm lại đề cương hoặc xin duyệt từng dòng mã nguồn. Nhóm tự quyết các lựa chọn triển khai trong phạm vi đã duyệt và ghi lý do. Nếu lựa chọn làm thay đổi bộ dữ liệu, mô hình, RQ, chỉ số chính, phương pháp hiệu chuẩn hoặc sản phẩm được yêu cầu, cần trao đổi với giảng viên trước khi áp dụng.

## 2. Ràng buộc chung — những gì giữ nguyên

### 2.1 Đề tài và câu hỏi nghiên cứu

**[ĐÃ DUYỆT] Tên đề tài:**

*Beyond Discrimination: An Empirical Evaluation of Predictive Performance, Probability Calibration, and Explanation Stability in Credit Default Prediction.*

Giữ nội dung ba câu hỏi tại mục 1.3, trang 2–3; dưới đây là bản dịch tiếng Việt, không phải cách đặt câu hỏi mới được phê duyệt. Đối chiếu [nguyên văn tiếng Anh](./PROPOSAL.md#rq-original-english):

1. **RQ1:** Logistic Regression, Shallow Decision Tree và XGBoost có khả năng phân biệt trong dự báo như thế nào khi so sánh với nhau?
2. **RQ2:** Các mô hình có khả năng phân biệt trong dự báo tốt hơn có đồng thời đưa ra xác suất được hiệu chuẩn tốt hơn không, và các kỹ thuật hiệu chuẩn sau huấn luyện ảnh hưởng như thế nào đến độ tin cậy của xác suất?
3. **RQ3:** Giải thích đặc trưng toàn cục bằng SHAP ổn định đến mức nào qua các mẫu huấn luyện lặp lại, và độ ổn định giải thích khác nhau như thế nào giữa các mô hình được đánh giá?

### 2.2 Phạm vi và phương pháp bắt buộc

| Thành phần | Yêu cầu theo PDF | Vị trí |
|---|---|---|
| Bộ dữ liệu | Default of Credit Card Clients từ UCI; đối chiếu 30.000 quan sát, 23 biến dự báo | §3.2, trang 5; Phụ lục, trang 11–12 |
| Nhãn đích | `default payment next month`; 1=vỡ nợ, 0=không vỡ nợ | Phụ lục, trang 12 |
| Mô hình | Logistic Regression, Shallow Decision Tree, XGBoost | §3.3, trang 5–6 |
| Khả năng phân biệt | ROC-AUC, Average Precision; đường ROC và Precision-Recall | §3.4, trang 6 |
| Lặp đánh giá dự báo | Tối thiểu 5 seeds ngẫu nhiên; trung bình, SD và CI phù hợp | §3.4, trang 6 |
| Hiệu chuẩn | Brier Score, ECE, biểu đồ độ tin cậy; trước/sau Platt Scaling và Isotonic Regression | §3.5, trang 6–7 |
| Kiểm tra | Không dùng tập kiểm tra để huấn luyện hoặc lựa chọn phương pháp hiệu chuẩn | §3.5, trang 7 |
| SHAP | Phương pháp phù hợp từng mô hình; thống nhất không gian đầu ra/tập nền; trung bình trị tuyệt đối SHAP; Top-10 và biểu đồ | §3.6, trang 7 |
| Độ ổn định | Thay mẫu huấn luyện có kiểm soát; huấn luyện lại; cố định tập tham chiếu; Spearman, Top-5/Top-10 Jaccard | §3.7, trang 7–8 |
| Lặp độ ổn định | Tối thiểu 5 seeds, khuyến khích 10 seeds | §3.7, trang 7 |
| Biến mã hóa | Điều chỉnh k theo đặc trưng thực tế và tổng hợp biến mã hóa nhất quán | §3.7, trang 8 |
| Tổng quan nghiên cứu liên quan | Khoảng 15–25 bài phù hợp, ưu tiên 2021–2026 và bài nền tảng | §2.5, trang 4 |
| So sánh tích hợp | Một bộ dữ liệu; Thảo luận so sánh tích hợp | §4.5, trang 9 |
| Tái lập | Môi trường, phiên bản, chia dữ liệu, dò siêu tham số, seeds, hiệu chuẩn, SHAP, chỉ số, mã và cấu hình | §3.8, trang 8 |

**Lưu ý đúng mức ràng buộc:** tỷ lệ **60% tập huấn luyện, 20% Xác thực/Hiệu chuẩn, 20% tập kiểm tra là định hướng ban đầu** trong §3.2. PDF cho phép bố trí phù hợp hoặc sử dụng CV để tránh dùng chung dữ liệu cho các quyết định không độc lập. Bản kế hoạch này giữ nguyên tính chất định hướng đó, không biến thành tỷ lệ bắt buộc bất kể thiết kế cụ thể.

### 2.3 Những điều bản kế hoạch này không mặc định

- Không thay yêu cầu lặp đánh giá dự báo bằng một lần khớp tham chiếu duy nhất.
- Không tự ấn định 20 bootstrap hoặc đổi mức tối thiểu/khuyến khích về seeds của PDF.
- Không bắt buộc bật hoặc tắt dừng sớm.
- Không bắt buộc dùng một loại bộ giải thích duy nhất cho cả ba mô hình.
- Không tự chốt xác suất hay log-odds là đầu ra SHAP; yêu cầu là phải thống nhất và giải thích được lựa chọn.
- Không tự chốt SHAP trước hay sau hiệu chuẩn; nhóm cần ghi đối tượng giải thích để thực hiện §3.6 nhất quán.
- Không thêm bộ dữ liệu/mô hình hoặc chuyển tính công bằng, dịch chuyển phân phối, chi phí thành thực nghiệm chính; các phần này vẫn thuộc giới hạn/hướng phát triển như §5.3–5.4.
- Không thay đổi nội dung đóng góp đã duyệt; khi viết bài, diễn đạt mức đóng góp dựa trên bằng chứng và tài liệu thực sự đối chiếu.

## 3. Bản đồ dàn ý → công việc → sản phẩm

| Mục PDF | Công việc triển khai | Sản phẩm/điều kiện hoàn thành |
|---|---|---|
| Tóm tắt, trang 1 | Hoàn thiện sau khi có kết quả; giữ chủ đề và ba trục đánh giá | Tóm tắt khớp phương pháp/số liệu thực sự thực hiện |
| 1.1 Bối cảnh và động lực | Viết bối cảnh dự báo vỡ nợ, khả năng phân biệt, hiệu chuẩn và nhu cầu độ ổn định giải thích | Phần mở đầu có nguồn dẫn và dẫn tới ba RQ |
| 1.2 Vấn đề và khoảng trống nghiên cứu | Tổng hợp bằng chứng liên quan, làm rõ nhu cầu đánh giá đồng thời | Nhận định gắn với tài liệu đã đọc |
| 1.3 Mục tiêu và RQ | Giữ nguyên ba câu hỏi | Mỗi RQ có kết quả và phần trả lời tương ứng |
| 1.4 Đóng góp | Mô tả đúng ba đóng góp dự kiến trong PDF | Phần đóng góp nhất quán với phần thực nghiệm |
| 1.5 Bố cục | Mô tả đúng bố cục 2–5 đã duyệt | Không thêm một cấu trúc bài mới |
| 2.1 Học máy cho vỡ nợ tín dụng | Đọc và tổng hợp LR, cây quyết định và XGBoost | Cơ sở lựa chọn ba mô hình |
| 2.2 Hiệu quả và hiệu chuẩn | Tổng hợp ROC-AUC/AP, Brier/ECE, biểu đồ, Platt/Isotonic | Cơ sở đánh giá xác suất và khả năng phân biệt |
| 2.3 XAI trong chấm điểm tín dụng | Giới thiệu SHAP, cục bộ/toàn cục, trung bình trị tuyệt đối SHAP và hạn chế | Cơ sở diễn giải mức quan trọng toàn cục |
| 2.4 Độ ổn định giải thích toàn cục | Phân biệt độ ổn định dự báo/giải thích; trình bày Spearman/Jaccard | Cơ sở đo độ ổn định khi tập huấn luyện thay đổi |
| 2.5 Khoảng trống và phân tích so sánh | Tổng hợp khoảng 15–25 bài, lập bảng đối chiếu | **Table 2** |
| 3.1 Khung tổng thể | Thể hiện toàn bộ luồng và ba nhánh RQ | **Figure 1** |
| 3.2 Dữ liệu và tiền xử lý | Tải, audit, từ điển dữ liệu, loại ID, kiểm rò rỉ dữ liệu, tiền xử lý và chia dữ liệu phân tầng | **Table 3**, **Table 4**, **Báo cáo kiểm tra dữ liệu** |
| 3.3 Mô hình | Triển khai/dò siêu tham số/khớp/lưu cấu hình ba mô hình | Mô hình và cấu hình theo lần chạy |
| 3.4 Đánh giá dự báo | Tối thiểu 5 seeds; AUC/AP, trung bình/SD, CI và đường cong | **Table 5**, **Figure 2** |
| 3.5 Hiệu chuẩn | Đánh giá trước/sau cả Platt và Isotonic; giữ tập kiểm tra ngoài khớp/lựa chọn | **Table 6**, **Figure 3** |
| 3.6 Phân tích SHAP | Tính SHAP, trung bình trị tuyệt đối SHAP, Top-10, biểu đồ tóm tắt và mức quan trọng | **Table 7**, **Figure 4**, biểu đồ mức quan trọng |
| 3.7 Độ ổn định | Tối thiểu 5 seeds, khuyến khích 10; giữ tham chiếu cố định; Spearman/Jaccard | **Table 8**, **Figure 5** |
| 3.8 Quy trình thực nghiệm | Ghi tất cả quyết định thực nghiệm và thông tin môi trường | Quy trình thực nghiệm, cấu hình và bản kê lần chạy |
| 4.1 Thiết lập | Báo dữ liệu sau tiền xử lý, phân bố lớp, cấu hình và số lần chạy | Thiết lập thực nghiệm từ sản phẩm lưu |
| 4.2 RQ1 | So sánh AUC/AP và biến thiên | Câu trả lời RQ1 có số liệu |
| 4.3 RQ2 | So sánh hiệu chuẩn trước/sau và với khả năng phân biệt | Câu trả lời RQ2 có bảng/biểu đồ |
| 4.4 RQ3 | So sánh độ ổn định, Top-10 và đặc trưng biến thiên lớn | Câu trả lời RQ3 có số liệu |
| 4.5 Thảo luận tích hợp | Đối chiếu thứ hạng các mô hình theo cả ba chiều | Thảo luận tích hợp trên một bộ dữ liệu |
| 4.6 Ý nghĩa | So sánh với tài liệu nghiên cứu, ý nghĩa và giới hạn ứng dụng | Thảo luận có dẫn chứng |
| 5.1–5.4 | Kết luận từng RQ, đóng góp, giới hạn và hướng phát triển | Kết luận đúng bố cục đã duyệt |
| Tài liệu tham khảo | Xác minh thông tin mô tả và liên kết trích dẫn trong bài | Danh mục tài liệu tham khảo hoàn chỉnh |
| Phụ lục 1 | Đối chiếu nguồn, cấu trúc dữ liệu (schema), lớp và nhóm đặc trưng | Giữ **Table 1** của phụ lục theo PDF |

Số thứ tự Table/Figure được giữ theo mô tả gốc. Table 1 ở phụ lục và Table 3 trong phương pháp có thể cùng mô tả bộ dữ liệu nhưng có vai trò theo bố cục; không tự gộp hoặc đánh lại số trong bản kế hoạch.

## 4. Các chi tiết kỹ thuật cần ghi rõ trước giai đoạn tương ứng

**[HỒ SƠ QUYẾT ĐỊNH]** Bảng dưới giữ danh mục K gốc. Owner đã duyệt K01–K13; diagnostic30/CV570/dev đã có ở v0.4. [Thiết kế v0.6](EXPERIMENTAL_DESIGN.md), owner Item120 ngày14/12/2026 sau CV/dev trước test: onehot sáu PAY và uniform chung primary RQ1–RQ3, balanced bổ sung RQ1/RQ2 tune params riêng từng subset model/onehot/weight đúng K04, cố định10seed. K06 đổi nhánh uniform đối chiếu cũ thành balanced, tối đa30 base fits riêng ngoài30 primary; calibrators độc lập, không reuse giữa weights, không SHAP phụ. [Bảng PAY](docs/pay_encoding_cv.md) giữ bytes/provenance; subset uniform95/balanced95 đều đã có trong570, không fit mới. K01/K02/K05/K07–K13/B128/E512/10permutations giữ nguyên; K11 chỉ rõ ghép cặp. PR #12 đã merge selector và kiểm dev v0.6. Chủ sở hữu đã nghiệm thu Item116. Item123 đã [diễn tập dev và chuẩn bị bàn giao](docs/main_run_guide.md), qua Neon medium review và merge PR #14. Phúc Lâm phụ trách huấn luyện/hiệu chuẩn, Đăng Khôi phụ trách SHAP/độ ổn định. Main và test thật chờ các quyết định ủy quyền riêng. Trạng thái từng Task nghiên cứu xem PROGRESS.

| Mã | Cần xác định | Mốc cần hoàn tất | Điều kiện lựa chọn bám PDF |
|---|---|---|---|
| K01 | Chia dữ liệu cụ thể; phần dùng dò siêu tham số và phần khớp hiệu chuẩn | Trước dò siêu tham số chính | Phân tầng; tham chiếu định hướng 60/20/20; tách các vai trò lựa chọn và tập kiểm tra |
| K02 | Số seeds và danh sách seed; seed nào đổi chia dữ liệu/tập huấn luyện/mô hình | Trước lô chạy đánh giá | §3.4 ≥5; §3.7 ≥5, khuyến khích 10; cùng phân hoạch giữa mô hình trong mỗi lần chạy |
| K03 | Chuẩn hóa/mã hóa, xử lý thiếu/trùng/ngoại lai/mã lạ | Sau audit, trước khớp | Dựa trên dữ liệu và ý nghĩa biến; loại ID; tránh rò rỉ dữ liệu |
| K04 | Không gian dò siêu tham số, ngân sách dò siêu tham số, chỉ số chọn cấu hình | Trước dò siêu tham số | LR điều chuẩn; độ sâu/số mẫu ở lá của cây; độ sâu/tốc độ học/số cây của XGB đúng §3.3 |
| K05 | Có dùng dừng sớm hay không và dữ liệu giám sát nếu dùng | Trước khớp XGB | Không lấy tập kiểm tra làm dữ liệu chọn số cây; không làm lẫn vai trò hiệu chuẩn |
| K06 | Quy trình Platt/Isotonic, điểm số đầu vào và phần dữ liệu khớp | Trước hiệu chuẩn | Có cả hai phương pháp; không khớp/chọn bằng tập kiểm tra |
| K07 | Cách tính ECE: chia khoảng, số khoảng, biên, khoảng rỗng | Trước tổng hợp hiệu chuẩn | Dùng cùng quy ước cho các điều kiện so sánh; ghi rõ trong Phương pháp |
| K08 | Mô hình/pipeline được giải thích, lớp đích và không gian đầu ra SHAP | Trước SHAP chính | Thống nhất thang đo, tập nền và ý nghĩa giải thích giữa mô hình |
| K09 | Bộ giải thích phù hợp từng mô hình và thông số tính | Trước SHAP chính | Đáp ứng K08; kiểm đầu ra/độ chính xác kỹ thuật trong môi trường thực tế |
| K10 | Dữ liệu nền và tập tham chiếu cố định, kích thước/ID hàng | Trước độ ổn định | Lưu và giữ nhất quán; tham chiếu cố định qua các lần chạy độ ổn định |
| K11 | Cách thay mẫu huấn luyện: chia dữ liệu lại, bootstrap hoặc subsample | Trước độ ổn định | Phải làm mẫu huấn luyện thực sự thay đổi có kiểm soát; chỉ đổi seed mô hình là chưa đủ mô tả §3.7 |
| K12 | Đơn vị đặc trưng sau mã hóa, cách gom và xử lý đồng hạng/Top-k | Trước độ ổn định thứ hạng | Cùng quy tắc; Top-5/10 hoặc điều chỉnh có lý do như §3.7 |
| K13 | Đơn vị bất định, cách tính CI, cách tổng hợp các lần chạy | Trước phân tích chính | Có trung bình/SD và CI phù hợp cho §3.4; không coi các cặp độ ổn định dùng chung lần chạy là độc lập |

**[TỔ CHỨC THỰC HIỆN]** Xem hồ sơ quyết định tại [điểm vào quy trình thực nghiệm](docs/experimental_protocol.md). Mọi thay đổi sau khóa phải có amendment theo [bản khóa](docs/PROTOCOL_LOCK.md) và chỉ rõ phần cần chạy lại. Không dùng điểm tập kiểm tra để chọn phương án có kết quả thuận lợi.

Không bắt buộc một cách xử lý duy nhất cho những gì PDF để mở. Bản kế hoạch vẫn quy định rõ **việc phải quyết định, thời điểm, ràng buộc và đầu ra**, thay vì điền thêm phương pháp chưa được thống nhất.

## 5. Cấu trúc tệp đề xuất

**[TỔ CHỨC THỰC HIỆN]** Chỉ là cách tổ chức để quản lý các đầu việc; không phải cấu trúc do giảng viên quy định. Hiện đã có audit, configs/schema, src/tests pilot và bằng chứng phát triển (xem README/PROGRESS). Cây dưới giữ định hướng tổ chức; notebook/bản thảo và đầu ra thực nghiệm chính vẫn chưa có.

```text
credit-default-reliability/
  02_Mo_ta.pdf                 # cục bộ, được ignore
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

Tách phần logic tái sử dụng khỏi notebook trình bày là đề xuất quản lý công việc, không bắt buộc khung phần mềm/gói thư viện mới. Tệp môi trường ghi phiên bản thực sự chạy; không chép phiên bản từ nguồn trực tuyến khi chưa kiểm tra cục bộ.

Hợp đồng dữ liệu tối thiểu giữa các bước:

- **Bộ dữ liệu:** X chứa biến dự báo, y chứa nhãn, ID hàng giữ riêng; cùng thứ tự hàng và không lẫn nhãn đích/ID vào X.
- **Bản kê phân hoạch:** mã lần chạy, seed, ID hàng, vai trò dữ liệu (tập huấn luyện/dò siêu tham số/hiệu chuẩn/tập kiểm tra/tham chiếu/tập nền khi liên quan).
- **Bản kê khớp mô hình:** mô hình, mã lần chạy, cấu hình tiền xử lý, siêu tham số, dữ liệu khớp/chọn cấu hình và trạng thái/cảnh báo.
- **Sản phẩm lưu dự báo:** mã lần chạy, mô hình, điều kiện hiệu chuẩn, ID hàng, phân hoạch, y_true, p_default; mỗi mô hình cùng ID hàng ở tập được so sánh.
- **Sản phẩm lưu SHAP:** mã lần chạy, mô hình, đối tượng/đầu ra được giải thích, ID tập nền/tham chiếu, ánh xạ đặc trưng, phi và trung bình trị tuyệt đối SHAP.
- **Sản phẩm lưu độ ổn định:** mô hình, hai lần chạy được so sánh, Spearman, Jaccard theo từng k, số đặc trưng, đồng hạng/NA và lý do.

Tên tệp có thể thay khi triển khai, nhưng quan hệ giữa lần chạy/mô hình/khách hàng/đặc trưng phải được lưu để truy ra từng số trong báo cáo.

## 6. Kế hoạch thực hiện theo thứ tự

Các đầu việc sau là thứ tự công việc; khi viết báo cáo vẫn dùng nguyên bố cục mục 1–5 của PDF.

### Task 1 — Chuẩn bị hồ sơ thực nghiệm và bảng đối chiếu

**Bám PDF:** §1.3–1.5, §3.8. **Tệp đề xuất:** `docs/experimental_protocol.md`, `docs/outline_to_artifacts.csv`, `configs/experiment.json`.

**Đầu vào:** PROPOSAL chuyển nội dung dàn ý đã duyệt; PDF cục bộ dùng đối chiếu nguồn gốc nếu có. **Đầu ra:** danh sách kiểm tra yêu cầu, hồ sơ quyết định K01–K13 và danh mục sản phẩm.

- [ ] Chép đúng RQ1–RQ3, ba mô hình, bộ dữ liệu và chỉ số bắt buộc vào hồ sơ, kèm mục/trang PDF.
- [ ] Lập danh sách Table 1–8, Figure 1–5 và các sản phẩm không đánh số như Báo cáo kiểm tra dữ liệu/Biểu đồ mức quan trọng đặc trưng SHAP.
- [ ] Ghi rõ mức tối thiểu của số seeds; chưa điền 20 bootstrap hoặc các giá trị từ kế hoạch cũ như yêu cầu đã duyệt.
- [ ] Ghi các quyết định K còn mở và mốc cần chốt. Hoàn tất K01/K02/K04/K05 trước dò siêu tham số chính, các K khác theo đầu việc liên quan.
- [ ] Mô tả môi trường, cách lưu kết quả và quy tắc không dùng tập kiểm tra cho lựa chọn.

**Nghiệm thu:** không thiếu RQ/chỉ số/sản phẩm; yêu cầu PDF và lựa chọn kỹ thuật được phân biệt. Task này không đòi phải quyết định xử lý mã dữ liệu trước khi audit.

### Task 2 — Xây dựng Tổng quan nghiên cứu liên quan đúng các nhóm đã duyệt

**Bám PDF:** §1.1–1.2, §2.1–2.5. **Tệp:** `docs/related_work_matrix.csv`, bản nháp phần Giới thiệu/Tổng quan nghiên cứu liên quan.

**Đầu vào:** danh mục Tài liệu tham khảo trong PROPOSAL (chuyển từ PDF, chưa audit đủ thông tin mô tả) và tài liệu tìm thêm phù hợp. **Đầu ra:** khoảng 15–25 bài đối chiếu và Table 2.

- [ ] Thu thập các bài theo năm nhóm: dự báo tín dụng/LR/cây/XGB; hiệu quả/hiệu chuẩn; SHAP/XAI; độ ổn định toàn cục; đánh giá tích hợp.
- [ ] Ưu tiên giai đoạn 2021–2026, bổ sung công trình nền tảng theo yêu cầu §2.5; không biến mốc ưu tiên thành cấm bài cũ.
- [ ] Với mỗi bài, ghi tác giả/năm/nguồn, bộ dữ liệu, mô hình, chỉ số, hiệu chuẩn, khả năng giải thích, độ ổn định và ghi chú giới hạn.
- [ ] Xác minh tên/DOI/thông tin mô tả trước trích dẫn. Đánh dấu phần nào mới đọc tóm tắt, phần nào đã đọc phương pháp/toàn văn.
- [ ] Viết cơ sở lựa chọn ba mô hình và giải thích vì sao ba trục đánh giá trả lời ba RQ; giữ nguyên định hướng đã duyệt.
- [ ] Tạo **Table 2. Tổng hợp so sánh các nghiên cứu liên quan** và gắn nguồn cho các nhận định trong thân bài.

**Nghiệm thu:** có bảng khoảng 15–25 bài phù hợp, đủ cột PDF yêu cầu; các nhận định có nguồn. Việc đọc thêm không tự tạo yêu cầu đổi đề tài hoặc thêm thực nghiệm.

Task 2 có thể làm song song về tiến độ với chuẩn bị dữ liệu.

### Task 3 — Tải dữ liệu, đọc đúng cấu trúc dữ liệu (schema) và lập báo cáo kiểm tra dữ liệu

**Bám PDF:** §3.2; Phụ lục 1. **Tệp:** `data/raw/`, `data/manifest.json`, `docs/data_dictionary.csv`, `docs/data_audit_report.md`, notebook audit.

**Đầu vào:** bộ gốc UCI được chỉ định tại Phụ lục 1 của PROPOSAL, chuyển từ PDF. **Đầu ra:** dữ liệu đọc đúng, từ điển dữ liệu, audit, Table 3 và số liệu Phụ lục.

- [ ] Tải tệp gốc từ UCI theo đường dẫn trong Phụ lục; lưu URL, tên tệp, ngày tải và checksum để định vị phiên bản dữ liệu.
- [ ] Kiểm trang tính/dòng tiêu đề và cách đọc tệp XLS thực tế; không dùng tên cột suy đoán hoặc coi một bản sao trên nguồn khác là dữ liệu gốc mà không ghi nhận.
- [ ] Đối chiếu 30.000 quan sát và 23 biến dự báo; tách ID/nhãn đích; kiểm nhãn 1=vỡ nợ và 0=không vỡ nợ.
- [ ] Lập Từ điển dữ liệu: tên, ý nghĩa, kiểu, miền/mã giá trị, nhóm đặc trưng và ghi chú chưa rõ nghĩa.
- [ ] Kiểm giá trị thiếu, bản ghi/ID trùng và giá trị ngoại lai; kiểm mã EDUCATION, MARRIAGE và PAY. Ghi phát hiện trước khi chọn cách xử lý.
- [ ] Tính tỷ lệ hai lớp từ tệp thực tế, đối chiếu tỷ lệ khoảng 22,12% trong Phụ lục; giải thích chênh lệch nếu có.
- [ ] Soạn **Table 3. Đặc điểm bộ dữ liệu**, **Báo cáo kiểm tra dữ liệu** và số liệu phục vụ **Table 1** trong Phụ lục.

**Kiểm tra có ý nghĩa:** số dòng/cột, ID/nhãn hợp lệ, ánh xạ cột không bị lệch dòng tiêu đề; không lẫn ID hoặc nhãn đích vào biến dự báo. Nếu hiện vật khác mô tả, báo rõ sai khác trước khi khớp, không tự sửa mô tả để khớp.

**Nghiệm thu:** mọi số trong Table 3 truy ra audit; các mã lạ được thống kê, không bị xóa/đổi tùy ý.

### Task 4 — Chốt chia dữ liệu/tiền xử lý và quy trình thực nghiệm cho các lần chạy

**Bám PDF:** §3.1–3.2, §3.8. **Tệp:** `preprocessing.py`, bản kê phân hoạch, `docs/experimental_protocol.md`, Table 4, Figure 1.

**Đầu vào:** audit và quyết định K01–K05. **Đầu ra:** pipeline nhất quán, phân hoạch từng lần chạy và khung quy trình.

- [ ] Chọn/ghi cách xử lý thiếu/trùng/ngoại lai/mã nhóm phân loại dựa trên audit; ghi rõ quy tắc giữ, gộp hoặc loại và lý do. Loại ID khỏi đầu vào mô hình.
- [ ] Xác định chuẩn hóa cho LR khi cần và mã hóa phù hợp; lưu ánh xạ đặc trưng để nối sang SHAP/độ ổn định.
- [ ] Bố trí tập huấn luyện/dò siêu tham số/hiệu chuẩn/tập kiểm tra có phân tầng; lấy 60/20/20 làm định hướng ban đầu như PDF, ghi thiết kế cụ thể và vị trí CV nếu dùng.
- [ ] Khóa số lần chạy/seeds đáp ứng §3.4 và §3.7; lưu bảng seed và danh sách hàng. Các mô hình trong một lần chạy dùng cùng phân hoạch.
- [ ] Làm rõ seed thay đổi yếu tố nào. Nếu các lần đánh giá dùng chia dữ liệu khác nhau, lưu ID tập kiểm tra riêng từng lần chạy; nếu tập kiểm tra cố định, giải thích yếu tố nào được lặp và giữ nguyên.
- [ ] Kiểm tập huấn luyện/hiệu chuẩn/tập kiểm tra theo thiết kế không giao nhau ngoài những tái sử dụng được mô tả trong CV. Nếu nguồn có nhiều hàng cùng khách hàng, xử lý theo đơn vị khách hàng thay vì để rò qua phân hoạch.
- [ ] Tạo **Table 4. Tóm tắt tiền xử lý dữ liệu** và **Figure 1. Khung nghiên cứu đề xuất** đủ các giai đoạn/ba nhánh trong §3.1.

**Làm rõ cách thực thi, không sửa dàn ý:** PDF nêu Tiền xử lý dữ liệu trước Chia dữ liệu ở sơ đồ và cũng yêu cầu kiểm rò rỉ dữ liệu. Giữ các giai đoạn trong khung quy trình; khi chạy, thao tác học tham số từ dữ liệu (chuẩn hóa/điền khuyết/chọn đặc trưng nếu có) chỉ khớp trên phần huấn luyện thích hợp, rồi biến đổi phần khác. Audit cấu trúc dữ liệu (schema)/quy tắc miền được phân biệt với phép biến đổi cần khớp.

**Kiểm tra:** dùng ví dụ tập xác thực có giá trị ngoại lai/nhóm phân loại mới để xác nhận bộ tiền xử lý không học từ tập xác thực/tập kiểm tra; xác nhận nhãn đích không được dùng trong biến đầu vào; bảo đảm cùng đầu vào cho các mô hình trong lần chạy.

**Nghiệm thu:** có bản kê phân hoạch và quy trình thực nghiệm rõ vai trò dữ liệu; pipeline và Table 4 khớp nhau; Figure 1 không che giấu sự khác biệt giữa audit, khớp biến đổi và đánh giá.

### Task 5 — Triển khai và dò siêu tham số đúng ba mô hình

**Bám PDF:** §3.3, §3.8. **Tệp:** `models.py`, cấu hình, sản phẩm lưu mô hình và nhật ký dò siêu tham số.

**Đầu vào:** tập huấn luyện/dò siêu tham số theo quy trình thực nghiệm, pipeline và K04/K05. **Đầu ra:** mô hình đã khớp và cấu hình từng lần chạy.

- [ ] LR: xây phương án cơ sở, chuẩn hóa khi cần, điều chỉnh mức điều chuẩn, khớp và lưu mô hình.
- [ ] Shallow Decision Tree: giới hạn độ sâu, thử `max_depth` và `min_samples_leaf`, kiểm khớp quá mức, lưu cấu hình.
- [ ] XGBoost: dò siêu tham số `max_depth`, `learning_rate`, `n_estimators`, kiểm khớp quá mức, lưu cấu hình/kết quả khớp.
- [ ] Chốt không gian dò siêu tham số, ngân sách, chỉ số lựa chọn và quy tắc xử lý hòa theo K04; không lấy không gian dò siêu tham số bản cũ làm yêu cầu giảng viên.
- [ ] Nếu dùng dừng sớm, ghi tập giám sát và quy trình khớp lại; nếu không dùng, ghi cách chọn số cây. Không mặc định một trong hai chỉ vì kế hoạch cũ từng đề xuất.
- [ ] Dò siêu tham số/tiền xử lý chỉ dùng phần dữ liệu được quy trình thực nghiệm cho phép; không dùng tập kiểm tra để điều chỉnh mô hình.
- [ ] Mỗi lần chạy lưu cấu hình, seed, ID hàng và trạng thái. Nếu dò siêu tham số một lần rồi giữ cấu hình hoặc dò siêu tham số lại mỗi lần chạy, phải ghi rõ thiết kế trước khi so sánh.

**Kiểm tra:** xác suất hữu hạn trong [0,1], ánh xạ lớp đúng, dự báo nối đúng ID; cả ba mô hình dùng cùng phân hoạch trong lần chạy; nhật ký dò siêu tham số không chứa tập kiểm tra như dữ liệu chọn cấu hình.

**Nghiệm thu:** đủ ba mô hình có cấu hình truy lại được; chưa kết luận mô hình thắng từ điểm tập huấn luyện.

### Task 6 — Đánh giá dự báo qua tối thiểu 5 seeds

**Bám PDF:** §3.4; §4.1–4.2. **Tệp:** `evaluation.py`, dự báo và bảng chỉ số, Table 5/Figure 2.

**Đầu vào:** mô hình/phân hoạch theo từng lần chạy, K02/K13. **Đầu ra:** kết quả RQ1 có lặp, trung bình/SD, CI và đường cong.

- [ ] Thực hiện đủ tối thiểu 5 seeds đã ghi trước, với cùng phân hoạch cho ba mô hình trong từng lần chạy.
- [ ] Lưu p_default và nhãn/ID của tập đánh giá theo đúng quy trình thực nghiệm; tính ROC-AUC và Average Precision từng mô hình/lần chạy.
- [ ] Tổng hợp trung bình và SD theo mô hình, ghi số lần chạy thực tế và cách tính SD.
- [ ] Báo khoảng tin cậy phù hợp; xác định rõ CI phản ánh biến thiên nào và lấy mẫu ở đơn vị nào. SD không được tự đổi nhãn thành CI.
- [ ] Vẽ đường ROC và PR; ghi rõ là đường của lần chạy nào, hoặc cách tổng hợp nếu dùng đường trung bình. Không chọn lần chạy đẹp nhất rồi trình bày như đại diện toàn bộ.
- [ ] Tạo **Table 5. So sánh hiệu quả dự báo** và **Figure 2. Đường ROC và Precision-Recall**.
- [ ] Viết nháp §4.2 trả lời RQ1 bằng điểm số và biến thiên giữa các lần chạy.

**Kiểm tra:** chỉ số trên ví dụ nhỏ biết trước; nhận diện nhãn một lớp/NA thay vì tự đặt điểm số; cùng ID hàng khi so sánh ghép cặp. Nếu tập kiểm tra dùng lặp giữa các lần chạy, CI phải giải thích sự phụ thuộc đó; không gọi các lần chạy là bộ dữ liệu độc lập.

**Nghiệm thu:** đủ ≥5 seeds cho cả ba mô hình, có trung bình/SD/CI phù hợp, bảng/đường cong truy ra dự báo. Một lần khớp tham chiếu không thay thế đầu việc này.

### Task 7 — Đánh giá hiệu chuẩn trước và sau hai phương pháp

**Bám PDF:** §3.5; §4.3. **Tệp:** `calibration.py`, `evaluation.py`, sản phẩm lưu hàm hiệu chuẩn, Table 6/Figure 3.

**Đầu vào:** mô hình đã khớp của các lần chạy, các phân hoạch hiệu chuẩn và K06/K07/K13. **Đầu ra:** so sánh gốc (raw)/Platt/Isotonic nhất quán.

- [ ] Ghi cách khớp Platt Scaling và Isotonic Regression, điểm số đầu vào, tập khớp và quy trình lựa chọn nếu có.
- [ ] Khớp hàm hiệu chuẩn bằng dữ liệu được phép; không dùng tập kiểm tra để khớp hoặc lựa chọn phương pháp hiệu chuẩn như PDF đã cấm.
- [ ] Với từng mô hình/lần chạy của lô chạy đánh giá, lưu xác suất trước hiệu chuẩn, sau Platt và sau Isotonic trên cùng tập kiểm tra của lần chạy đó.
- [ ] Tính Brier Score và ECE trước/sau theo cùng quy ước; lưu số khoảng/biên và cách xử lý khoảng rỗng.
- [ ] Vẽ biểu đồ độ tin cậy cho ba mô hình và các trạng thái trước/sau, ghi số mẫu hoặc thông tin hỗ trợ đọc khoảng khi cần.
- [ ] Tổng hợp **Table 6. Kết quả hiệu chuẩn xác suất** và **Figure 3. Biểu đồ độ tin cậy**. Cách dùng lặp theo lô chạy dự báo là tổ chức thực hiện để ba nhánh so sánh nhất quán, không tạo ngưỡng số lần chạy mới ngoài PDF.
- [ ] Viết §4.3: so sánh Platt/Isotonic, đối chiếu mô hình AUC cao nhất với chất lượng hiệu chuẩn, nêu cả trường hợp hiệu chuẩn không cải thiện.

**Kiểm tra:** mô hình gốc không bị khớp lại ngoài thiết kế khi hiệu chuẩn; hàm hiệu chuẩn không chạm tập kiểm tra để khớp/chọn; p_default đúng lớp và ID; Brier/ECE đúng trên ví dụ nhỏ. Không đọc Brier như chỉ chứa hiệu chuẩn, cần diễn giải cùng biểu đồ độ tin cậy/ECE.

**Nghiệm thu:** đủ gốc (raw)/Platt/Isotonic cho ba mô hình theo lô chạy đã định; không thiếu trường hợp bất lợi; kết quả trả lời đúng RQ2.

### Task 8 — Tính SHAP và giải thích toàn cục

**Bám PDF:** §3.6; phần Top-10 trong §4.4. **Tệp:** `explainability.py`, sản phẩm lưu SHAP, Table 7/Figure 4 và biểu đồ mức quan trọng.

**Đầu vào:** mô hình đã khớp/pipeline được chọn theo K08, tập nền/tham chiếu theo K10 và ánh xạ đặc trưng. **Đầu ra:** SHAP/mức quan trọng so sánh được giữa mô hình.

- [ ] Chốt K08/K09: giải thích đối tượng nào, lớp nào, không gian đầu ra nào và bộ giải thích phù hợp cho từng mô hình.
- [ ] Thống nhất không gian đầu ra và tập nền như PDF yêu cầu; nếu dùng khác thuật toán cho từng mô hình, kiểm các đầu ra vẫn trả lời cùng câu hỏi.
- [ ] Chọn/lưu tập nền và tập mẫu được giải thích. Không buộc kích thước tập nền/tham chiếu của bản kế hoạch cũ.
- [ ] Chạy thử trên ít mẫu để kiểm kích thước các trục SHAP, thứ tự đặc trưng, tính cộng khi áp dụng và chi phí thực tế. Nếu bộ giải thích xấp xỉ/ngẫu nhiên, kiểm nhiễu kỹ thuật trước khi gán mọi biến thiên cho mẫu huấn luyện.
- [ ] Tính SHAP và trung bình trị tuyệt đối của giá trị SHAP (Mean Absolute SHAP Values); định nghĩa rõ tập mẫu được lấy trung bình.
- [ ] Xác định Top-10 theo đơn vị đặc trưng đã thống nhất; gom biến đã mã hóa nếu thiết kế chọn gom và ghi công thức.
- [ ] Tạo **Table 7. Mức quan trọng đặc trưng SHAP**, **Figure 4. Biểu đồ tóm tắt SHAP** và **Biểu đồ mức quan trọng đặc trưng SHAP** cho ba mô hình; phân tích khác biệt.

**Kiểm tra:** không nhầm trục lớp với đặc trưng; không so log-odds của mô hình này với xác suất của mô hình khác mà gọi cùng thang đo; tên đặc trưng nối đúng phi; việc gom biến nhất quán giữa bảng/biểu đồ/độ ổn định.

**Nghiệm thu:** có Top-10 và đủ hai loại biểu đồ theo PDF; cách tính/đối tượng SHAP có hồ sơ rõ, chưa coi mức quan trọng là quan hệ nhân quả.

### Task 9 — Đo độ ổn định khi mẫu huấn luyện thay đổi

**Bám PDF:** §3.7; §4.4. **Tệp:** `stability.py`, bản kê mẫu huấn luyện, SHAP/thứ hạng từng lần chạy, Table 8/Figure 5.

**Đầu vào:** K02/K08–K13 và pipeline đã kiểm kỹ thuật. **Đầu ra:** so sánh độ ổn định toàn cục giữa ba mô hình.

- [ ] Ghi rõ cơ chế thay đổi mẫu huấn luyện có kiểm soát và danh sách seeds; dùng tối thiểu 5, khuyến khích 10 theo PDF. Không tự thay bằng yêu cầu 20 bootstrap.
- [ ] Ghi yếu tố giữ nguyên/thay đổi: siêu tham số, dò siêu tham số, tiền xử lý, seed mô hình, tập nền, tính ngẫu nhiên của bộ giải thích. Phân biệt seed lấy mẫu với seed thuật toán.
- [ ] Tạo các mẫu huấn luyện theo cách đã chọn và lưu ID hàng; cùng mẫu/phân hoạch phù hợp cho các mô hình trong một lần chạy.
- [ ] Huấn luyện lại từng mô hình. **Giữ cố định tập tham chiếu để tính SHAP** qua các lần chạy độ ổn định.
- [ ] Tính trung bình trị tuyệt đối của giá trị SHAP (Mean Absolute SHAP Values) từng lần chạy và xếp hạng trên cùng đơn vị đặc trưng.
- [ ] Tính Spearman giữa các lần chạy; tính Jaccard Top-5 và Top-10. Nếu đặc trưng thực tế sau tiền xử lý cần điều chỉnh k, ghi lý do đúng §3.7 và giữ nhất quán.
- [ ] Xử lý đồng hạng/bằng 0/thứ hạng không xác định theo quy tắc ghi trước; không âm thầm biến NA thành 0 hoặc 1.
- [ ] Tổng hợp trung bình và mức độ biến thiên; so sánh cả ba mô hình, đặc trưng thường xuyên ở Top-10 và đặc trưng có thứ hạng thay đổi lớn.
- [ ] Tạo **Table 8. Kết quả độ ổn định giải thích toàn cục**, **Figure 5. So sánh độ ổn định giải thích** và nháp trả lời RQ3.

**Kiểm tra:** mẫu huấn luyện thực sự đổi; ID tham chiếu cố định; thứ hạng/Top-k dùng cùng ánh xạ đặc trưng; các cặp so sánh không bị đếm lặp. Với R lần chạy hợp lệ, có R(R−1)/2 cặp; các cặp dùng chung lần chạy không phải các quan sát độc lập cho suy luận thống kê.

**Nghiệm thu:** đủ số seeds theo PDF, có Spearman và cả Top-5/Top-10 Jaccard (hoặc điều chỉnh k có giải trình như PDF cho phép), trung bình/biến thiên và câu trả lời RQ3. Chỉ đổi random_state của mô hình mà giữ nguyên tập huấn luyện không tự đáp ứng đầu việc này.

### Task 10 — Chạy kiểm tra nhanh (smoke) tích hợp trước lô chạy chính, rồi kiểm bộ kết quả

**Bám PDF:** §3.8 và tính nhất quán ba nhánh. **Tệp:** kiểm thử tích hợp, bản kê lần chạy và bảng đối chiếu sản phẩm lưu.

**Thời điểm:** viết logic/kiểm riêng của Task 3–9 trước; thực hiện phần A dưới đây **trước các lô chạy chính tốn thời gian của Task 6–9**. Phần B làm sau khi đủ kết quả. Thứ tự đầu việc trong tài liệu không có nghĩa chờ chạy xong mới kiểm tích hợp.

**A. Trước lô chạy chính:**

- [ ] Chạy một cấu hình nhỏ để kiểm luồng dữ liệu → tiền xử lý → ba mô hình → chỉ số → hiệu chuẩn → SHAP → độ ổn định → xuất bảng.
- [ ] Xác nhận lần chạy/mô hình/ID hàng/ánh xạ đặc trưng khớp xuyên suốt, hàm hiệu chuẩn không dùng nhầm dữ liệu và dự báo không bị đảo lớp.
- [ ] Kiểm tra nhanh (smoke) ưu tiên bộ dữ liệu kiểm thử giả lập hoặc dữ liệu phát triển theo quy trình thực nghiệm; không dùng tập kiểm tra cuối để điều chỉnh phương pháp. Kiểm tra nhanh (smoke) không được tính thay số seeds của thực nghiệm chính.
- [ ] Kiểm log lỗi/cảnh báo, thời gian chạy/RAM và đường lưu. Chốt các K liên quan trước lô chạy tương ứng.

**B. Sau lô chạy chính:**

- [ ] Kiểm số lần chạy thực tế của từng mô hình/nhánh so với kế hoạch; lần chạy thất bại phải được ghi và xử lý, không chỉ giữ những lần chạy có điểm đẹp.
- [ ] Kiểm Table 5–8/Figure 2–5 lấy dữ liệu từ đúng bản kê và đúng phiên bản quy trình thực nghiệm.
- [ ] Ghi các sai khác so với thiết kế ban đầu và ảnh hưởng tới so sánh; chạy lại phần cần thiết nếu phát hiện lỗi logic.

**Nghiệm thu:** có bằng chứng kiểm tích hợp trước lần chạy chính và audit đầy đủ sau lần chạy chính; không tuyên bố mô hình/chỉ số đúng chỉ vì tệp được tạo thành công.

### Task 11 — Hoàn thiện Kết quả và thảo luận đúng mục 4.1–4.6

**Bám PDF:** toàn bộ mục 4. **Tệp:** bản thảo phần Kết quả/Thảo luận, bảng/hình từ sản phẩm lưu.

- [ ] **4.1:** mô tả phần cứng/phần mềm, dữ liệu sau tiền xử lý, phân bố lớp, cấu hình mô hình, số lần chạy và cách đánh giá thực tế.
- [ ] **4.2:** trả lời RQ1 bằng ROC-AUC/AP và biến thiên; nêu mô hình tốt nhất theo từng tiêu chí khi tiêu chí không đồng thuận.
- [ ] **4.3:** trả lời RQ2 bằng Brier/ECE/biểu đồ trước–sau Platt/Isotonic; nêu trường hợp không cải thiện.
- [ ] **4.4:** trả lời RQ3 bằng Top-10, Spearman/Jaccard và đặc trưng biến động; giải thích đúng loại độ ổn định đã đo.
- [ ] **4.5:** đối chiếu thứ hạng mô hình theo ROC-AUC, AP, Brier, ECE và độ ổn định; phân tích cả sự đồng thuận và đánh đổi. Giữ tên/ý nghĩa **Thảo luận so sánh tích hợp**, không viết như có nhiều bộ dữ liệu.
- [ ] **4.6:** đối chiếu tài liệu nghiên cứu, ý nghĩa hiệu chuẩn/độ ổn định và giới hạn áp dụng thực tế; gắn phát hiện với bảng/hình cụ thể.

**Nghiệm thu:** mọi nhận định có số liệu/nguồn tương ứng; không suy ra quan hệ tổng quát của mọi mô hình từ ba mô hình trên một bộ dữ liệu; không tạo kết quả chỉ để lấp dàn ý.

### Task 12 — Hoàn thiện Kết luận, Tóm tắt, Tài liệu tham khảo và bàn giao

**Bám PDF:** Tóm tắt, §1.4–1.5, §5.1–5.4, Tài liệu tham khảo, Phụ lục 1. **Tệp:** bản báo cáo cuối, README, môi trường/cấu hình/bản lưu trữ.

- [ ] **5.1:** tóm tắt riêng kết quả RQ1, RQ2, RQ3 và phát hiện chung.
- [ ] **5.2:** làm rõ đóng góp đánh giá ba chiều và ý nghĩa của hiệu chuẩn/độ ổn định như dàn ý, dựa trên việc thực sự làm.
- [ ] **5.3:** giữ các giới hạn: một bộ dữ liệu, ba mô hình, nhóm khách hàng/giai đoạn cụ thể, chưa kiểm chứng dữ liệu độc lập, tính công bằng/dịch chuyển phân phối/chi phí chưa đầy đủ.
- [ ] **5.4:** giữ các hướng mở rộng trong PDF; không biến chúng thành điều kiện hoàn thành thực nghiệm chính.
- [ ] Hoàn thiện Tóm tắt sau Kết quả, kiểm sự thống nhất với mục tiêu/phương pháp và những gì đã đo.
- [ ] Hoàn thiện Giới thiệu/bố cục, kiểm tài liệu tham khảo/trích dẫn, Phụ lục và Table 1; giữ bố cục đã duyệt.
- [ ] Bổ sung README hiện có bằng môi trường, dữ liệu, quy trình thực nghiệm, cách chạy từng phần và cách tạo lại bảng/hình sau khi có triển khai thực tế. Lưu mã nguồn/cấu hình theo §3.8.
- [ ] Chạy lại một cấu hình kiểm chứng và tạo lại ít nhất một bảng từ sản phẩm lưu; ghi rõ phần nào đã kiểm, phần nào chưa.

**Nghiệm thu:** người đọc truy được từ RQ → phương pháp → lần chạy → bảng/hình → kết luận; không cần đoán cách chia dữ liệu hoặc cách chọn hàm hiệu chuẩn. Các lỗi trình bày được sửa khi hoàn thiện bài, không thay nội dung khoa học đã chốt một cách ngầm định.

## 7. Trọng tâm rà soát — năm điểm kiểm quan trọng

| Điểm dễ sai | Task chịu trách nhiệm | Kiểm chứng cần có |
|---|---|---|
| XLS dòng tiêu đề/ID/nhãn đích bị đọc sai hoặc lệch hàng | Task 3, 4, 10 | Cấu trúc dữ liệu (schema), ánh xạ lớp, ID hàng và danh sách biến dự báo đúng |
| Rò rỉ dữ liệu hoặc trộn dữ liệu dò siêu tham số/hiệu chuẩn/tập kiểm tra | Task 4, 5, 7, 10 | Bản kê phân hoạch; khớp phép biến đổi đúng tập huấn luyện; hàm hiệu chuẩn không khớp/chọn bằng tập kiểm tra |
| Thiếu số seeds/trung bình/SD/CI của dự báo | Task 1, 6, 10 | ≥5 seeds, chỉ số từng lần chạy, trung bình/SD và CI giải thích đơn vị bất định |
| SHAP khác không gian đầu ra hoặc xếp hạng khác đơn vị đặc trưng | Task 8, 9 | Đầu ra/tập nền/tham chiếu/ánh xạ đặc trưng có hồ sơ và kiểm kỹ thuật |
| Độ ổn định chỉ đổi seed mô hình hoặc đổi luôn tập tham chiếu | Task 9, 10 | Mẫu huấn luyện thực sự đổi, tham chiếu cố định, Spearman và Top-k hợp lệ |

Đây là các tiêu chí nghiệm thu gắn với nội dung PDF, không phải kết quả kiểm thử hiện đã đạt.

## 8. Lộ trình và điểm kiểm tra

Không ấn định hạn chót/ngày chạy vì chưa có lịch và tài nguyên thực tế. Tiến độ theo đầu ra:

| Chặng | Task | Điểm kiểm tra trước khi đi tiếp |
|---|---|---|
| A. Chuẩn bị | 1–3; Task 2 tiếp tục theo tiến độ đọc | Có danh sách kiểm tra, dữ liệu/audit/từ điển dữ liệu và bảng tài liệu nghiên cứu đang hoàn thiện |
| B. Dựng quy trình | 4–5, phần mã nguồn/kiểm nhỏ của 6–9 | Chia dữ liệu và vai trò dữ liệu rõ, đủ ba mô hình, các K liên quan được ghi |
| C. Kiểm tích hợp | Task 10A | Kiểm tra nhanh (smoke) đạt, đủ ghi nhật ký và chi phí pilot phù hợp |
| D. Thực nghiệm chính | Lô chạy của 6–9 | Dự báo ≥5 seeds; độ ổn định ≥5, khuyến khích 10; đủ sản phẩm lưu hiệu chuẩn/SHAP |
| E. Tổng hợp | Task 10B, Task 11 | Đủ Table 2–8/Figure 1–5 và câu trả lời ba RQ |
| F. Hoàn thiện | Task 12 | Tóm tắt/Kết luận/Tài liệu tham khảo/Phụ lục/README khớp kết quả |

Sau chặng A có thể trình bày được bộ dữ liệu và việc cần làm, chưa cần kết luận mô hình nào tốt nhất. Sau chặng C mới chạy lô chạy chính để tránh tốn thời gian với pipeline sai.

## 9. Danh sách kiểm tra bộ bàn giao theo PDF

- [ ] Dàn ý mục 1–5 được giữ nguyên; RQ1–RQ3 đúng nội dung đã duyệt.
- [ ] Khoảng 15–25 bài Tổng quan nghiên cứu liên quan phù hợp và **Table 2**.
- [ ] Bộ dữ liệu/audit/từ điển dữ liệu, **Table 3**, **Table 4**, **Báo cáo kiểm tra dữ liệu**.
- [ ] **Figure 1** thể hiện khung quy trình và ba nhánh đánh giá.
- [ ] Ba mô hình có mã, cấu hình, nhật ký dò siêu tham số/khớp và cùng phân hoạch trong mỗi lần chạy.
- [ ] Dự báo ≥5 seeds, ROC-AUC/AP, trung bình/SD/CI, **Table 5**, **Figure 2**.
- [ ] Platt và Isotonic, Brier/ECE trước–sau, **Table 6**, **Figure 3**; không dùng tập kiểm tra để khớp/chọn hiệu chuẩn.
- [ ] SHAP phù hợp từng mô hình, đầu ra/tập nền thống nhất, Top-10, **Table 7**, **Figure 4** và Biểu đồ mức quan trọng đặc trưng.
- [ ] Độ ổn định ≥5 seeds, khuyến khích 10; đổi tập huấn luyện có kiểm soát; tham chiếu cố định; Spearman/Top-5/Top-10 Jaccard, **Table 8**, **Figure 5**.
- [ ] §4.1–4.6 trả lời ba RQ và so sánh tích hợp trên một bộ dữ liệu.
- [ ] §5.1–5.4, Tóm tắt, Tài liệu tham khảo, Phụ lục 1 và **Table 1** hoàn chỉnh.
- [ ] Môi trường/phiên bản, seeds, quy trình thực nghiệm, toàn bộ mã nguồn/cấu hình và cách chạy lại được lưu.

## 10. Việc bắt đầu ngay khi triển khai

Thực hiện Task 1 và Task 3: lập danh sách kiểm tra theo PDF, tải đúng dữ liệu UCI, đọc đúng dòng tiêu đề/nhãn, lập Từ điển dữ liệu và Báo cáo kiểm tra dữ liệu. Đồng thời bắt đầu Task 2 với tài liệu tham khảo có sẵn trong PDF.

Sau audit mới chốt cách xử lý dữ liệu và thiết kế chia dữ liệu/dò siêu tham số/hiệu chuẩn cụ thể. Không cần làm lại đề cương; cũng chưa cần áp dụng các lựa chọn thêm của kế hoạch cũ.

## 11. Ghi nhận phạm vi bản kế hoạch

Bản này được viết từ bản trích xuất đủ 12 trang của PDF đã rà soát trước đó, đối chiếu từng mục và các sản phẩm dự kiến. Không phải một vòng sửa đề cương hoặc xác lập hướng nghiên cứu mới.

**Ghi chú lịch sử 12/12/2026:** lần lập kế hoạch chỉ tạo PLAN; không sửa PDF, tạo mô-đun, tải dữ liệu, cài môi trường hoặc chạy mô hình.

**Cập nhật 13/12/2026:** bổ sung PROPOSAL, PROGRESS, README và ignore; cập nhật liên kết và trạng thái PLAN. PDF và HTML được giữ nguyên. Đã có mô-đun và cấu trúc pilot; đặc tả main v0.4 cần triển khai/kiểm tiếp. Những câu “kiểm tra”, “tính”, “vẽ”, “chạy” trong danh sách kiểm tra là công việc tương lai, không phải kết quả đã có.
