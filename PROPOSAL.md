# Beyond Discrimination — Đề cương nghiên cứu

**Tên đầy đủ:** *Beyond Discrimination: An Empirical Evaluation of Predictive Performance, Probability Calibration, and Explanation Stability in Credit Default Prediction*

**Trạng thái ngày 13/12/2026:** đề cương và chuẩn bị tài liệu; chưa có kết quả thực nghiệm trong dự án.

Bản Markdown này chuyển nội dung từ dàn ý PDF 12 trang mà chủ sở hữu xác nhận đã được duyệt. Phần diễn giải tiếng Việt giúp người đọc hiểu độc lập; không có nghĩa giảng viên đã duyệt riêng từng diễn giải trong Markdown. PDF gốc `02_Mo_ta.pdf` được giữ local làm provenance, không phải tài liệu bắt buộc để hiểu đề cương trên GitHub. Bố cục mục 1–5, phụ lục và số Table/Figure được giữ theo nguồn. Đây là kế hoạch nghiên cứu, không phải bài báo đã có mô hình hoặc kết quả.

Xem [PLAN.md](./PLAN.md) để triển khai 12 task và ghi các quyết định kỹ thuật còn mở; xem [PROGRESS.md](./PROGRESS.md) để biết những gì thực sự đã làm.

**Tóm tắt định hướng:** Nghiên cứu dự kiến so sánh Logistic Regression, Shallow Decision Tree và XGBoost trên một bộ dữ liệu tín dụng, đồng thời xem xét khả năng phân biệt, chất lượng xác suất và độ ổn định của giải thích toàn cục. ROC-AUC và Average Precision đánh giá discrimination; Brier Score, ECE và reliability diagrams đánh giá chất lượng xác suất trước/sau Platt Scaling và Isotonic Regression. SHAP cung cấp thứ hạng đặc trưng, còn Spearman và Top-k Jaccard đo độ ổn định khi thay đổi mẫu huấn luyện. Mục tiêu là tìm bằng chứng về quan hệ và sự đánh đổi giữa ba chiều đánh giá trong cùng điều kiện thực nghiệm.

**Từ khóa:** Credit Default Prediction; Machine Learning; Predictive Performance; Probability Calibration; Explainable AI; SHAP; Explanation Stability.

## 1. Introduction

### 1.1. Research Background and Motivation

Dự báo vỡ nợ tín dụng hỗ trợ quản trị rủi ro và đánh giá khách hàng. Mô hình Machine Learning có thể được đánh giá qua khả năng phân biệt người thuộc lớp default và non-default, nhưng một thứ hạng dự báo tốt chưa đủ để kết luận xác suất dự báo đáng tin cậy. Nghiên cứu vì vậy xem xét thêm probability calibration và vai trò của giải thích mô hình.

Khi mẫu huấn luyện thay đổi, thứ hạng các đặc trưng quan trọng từ SHAP cũng cần được kiểm tra tính nhất quán. Động lực của đề tài là đánh giá mô hình theo cả discrimination, độ tin cậy xác suất và explanation stability để hỗ trợ thảo luận lựa chọn mô hình đầy đủ hơn.

### 1.2. Research Problem and Research Gap

Vấn đề nghiên cứu là liệu các mô hình có khả năng phân biệt tốt hơn cũng cung cấp xác suất đáng tin cậy hơn và giải thích ổn định hơn hay không. Phần Related Work sẽ đối chiếu các nghiên cứu về hiệu quả phân loại, calibration, SHAP trong credit scoring và explanation stability để làm rõ nhu cầu đánh giá đồng thời ba chiều trong một quy trình thống nhất.

Đây là **định hướng khoảng trống cần được kiểm chứng bằng tổng quan tài liệu**, chưa phải kết luận rằng chưa có công trình tương tự. Không tuyên bố nghiên cứu là đầu tiên hoặc đã chứng minh tính mới.

### 1.3. Research Objectives and Research Questions

