# Beyond Discrimination — Đề cương nghiên cứu

**Tên đầy đủ:** *Beyond Discrimination: An Empirical Evaluation of Predictive Performance, Probability Calibration, and Explanation Stability in Credit Default Prediction*

**Trạng thái ngày 14/12/2026:** đã đo CV570/dev v0.4 lịch sử và kiểm tích hợp dev v0.6, chưa có kết quả main/test. [Thiết kế v0.6](EXPERIMENTAL_DESIGN.md): owner Item120 duyệt onehot sáu PAY + uniform chung primary RQ1–RQ3, balanced bổ sung RQ1/RQ2 tune riêng theo K04; [phụ lục PAY TRAIN-CV](docs/pay_encoding_cv.md) giữ nguyên. Quyết định sau CV/dev trước test, không suy ra giảng viên duyệt riêng hoặc preregistered trước development. PR #12 đã merge và chủ sở hữu nghiệm thu dev v0.6 theo Item116. Item123 chuẩn bị [bộ chạy và bàn giao](docs/main_run_guide.md). Preregistration, chạy chính và chấm test thật chờ quyết định riêng. Nội dung đề cương bên dưới giữ phạm vi gốc.

Bản Markdown này chuyển nội dung từ dàn ý PDF 12 trang mà chủ sở hữu xác nhận đã được duyệt. Phần diễn giải tiếng Việt giúp người đọc hiểu độc lập; không có nghĩa giảng viên đã duyệt riêng từng diễn giải trong Markdown. PDF gốc `02_Mo_ta.pdf` được giữ cục bộ làm nguồn gốc đối chiếu, không phải tài liệu bắt buộc để hiểu đề cương trên GitHub. Bố cục mục 1–5, phụ lục và số Table/Figure được giữ theo nguồn. Đây là kế hoạch nghiên cứu, không phải bài báo đã có mô hình hoặc kết quả.

Xem [PLAN.md](./PLAN.md) để triển khai 12 đầu việc và ghi các quyết định kỹ thuật còn mở; xem [PROGRESS.md](./PROGRESS.md) để biết những gì thực sự đã làm.

**Tóm tắt định hướng:** Nghiên cứu dự kiến so sánh Logistic Regression, Shallow Decision Tree và XGBoost trên một bộ dữ liệu tín dụng, đồng thời xem xét khả năng phân biệt, chất lượng xác suất và độ ổn định của giải thích toàn cục. ROC-AUC và Average Precision đánh giá khả năng phân biệt; Brier Score, ECE và biểu đồ độ tin cậy đánh giá chất lượng xác suất trước/sau Platt Scaling và Isotonic Regression. SHAP cung cấp thứ hạng đặc trưng, còn Spearman và Top-k Jaccard đo độ ổn định khi thay đổi mẫu huấn luyện. Mục tiêu là tìm bằng chứng về quan hệ và sự đánh đổi giữa ba chiều đánh giá trong cùng điều kiện thực nghiệm.

**Từ khóa:** Dự báo vỡ nợ tín dụng; Học máy; Hiệu quả dự báo; Hiệu chuẩn xác suất; AI có khả năng giải thích; SHAP; Độ ổn định giải thích.

## 1. Giới thiệu

### 1.1. Bối cảnh và động lực nghiên cứu

Dự báo vỡ nợ tín dụng hỗ trợ quản trị rủi ro và đánh giá khách hàng. Mô hình Học máy có thể được đánh giá qua khả năng phân biệt người thuộc lớp vỡ nợ và không vỡ nợ, nhưng một thứ hạng dự báo tốt chưa đủ để kết luận xác suất dự báo đáng tin cậy. Nghiên cứu vì vậy xem xét thêm hiệu chuẩn xác suất và vai trò của giải thích mô hình.

Khi mẫu huấn luyện thay đổi, thứ hạng các đặc trưng quan trọng từ SHAP cũng cần được kiểm tra tính nhất quán. Động lực của đề tài là đánh giá mô hình theo cả khả năng phân biệt, độ tin cậy xác suất và độ ổn định giải thích để hỗ trợ thảo luận lựa chọn mô hình đầy đủ hơn.

### 1.2. Vấn đề và khoảng trống nghiên cứu

