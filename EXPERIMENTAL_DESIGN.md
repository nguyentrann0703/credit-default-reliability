# Thiết kế thực nghiệm — bản đề xuất v0.1

**Trạng thái ngày 13/12/2026: ĐỀ XUẤT để chủ sở hữu xem xét. Chưa khóa thiết kế, chưa đăng ký trước nghiên cứu (preregistration), chưa được phê duyệt.**

Đây là đầu ra chuẩn bị của giai đoạn 1–5. Phạm vi nghiên cứu vẫn theo đề cương đã duyệt trong
[PROPOSAL](PROPOSAL.md). Kết quả chạy thử (pilot) chỉ kiểm tra khả năng vận hành của phần mềm;
không đủ để xác định mô hình tốt nhất, tính mới hoặc câu trả lời cho các câu hỏi nghiên cứu (RQ).
Ở giai đoạn 6, chủ sở hữu cần xem xét tài liệu này, báo cáo kiểm tra dữ liệu và các điều chỉnh
trước khi chạy bất kỳ thực nghiệm chính nào.

## 1. Các yêu cầu nghiên cứu cần giữ nguyên

Ba RQ dưới đây được diễn giải sang tiếng Việt; nguyên văn tiếng Anh nằm trong [PROPOSAL](PROPOSAL.md).

1. **RQ1:** Logistic Regression, cây quyết định nông (Shallow Decision Tree) và XGBoost khác nhau như thế nào về khả năng phân biệt khách hàng vỡ nợ với khách hàng không vỡ nợ?
2. **RQ2:** Mô hình có khả năng phân biệt tốt hơn có đồng thời đưa ra xác suất được hiệu chuẩn tốt hơn không? Các phương pháp hiệu chuẩn sau huấn luyện ảnh hưởng như thế nào đến độ tin cậy của xác suất?
3. **RQ3:** Giải thích đặc trưng toàn cục bằng SHAP ổn định đến mức nào khi thay đổi mẫu huấn luyện qua nhiều lần, và độ ổn định đó khác nhau như thế nào giữa các mô hình được đánh giá?

Chỉ dùng một bộ dữ liệu: **UCI Default of Credit Card Clients**. Ba mô hình là Logistic
Regression, Shallow Decision Tree và XGBoost. Các thành phần đánh giá cần có:

- **Khả năng phân biệt:** ROC-AUC và Average Precision (AP).
- **Chất lượng xác suất:** Brier cho bài toán nhị phân, ECE và biểu đồ độ tin cậy (reliability diagram); so sánh xác suất gốc với hai phương pháp Platt và isotonic.
- **Giải thích SHAP:** mức quan trọng bằng trung bình trị tuyệt đối của SHAP và Top-10 đặc trưng.
- **Độ ổn định giải thích:** tương quan thứ hạng Spearman và độ tương đồng Jaccard của Top-5/Top-10.

Đánh giá dự báo chính cần ít nhất **5 seeds**; đánh giá độ ổn định cần ít nhất **5**, ưu tiên
**10 seeds**. Khi so sánh mô hình, phải ghép cặp trên cùng khách hàng, vai trò dữ liệu, mẫu
huấn luyện được lấy lại, tập nền SHAP (background) và tập tham chiếu SHAP (reference).

## 2. Các lựa chọn kỹ thuật đề xuất K01–K13

**Mọi dòng dưới đây đều là đề xuất**, kể cả những giá trị đã chạy được trong pilot.
Nguồn S1–S7 và phạm vi đã đọc được ghi trong [ghi chú nguồn phương pháp](docs/protocol_sources.md).

