# Hồ sơ claim và bằng chứng v0.6 — chuẩn bị Item157

Đây là hồ sơ kỹ thuật sau khi xem kết quả, chưa phải bản thảo báo cáo hoặc nghiệm thu Item156. Ba RQ giữ dạng câu hỏi mở. Các contrasts trình bày sau đo, không phải so sánh xác nhận đã đăng ký trước, không điều chỉnh đa so sánh. Giữ nguyên số và CI frozen; chưa có phép ML mới.

Nguồn E luôn là [commit bằng chứng PR33](https://github.com/nguyentrann0703/credit-default-reliability/tree/1fc7077d3fd658b6b2c0f20989ee8ae7f6e96667/results/evidence/main-v06-20261216), source đo C là [PR32 SHA](https://github.com/nguyentrann0703/credit-default-reliability/tree/8abc721fc4c15d05a7404cc8400a723fe89ca3f2). Main ngày chuẩn bị còn ghi trạng thái lịch sử trước thực nghiệm; không dùng trạng thái đó thay manifests thực. Owner chưa nghiệm thu Item156.

## Claim–evidence–guardrails

| Câu hỏi | Kết quả có căn cứ | Nguồn / bất định | Không suy ra |
|---|---|---|---|
| RQ1: ba họ phân biệt thế nào? | Raw uniform: XGB AUC 0,77672 / AP 0,55215; LR 0,76767 / 0,54549; Tree 0,73732 / 0,48709. XGB−LR AUC +0,00905 [0,00153; 0,01633], AP +0,00667 [−0,00093; 0,01518]. LR vượt Tree theo cả AUC/AP. | E/final-metrics-ci.csv; contrasts.csv; CI hiệu ghép cặp. | AP qua 0 không chứng minh tương đương hoặc XGB hơn rõ LR; không SOTA hoặc ưu thế mọi quần thể. |
| RQ2: phân biệt tốt có xác suất tốt? | Trong raw uniform, XGB cũng có Brier/ECE thấp nhất (0,13457 / 0,01114). Brier XGB−LR và XGB−Tree có CI âm; ECE hai hiệu qua 0. LR có Brier thấp hơn Tree nhưng ECE điểm cao hơn. | E/final-metrics-ci.csv; contrasts.csv; Figure 3. | Không buộc ba trục phải đánh đổi. Brier là sai số xác suất tổng thể; ECE phụ thuộc bin và không thay thế Brier. |
| RQ2: hiệu chuẩn thay đổi gì? | Tree isotonic−raw ECE −0,00726 [−0,01063; −0,00216]; Brier qua 0; AP giảm khoảng 0,00374. Giữ đủ LR/Tree/XGB × Platt/isotonic ở cả hai nhánh bên dưới. | 48 calibration contrasts đầy đủ; E/Table 6 và supplemental. | Không chọn biến thể thắng sau đo; isotonic có thể tạo ties, chưa chứng minh ties gây mức giảm AP cụ thể. |
| RQ3: ổn định đến đâu? | Raw uniform XGB Spearman 0,8054, fixed Top-5 0,7704, fixed Top-10 0,6741; LR 0,6689 / 0,5704 / 0,5721; Tree 0,5432 / 0,4518 / 0,5414. PAY_0 đứng đầu mean ở cả ba. | E/table7.csv, table8.csv, stability-flags.csv; rank-notes.csv. | Mean absolute SHAP không nhân quả hoặc độ đúng giải thích. 45 cặp chung seed không là 45 quan sát độc lập; không p-value/CI ổn định. |
| Cả ba trục | Raw uniform XGB thuận lợi đồng thời về điểm phân biệt, Brier/ECE và stability. | Đối chiếu cùng panel và output raw class-1. | Không biến đồng thuận điểm thành thắng có ý nghĩa ở mọi metric; không suy luật đánh đổi hoặc luật không đánh đổi. |
| Balanced bổ sung | Raw có Brier khoảng 0,18–0,19 và ECE khoảng 0,20–0,22; Platt/isotonic giảm chênh xác suất theo điểm. | [36 balanced−uniform deltas](https://github.com/nguyentrann0703/credit-default-reliability/blob/1fc7077d3fd658b6b2c0f20989ee8ae7f6e96667/results/evidence/main-v06-20261216/cross-weight-deltas.csv). | Hai quy trình tune riêng; không cô lập tác động nhân quả weighting. |

## SD, CI và note đính chính ECE

SD mẫu (`ddof=1`) mô tả 10 seed train có mẫu chồng lặp. CI percentile 95% có điều kiện trên split, số khách mỗi lớp, 10 seed, các mô hình/calibrator đã fit. Mỗi trong 1.000 lượt bootstrap phân tầng có hoàn lại trên 6.000 khách dùng chung cho 18 panels; tính metric từng seed rồi mean và hiệu ghép cặp. Không gộp xác suất seed trước tính metric. CI không bao phủ refit hoặc thay quần thể; SD không là SE hay CI.

**Đính chính diễn giải trong review frozen:** ECE uniform/tree/isotonic **0,00636 [0,00700; 0,01403]** có điểm nằm dưới cận percentile. Đây là quan sát, không phải lỗi đổi dấu. Giữ nguyên CI, không kéo cận về điểm và không ép thanh sai số đối xứng. CI hiệu ECE isotonic−raw là đối tượng khác và giữ riêng.

Theo K07 và [evaluation_v06.py](https://github.com/nguyentrann0703/credit-default-reliability/blob/8abc721fc4c15d05a7404cc8400a723fe89ca3f2/src/credit_reliability/evaluation_v06.py), 10 bin cố định theo p đã fit; p ở biên thuộc bin bên phải, p=1 thuộc bin cuối, bin rỗng góp 0. Với bội số bootstrap Wᵢ*, ECE* = (1/N) Σ_b |Σ_{i∈b} Wᵢ*(pᵢ−yᵢ)|. Mỗi khách có kỳ vọng multiplicity bằng 1 trong lấy mẫu phân tầng giữ N₀/N₁; Jensen cho E*ECE* ≥ ECE quan sát, kể cả sau mean seed. Điều này chỉ ràng buộc **kỳ vọng bootstrap**, không chứng minh phân vị 2,5% vượt điểm, độ phủ CI, bias dân số hoặc dấu bias của hiệu. Không dùng nguồn phương pháp để chứng minh phân vị cụ thể của run. Note này bổ sung cách đọc; không sửa báo cáo review đã đóng.

Nguồn bootstrap: [uncertainty.py](https://github.com/nguyentrann0703/credit-default-reliability/blob/8abc721fc4c15d05a7404cc8400a723fe89ca3f2/src/credit_reliability/uncertainty.py) và [uncertainty_v06.py](https://github.com/nguyentrann0703/credit-default-reliability/blob/8abc721fc4c15d05a7404cc8400a723fe89ca3f2/src/credit_reliability/uncertainty_v06.py), K13. Kiểm containment 171 nhóm × 4 = 684 trường hợp ghi trong claims-checks.json: 18 nhóm điểm và 153 nhóm hiệu, đúng một điểm ngoài CI nêu trên. Đây không là lần tái tính bootstrap.

## RQ3: hạng, zero và đơn vị bất định

B128/E512 cố định, 10 permutations, raw xác suất lớp 1, 23 biến gốc. Mean |SHAP| được tính trên E rồi mean seed. Table 7 xếp ordinal theo mean, phá hòa tên tăng dần; Spearman dùng midrank đồng hạng từng seed. Fixed Top-5/10 phá hòa tên tăng dần; positive Top-k là phụ, chỉ lọc giá trị **>0 chính xác** trước lấy k.

Mỗi mô hình có 45 cặp phụ thuộc; Table 8 có valid=45, NA=0 ở cả 15 hàng. Bỏ mỗi seed còn 36 cặp; jackknife SE thăm dò có điều kiện B/E, không phải SD hay CI 95%. Tree có 7–12 biến khác 0, 5/10 seed có zero ở Top-10. Fixed Top-10 0,5414 so với positive Top-10 0,5117 phải đọc cùng cờ K12.

[rank-notes.csv](rank-notes.csv) mô tả bổ sung sau đo từ 690 aggregate keys đã băm theo manifest B, nối 69 hàng Table 7. Ví dụ LR BILL_AMT4 hạng mean 12 nhưng midrank seed từ 2 đến 23; SEX hạng mean 9, seed từ 3 đến 21. Khoảng hạng có đồng hạng được giữ, không suy đổi hạng chỉ từ SD độ lớn. Các zero của Tree tạo midrank cùng nhóm và ảnh hưởng membership Top-k; đó là quy ước đo, không bằng chứng biến không tác động nhân quả.

## Cấu hình hai nhánh và phạm vi kiểm

[Lock candidates](../../protocol/lock-v06-20261214.json) chọn riêng theo weight nhưng cả ba họ trùng params: LR C=0,1; Tree max_depth=4/min_samples_leaf=50; XGB max_depth=3/learning_rate=0,05/n_estimators=200. Candidate IDs riêng; 60 base fits được fit riêng theo cấu hình trên cùng 10 ordered train draws ghép cặp giữa họ/nhánh. Các calibrator fit riêng nhưng dùng chung phân hoạch calibration 3.000; không phải 60 lần lặp thống kê độc lập. Không giải thích chênh lệch bằng “params đổi” hoặc tác động causal thuần trọng số.

Receipt saved-only lịch sử ghi 5.187 kiểm, 180 hàng metric panel/seed, hash stream 1.000 draws, đại số 153×1.000 hiệu và 171 bộ CI. Chỉ **6 draws (0,1,17,99,499,999)×18×10** được tính metric độc lập; không nhận đã numerical recompute cả 1.000 draws. Review trước xem 9 PNG; đó không phải lượt kiểm ảnh mới ở Item157.

Item157 chạy lại phép tổng hợp trên saved CSV: 72 mean và 72 SD, 144 nhóm metric/bảng (mỗi nhóm so mean và SD) qua bốn bảng 5/6, 36 matched deltas và CI, 60 hướng hiệu/CI (kiểm riêng bằng nhân dấu và sort endpoints), 690 importance keys và 69 mean/SD Table 7. Sai số tuyệt đối tối đa cho phép 1e−12. Negative cases thiếu khóa, trùng khóa, sai hash đều bị chặn. Không đọc predictions/phi/draws/joblib; không import thư viện ML hoặc gọi ML.

Tái tạo: `python3 docs/prereport/v06/prepare-claims.py --importance <local-aggregate-importance.csv> --importance-sha256 130a87b303aadf1869482036e9f8f7bd5d9484351ede1d5411bba8b3445a06db --output docs/prereport/v06`. Git object E phải có cục bộ. Không đưa aggregate đầu vào local hoặc manifest chứa private metadata vào Git. Output receipt lưu hash, không đường dẫn máy.

## Toàn bộ contrasts calibration − raw

Các khoảng dưới đây là CI hiệu có điều kiện, không điều chỉnh đa so sánh. `contrasts.csv` giữ full precision và source_key/reversed cho 60 hàng; 12 hàng raw liên mô hình được giữ ở đó. Giá trị âm Brier/ECE là giảm điểm sai số; âm AUC/AP là giảm phân biệt.

| Nhánh/model/variant − raw | Metric | Δ [95% CI] |
|---|---|---|
| uniform/lr/platt | roc_auc | -0.00000 [-0.00000; +0.00000] |
| uniform/lr/platt | average_precision | -0.00000 [-0.00000; +0.00000] |
| uniform/lr/platt | brier | -0.00001 [-0.00014; +0.00012] |
| uniform/lr/platt | ece | +0.00024 [-0.00068; +0.00259] |
| uniform/lr/isotonic | roc_auc | -0.00150 [-0.00209; -0.00081] |
| uniform/lr/isotonic | average_precision | -0.02170 [-0.02599; -0.01779] |
| uniform/lr/isotonic | brier | +0.00038 [-0.00034; +0.00109] |
| uniform/lr/isotonic | ece | -0.00428 [-0.00913; +0.00346] |
| uniform/tree/platt | roc_auc | +0.00000 [+0.00000; +0.00000] |
| uniform/tree/platt | average_precision | +0.00000 [+0.00000; +0.00000] |
| uniform/tree/platt | brier | -0.00001 [-0.00007; +0.00006] |
| uniform/tree/platt | ece | -0.00123 [-0.00293; +0.00183] |
| uniform/tree/isotonic | roc_auc | -0.00002 [-0.00019; +0.00016] |
| uniform/tree/isotonic | average_precision | -0.00374 [-0.00595; -0.00157] |
| uniform/tree/isotonic | brier | -0.00028 [-0.00071; +0.00015] |
| uniform/tree/isotonic | ece | -0.00726 [-0.01063; -0.00216] |
| uniform/xgb/platt | roc_auc | +0.00000 [+0.00000; +0.00000] |
| uniform/xgb/platt | average_precision | +0.00000 [+0.00000; +0.00000] |
| uniform/xgb/platt | brier | -0.00002 [-0.00016; +0.00013] |
| uniform/xgb/platt | ece | +0.00061 [-0.00168; +0.00243] |
| uniform/xgb/isotonic | roc_auc | -0.00164 [-0.00213; -0.00116] |
| uniform/xgb/isotonic | average_precision | -0.02242 [-0.02677; -0.01844] |
| uniform/xgb/isotonic | brier | +0.00039 [-0.00011; +0.00086] |
| uniform/xgb/isotonic | ece | +0.00228 [-0.00356; +0.00671] |
| balanced/lr/platt | roc_auc | -0.00000 [-0.00000; +0.00000] |
| balanced/lr/platt | average_precision | -0.00000 [-0.00000; +0.00000] |
| balanced/lr/platt | brier | -0.04816 [-0.05036; -0.04589] |
| balanced/lr/platt | ece | -0.19729 [-0.20201; -0.18781] |
| balanced/lr/isotonic | roc_auc | -0.00182 [-0.00242; -0.00116] |
| balanced/lr/isotonic | average_precision | -0.02285 [-0.02840; -0.01834] |
| balanced/lr/isotonic | brier | -0.04778 [-0.04987; -0.04560] |
| balanced/lr/isotonic | ece | -0.20169 [-0.20463; -0.19272] |
| balanced/tree/platt | roc_auc | +0.00000 [+0.00000; +0.00000] |
| balanced/tree/platt | average_precision | +0.00000 [+0.00000; +0.00000] |
| balanced/tree/platt | brier | -0.05047 [-0.05262; -0.04838] |
| balanced/tree/platt | ece | -0.20527 [-0.20750; -0.19657] |
| balanced/tree/isotonic | roc_auc | +0.00018 [-0.00022; +0.00057] |
| balanced/tree/isotonic | average_precision | -0.00414 [-0.00687; -0.00139] |
| balanced/tree/isotonic | brier | -0.05060 [-0.05277; -0.04853] |
| balanced/tree/isotonic | ece | -0.21058 [-0.21192; -0.20197] |
| balanced/xgb/platt | roc_auc | +0.00000 [+0.00000; +0.00000] |
| balanced/xgb/platt | average_precision | +0.00000 [+0.00000; +0.00000] |
| balanced/xgb/platt | brier | -0.04428 [-0.04643; -0.04216] |
| balanced/xgb/platt | ece | -0.18895 [-0.19171; -0.17968] |
| balanced/xgb/isotonic | roc_auc | -0.00173 [-0.00228; -0.00117] |
| balanced/xgb/isotonic | average_precision | -0.02427 [-0.02983; -0.01917] |
| balanced/xgb/isotonic | brier | -0.04367 [-0.04582; -0.04160] |
| balanced/xgb/isotonic | ece | -0.18854 [-0.19099; -0.18018] |