Vấn đề nghiên cứu là liệu các mô hình có khả năng phân biệt tốt hơn cũng cung cấp xác suất đáng tin cậy hơn và giải thích ổn định hơn hay không. Phần Tổng quan nghiên cứu liên quan sẽ đối chiếu các nghiên cứu về hiệu quả phân loại, hiệu chuẩn, SHAP trong chấm điểm tín dụng và độ ổn định giải thích để làm rõ nhu cầu đánh giá đồng thời ba chiều trong một quy trình thống nhất.

Đây là **định hướng khoảng trống cần được kiểm chứng bằng tổng quan tài liệu**, chưa phải kết luận rằng chưa có công trình tương tự. Không tuyên bố nghiên cứu là đầu tiên hoặc đã chứng minh tính mới.

### 1.3. Mục tiêu và câu hỏi nghiên cứu

Mục tiêu tổng quát là xây dựng đánh giá thực nghiệm ba chiều cho ba mô hình trên cùng bộ dữ liệu. Các mục tiêu cụ thể là so sánh khả năng phân biệt; đánh giá xác suất trước/sau hiệu chuẩn; đo độ ổn định của giải thích SHAP khi thay đổi mẫu huấn luyện; và phân tích tích hợp kết quả.

Ba RQ dưới đây là bản dịch tiếng Việt từ nguồn, không phải cách đặt câu hỏi mới được phê duyệt:

1. **RQ1:** Logistic Regression, Shallow Decision Tree và XGBoost có khả năng phân biệt trong dự báo như thế nào khi so sánh với nhau?
2. **RQ2:** Các mô hình có khả năng phân biệt trong dự báo tốt hơn có đồng thời đưa ra xác suất được hiệu chuẩn tốt hơn không, và các kỹ thuật hiệu chuẩn sau huấn luyện ảnh hưởng như thế nào đến độ tin cậy của xác suất?
3. **RQ3:** Giải thích đặc trưng toàn cục bằng SHAP ổn định đến mức nào qua các mẫu huấn luyện lặp lại, và độ ổn định giải thích khác nhau như thế nào giữa các mô hình được đánh giá?

<a id="rq-original-english"></a>
<details>
<summary>Nguyên văn ba câu hỏi nghiên cứu bằng tiếng Anh (nguồn đối chiếu)</summary>

Ba câu dưới đây giữ nguyên văn nguồn, chỉ nối các dòng bị ngắt khi trích xuất. Bản dịch tiếng Việt phía trên không thay đổi nội dung hoặc trạng thái phê duyệt của RQ.

1. **RQ1:** How do Logistic Regression, Shallow Decision Tree, and XGBoost compare in terms of predictive discrimination?
2. **RQ2:** Do models with stronger predictive discrimination also provide better-calibrated probabilities, and how do post-hoc calibration techniques affect probability reliability?
3. **RQ3:** How stable are SHAP-based global feature explanations across repeated training samples, and how does explanation stability differ among the evaluated models?

</details>

Diễn giải: RQ1 so sánh khả năng phân biệt; RQ2 xem quan hệ giữa khả năng phân biệt và hiệu chuẩn cùng tác động của hiệu chuẩn hậu nghiệm; RQ3 so sánh độ ổn định của giải thích toàn cục giữa các lần thay mẫu huấn luyện và giữa các mô hình.

### 1.4. Đóng góp nghiên cứu

Ba đóng góp **dự kiến**, cần được chứng minh bằng thực nghiệm và đối chiếu tài liệu nghiên cứu:

1. Xây dựng quy trình đánh giá kết hợp Hiệu quả dự báo, Hiệu chuẩn xác suất và Độ ổn định giải thích.
2. Cung cấp bằng chứng thực nghiệm so sánh Logistic Regression, Shallow Decision Tree và XGBoost trên cùng một bộ dữ liệu, theo quy trình đánh giá nhất quán.
3. Phân tích sự đánh đổi giữa khả năng phân biệt, độ tin cậy của xác suất và tính ổn định của lời giải thích.

### 1.5. Bố cục bài báo

Bài báo dự kiến gồm Giới thiệu (mục 1), Tổng quan nghiên cứu liên quan (mục 2), Phương pháp nghiên cứu (mục 3), Kết quả thực nghiệm và thảo luận (mục 4), Kết luận và hướng phát triển (mục 5), Tài liệu tham khảo và Phụ lục 1. Tóm tắt sẽ hoàn thiện sau khi có kết quả thực tế.