| Mã | Lựa chọn đề xuất và lý do | Trạng thái / bằng chứng |
|---|---|---|
| K01 | Chia dữ liệu cố định, phân tầng theo nhãn: 60% huấn luyện, 10% hiệu chuẩn, 10% đánh giá trong quá trình phát triển (dev_eval), 20% kiểm tra cuối (final test). Đây là cách cụ thể hóa định hướng 60/20/20 ban đầu bằng việc tách riêng hai vai trò trong phần 20% ở giữa. Chọn siêu tham số bằng kiểm định chéo 3 phần (3-fold CV) chỉ trên tập huấn luyện; tập hiệu chuẩn chỉ dùng để khớp hàm hiệu chuẩn, không dùng để chọn mô hình. Giữ kín tập kiểm tra cuối cho đến khi giai đoạn 6 được phê duyệt và hoàn thành phần phát triển. | Đề xuất; S2, S3; pilot kiểm tra việc tách biệt vai trò dữ liệu. |
| K02 | Seed chia dữ liệu ngoài là 271828; seed chia các vai trò bên trong lần lượt +1, +2. Seeds lấy lại mẫu huấn luyện cho chạy chính: 2101–2110; seed mô hình cố định 31415; seed bộ giải thích SHAP cố định 161803; seed CV 57721. Pilot chỉ dùng 1101/1102. Dùng cùng bảng seed cho cả ba họ mô hình. Mười lần lấy lại mẫu ước lượng biến thiên có điều kiện theo thiết kế cố định, không phải mười bộ dữ liệu độc lập. | Đề xuất; giữ yêu cầu ≥5, ưu tiên mười lần. |
| K03 | Giữ nguyên bytes dữ liệu gốc, ID và các mã bất thường. Loại ID/nhãn đích khỏi ma trận đầu vào X. Mã hóa one-hot SEX/EDUCATION/MARRIAGE, không tự suy diễn ý nghĩa mã; danh mục chưa gặp được mã hóa toàn 0 và ghi nhận trong kiểm tra chẩn đoán. Chuẩn hóa biến số, trong đó phương án cơ sở coi mã PAY là biến số. Chỉ học các phép biến đổi trên phần huấn luyện của từng phần CV hoặc từng mẫu huấn luyện lấy lại. Không xóa quan sát, chặn giá trị cực trị (winsorization), dùng SMOTE hoặc đặt trọng số lớp. | Đề xuất dựa trên audit thực đo; khoảng cách số học giữa các mã PAY và sự trùng hồ sơ là các giới hạn cần lưu ý. |
| K04 | Chỉ dò siêu tham số một lần trên tập huấn luyện cố định sau khi loại tập nền SHAP: LR C ∈ {0.1,1,10}; cây (độ sâu, số mẫu tối thiểu ở lá) ∈ {(2,20),(3,20),(4,20),(3,50)}; XGB (độ sâu, tốc độ học, số cây) ∈ {(2,.05,100),(3,.05,100),(2,.1,100),(2,.05,200)}. Dùng CV 3 phần phân tầng, tối đa hóa ROC-AUC trung bình: tổng 33 lần khớp mô hình trong CV và 3 lần khớp lại cấu hình được chọn. Cố định siêu tham số trước khi lấy lại mẫu; không dò lại cho từng seed. Nếu AUC chênh trong phạm vi 1e-4: ưu tiên AP trung bình cao hơn, rồi độ phức tạp thấp hơn (LR: C nhỏ hơn; cây: nông hơn rồi lá có số mẫu tối thiểu lớn hơn; XGB: ít cây hơn, nông hơn, tốc độ học nhỏ hơn), cuối cùng theo thứ tự liệt kê. | Đề xuất với ngân sách CPU vừa phải; pilot chưa chạy dò siêu tham số. S3/S5. |
| K05 | Tắt dừng sớm (early stopping) của XGB; chọn n_estimators từ danh sách hữu hạn bằng CV chỉ trên tập huấn luyện. Cách này tránh phát sinh thêm một vai trò validation trong từng phần CV. Nếu bổ sung dừng sớm về sau, phải dành một phần dữ liệu bên trong phần huấn luyện của mỗi lần CV; không dùng tập hiệu chuẩn, dev_eval hoặc test, và phải ghi điều chỉnh trước khi áp dụng. | Đề xuất; S5 mô tả vai trò dữ liệu theo dõi dừng sớm. |
| K06 | Giữ cố định mô hình gốc. Khớp ánh xạ logistic Platt trên z=logit(clip(p_default,1e-6,1−1e-6)), có hệ số chặn và hệ số góc, C=1e6 (điều chuẩn yếu), không dùng trọng số lớp; isotonic nhận đầu vào p_default, với out_of_bounds=clip. Khớp cả hai chỉ trên tập hiệu chuẩn và báo cáo cả hai biến thể. Việc quy định rõ điểm số đầu vào giúp tránh khác biệt mặc định giữa các phiên bản CalibratedClassifierCV. Không chọn ngưỡng phân loại ở bước này. | Đề xuất; S2; đã kiểm tra ánh xạ tự triển khai. Isotonic có thể khớp quá mức khi tập hiệu chuẩn nhỏ. |
| K07 | ECE=Σ_b n_b/n · \|mean(y_b)−mean(p_b)\|, dùng mười khoảng xác suất có độ rộng bằng nhau trên [0,1]. Mỗi khoảng chứa biên trái và không chứa biên phải, riêng khoảng cuối chứa 1; khoảng rỗng đóng góp 0, vẫn lưu số lượng=0 và các giá trị trung bình là NA. Brier nhị phân=mean((p−y)²), không nhân thêm hệ số 2. Dùng cùng quy tắc cho mọi mô hình/biến thể/lần chạy và báo cáo số quan sát trong từng khoảng. | Định nghĩa chẩn đoán đề xuất; S2/S6. ECE phụ thuộc cách chia khoảng; Brier cũng phản ánh khả năng phân biệt. |
| K08 | Đối tượng giải thích chính: **pipeline mô hình gốc chưa hiệu chuẩn** đã khớp, lớp vỡ nợ=1, đầu ra là xác suất vô hướng p_default trong [0,1], dùng hàm liên kết đồng nhất (identity link) cho cả ba họ mô hình. SHAP của pipeline đã hiệu chuẩn nằm ngoài phương án chính cho RQ3, để tránh trộn ảnh hưởng của hàm hiệu chuẩn với độ ổn định do thay mẫu huấn luyện. Ghi rõ đối tượng giải thích là mô hình gốc khi trình bày cùng kết quả so sánh hiệu chuẩn. | Đề xuất; cần cùng thang đo theo đề cương; S4/S7. |
| K09 | Dùng chung PermutationExplainer, tương thích cả ba họ mô hình, nhận hàm predict_proba→xác suất lớp 1; dùng Independent masker trên 23 cột gốc. Ngân sách chạy chính đề xuất là năm lượt hoán vị xuôi/ngược cho mỗi quan sát tham chiếu; pilot chỉ một lượt. Sai số cộng tính ≤1e-5 là phép kiểm giao diện, không phải bằng chứng hội tụ. Đề xuất kiểm độ nhạy giữa năm và mười lượt hoán vị trên cùng tập tham chiếu phát triển trước khi duyệt chạy chính nếu chi phí cho phép. | Đề xuất; S4 mô tả phép xấp xỉ bằng hoán vị. Dùng cùng giao diện hàm để tránh so lệch đầu ra log-odds của LR với raw margin của cây. |
| K10 | Tập nền B cố định: 32 khách hàng được chọn phân tầng từ tập huấn luyện ban đầu, sau đó loại khỏi tập dùng lấy lại mẫu/dò siêu tham số. Tập tham chiếu E cố định: 128 khách hàng từ dev_eval, không lấy từ test hoặc tập hiệu chuẩn. Lưu ID theo thứ tự và mã băm; dùng đúng cùng B/E cho mọi mô hình/lần lấy lại mẫu. Pilot dùng B=8 và E=16. Nhãn chỉ dùng cho việc chọn mẫu phân tầng, không dùng để khớp bộ giải thích. | Đề xuất; S4; phép che độc lập phá vỡ quan hệ phụ thuộc giữa các đặc trưng, nhất là các biến hóa đơn/thanh toán có tương quan. |
| K11 | Lấy mẫu bootstrap phân tầng theo khách hàng trong tập huấn luyện cố định, có hoàn lại và giữ số quan sát từng lớp như tập gốc khi chạy chính. Mỗi seed tạo một mẫu riêng, dùng chung giữa các mô hình. Chỉ khớp lại preprocessing/mô hình trên mẫu đó; khớp lại từng hàm hiệu chuẩn trên tập hiệu chuẩn cố định. Giữ cố định tập nền/tham chiếu, seed mô hình và seed bộ giải thích. Cách này tách biến thiên do mẫu huấn luyện trong khi kiểm soát ngẫu nhiên của thuật toán/bộ giải thích. | Thiết kế đề xuất; pilot lấy hai mẫu, mỗi mẫu khoảng 1200 khách hàng. Kết quả có điều kiện theo một cách chia dữ liệu/B/E, nên khả năng khái quát bị giới hạn. |
| K12 | Che đặc trưng ở đơn vị cột gốc trước preprocessing. Một cột phân loại và toàn bộ các mức đã mã hóa của nó thay đổi cùng nhau; không cộng các trị tuyệt đối của đóng góp từng biến giả. Với đặc trưng j, I_j=mean_E \|phi_ij\|; xếp giảm dần và dùng thứ hạng trung bình khi đồng hạng để tính Spearman. Khi ranh giới Top-k gặp đồng hạng, phân xử cố định bằng thứ tự tăng dần của tên đặc trưng gốc; báo cáo số giá trị đồng hạng/bằng 0, không thêm nhiễu để phá hòa. k=5/10 trong 23 đặc trưng. Nếu toàn bộ mức quan trọng bằng nhau, ghi Spearman là NA kèm lý do; Jaccard vẫn xác định theo quy tắc nhưng phải đánh dấu thứ hạng không cung cấp thông tin. | Đề xuất; S7 và các quy ước nêu rõ; đã kiểm trường hợp đồng hạng/toàn 0. |
| K13 | Báo cáo điểm từng lần chạy, trung bình/độ lệch chuẩn qua mười lần lấy lại mẫu huấn luyện, có điều kiện theo cách chia dữ liệu/dò siêu tham số/tập hiệu chuẩn/B/E cố định; không tính khoảng tin cậy t bằng cách coi các mẫu bootstrap chồng lặp là những lần thử độc lập. Với các mô hình đã khớp và giữ cố định, đề xuất bootstrap khách hàng phân tầng, ghép cặp (1000 mẫu, khoảng tin cậy 95% theo phân vị) trên dự báo của tập kiểm tra cuối để ước lượng AUC/AP/Brier/ECE và chênh lệch; dùng cùng ID được lấy mẫu giữa mọi điều kiện. Trong mỗi mẫu bootstrap khách hàng, lấy trung bình các chỉ số tính riêng cho từng lần chạy để tóm tắt tập hợp các lần chạy, không gộp các hàng rồi coi là độc lập. Trung bình độ ổn định trên mọi cặp lần chạy dùng để mô tả; ước lượng bất định bằng jackknife bỏ từng lần chạy (tính lại trung bình các cặp sau khi bỏ mỗi lần), ghi rõ đây là xấp xỉ có điều kiện, tuyệt đối không coi số cặp là cỡ mẫu n độc lập. Pilot hai lần chạy không tính khoảng tin cậy. | Đề xuất; phân biệt bất định do lấy mẫu khách hàng với biến thiên do huấn luyện. Với mười lần chạy, khoảng ước lượng độ ổn định vẫn chỉ mang tính thăm dò; không suy luận nhân quả cho quần thể. |