Mục tiêu tổng quát là xây dựng đánh giá thực nghiệm ba chiều cho ba mô hình trên cùng dataset. Các mục tiêu cụ thể là so sánh khả năng phân biệt; đánh giá xác suất trước/sau hiệu chuẩn; đo độ ổn định của giải thích SHAP khi thay đổi mẫu Training; và phân tích tích hợp kết quả.

Ba RQ dưới đây giữ nguyên văn tiếng Anh trong nguồn, chỉ nối các dòng bị ngắt khi trích xuất:

1. **RQ1:** How do Logistic Regression, Shallow Decision Tree, and XGBoost compare in terms of predictive discrimination?
2. **RQ2:** Do models with stronger predictive discrimination also provide better-calibrated probabilities, and how do post-hoc calibration techniques affect probability reliability?
3. **RQ3:** How stable are SHAP-based global feature explanations across repeated training samples, and how does explanation stability differ among the evaluated models?

Diễn giải: RQ1 so sánh discrimination; RQ2 xem quan hệ giữa discrimination và calibration cùng tác động của hiệu chuẩn hậu nghiệm; RQ3 so sánh độ ổn định của giải thích toàn cục giữa các lần thay mẫu huấn luyện và giữa các mô hình.

### 1.4. Research Contributions

Ba đóng góp **dự kiến**, cần được chứng minh bằng thực nghiệm và đối chiếu literature:

1. Xây dựng quy trình đánh giá kết hợp Predictive Performance, Probability Calibration và Explanation Stability.
2. Cung cấp bằng chứng thực nghiệm so sánh Logistic Regression, Shallow Decision Tree và XGBoost trên cùng một bộ dữ liệu, theo quy trình đánh giá nhất quán.
3. Phân tích sự đánh đổi giữa khả năng phân biệt, độ tin cậy của xác suất và tính ổn định của lời giải thích.

### 1.5. Organization of the Paper

Bài báo dự kiến gồm Introduction (mục 1), Related Work (mục 2), Research Methodology (mục 3), Experimental Results and Discussion (mục 4), Conclusion and Future Work (mục 5), References và Appendix 1. Abstract sẽ hoàn thiện sau khi có kết quả thực tế.

## 2. Related Work

### 2.1. Machine Learning for Credit Default Prediction

Tổng quan các nghiên cứu dùng Logistic Regression, Decision Tree và XGBoost trong dự báo rủi ro tín dụng; phân tích ưu/nhược điểm và cơ sở lựa chọn ba mô hình của đề tài.

### 2.2. Predictive Performance and Probability Calibration

Tổng hợp cách sử dụng ROC-AUC và Average Precision (AP); giới thiệu Brier Score, Expected Calibration Error (ECE), reliability diagrams, Platt Scaling và Isotonic Regression; đối chiếu quan hệ giữa discrimination và chất lượng xác suất.

### 2.3. Explainable Artificial Intelligence in Credit Scoring

Tổng quan XAI trong credit scoring và SHAP; phân biệt local/global explanation; trình bày Mean Absolute SHAP Values cho global importance và các hạn chế khi diễn giải dữ liệu tài chính.

### 2.4. Global Explanation Stability

Phân biệt prediction stability với explanation stability. Trình bày Spearman Rank Correlation để so thứ hạng đặc trưng và Top-k Jaccard Similarity để đo giao nhau của nhóm quan trọng nhất khi mẫu huấn luyện thay đổi.

### 2.5. Research Gap and Comparative Analysis

Dự kiến tổng hợp **khoảng 15–25 bài phù hợp**, ưu tiên **2021–2026**, bổ sung công trình nền tảng quan trọng. Đối chiếu theo dataset, models, metrics, calibration, explainability và stability; phân tích giới hạn và vị trí đóng góp dự kiến. Danh mục References bên dưới là nguồn ban đầu, chưa thay thế việc đọc và tổng hợp này.

**Sản phẩm dự kiến:** Table 2. Comparative Summary of Related Studies.

## 3. Research Methodology

### 3.1. Overall Research Framework

Quy trình dự kiến: Dataset Collection → Data Audit → Data Preprocessing → Data Splitting → Machine Learning Models → ba nhánh đánh giá RQ1/RQ2/RQ3 → Integrated Comparative Analysis. Ba nhánh gồm Predictive Performance Evaluation, Probability Calibration Assessment, và SHAP Explainability Analysis → Global Explanation Stability Evaluation.