## 2. Tổng quan nghiên cứu liên quan

### 2.1. Học máy trong dự báo vỡ nợ tín dụng

Tổng quan các nghiên cứu dùng Logistic Regression, Decision Tree và XGBoost trong dự báo rủi ro tín dụng; phân tích ưu/nhược điểm và cơ sở lựa chọn ba mô hình của đề tài.

### 2.2. Hiệu quả dự báo và hiệu chuẩn xác suất

Tổng hợp cách sử dụng ROC-AUC và Average Precision (AP); giới thiệu Brier Score, Expected Calibration Error (ECE), biểu đồ độ tin cậy, Platt Scaling và Isotonic Regression; đối chiếu quan hệ giữa khả năng phân biệt và chất lượng xác suất.

### 2.3. Trí tuệ nhân tạo có khả năng giải thích trong chấm điểm tín dụng

Tổng quan XAI trong chấm điểm tín dụng và SHAP; phân biệt giải thích cục bộ/toàn cục; trình bày trung bình trị tuyệt đối của giá trị SHAP (Mean Absolute SHAP Values) cho mức quan trọng toàn cục và các hạn chế khi diễn giải dữ liệu tài chính.

### 2.4. Độ ổn định giải thích toàn cục

Phân biệt độ ổn định dự báo với độ ổn định giải thích. Trình bày Tương quan thứ hạng Spearman để so thứ hạng đặc trưng và Độ tương đồng Jaccard Top-k để đo giao nhau của nhóm quan trọng nhất khi mẫu huấn luyện thay đổi.

### 2.5. Khoảng trống nghiên cứu và phân tích so sánh

Dự kiến tổng hợp **khoảng 15–25 bài phù hợp**, ưu tiên **2021–2026**, bổ sung công trình nền tảng quan trọng. Đối chiếu theo bộ dữ liệu, mô hình, chỉ số, hiệu chuẩn, khả năng giải thích và độ ổn định; phân tích giới hạn và vị trí đóng góp dự kiến. Danh mục Tài liệu tham khảo bên dưới là nguồn ban đầu, chưa thay thế việc đọc và tổng hợp này.

**Sản phẩm dự kiến:** Table 2. Tổng hợp so sánh các nghiên cứu liên quan.

## 3. Phương pháp nghiên cứu

### 3.1. Khung nghiên cứu tổng thể

Quy trình dự kiến: Thu thập dữ liệu → Kiểm tra dữ liệu → Tiền xử lý dữ liệu → Chia dữ liệu → Các mô hình học máy → ba nhánh đánh giá RQ1/RQ2/RQ3 → Phân tích so sánh tích hợp. Ba nhánh gồm Đánh giá hiệu quả dự báo, Đánh giá hiệu chuẩn xác suất, và Phân tích khả năng giải thích bằng SHAP → Đánh giá độ ổn định giải thích toàn cục.

**Sản phẩm dự kiến:** Figure 1. Khung nghiên cứu đề xuất. Các phép biến đổi cần học tham số sẽ chỉ khớp trên phần huấn luyện thích hợp để tránh rò rỉ dữ liệu; sơ đồ giai đoạn không cho phép học tiền xử lý từ tập kiểm tra.

### 3.2. Mô tả và tiền xử lý dữ liệu

Phạm vi là **một bộ dữ liệu: Default of Credit Card Clients**, từ UCI Machine Learning Repository. Theo mô tả nguồn, dữ liệu dự kiến có **30.000 quan sát, 23 biến dự báo**, nhãn đích `default payment next month`; **1 = vỡ nợ, 0 = không vỡ nợ**. Các số này và tỷ lệ vỡ nợ khoảng 22,12% là thông tin mô tả cần kiểm lại khi audit, chưa phải thống kê đã đo trong dự án.

Cần tải bản gốc, kiểm trang tính/dòng tiêu đề, xây Từ điển dữ liệu, kiểm giá trị thiếu, bản ghi trùng, giá trị ngoại lai, phân bố lớp và các mã có khả năng bất thường trong EDUCATION, MARRIAGE và PAY. Loại ID khỏi biến dự báo, kiểm nguy cơ rò rỉ dữ liệu, xây tiền xử lý nhất quán và chia dữ liệu phân tầng theo nhãn.