## 3. Quy trình phát triển và kiểm soát rò rỉ dữ liệu

1. Kiểm tra toàn bộ dữ liệu gốc về cấu trúc, danh mục và số lượng từng lớp; được đọc nhãn
   để audit/chia phân tầng. Lưu phân hoạch; không để dữ liệu test tham gia bất kỳ bước
   khớp mô hình, chọn cấu hình hoặc tính SHAP nào.
2. Chọn B trước CV và loại các ID của B khỏi tập huấn luyện mô hình. Với mỗi cấu hình/phần
   CV, tạo mới đầy đủ pipeline preprocessing+mô hình, chỉ khớp trên phần huấn luyện đó.
   Cố định cấu hình được chọn chỉ bằng CV; dev_eval dùng chẩn đoán triển khai và ước lượng
   hiệu quả trong phát triển, không dùng để chọn mô hình tốt nhất làm kết luận khoa học.
3. Lấy lại mẫu khách hàng huấn luyện; LR/cây/XGB dùng cùng mẫu. Seed mô hình cố định để kiểm
   soát tính ngẫu nhiên. Các hàng hiệu chuẩn không được dùng để khớp lại mô hình gốc hoặc
   bộ biến đổi. Lưu chỉ số lượt lấy mẫu vì bootstrap có thể lặp ID, nên chỉ row_id không
   đủ làm khóa cho từng lượt được lấy vào mẫu.