**Sản phẩm dự kiến:** Figure 1. Proposed Research Framework. Các phép biến đổi cần học tham số sẽ chỉ fit trên phần Training thích hợp để tránh leakage; sơ đồ giai đoạn không cho phép học preprocessing từ test.

### 3.2. Dataset Description and Data Preprocessing

Phạm vi là **một dataset: Default of Credit Card Clients**, từ UCI Machine Learning Repository. Theo mô tả nguồn, dữ liệu dự kiến có **30.000 quan sát, 23 biến dự báo**, target `default payment next month`; **1 = default, 0 = non-default**. Các số này và tỷ lệ default khoảng 22,12% là metadata cần kiểm lại khi audit, chưa phải thống kê đã đo trong dự án.

Cần tải bản gốc, kiểm sheet/header, xây Data Dictionary, kiểm missing values, duplicates, outliers, class balance và các mã có khả năng bất thường trong EDUCATION, MARRIAGE và PAY. Loại ID khỏi predictors, kiểm nguy cơ leakage, xây preprocessing nhất quán và chia dữ liệu phân tầng theo nhãn.

**60% Training / 20% Validation–Calibration / 20% Testing là định hướng ban đầu**, không phải tỷ lệ bắt buộc. Cần bố trí vai trò tuning và calibration phù hợp hoặc dùng cross-validation để tránh dùng chung dữ liệu cho các quyết định không độc lập.

**Sản phẩm dự kiến:** Table 3. Dataset Characteristics; Table 4. Data Preprocessing Summary; Data Audit Report.

### 3.3. Machine Learning Models

| Mô hình | Việc dự kiến thực hiện |
|---|---|
| Logistic Regression | Baseline; chuẩn hóa khi cần; điều chỉnh regularization; fit và lưu model |
| Shallow Decision Tree | Giới hạn độ sâu; thử max_depth và min_samples_leaf; kiểm overfitting; lưu cấu hình |
| XGBoost | Tối ưu max_depth, learning_rate, n_estimators; kiểm overfitting; lưu config và kết quả fit |

Trong mỗi lần chạy, ba mô hình dùng **cùng phân hoạch dữ liệu** để so sánh. Search space, ngân sách tuning và cách dùng early stopping còn mở, cần ghi trong protocol trước giai đoạn tương ứng.

### 3.4. Predictive Performance Evaluation

Tính **ROC-AUC và Average Precision**, vẽ ROC Curve và Precision-Recall Curve. Đánh giá dự báo qua **tối thiểu 5 random seeds**, báo cáo **mean, SD và khoảng tin cậy phù hợp** cùng số lần chạy thực tế. So sánh ba mô hình dựa trên điểm số và biến thiên, chưa định trước mô hình thắng.

**Sản phẩm dự kiến:** Table 5. Predictive Performance Comparison; Figure 2. ROC and Precision-Recall Curves.

### 3.5. Probability Calibration Assessment

Tính **Brier Score, ECE và reliability diagrams** trước hiệu chuẩn; áp dụng **cả Platt Scaling và Isotonic Regression**; tính lại chỉ số và so sánh trước/sau. Phân tích quan hệ với discrimination và nêu cả trường hợp calibration không cải thiện.

**Không dùng Testing để huấn luyện hoặc lựa chọn phương pháp hiệu chuẩn.** Cách fit calibrator, score đầu vào, phần dữ liệu fit và cách tính ECE cần được ghi rõ trong protocol; chưa chốt số bin hoặc cách binning.

**Sản phẩm dự kiến:** Table 6. Probability Calibration Results; Figure 3. Reliability Diagrams.

### 3.6. SHAP-Based Explainability Analysis

Chọn phương pháp tính SHAP phù hợp từng mô hình; **thống nhất output space và background data**. Tính SHAP Values và **Mean Absolute SHAP Values**, xác định **Top-10** đặc trưng, vẽ **SHAP Summary Plot** và **SHAP Feature Importance Plot**, phân tích khác biệt giữa ba mô hình.