**60% tập huấn luyện / 20% Xác thực–Hiệu chuẩn / 20% tập kiểm tra là định hướng ban đầu**, không phải tỷ lệ bắt buộc. Cần bố trí vai trò dò siêu tham số và hiệu chuẩn phù hợp hoặc dùng kiểm định chéo để tránh dùng chung dữ liệu cho các quyết định không độc lập.

**Sản phẩm dự kiến:** Table 3. Đặc điểm bộ dữ liệu; Table 4. Tóm tắt tiền xử lý dữ liệu; Báo cáo kiểm tra dữ liệu.

### 3.3. Các mô hình học máy

| Mô hình | Việc dự kiến thực hiện |
|---|---|
| Logistic Regression | Phương án cơ sở; chuẩn hóa khi cần; điều chỉnh mức điều chuẩn; khớp và lưu mô hình |
| Shallow Decision Tree | Giới hạn độ sâu; thử max_depth và min_samples_leaf; kiểm khớp quá mức; lưu cấu hình |
| XGBoost | Tối ưu max_depth, learning_rate, n_estimators; kiểm khớp quá mức; lưu cấu hình và kết quả khớp |

Trong mỗi lần chạy, ba mô hình dùng **cùng phân hoạch dữ liệu** để so sánh. Không gian dò siêu tham số, ngân sách dò siêu tham số và cách dùng dừng sớm còn mở, cần ghi trong quy trình thực nghiệm trước giai đoạn tương ứng.

### 3.4. Đánh giá hiệu quả dự báo

Tính **ROC-AUC và Average Precision**, vẽ đường ROC và đường Precision-Recall. Đánh giá dự báo qua **tối thiểu 5 seeds ngẫu nhiên**, báo cáo **trung bình, SD và khoảng tin cậy phù hợp** cùng số lần chạy thực tế. So sánh ba mô hình dựa trên điểm số và biến thiên, chưa định trước mô hình thắng.

**Sản phẩm dự kiến:** Table 5. So sánh hiệu quả dự báo; Figure 2. Đường ROC và Precision-Recall.

### 3.5. Đánh giá hiệu chuẩn xác suất

Tính **Brier Score, ECE và biểu đồ độ tin cậy** trước hiệu chuẩn; áp dụng **cả Platt Scaling và Isotonic Regression**; tính lại chỉ số và so sánh trước/sau. Phân tích quan hệ với khả năng phân biệt và nêu cả trường hợp hiệu chuẩn không cải thiện.

**Không dùng tập kiểm tra để huấn luyện hoặc lựa chọn phương pháp hiệu chuẩn.** Cách khớp hàm hiệu chuẩn, điểm số đầu vào, phần dữ liệu khớp và cách tính ECE cần được ghi rõ trong quy trình thực nghiệm; chưa chốt số khoảng hoặc cách chia khoảng.

**Sản phẩm dự kiến:** Table 6. Kết quả hiệu chuẩn xác suất; Figure 3. Biểu đồ độ tin cậy.

### 3.6. Phân tích khả năng giải thích bằng SHAP

Chọn phương pháp tính SHAP phù hợp từng mô hình; **thống nhất không gian đầu ra và dữ liệu nền**. Tính Giá trị SHAP và **trung bình trị tuyệt đối của giá trị SHAP (Mean Absolute SHAP Values)**, xác định **Top-10** đặc trưng, vẽ **Biểu đồ tóm tắt SHAP** và **Biểu đồ mức quan trọng đặc trưng SHAP**, phân tích khác biệt giữa ba mô hình.

Đối tượng giải thích trước/sau hiệu chuẩn, thuật toán bộ giải thích, kích thước tập nền và tập tham chiếu còn mở; không mặc định một bộ giải thích cho mọi mô hình. Mức quan trọng đặc trưng không được diễn giải thành quan hệ nhân quả.

**Sản phẩm dự kiến:** Table 7. Mức quan trọng đặc trưng SHAP; Figure 4. Biểu đồ tóm tắt SHAP; Biểu đồ mức quan trọng đặc trưng.

### 3.7. Đánh giá độ ổn định giải thích toàn cục

