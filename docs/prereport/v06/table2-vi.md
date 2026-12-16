# Table 2 — ma trận nguồn chuẩn bị, chưa là phần tổng quan hoàn tất

Item157 P3 là xác minh và trích xuất có trọng tâm sau đo. Đây chưa phải bản thảo báo cáo, systematic review, nghiệm thu Task2 hay xác nhận owner Item156. [Ma trận đầy đủ](../../related_work_matrix.csv) giữ đúng schema đã giao và [source-log](source-log.csv) giữ 20 mục gốc PROPOSAL cùng nguồn bổ sung. Danh mục PROPOSAL/PDF không bị sửa.

Có **22 công trình nghiên cứu** được chọn: **20 công trình đọc các đoạn phương pháp/toàn văn được chỉ rõ**, **2 công trình chỉ đọc abstract/preview** (P14, S29). “Full-text-selected” nghĩa là đã mở và đọc các đoạn ở locator, không khẳng định đã đọc hết bài, audit mọi chứng minh hoặc tái lập thí nghiệm của tác giả. Cả 20 mục gốc có kiểm metadata:14 đọc đoạn toàn văn,4 chỉ abstract,2 chỉ metadata (P16/P20). S28 là correction; D01–D05 là dataset/docs; S31 là discovery chưa xác minh: không cộng vào22.

Các mã trong CSV: `not_checked` là chưa trích xuất/xác minh; `not_reported_in_inspected_methods` chỉ mô tả đúng phần đã đọc, không kết luận toàn bài thiếu phương pháp; `NA` là đối tượng không áp dụng cho phạm vi khái niệm của hàng. Không suy thiếu phương pháp từ abstract. Locator là mục/trang PDF và nguồn công bố hoặc bản mở hợp pháp; số trang preprint không được gán sang bản tạp chí.

| Work ID | Công trình / nhóm | Điều được nguồn hỗ trợ trong phạm vi đã đọc | Giới hạn đối chiếu / mức đọc |
|---|---|---|---|
| P01 | Ayari et al., online2025 / volume2026 | Tổng quan ML tín dụng; trích xuất các họ mô hình, dữ liệu, chỉ số. | Đọc §§3.3–3.5; không kiểm lại mọi nghiên cứu của review. |
| P02 | Bussmann et al.,2021 | XGB so với LR; Shapley kết hợp mạng tương đồng trên SME châu Âu. | §§3.1–3.2;80/20; đối tượng khác Taiwan, tương đồng khách khác ổn định train. |
| P03 | Vakrani et al.,2026 | LR/DT/XGB/MLP,70/30 và SHAP được mô tả trong §3. | Đọc phương pháp; abstract và §3 mô tả tuning khác nhau, không dùng số làm chuẩn. |
| P04 | Emmanuel et al.,2024 | Stack RF/GB/XGB, chọn biến bằng information gain; Australian/German/Taiwan. | Đọc dataset/framework/setup; không xác lập fit-scope lựa chọn biến; không ngang protocol23biến. |
| P06 | Bulut & Arslan,2024 | LR/DT/RF/NB, PCA và66/34 so10foldCV. | §§3.1–3.4;German1000; nhạy với biểu diễn/split khác thí nghiệm chính. |
| P07 | Kyeong & Shin,2022 | Biến phái sinh Bayesian rồi LR; dữ liệu log KakaoBank. | Đọc Datasets;100000train/100000test; prevalence khác, không phải UCI. |
| P09 | Silva Filho et al.,2023 | Proper scores, phân rã Brier, ECE/reliability, Platt/isotonic. | §§3–3.1,4.1,5.3.2–3; chú ý convention Brier hai lớp khác single-event. |
| P10 | Niculescu-Mizil & Caruana,UAI2005 | Tách dữ liệu hiệu chuẩn; Platt/isotonic cho boosted stumps/trees. | AuthorPDFp1§1 ROC/AP context;pp4–5§§3.2–4; AdaBoost không đồng nhất XGBoost; không DOI được xác lập. |
| P11 | Niculescu-Mizil & Caruana,ICML2005 | Dữ liệu calibration độc lập; so learner và learning curves. | OfficialPDFp2§2/Table2;p3§4 shared4000train/separate1000cal;p6§5;8binarytasks; khác công trình UAI cùng năm. |
| P12 | Guo et al.,2017 | Neural confidence calibration, reliability/ECE và temperature scaling. | OfficialPDF p2§2;pp4–5§4.1 Platt/isotonic;p6§4.2 Eq9 temperature; top-label confidence khác ECE xác suất class1 của run. |
| P13 | Lundberg & Lee,2017 | SHAP và các tính chất local accuracy/missingness/consistency. | §3 Theorem1/§4 mở đầu; không suy nhân quả hoặc bảo đảm ổn định resampling. |
| P14 | Barredo Arrieta et al.,2020 | Bối cảnh khái niệm/taxonomy XAI. | **Abstract-only**, preprint tải được nhưng chưa đọc phương pháp/taxonomy chi tiết. |
| P19 | Ballegeer et al.,2025 | Hiệu năng/cost và LIME/SHAP qua resampling đổi imbalance. | §§3.6–3.8;local CoV/SRA trên300test,25resamples; khác global ranks và fixed prevalence. |
| S21 | Roelofs et al.,2022 | ECE finite-sample bias phụ thuộc bin, số mẫu và phân phối output. | §§3.1–4;thực nghiệm tập trung L2; bias có thể hai chiều; không chứng minh CI run. |
| S22 | Kumar et al.,2019 | Binning có thể che calibration error; scaling-binning calibrator. | v2pp4–5§3/Prop3.3;p5§3.1 three-way ImageNet;pp5–6§4–4.1 scaling-binning; không audit proof appendix hoặc suy bootstrap quantile. |
| S23 | Hesterberg,2015 | Percentile interval có giới hạn do bias/skewness/small sample. | Đọc preprint2014§5.1/5.3; bản tạp chí bị chặn; không xác lập coverage ECE run. |
| S24 | Nogueira et al.,2018 | Sampling làm đổi tập biến; phân biệt weights/ranks/subsets và pairwise similarity. | JMLR§2–2.1;feature selection khác SHAP; không cấp CI cho45cặp của run. |
| S25 | Saito & Rehmsmeier,2015 | PR và ROC cho thông tin khác dưới imbalance. | Results/Simulation/Fig5; không đồng nhất diện tích PR nội suy với average precision. |
| S26 | Lin & Wang,2025 | Global SHAP mean-absolute/ranks với100XGBseedmodels;KendallW. | §§3.1–3.3,4.1–4.2;79encodedfeatures/TreeExplainer khác23originalunits/B128/E512; split constancy chưa rõ. |
| S27 | Hlongwane et al.,2024 | Shapley scorecards;Taiwan feature engineering/selection và80/20. | Methodology;23→59→7biến, khác preprocessing; correction2025 sửa Ramaboa. |
| S29 | Chen et al.,2024 | Ảnh hưởng imbalance tới ổn định LIME/SHAP được nêu ở nguồn sơ cấp. | **Abstract/Highlights-only** sơ cấp đã đọc lại trực tiếp; không suy chi tiết methods/split/metrics. |
| S30 | Mallireddy et al.,2026 | Đánh giá tín dụng tích hợp discrimination/calibration/stress/SHAP. | §§3.2–3.3,4.2,4.4;70/15/15;stress-shift khác train bootstrap;không dùng làm thẩm quyền pháp lý. |