4. Với mỗi mô hình gốc đã cố định, khớp Platt và isotonic độc lập trên tập hiệu chuẩn cố định;
   dự đoán cả ba biến thể trên đúng cùng ID đánh giá. Ghi cả bốn chỉ số cho mọi biến thể,
   vì đồng hạng hoặc hệ số góc Platt âm sau khi khớp có thể làm thay đổi khả năng phân biệt.
   Vẽ biểu đồ độ tin cậy theo p_default, không dùng xác suất lớn nhất giữa các lớp.
5. Giải thích xác suất gốc trên E cố định, với B cố định và đơn vị đặc trưng gốc. Phép che
   độc lập là xấp xỉ theo cách tiếp cận can thiệp (interventional), không phải phân bổ đóng
   góp có điều kiện hoặc quy kết nhân quả. Ghi phi, giá trị nền, sai số cộng tính; lưu giá trị
   có dấu ở local, trung bình trị tuyệt đối và thứ hạng; ghi seed/ngân sách hoán vị của bộ
   giải thích. Sai số lấy mẫu và tương quan có thể ảnh hưởng thứ hạng.
6. So sánh thứ hạng trong từng họ mô hình qua các mẫu huấn luyện. So sánh phân bố giữa các
   họ theo hướng mô tả; ba họ mô hình trên một bộ dữ liệu lịch sử không đủ để khẳng định
   quy luật chung cho mọi mô hình.