Thay đổi mẫu huấn luyện có kiểm soát và huấn luyện lại từng mô hình với **tối thiểu 5 seeds ngẫu nhiên, khuyến khích 10 seeds**. **Giữ cố định tập tham chiếu để tính SHAP** giữa các lần chạy. Tính trung bình trị tuyệt đối của giá trị SHAP (Mean Absolute SHAP Values), xếp hạng đặc trưng và đo **Tương quan thứ hạng Spearman, Độ tương đồng Jaccard Top-5, Độ tương đồng Jaccard Top-10**. Tổng hợp trung bình và mức độ biến thiên; so sánh giữa ba mô hình và nhận diện thứ hạng biến động nhiều.

Top-5 và Top-10 là dự kiến với 23 biến dự báo ban đầu. Điều chỉnh k theo số đặc trưng thực tế sau tiền xử lý nếu cần và tổng hợp các biến mã hóa nhất quán. Cơ chế thay mẫu huấn luyện và cách tổng hợp bất định phải được xác định trong quy trình thực nghiệm; chỉ đổi seed thuật toán khi giữ nguyên mẫu huấn luyện chưa thể hiện đầy đủ yêu cầu thay mẫu.

**Sản phẩm dự kiến:** Table 8. Kết quả độ ổn định giải thích toàn cục; Figure 5. So sánh độ ổn định giải thích.

### 3.8. Thiết kế thực nghiệm và quy trình đánh giá

Ghi phần cứng/phần mềm, phiên bản Python, scikit-learn, XGBoost và SHAP; phương pháp chia dữ liệu, dò siêu tham số, seeds, hiệu chuẩn, tính SHAP, chỉ số, tổng hợp/so sánh; lưu toàn bộ mã và cấu hình để tái lập.

**Quy trình thực nghiệm chưa khóa.** PLAN phân biệt yêu cầu đã có trong dàn ý, cách tổ chức thực hiện và K01–K13 còn mở: chia dữ liệu/vai trò; bảng seed; tiền xử lý; dò siêu tham số; dừng sớm; hiệu chuẩn; ECE; đối tượng/đầu ra SHAP; bộ giải thích; tập nền/tham chiếu; thay mẫu huấn luyện; ánh xạ đặc trưng/Top-k/đồng hạng; CI và tổng hợp. Không tự đặt 20 bootstrap, bắt buộc dừng sớm hoặc PermutationExplainer. Các quyết định sẽ được ghi trước giai đoạn liên quan, dựa trên audit và kiểm kỹ thuật, không dựa trên lựa chọn điểm tập kiểm tra thuận lợi.

## 4. Kết quả thực nghiệm và thảo luận

Mục này là **bố cục cần hoàn thiện sau thực nghiệm**, chưa có số liệu hoặc kết luận để điền.

| Mục | Nội dung dự kiến |
|---|---|
| 4.1. Thiết lập thực nghiệm | Môi trường, dữ liệu sau tiền xử lý, phân bố lớp, cấu hình ba mô hình, số lần chạy và phương pháp đánh giá thực tế |
| 4.2. RQ1 — So sánh hiệu quả dự báo | ROC-AUC/AP, biến thiên và so sánh khả năng phân biệt để trả lời RQ1 |
| 4.3. RQ2 — Phân tích hiệu chuẩn xác suất | Brier/ECE/biểu đồ trước–sau; Platt/Isotonic; kiểm tra mô hình có khả năng phân biệt tốt nhất có hiệu chuẩn tốt nhất không |
| 4.4. RQ3 — Phân tích độ ổn định giải thích toàn cục | Top-10, Spearman, Top-k Jaccard; so độ ổn định và đặc trưng đổi hạng để trả lời RQ3 |
| 4.5. Thảo luận so sánh tích hợp | Đối chiếu thứ hạng theo ROC-AUC, AP, Brier, ECE, độ ổn định; phân tích đồng thuận, không nhất quán và đánh đổi trên **một bộ dữ liệu** |
| 4.6. Ý nghĩa nghiên cứu và thảo luận | Đối chiếu tài liệu nghiên cứu, ý nghĩa hiệu chuẩn/độ ổn định, giới hạn ứng dụng và các phát hiện được bằng chứng hỗ trợ |

## 5. Kết luận và hướng phát triển

### 5.1. Tóm tắt phát hiện chính

Sau thực nghiệm, tóm tắt riêng RQ1, RQ2, RQ3 và phát hiện chung. Hiện chưa có phát hiện.

### 5.2. Đóng góp nghiên cứu và ý nghĩa thực tiễn