## Ma trận nguồn cho rationale và giới hạn claim

| Lý do chuẩn bị cho người viết | Nguồn / locator | Điều được phép dùng | Điều chưa được phép suy ra |
|---|---|---|---|
| Ba họ mô hình đại diện | P02§3;P03§3;P06§3.4 | LR, cây đơn và boosting có tiền lệ làm các họ đối chiếu. | Không có chứng minh ba họ đủ đại diện mọi learner hoặc XGB luôn thắng. Không dùng assertion chất lượng của tác giả như kết quả đã tái lập. |
| Discrimination và probability quality cần đọc riêng | P09§3.1;P10§3;P11§2;S25Simulation | Brier có thành phần ngoài calibration; AUC/AP và reliability/ECE trả lời các khía cạnh khác. | Không suy AUC cao kéo theo calibrated probabilities; không ép trade-off hoặc xem Brier là calibration thuần. |
| Hiệu chuẩn sau fit | P09§5.3.2–3;P10/P11;D02§1.16.3 | Platt/isotonic có hình dạng và nhu cầu dữ liệu khác; giữ role calibration độc lập. | Ties có thể ảnh hưởng ranking không chứng minh nguyên nhân mức giảm AP cụ thể trong run; không đổi calibrator hậu nghiệm. |
| Global explanation stability có công trình đi trước | P19§3.8;S24§2;S26§3.3;S29abstract | Phân biệt biến thiên độ lớn, hạng và membership; giải thích rõ loại perturbation. | Không lấy local-instance SRA/CoV, KendallW trên79encodedfeatures hoặc thay prevalence làm cùng đại lượng Spearman/Jaccard23biến/fixedB/E của dự án. |
| Đánh giá tích hợp đã có tiền lệ | P19§3.7–3.8;S30§4.2/4.4 | Đặt đóng góp ở so sánh có kiểm soát, ba trục cùng protocol và truy vết bất định của lần chạy này. | **Không claim “đầu tiên đánh giá tích hợp”**. S31 còn chưa đọc được, không khẳng định khoảng trống đã tìm hết hoặc không có nghiên cứu gần hơn. |
| ECE và khoảng bất định | S21§§3–4;S22§3;S23§5.1 | Phân biệt population calibration/binned estimation/bootstrap conditional; trình bày giới hạn phương pháp. | Không dẫn một bài để chứng minh q2,5% ECE run vượt điểm; Jensen riêng trong P1 chỉ ràng buộc kỳ vọng bootstrap, không độ phủ hoặc bias dân số. |
| So giữa protocol khác nhau | P04framework;P06split/PCA;S26§3;S27Methodology;S30§3.3 | Đối chiếu dataset/split/prevalence/preprocessing/HPO/outputSHAP/background/resampling trước mọi so sánh. | Không bảng xếp hạng SOTA từ điểm công bố;không chuyển seed variance của paper thành CI của run hoặc đồng nhất các output probability/log-odds chưa xác minh. |