Đối tượng giải thích trước/sau calibration, thuật toán explainer, kích thước background và reference panel còn mở; không mặc định một explainer cho mọi mô hình. Feature importance không được diễn giải thành quan hệ nhân quả.

**Sản phẩm dự kiến:** Table 7. SHAP Feature Importance; Figure 4. SHAP Summary Plots; Feature Importance Plots.

### 3.7. Global Explanation Stability Evaluation

Thay đổi mẫu Training có kiểm soát và huấn luyện lại từng mô hình với **tối thiểu 5 random seeds, khuyến khích 10 seeds**. **Giữ cố định reference panel để tính SHAP** giữa các lần chạy. Tính Mean Absolute SHAP Values, xếp hạng đặc trưng và đo **Spearman Rank Correlation, Top-5 Jaccard Similarity, Top-10 Jaccard Similarity**. Tổng hợp mean và mức độ biến thiên; so sánh giữa ba mô hình và nhận diện thứ hạng biến động nhiều.

Top-5 và Top-10 là dự kiến với 23 predictors ban đầu. Điều chỉnh k theo số feature thực tế sau preprocessing nếu cần và tổng hợp các biến mã hóa nhất quán. Cơ chế thay mẫu train và cách tổng hợp bất định phải được xác định trong protocol; chỉ đổi seed thuật toán khi giữ nguyên mẫu train chưa thể hiện đầy đủ yêu cầu thay mẫu.

**Sản phẩm dự kiến:** Table 8. Global Explanation Stability Results; Figure 5. Explanation Stability Comparison.

### 3.8. Experimental Design and Evaluation Protocol

Ghi phần cứng/phần mềm, phiên bản Python, scikit-learn, XGBoost và SHAP; phương pháp split, tuning, seeds, calibration, tính SHAP, metrics, tổng hợp/so sánh; lưu toàn bộ mã và cấu hình để tái lập.

**Protocol chưa khóa.** PLAN phân biệt yêu cầu đã có trong dàn ý, cách tổ chức thực hiện và K01–K13 còn mở: split/roles; seed map; preprocessing; tuning; early stopping; calibration; ECE; đối tượng/output SHAP; explainer; background/reference; thay mẫu train; feature mapping/Top-k/ties; CI và tổng hợp. Không tự đặt 20 bootstrap, bắt buộc early stopping hoặc PermutationExplainer. Các quyết định sẽ được ghi trước giai đoạn liên quan, dựa trên audit và kiểm kỹ thuật, không dựa trên lựa chọn điểm test thuận lợi.

## 4. Experimental Results and Discussion

Mục này là **bố cục cần hoàn thiện sau thực nghiệm**, chưa có số liệu hoặc kết luận để điền.

| Mục | Nội dung dự kiến |
|---|---|
| 4.1. Experimental Setup | Môi trường, dữ liệu sau preprocessing, class balance, config ba model, số run và phương pháp đánh giá thực tế |
| 4.2. RQ1 — Predictive Performance Comparison | ROC-AUC/AP, biến thiên và so sánh khả năng phân biệt để trả lời RQ1 |
| 4.3. RQ2 — Probability Calibration Analysis | Brier/ECE/diagrams trước–sau; Platt/Isotonic; kiểm tra model discrimination tốt nhất có calibration tốt nhất không |
| 4.4. RQ3 — Global Explanation Stability Analysis | Top-10, Spearman, Top-k Jaccard; so stability và feature đổi hạng để trả lời RQ3 |
| 4.5. Integrated Comparative Discussion | Đối chiếu thứ hạng theo ROC-AUC, AP, Brier, ECE, stability; phân tích đồng thuận, không nhất quán và đánh đổi trên **một dataset** |
| 4.6. Research Implications and Discussion | Đối chiếu literature, ý nghĩa calibration/stability, giới hạn ứng dụng và các phát hiện được bằng chứng hỗ trợ |

## 5. Conclusion and Future Work

### 5.1. Summary of Main Findings

Sau thực nghiệm, tóm tắt riêng RQ1, RQ2, RQ3 và phát hiện chung. Hiện chưa có findings.