Đánh giá đóng góp thực tế của quy trình ba chiều, giá trị của hiệu chuẩn và độ ổn định giải thích trong đánh giá/lựa chọn mô hình dự báo vỡ nợ tín dụng. Mức đóng góp phải phù hợp với bằng chứng thu được.

### 5.3. Giới hạn nghiên cứu

Giới hạn dự kiến: một bộ dữ liệu, ba mô hình; dữ liệu phản ánh nhóm khách hàng và giai đoạn lịch sử cụ thể; chưa kiểm chứng khả năng khái quát hóa trên dữ liệu độc lập; chưa đánh giá đầy đủ tính công bằng, dịch chuyển phân phối theo thời gian và chi phí ra quyết định.

### 5.4. Hướng nghiên cứu tiếp theo

Mở rộng bộ dữ liệu và mô hình; đánh giá độ ổn định theo thời gian; nghiên cứu tính công bằng, tính vững; bổ sung đánh giá theo chi phí và rủi ro quyết định. Các hướng này không tự trở thành thực nghiệm chính của đề tài hiện tại.

## Tài liệu tham khảo — danh mục từ PDF, chưa audit đủ thông tin mô tả

Danh mục dưới đây bảo toàn nội dung của 20 mục trong PDF, chỉ nối dòng để đọc Markdown. **Chưa xác minh đầy đủ tác giả, năm, tên, nơi công bố, DOI và tính phù hợp; không gắn nhãn trích dẫn đã xác minh.** Các mục thiếu thông tin mô tả giữ nguyên mức thông tin của nguồn, không điền bằng suy đoán. Task 2 sẽ đọc/đối chiếu và hoàn thiện danh mục tài liệu tham khảo trước khi dùng trong bản báo cáo khoa học.

1. Machine Learning Powered Financial Credit Scoring: A Systematic Literature Review. (2025). Artificial Intelligence Review. https://doi.org/10.1007/s10462-025-11416-2

2. Explainable Machine Learning in Credit Risk Management. (2021). Computational Economics. https://doi.org/10.1007/s10614-020-10042-0

3. Evaluating AI-Driven Credit Scoring Models Versus Traditional Statistical Techniques. (2026). Discover Artificial Intelligence. https://doi.org/10.1007/s44163-025-00772-1

4. A Machine Learning-Based Credit Risk Prediction Engine System Using a Stacked Classifier and a Filter-Based Feature Selection Method. (2024). Journal of Big Data. https://doi.org/10.1186/s40537-024-00882-0

5. Machine Learning Techniques for Default Prediction: An Application to Small Italian Companies. (2024). Risk Management. https://doi.org/10.1057/s41283-023-00132-2

6. Comparison of the Impact of Dimensionality Reduction and Data Splitting on Classification Performance in Credit Risk Assessment. (2024). Artificial Intelligence Review. https://doi.org/10.1007/s10462-024-10904-1

7. Two-Stage Credit Scoring Using Bayesian Approach. (2022). Journal of Big Data. https://doi.org/10.1186/s40537-022-00665-5

8. Prediction of Bank Credit Worthiness Through Credit Risk Analysis: An Explainable Machine Learning Study. (2025). Annals of Operations Research. https://doi.org/10.1007/s10479-024-06134-x

9. Classifier Calibration: A Survey on How to Assess and Improve Predicted Class Probabilities. (2023). Machine Learning. https://doi.org/10.1007/s10994-023-06336-7

10. Niculescu-Mizil, A., & Caruana, R. (2005). Obtaining calibrated probabilities from boosting. Proceedings of the Conference on Uncertainty in Artificial Intelligence.

11. Niculescu-Mizil, A., & Caruana, R. (2005). Predicting good probabilities with supervised learning. Proceedings of the International Conference on Machine Learning.

12. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. Proceedings of the 34th International Conference on Machine Learning. https://proceedings.mlr.press/v70/guo17a.html

13. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30. https://arxiv.org/abs/1705.07874

14. Arrieta, A. B., et al. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion. https://doi.org/10.1016/j.inffus.2019.12.012

15. Lessmann, S., Baesens, B., Seow, H.-V., & Thomas, L. C. (2015). Benchmarking state-of-the-art classification algorithms for credit scoring: An update of research. European Journal of Operational Research, 247(1), 124-136. https://doi.org/10.1016/j.ejor.2015.05.030