## Khoảng trống xác minh và cách tiếp nối

P15/P17 bị loại khỏi ma trận/Table2 hoạt động sau follow-up: publisher và legalOA thử lại vẫn lỗi, nên không giữ các claim benchmark41/8/6 hoặc phạm vi calibration chưa kiểm lại được. Hai mục gốc vẫn có trong source-log với metadata và mức đọc abstract lịch sử, không suy thành xác minh mới. S29 đã mở trực tiếp Publisher Highlights/Abstract để kiểm UK2016–2020/EuropeanDatawarehouse, hai tập công khai vàLIME/SHAP; không nâng thành full-method reading. P16/P20 chỉ metadata, không đưa vào Table2; P20 đã xác lập DOI thiếu bằng match title/Crossref. P05/P08 đọc chọn lọc nhưng không chọn vào ma trận trọng tâm; P18 chỉ abstract/counterfactual, không suy có hoặc không có global stability.

Follow-up Sol tự đọc Guo officialPMLR PDFp6§4.2 Eq9 cho temperature scaling vàpp4–5§4.1 cho binaryPlatt/isotonic; Kumarv2pp5–6§§4–4.1 cho scaling-binning,pp4–5§3/Prop3.3 cho population lower bound,p5§3.1 cho ImageNetthree-way. P10p1§1 choROC/APcontext,pp4–5 chofit/cal/crossentropy; P11p3§4 cho4000train và1000calibration riêng, cạnhTable2p2 vàlearningcurvesp6. Timestamp follow-up/version/pages ởsource-log; không nâng scope dựa lượt đọc reviewer.

S23 dùng preprint2014 dài83trang với locator riêng, citation journal2015; không gọi đó là toàn văn version-of-record đã đọc. ArXiv của P13/P19/S21/S22 và bản công bố tương ứng được gộp theo work, không đếm hai lần. Năm volume/online khác nhau được ghi rõ, đặc biệt P01/P02/P03/P05/P08. S27 dùng tên Kutlwano **Ramaboa** theo S28 correction, không giữ lỗi metadata gốc mà bỏ notice.

Crossref metadata, publisher headers/notices và version records đã kiểm trong phạm vi log; Crossref lúc đầu429 cho ba DOI rồi lấy lại thành công. Không thấy update-to ở các record gốc đã tải; điều này **không chứng nhận vắng mọi correction/retraction**, vì quan hệ có thể không được nộp đầy đủ. D05 online mang nhãn3.1.3 dù URLrelease3.1; không thay phiên bản run3.1.2. D04latest cũng không thay bằng chứng localSHAP0.49.1. Docs và dataset không tính để đủ22bài.

Cần review độc lập từng claim/locator và quyết định mức đủ đọc trước viết tổng quan cuối. Gate nguồn tổng thể vẫn **partial**: 22hàng hoạt động được giới hạn theo claim/locator đã đọc, nhưng các ô chưa kiểm và nguồn bị loại/chặn còn trong log; chưa đánh dấu Task2 hoàn tất. Các claim cần dùng trong phạm vi hàng đã kiểm có thể đưa cho reviewer đánh giá, không đồng nghĩa đọc hết mọi bài. Hai PR chuẩn bị trước là [PR35](https://github.com/nguyentrann0703/credit-default-reliability/pull/35) và [PR37](https://github.com/nguyentrann0703/credit-default-reliability/pull/37), lượt sửa sau review cập nhật inventory P2 thành partial và dẫn permalink tới head PR39 mới; checkpoint cũ giữ trong hồ sơ ngoài repo. Lượt recheck hiện chờ Neon medium; review Astra trước giữ là lịch sử.