### 5.2. Research Contributions and Practical Implications

Đánh giá đóng góp thực tế của quy trình ba chiều, giá trị của calibration và explanation stability trong đánh giá/lựa chọn mô hình credit default prediction. Mức đóng góp phải phù hợp với bằng chứng thu được.

### 5.3. Research Limitations

Giới hạn dự kiến: một dataset, ba mô hình; dữ liệu phản ánh nhóm khách hàng và giai đoạn lịch sử cụ thể; chưa kiểm chứng khả năng khái quát hóa trên dữ liệu độc lập; chưa đánh giá đầy đủ fairness, temporal drift và chi phí ra quyết định.

### 5.4. Future Research Directions

Mở rộng dataset và mô hình; đánh giá stability theo thời gian; nghiên cứu fairness, robustness; bổ sung đánh giá theo chi phí và rủi ro quyết định. Các hướng này không tự trở thành thực nghiệm chính của đề tài hiện tại.

## References — danh mục từ PDF, chưa audit đủ metadata

Danh mục dưới đây bảo toàn nội dung của 20 mục trong PDF, chỉ nối dòng để đọc Markdown. **Chưa xác minh đầy đủ tác giả, năm, tên, venue, DOI và tính phù hợp; không gắn nhãn citation đã verified.** Các mục thiếu metadata giữ nguyên mức thông tin của nguồn, không điền bằng suy đoán. Task 2 sẽ đọc/đối chiếu và hoàn thiện bibliography trước khi dùng trong bản báo cáo khoa học.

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

## Appendix 1: Dataset — Default of Credit Card Clients

### A1. Dataset Source

- **Dataset:** Default of Credit Card Clients.
- **Source:** UCI Machine Learning Repository.
- **Dataset URL:** [Trang dữ liệu UCI](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients).
- **Original dataset file:** `default of credit card clients.xls`.

Đây là thông tin từ đề cương, chưa phải bằng chứng đã tải và kiểm dữ liệu trong dự án.

### A2. Dataset Characteristics

**Table 1. Dataset characteristics** — metadata dự kiến từ nguồn, cần đối chiếu bằng audit:

| Characteristic | Description |
|---|---|
| Number of observations | 30,000 |
| Number of predictive features | 23 |
| Problem type | Binary Classification |
| Target variable | default payment next month |
| Positive class (1) | Customer defaults on payment in the following month |
| Negative class (0) | Customer does not belong to the default class |
| Default rate | Approximately 22.12% |

### A3. Feature Categories

1. Credit Limit.
2. Demographic Information.
3. Repayment Status.
4. Bill Statement Amount.
5. Previous Payment Amount.

Table 1 ở phụ lục và Table 3 trong Methods được giữ riêng như dàn ý, không gộp hoặc đánh lại số.

## Danh mục sản phẩm dự kiến để đối chiếu

Các bảng/hình dưới đây chưa phải artifacts đã tạo hoặc kết quả đã có.

| Số | Tên theo dàn ý | Mục |
|---|---|---|
| Table 1 | Dataset characteristics | Appendix 1 |
| Table 2 | Comparative Summary of Related Studies | 2.5 |
| Table 3 | Dataset Characteristics | 3.2 |
| Table 4 | Data Preprocessing Summary | 3.2 |
| Table 5 | Predictive Performance Comparison | 3.4 |
| Table 6 | Probability Calibration Results | 3.5 |
| Table 7 | SHAP Feature Importance | 3.6 |
| Table 8 | Global Explanation Stability Results | 3.7 |
| Figure 1 | Proposed Research Framework | 3.1 |
| Figure 2 | ROC and Precision-Recall Curves | 3.4 |
| Figure 3 | Reliability Diagrams | 3.5 |
| Figure 4 | SHAP Summary Plots | 3.6 |
| Figure 5 | Explanation Stability Comparison | 3.7 |

Data Audit Report và SHAP Feature Importance Plots cũng là sản phẩm yêu cầu. Hồ sơ protocol, code/config và artifacts tái lập sẽ được xây trong các task của PLAN.
