# Ghi chú nguồn theo trọng tâm

Truy cập ngày 2026-12-13. Đây là kiểm tra phương pháp có giới hạn, chưa phải phần tổng quan
nghiên cứu liên quan có hệ thống đã hoàn tất. Hành vi của phiên bản thư viện được kiểm cục bộ;
trang trực tuyến mới nhất có thể khác phiên bản đã cài, nhất là mặc định điểm số hiệu chuẩn.
Không gọi danh mục PDF chưa xác minh là đã xác minh.

| ID | Nguồn và phạm vi đã đọc | Cách dùng / giới hạn |
|---|---|---|
| S1 | [Dữ liệu chính thức UCI 350](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients): biến, mô tả mã, ghi công và giấy phép | Nguồn gốc/từ điển dữ liệu. Mã không có trong nguồn vẫn được ghi là chưa có tài liệu. |
| S2 | [Hướng dẫn hiệu chuẩn scikit-learn](https://scikit-learn.org/stable/modules/calibration.html): khớp hàm hiệu chuẩn, dữ liệu tách biệt, sigmoid/isotonic và thảo luận thứ hạng | Tách biệt hiệu chuẩn và lưu ý; triển khai dùng điểm số tự định nghĩa rõ, không giả định hành vi sklearn mới nhất. |
| S3 | [Các lỗi thường gặp của scikit-learn](https://scikit-learn.org/stable/common_pitfalls.html): rò rỉ tiền xử lý và pipeline | Tiền xử lý chỉ học trên phần huấn luyện của từng phần CV. |
| S4 | [API SHAP PermutationExplainer](https://shap.readthedocs.io/en/latest/generated/shap.PermutationExplainer.html): hàm gọi, bộ che, seed, giải thích bằng hoán vị | Hàm xác suất chung; tính toán xấp xỉ, không chứng minh hội tụ thứ hạng. |
| S5 | [API Python XGBoost](https://xgboost.readthedocs.io/en/stable/python/python_api.html): estimator sklearn, luồng CPU, theo dõi dừng sớm | Kiểm soát CPU và tắt dừng sớm rõ ràng; đã kiểm phiên bản cài 3.1.2. |
| S6 | [Guo et al. 2017, PMLR 70:1321–1330](https://proceedings.mlr.press/v70/guo17a.html): tóm tắt và thông tin thư mục | Bối cảnh hiệu chuẩn; kết quả về mạng nơ-ron không chứng minh tác động trên bộ dữ liệu dạng bảng này. ECE ở đây được định nghĩa rõ là hiệu chuẩn biến cố nhị phân. |
| S7 | [Lundberg and Lee 2017, arXiv:1705.07874](https://arxiv.org/abs/1705.07874): tóm tắt và thông tin thư mục | Bối cảnh phân bổ đóng góp có tính cộng của SHAP; không tuyên bố tái lập kết quả lý thuyết hoặc đã đọc toàn văn. |

Ghi công dữ liệu: Yeh, I. (2009). Default of Credit Card Clients [Dataset]. UCI Machine
Learning Repository. DOI [10.24432/C55S3H](https://doi.org/10.24432/C55S3H), CC BY 4.0.
Giấy phép dữ liệu không cấp giấy phép phần mềm cho kho mã này.

## Bổ sung v0.5 — truy cập 14/12/2026

Đã đối chiếu metadata UCI chính thức, mục categorical preprocessing của [scikit-learn 1.7](https://scikit-learn.org/1.7/modules/preprocessing.html), §3.1 của [Lin và Wang (2025)](https://www.mdpi.com/2227-9091/13/12/238) và abstract/framework của [Tschalzev et al. (2024), A Data-Centric Perspective on Evaluating Machine Learning Models for Tabular Data](https://proceedings.neurips.cc/paper_files/paper/2024/file/ae00e5ce7142d02e30a8235ede1ec6fc-Paper-Datasets_and_Benchmarks_Track.pdf). Lin/Wang có tiền lệ one-hot payment status; tài liệu sklearn giải thích categorical encoding; benchmarking nêu preprocessing/HPO ảnh hưởng so sánh mô hình. Đây là rationale cho kiểm soát biểu diễn chung và báo cáo phụ lục tuning-conditional, không chứng minh onehot tối ưu/công bằng tuyệt đối. Không chép cách tác giả khác diễn giải mã raw chưa có căn cứ vào từ điển dữ liệu dự án; không gọi lần đọc có giới hạn này là hoàn tất Task2.