16. Moscato, V., Picariello, A., & Sperlí, G. (2021). A benchmark of machine learning approaches for credit score prediction. Expert Systems with Applications, 165, 113986. https://doi.org/10.1016/j.eswa.2020.113986

17. Bequé, A., Coussement, K., Gayler, R., & Lessmann, S. (2017). Approaches for credit scorecard calibration: An empirical analysis. Knowledge-Based Systems, 134, 213-227. https://doi.org/10.1016/j.knosys.2017.07.034

18. Bueff, A. C., et al. (2022). Machine learning interpretability for a stress scenario generation in credit scoring based on counterfactuals. Expert Systems with Applications, 202, 117271. https://doi.org/10.1016/j.eswa.2022.117271

19. Ballegeer, M., Bogaert, M., & Benoit, D. F. (2025). Evaluating the stability of model explanations in instance-dependent cost-sensitive credit scoring. European Journal of Operational Research, 326(3), 630-640. https://doi.org/10.1016/j.ejor.2025.05.039

20. Nallakaruppan, M. K., et al. (2024). An explainable AI framework for credit evaluation and analysis. Applied Soft Computing, 153, 111307.

## Phụ lục 1: Bộ dữ liệu — Default of Credit Card Clients

### A1. Nguồn dữ liệu

- **Bộ dữ liệu:** Default of Credit Card Clients.
- **Nguồn:** UCI Machine Learning Repository.
- **URL bộ dữ liệu:** [Trang dữ liệu UCI](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients).
- **Tệp dữ liệu gốc:** `default of credit card clients.xls`.

Đây là thông tin từ đề cương, chưa phải bằng chứng đã tải và kiểm dữ liệu trong dự án.

### A2. Đặc điểm bộ dữ liệu

**Table 1. Đặc điểm bộ dữ liệu** — thông tin mô tả dự kiến từ nguồn, cần đối chiếu bằng audit:

| Đặc điểm | Mô tả |
|---|---|
| Số quan sát | 30,000 |
| Số biến dự báo | 23 |
| Loại bài toán | Phân loại nhị phân |
| Biến đích | `default payment next month` |
| Lớp dương (1) | Khách hàng vỡ nợ thanh toán trong tháng tiếp theo |
| Lớp âm (0) | Khách hàng không thuộc lớp vỡ nợ |
| Tỷ lệ vỡ nợ | Khoảng 22.12% |

### A3. Nhóm đặc trưng

1. Hạn mức tín dụng.
2. Thông tin nhân khẩu học.
3. Trạng thái trả nợ.
4. Số tiền trên sao kê hóa đơn.
5. Số tiền thanh toán trước đó.

Table 1 ở phụ lục và Table 3 trong Phương pháp được giữ riêng như dàn ý, không gộp hoặc đánh lại số.

## Danh mục sản phẩm dự kiến để đối chiếu

Các bảng/hình dưới đây chưa phải sản phẩm lưu đã tạo hoặc kết quả đã có.

| Số | Tên theo dàn ý | Mục |
|---|---|---|
| Table 1 | Đặc điểm bộ dữ liệu | Phụ lục 1 |
| Table 2 | Tổng hợp so sánh các nghiên cứu liên quan | 2.5 |
| Table 3 | Đặc điểm bộ dữ liệu | 3.2 |
| Table 4 | Tóm tắt tiền xử lý dữ liệu | 3.2 |
| Table 5 | So sánh hiệu quả dự báo | 3.4 |
| Table 6 | Kết quả hiệu chuẩn xác suất | 3.5 |
| Table 7 | Mức quan trọng đặc trưng SHAP | 3.6 |
| Table 8 | Kết quả độ ổn định giải thích toàn cục | 3.7 |
| Figure 1 | Khung nghiên cứu đề xuất | 3.1 |
| Figure 2 | Đường ROC và Precision-Recall | 3.4 |
| Figure 3 | Biểu đồ độ tin cậy | 3.5 |
| Figure 4 | Biểu đồ tóm tắt SHAP | 3.6 |
| Figure 5 | So sánh độ ổn định giải thích | 3.7 |

Báo cáo kiểm tra dữ liệu và Biểu đồ mức quan trọng đặc trưng SHAP cũng là sản phẩm yêu cầu. Hồ sơ quy trình thực nghiệm, mã nguồn/cấu hình và sản phẩm lưu tái lập sẽ được xây trong các đầu việc của PLAN.