Audit hồ sơ trùng hoàn toàn về các biến đầu vào phát hiện có những ID khác nhau nhưng cùng
đặc trưng, và có nhóm chứa cả hai nhãn. Phương án chia phân tầng theo hàng vẫn giữ khách hàng,
đồng thời định lượng mức trùng hồ sơ giữa các vai trò dữ liệu. Điều này có thể làm đánh giá
lạc quan ngay cả khi ID không trùng. Chủ sở hữu cần xem có yêu cầu kiểm độ nhạy bằng cách
chia theo nhóm hồ sơ giống nhau hay không. Kiểm tra này vẫn giữ dataset/mô hình/RQ, nhưng
thay đổi đại lượng cần ước lượng (estimand), nên phải ghi điều chỉnh trước khi chạy. Không
xóa hồ sơ dựa trên nhãn. Số dư âm và mã bất thường được giữ như quan sát; không mặc định là
lỗi hoặc nguyên nhân gây vỡ nợ.

## 4. Giai đoạn 1–5 đã chạy gì, còn lại gì?

CLI hiện chỉ chấp nhận chế độ kiểm tra nhanh (smoke) hoặc pilot: tối đa hai lần lấy lại mẫu,
bốn luồng CPU, train≤2000, calibration≤1000, dev_eval≤500, tập nền/tham chiếu≤32 và ≤2 lượt
hoán vị SHAP. Cấu hình pilot dùng 1200/800/240 hàng tương ứng cho train/calibration/dev_eval,
B/E=8/16, một lượt hoán vị và tổng sáu lần khớp mô hình gốc.

Cấu hình pilot cố định và ít tốn tài nguyên: LR C=1; cây độ sâu=3/số mẫu tối thiểu ở lá=20;
XGB độ sâu=2/tốc độ học=.1/30 cây. Đây là **cấu hình kiểm giao diện, không phải cấu hình
tốt nhất sau dò siêu tham số hoặc cấu hình chạy chính**. Cả ba biến thể gốc/Platt/isotonic
đều được chạy. Pilot thực chỉ dùng các tập huấn luyện/phát triển, để nguyên 6000 khách hàng
kiểm tra cuối chưa được chấm điểm dự báo.

Ngân sách huấn luyện chính đề xuất: 33 lần khớp trong CV, 3 lần khớp lại cấu hình được chọn
và 30 lần khớp mô hình gốc trên các mẫu lấy lại, tổng **66 lần khớp mô hình gốc**; cộng thêm
hai hàm hiệu chuẩn cho mỗi mô hình gốc được đánh giá. Các con số này là ước tính để xem xét,
không phải quyền cho phép chạy. CLI chủ động từ chối cấu hình chạy chính.

Các việc **chưa thực hiện**: CV/dò siêu tham số chính, chạy lô ≥5 seeds, đánh giá trên tập
kiểm tra cuối, ước lượng bất định, hình/kết luận trong bài viết và tổng quan Related Work
có hệ thống. Ghi chú nguồn hiện tại chỉ là đọc có giới hạn về phương pháp, chưa phải tổng
quan 15–25 bài của Task 2 trong PLAN. Chưa tạo file PREREGISTRATION.

## 5. Các điểm chủ sở hữu cần xem xét và cách ghi điều chỉnh

Trước giai đoạn 6, xem lại K01–K13, kiểm độ nhạy khi chia theo nhóm hồ sơ trùng, giả định
mã PAY là biến số, định nghĩa điểm số đầu vào hiệu chuẩn, lựa chọn cố định hay lặp lại cách
chia dữ liệu ngoài, hội tụ/chi phí SHAP chính và đại lượng cần ước lượng bằng khoảng tin cậy.

Cần phê duyệt hoặc điều chỉnh rõ ràng; ghi ngày, người quyết định, lý do, cấu hình/mã băm
bị ảnh hưởng và các đầu ra cần chạy lại. Ghi phê duyệt trong một lần cập nhật sau; không có
ý kiến phản đối không đồng nghĩa đã phê duyệt. Tiếp tục giữ kín tập kiểm tra cuối nếu cần
thay đổi trong quá trình sửa lỗi phát triển.

| Phiên bản | Ngày | Nội dung thay đổi | Phê duyệt thiết kế khoa học |
|---|---|---|---|
| 0.1 | 2026-12-13 | Các phương án ban đầu dựa trên audit dữ liệu gốc và giao diện triển khai có giới hạn | Chờ chủ sở hữu xem xét |

Tài liệu này là bản dịch tiếng Việt của thiết kế đề xuất v0.1; việc dịch không thay đổi
các lựa chọn kỹ thuật hoặc trạng thái phê duyệt.

Triển khai và cách dùng: [hướng dẫn pipeline](docs/pipeline_guide.md).
Đầu vào/đầu ra để phân công: [hướng dẫn bàn giao](docs/handoff.md). Chưa gửi tin nhắn phân công
cho thành viên nào.
