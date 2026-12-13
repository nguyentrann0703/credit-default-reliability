# Thiết kế thực nghiệm — phiên bản 0.4

**Ngày 13/12/2026, chủ sở hữu đã duyệt phương pháp K01–K13.** Phạm vi nghiên cứu bám [đề cương đã duyệt](PROPOSAL.md). Chủ sở hữu đã chốt B = 128 khách nền trước đó, duyệt E = 512 và 10 lượt hoán vị ngày 13/12/2026, đồng thời giao bổ sung diagnostic nhóm hồ sơ trùng. Đặc tả v0.4 giữ các sửa I1–I5 đã được review đạt ở v0.3. Cập nhật triển khai14/12: diagnostic30 đã chạy/review, pipeline đã có CV570 và kiểm dev; xem [PROGRESS](PROGRESS.md) cho bằng chứng thực. Main10/test cuối chưa chạy. Việc khóa preregistration và cho phép chạy thí nghiệm chính là các bước riêng; đợt implementation không đổi phương pháp.

## Phạm vi và câu hỏi nghiên cứu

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

## Dữ liệu và thiết kế so sánh

### K01 — Bốn vai trò dữ liệu

Chia cố định 30.000 khách theo hàng, phân tầng theo nhãn. Cả ba mô hình dùng cùng ID trong từng tập.

| Tập | Số khách | Vai trò |
|---|---:|---|
| Train | 18.000 (60%) | Dành riêng khách làm nền SHAP, chọn cấu hình bằng CV và lấy mẫu huấn luyện |
| Calibration | 3.000 (10%) | Học hàm Platt và isotonic cho từng mô hình đã huấn luyện |
| Dev_eval | 3.000 (10%) | Kiểm tra trong phát triển và chọn tập khách cần giải thích SHAP |
| Test cuối | 6.000 (20%) | Đánh giá trên cùng khách sau khi khóa quy trình và được phép chạy chính |

Tập test được giữ kín trong quá trình chọn cấu hình, hiệu chuẩn và kiểm độ nhạy SHAP.

### K02 — Seed và nguồn biến thiên

Dùng seed 271828 để chia dữ liệu, hai lần chia bên trong dùng lần lượt 271829 và 271830. Dùng 10 seed lấy mẫu train từ 2101 đến 2110. Seed mô hình là 31415, seed CV là 57721 và seed SHAP là 161803. Bốn tập ở K01 giữ nguyên qua các seed. K11 quy định phần thay đổi giữa các lần huấn luyện.

Recipe tái lập giữ nguyên thứ tự hàng từ XLS chính thức có checksum trong
[manifest](data/manifest.json), đọc sheet `Data`, header chỉ số 1. Dùng
`train_test_split` phân tầng theo nhãn: tách test 20% với 271828; tách phần held
25% của development với 271829; chia held đôi thành calibration/dev_eval với
271830. Giữ thứ tự trả về, không sort theo ID. Phiên bản thư viện theo
`requirements.lock` của bằng chứng SHAP. `subset(F,n,s)` lấy đầu ra thứ nhất của
`train_test_split(F, train_size=n, stratify=F[target], random_state=s)`.

Mẫu lồng dùng `first=subset(F,n_small,s)`, bỏ các ID của first khỏi F nhưng giữ
thứ tự F, rồi `extra=subset(remaining,n_large-n_small,s+100)`; concat **first,
extra** theo thứ tự đó, không trộn/sort lại. B128 dùng first32 seed **271833**,
extra96 seed **271933**; E512 dùng first128 seed **271834**, extra384 seed
**271934**. SHA256 là băm bytes mảng ID có thứ tự, kiểu **little-endian signed
int64 (`<i8`), C order**, không băm văn bản JSON/CSV:

| Mẫu | SHA256 ordered IDs |
|---|---|
| B128 | `163273b5e1c902739464310794d973c6ecf202cc840c7178bc92f23219092d9b` |
| E512 đã duyệt | `02aa7230f0ddaf367a4258a9e47e91c111fc148b6e5a0b35dff03e2ab31e70a9` |

Danh sách ID giữ local. Trước CV/bootstrap phải tái tạo đúng B128 này và loại
toàn bộ 128 ID khỏi train18000, thu được **train_pool17872**; lấy trực tiếp
subset128 với một seed không tương đương mẫu lồng. Đây là tiêu chí kiểm triển
khai main, chưa phải khẳng định đã thêm split main vào `src`.

### K03 — Tiền xử lý, mã PAY và trọng số lớp

Giữ tệp gốc để đối chiếu và dùng ID để ghép kết quả theo khách. Ma trận đầu vào gồm 23 biến dự báo, loại ID và nhãn đích. Giữ các hồ sơ có ID khác nhau dù trùng đặc trưng, các mã chưa rõ nghĩa, hóa đơn âm và giá trị cực trị theo [báo cáo audit](docs/data_audit_report.md). Dữ liệu gốc có 0 ô thiếu. Phân tích chính giữ các giá trị quan sát được, không cắt ngọn hay dùng SMOTE.

Học phép chuẩn hóa biến số và danh mục one-hot chỉ từ phần train của mỗi fold hoặc mẫu bootstrap đang fit. One-hot các cột `SEX`, `EDUCATION`, `MARRIAGE`. Danh mục chưa gặp lúc fit được biểu diễn bằng toàn số 0 trong nhóm cột tương ứng và được ghi nhận khi đánh giá.

Với cả sáu cột **trạng thái trả nợ** (`PAY_0`, `PAY_2` đến `PAY_6`), thử ba cách biểu diễn. Các cột số tiền `PAY_AMT1` đến `PAY_AMT6` vẫn là biến số.

1. **Dạng số gốc** giữ mã nguyên và chuẩn hóa như biến số.
2. **One-hot** học các mức quan sát được riêng cho từng tháng.
3. **Kết hợp** biểu diễn mỗi tháng bằng phần dương `max(PAY, 0)` và ba cờ riêng cho các mã −2, −1, 0. Chỉ chuẩn hóa sáu phần dương; giữ nguyên 18 cờ 0/1. Giữ mã gốc để đối chiếu, không gán ý nghĩa suy đoán cho −2 hoặc 0.

Ghép mỗi cách mã hóa với hai cách huấn luyện: trọng số đều hoặc trọng số lớp nghịch tần suất tính trên phần dữ liệu đang fit. Tập calibration và các tập đánh giá dùng trọng số đều và tỷ lệ lớp tự nhiên. K04 chọn một tổ hợp cho từng họ mô hình.

Mọi biến số gốc được chuẩn hóa (gồm sáu PAY ở numeric); mọi cột one-hot không
chuẩn hóa. Cả ba họ ở chế độ balanced đều tính
`compute_sample_weight('balanced', y_fit)` trên đúng fold-train hoặc bootstrap
draw đang fit: `w_i=N/(2*N_class_i)`, tổng trọng số bằng N. Uniform dùng trọng
số 1. Truyền một lần vào `estimator.fit(..., sample_weight=w)`; không đồng thời
bật `class_weight` hoặc `scale_pos_weight` khác 1. Preprocessor vẫn fit trên X
fold-train/bootstrap chuẩn, **unweighted**. Diagnostics danh mục chưa gặp phải
bao gồm SEX/EDUCATION/MARRIAGE và cả sáu PAY khi one-hot; kiểm trên fold-validation,
B, E, calibration, dev_eval; test chỉ khi được phép mở test. Ghi mã, số lượng,
tỷ lệ và nhóm cột bị all-zero, không âm thầm bỏ khách hay fit lại encoder.

### K04 — Dò cấu hình một lần bằng CV

Trên train_pool17872 đã dành riêng đúng B128, tạo **5 fold phân tầng dùng chung**
bằng `StratifiedKFold(n_splits=5, shuffle=True, random_state=57721)`.
Mỗi tổ hợp học trên bốn fold và chấm trên fold còn lại, luân phiên đủ năm lượt.
Kết hợp mọi cấu hình trong bảng với ba cách mã hóa PAY và hai chế độ trọng số.

| Họ mô hình | Lưới siêu tham số | Cấu hình mô hình | Lần fit CV |
|---|---|---:|---:|
| Logistic Regression | C ∈ {0.01, 0.1, 1, 10, 100} | 5 | 150 |
| Cây quyết định nông | Độ sâu {2, 3, 4} × số khách tối thiểu ở lá {20, 50} | 6 | 180 |
| XGBoost | Độ sâu {2, 3} × tốc độ học {0.05, 0.10} × số cây {100, 200} | 8 | 240 |
| **Tổng** | **19 × 3 cách PAY × 2 chế độ trọng số × 5 fold** | **19** | **570** |

Chọn riêng trong từng họ. Lấy tất cả tổ hợp có ROC-AUC trung bình cách mức cao nhất tối đa 0,0001. Trong nhóm này, chọn AP trung bình cao nhất. Nếu hòa, ưu tiên C nhỏ hơn với LR; cây nông hơn rồi số khách tối thiểu ở lá lớn hơn với cây đơn; ít cây hơn, độ sâu nhỏ hơn rồi tốc độ học nhỏ hơn với XGBoost. Nếu vẫn hòa, ưu tiên PAY theo **numeric, onehot, hybrid**, trọng số theo **uniform, balanced**, cuối cùng candidate index ổn định. Index được tạo trước CV theo grid trong JSON (thứ tự model params, PAY, weight; vòng weight trong cùng), lưu cùng điểm từng fold. Thứ tự ordinal này là quyết định triển khai routine của coordinator ngày 13/12/2026, không phải phê duyệt riêng của giảng viên. Lỗi fold hoặc cảnh báo convergence phải được lưu và surfaced để xử lý trước khi chọn; không âm thầm bỏ candidate hoặc lấy trung bình trên ít hơn năm fold.

Sau CV, ba refit trên toàn train_pool của **cả ba winners** dùng validation/debug
và dev-SHAP; không đưa ba refit này vào 30 bootstrap fits chính (3 họ × 10 seed).
Riêng CV chỉ thực hiện một lần, đủ **570 fits**. Đối chiếu uniform ở K06 có tối
đa 30 base fits bổ sung, đếm riêng; các fit calibrator cũng ghi riêng, không tính
là base fits hay CV. Không có SHAP cho nhánh uniform phụ.

### K05 — Số vòng XGBoost

Tắt early stopping. Mỗi lần fit học đủ 100 hoặc 200 cây theo cấu hình. Giữ số cây đã chọn qua 10 seed.

## Đánh giá xác suất và giải thích SHAP

### K06 — Hiệu chuẩn sau huấn luyện

Với từng mô hình ở từng seed, giữ cố định mô hình gốc. Dùng dự đoán và nhãn thật của cùng 3.000 khách calibration, với trọng số đều, để học độc lập hai hàm:

- **Platt** dùng hồi quy logistic có hệ số chặn và hệ số góc trên `logit(clip(p_default, 1e-6, 1−1e-6))`, với C = 1e6.
- **Isotonic** nhận trực tiếp xác suất gốc và dùng `out_of_bounds="clip"` ngoài miền đã học.

Lưu và đánh giá cả ba phiên bản (gốc, Platt, isotonic) trên cùng ID đánh giá. Báo cáo ROC-AUC và AP của lớp vỡ nợ cho RQ1, cùng Brier và ECE để đối chiếu khả năng phân biệt với chất lượng xác suất ở RQ2. Ghi đủ bốn chỉ số cho từng phiên bản vì biến đổi có thể tạo đồng hạng hoặc thay đổi thứ tự. Các phép chấm này dùng xác suất trực tiếp.

Ép `p_default` sang float64 trước xuất/tính chỉ số; kiểm hữu hạn, [0,1] và ánh
xạ class1, không dùng nhãn cứng hoặc nhầm cột xác suất.

RQ2 chính so sánh **các pipeline thắng CV**, gồm lựa chọn encoding và trọng số,
không quy chất lượng raw probability thành bản chất riêng của thuật toán.
Đối chiếu phụ đồng nhất uniform cho cả ba họ: từ các ứng viên uniform **đã có
điểm trong 570 fits**, chọn tốt nhất theo cùng luật AUC/AP và tie-break K04,
cố định cấu hình qua 10 seed. Nếu winner chính là uniform thì reuse fit và
calibrators chính; nếu balanced thì fit nhánh uniform riêng trên cùng draw,
fit Platt/isotonic riêng trên cùng calibration. Báo raw/Platt/isotonic và các
chỉ số RQ2 riêng theo nhánh, không trộn nguồn kết luận; tối đa 30 base fits
thêm và không thêm CV. RQ3 chỉ giải thích main CV winners.

Balanced có thể thay đổi mặt bằng xác suất và tương tác điều chuẩn. Dự đoán
hằng tối ưu weighted logloss với balanced bằng 0,5; điều này **không** suy ra
mean p của mọi mô hình có đặc trưng luôn lên 0,5. Chưa thêm prior-odds correction.

### K07 — Brier, ECE và biểu đồ độ tin cậy

Brier nhị phân là trung bình `(p_default − y)²`, không nhân hệ số 2. ECE dùng 10 khoảng rộng 0,1 trên [0, 1]. Mỗi khoảng chứa biên trái, riêng khoảng cuối chứa cả 1. Trong từng khoảng, lấy độ lệch tuyệt đối giữa xác suất trung bình và tỷ lệ vỡ nợ quan sát. ECE là trung bình các độ lệch này, có trọng số theo số khách. Khoảng rỗng có số khách bằng 0, trung bình là NA và đóng góp bằng 0. Vẽ biểu đồ độ tin cậy với số khách mỗi khoảng cho mọi mô hình, phiên bản và seed.

### K08 — Đại lượng được SHAP giải thích

RQ3 giải thích pipeline gốc đã fit, gồm cả tiền xử lý. Dùng xác suất vỡ nợ lớp 1 trước hiệu chuẩn và hàm liên kết đồng nhất cho cả ba họ mô hình. Giá trị nền cộng các đóng góp SHAP cho ra xác suất gốc của khách. Cách chọn này tách biến thiên của mô hình gốc khỏi tác động của Platt và isotonic ở RQ2.

### K09 — Phép hoán vị và độ nhạy của thứ hạng

Dùng `PermutationExplainer` với `Independent` masker trên 23 cột gốc. Che một cột bằng giá trị từ khách nền trước khi chạy toàn bộ pipeline. Kiểm sai số cộng tính tối đa 1e-5. Phép che có thể tạo ra tổ hợp ít gặp giữa các biến tương quan, đặc biệt với hóa đơn và lịch sử trả nợ.

Trước khi cố định ngân sách, so **5 và 10 lượt hoán vị xuôi/ngược** trên cùng mô hình đã fit, cùng B, E và seed bộ giải thích. Đối chiếu thứ hạng và Top-5/Top-10 theo K12. Phép kiểm cộng tính đạt vẫn có thể đi kèm thay đổi thứ hạng. Ghi kết quả kiểm và số lượt cuối cùng trước khi khóa quy trình.

### K10 — Chọn khách nền B và khách được giải thích E

Lấy B phân tầng từ train và E từ dev_eval. Nhãn chỉ hỗ trợ chọn mẫu phân tầng. Dùng các mẫu lồng nhau để kiểm riêng ảnh hưởng của mỗi cỡ mẫu trên tập phát triển:

| So sánh | Giữ cố định | Thay đổi |
|---|---|---|
| Quy mô nhóm được giải thích | B = 32 | E từ 128 lên 512, giữ 128 khách ban đầu |
| Quy mô nhóm nền | E = 512 | B từ 32 lên 128, giữ 32 khách nền ban đầu |

Trong phép so sánh, giữ nguyên mô hình, số lượt hoán vị và seed. Để toàn bộ khách nền ứng viên nằm ngoài dữ liệu học, dành riêng danh sách B lớn nhất trước khi tạo fold hoặc fit mô hình dùng cho phép kiểm. Ghi rõ ID dành riêng và tập train thực dùng khi bàn giao. So thứ hạng và thành phần Top-5/Top-10. Ghi kết quả để chủ sở hữu xem xét nếu thứ hạng còn thay đổi nhiều. **Chủ sở hữu đã chốt B = 128.** Tập train còn 17.872 khách sau khi dành riêng B. Cỡ E = 512 và 10 lượt hoán vị đã được owner duyệt ngày 13/12/2026 sau kiểm phát triển. Xem [báo cáo kiểm độ nhạy](results/evidence/shap-dev-s2101/report.md). Sau khi chọn, lưu ID theo thứ tự và mã băm, dùng cùng B/E cho cả ba mô hình và 10 seed. Kaggle là môi trường có thể sử dụng khi thực hiện các phép kiểm phát triển.

K02 là recipe có thẩm quyền cho đúng B/E đã dùng trong bằng chứng; B32/E128
là prefix tương ứng của B128/E512. Không thay bằng phép chọn subset đơn lẻ.
Triển khai phải kiểm checksum B/E, kích thước và loại B khỏi pool trước mọi CV
hoặc bootstrap, cùng tính tách biệt vai trò. E512 đã được owner chốt ngày 13/12/2026.

### K11 — Tạo 10 mẫu huấn luyện

Sau khi dành riêng B, lấy mẫu khách train có hoàn lại trong từng lớp, giữ số lượt rút bằng số khách của mỗi lớp trong tập được lấy mẫu. Cả ba họ dùng cùng danh sách và số lần xuất hiện của từng ID ở cùng seed. Lưu chỉ số lượt rút để phân biệt các lượt trùng ID. Fit lại tiền xử lý và mô hình theo cấu hình đã chọn, rồi fit lại hai hàm hiệu chuẩn trên tập calibration cố định. Giữ B, E, seed mô hình và seed SHAP cố định qua các lần huấn luyện.

Recipe draw: một `numpy.random.default_rng(seed)` cho mỗi seed, lần lượt lớp0
rồi lớp1; trong từng lớp giữ thứ tự pool và lấy `rng.integers(len(g), size=len(g))`,
concat các lượt rút lớp0 rồi lớp1. Cùng draw cho main và uniform supplementary.

### K12 — Xếp hạng 23 biến và so độ ổn định

Cho từng mô hình và seed, lấy trung bình độ lớn đóng góp SHAP của từng biến trên cùng E rồi xếp giảm dần. Một cột gốc là một đơn vị giải thích, kể cả khi đã được one-hot bên trong pipeline. Lưu đóng góp có dấu, giá trị nền và sai số cộng tính cho từng khách ở local.

So từng cặp seed của cùng họ mô hình bằng Spearman trên cả 23 hạng và Jaccard trên Top-5/Top-10 (số biến chung chia số biến thuộc hợp hai tập). Spearman dùng hạng trung bình khi đồng hạng. Nếu hòa ở ranh giới Top-k, dùng tên cột gốc tăng dần và ghi số giá trị bằng nhau hoặc bằng 0. Khi mọi mức quan trọng bằng nhau, ghi Spearman là NA kèm lý do và đánh dấu Top-k thiếu thông tin phân biệt.

Giữ Jaccard fixed Top-5/10 là chỉ số chính. Mỗi model/seed lưu `n_nonzero`,
`vector_constant`, `spearman_undefined` và lý do; mỗi k lưu `top_k_has_zero`,
`top_k_zero_count`, `boundary_tie_count`: chỉ khác 0 nếu importance hạng k bằng hạng k+1;
nếu có hòa cắt biên, đếm toàn bộ biến bằng giá trị tại biên (trong và ngoài Top-k). Mỗi cặp lưu cờ/lý do của hai đầu.
Phân tích phụ dùng `S_k+={f thuộc Top-k: importance(f)>0}` với threshold
**exact 0**, không tự đặt epsilon. Jaccard tích cực bằng giao/hợp: cả hai rỗng
thì NA (`both_positive_sets_empty`), chỉ một rỗng thì 0. Đồng hạng nonzero vẫn
theo tên cột tăng dần và lưu quy tắc. Fixed Top-k có zeros có thể phụ thuộc tên
cột; không diễn giải cây ổn định chỉ từ Jaccard cao. Table 8/Figure 5 báo cả
chỉ số chính, phụ, số cặp hợp lệ/NA và các cờ. Các cột/cờ mới đã có trong
schema v2/code/tests phát triển; pilot lịch sử giữ version1.

### K13 — Dao động giữa các seed và độ bất định

1. **Biến thiên theo mẫu train.** Báo cáo điểm từng seed và trung bình, độ lệch chuẩn mẫu **ddof=1** qua 10 lần huấn luyện, có điều kiện theo phân hoạch, cấu hình, calibration và B/E đã chọn. Tính metric từng seed rồi mean/SD; không thay bằng metric trên xác suất trung bình. Mười mẫu train chồng lặp, nên không dùng khoảng tin cậy t với giả định 10 lần chạy độc lập.
2. **RQ1 và RQ2.** Sau khi được phép chấm test cuối, giữ cố định các mô hình và dự đoán. Tạo 1.000 mẫu bootstrap khách test có hoàn lại, phân tầng theo nhãn và giữ số lượt từng lớp. Trong mỗi mẫu, mọi mô hình, seed và phiên bản xác suất dùng cùng lượt rút ID. Tính ROC-AUC, AP, Brier và ECE riêng từng seed rồi lấy trung bình qua seed. Tính chênh lệch ghép cặp trong cùng mẫu. Dùng các phân vị 2,5% và 97,5% cho khoảng tin cậy 95% của điểm và chênh lệch. Quy trình này đo bất định theo mẫu khách test với các mô hình đã fit.
3. **RQ3.** Báo cáo độ ổn định trung bình trên 45 cặp của 10 seed trong từng họ. Jackknife lần lượt bỏ từng seed, mỗi lần tính lại trung bình trên 36 cặp còn lại. Ước lượng độ bất định này mang tính thăm dò và phụ thuộc vào B/E cố định. Các cặp dùng chung seed nên không thể coi 45 cặp là 45 quan sát độc lập.

Bootstrap test dùng một stream `numpy.random.default_rng(271835)` khởi tạo một lần,
loop 1.000 lượt; trong mỗi lượt rút lớp0 rồi lớp1 theo thứ tự ID test gốc,
concat lớp0 rồi lớp1, giữ số lượt mỗi lớp; không reset RNG trong loop.
Bootstrap test dùng seed **271835**, phân vị 2,5/97,5 theo linear interpolation
(NumPy `method='linear'`). Jackknife với R=10 và U_leave_i là trung bình cặp
khi bỏ seed i: `SE=sqrt((R-1)/R * sum((U_leave_i-mean_leave)^2))`.
Báo SE thăm dò, **chưa thiết kế CI 95% cho stability**. Nếu cặp/leave-one có
NA (vector hằng hoặc hai tập tích cực rỗng), báo số hợp lệ và lý do; không điền
NA bằng 0. Trung bình cặp dùng các cặp hợp lệ và ghi mẫu số thực tế; chỉ báo
jackknife SE khi mọi trung bình cần thiết xác định, đồng thời ghi cờ nếu số
cặp hợp lệ khác 45/36 danh định.

### Quy tắc tổng hợp bảng và hình (v0.4; implementation được kiểm bằng dữ liệu dev)

- **Table 5/6:** metric mean/SD từ 10 điểm seed theo K13, tách main và uniform
  supplementary. Figure không thay thế AUC/AP chính.
- **Figure 2:** mỗi seed là đường ROC/PR mờ. Mean curve trên grid cố định
  `linspace(0,1,1001)` của FPR (ROC) hoặc recall (PR). Gọi `roc_curve(..., drop_intermediate=False)`. ROC: sort FPR tăng,
  gộp FPR trùng bằng max TPR, nội suy tuyến tính. PR: đảo/sort recall tăng,
  gộp recall trùng bằng max precision, nội suy bậc thang lấy giá trị tại recall
  nhỏ nhất >= grid (left search). Seed traces giữ endpoints do metric trả về;
  mean grid áp dụng luật gộp trùng nói trên (kể cả tại biên), lấy trung bình
  tung độ bằng trọng số đều qua 10 seed. Không gán diện tích mean curve làm
  AUC/AP chính.
- **Figure 3:** cố định bins K07 qua mọi seed/model/variant. Dùng seed traces
  hoặc small multiples; nếu overlay mean thì mỗi bin mean p/rate qua các seed
  có bin không rỗng, ghi số seed đóng góp và count từng seed. Bin rỗng NA,
  không pooled khách lặp qua seed như quan sát độc lập, không tính ECE từ
  mean bins thay cho mean ECE.
- **Table 7:** mỗi biến `mean_seed(mean_E(abs(phi)))`, SD giữa seed ddof=1,
  rank theo mean giảm dần, hòa theo tên gốc. Giữ bảng từng seed để truy vết.
  Biểu đồ mức quan trọng SHAP không đánh số ở §3.6 dùng đúng mean của Table 7
  và thanh sai số ±1 SD giữa seed (ddof=1).
- **Figure 4:** beeswarm từng model dùng **seed2101 chọn trước**, cùng E, phi
  có dấu trên probability lớp1. Ghi rõ seed đại diện preselected, không chọn
  best seed. Figure 5/Table 8 bổ sung stability trên đủ 10 seed theo K12/K13.

## Bằng chứng hiện có và việc còn mở

- **Pilot kiểm tra pipeline** dùng hai seed 1101/1102, các tập train/calibration/dev_eval cỡ 1.200/800/240, B/E = 8/16 và một lượt hoán vị. Sáu lần huấn luyện dùng cấu hình cố định: LR C = 1, cây sâu 3 với ít nhất 20 khách mỗi lá, XGBoost sâu 2 với tốc độ học 0,1 và 30 cây. Ba phiên bản xác suất đã chạy trên dữ liệu phát triển.
- **Benchmark một seed trên CPU** dùng B/E = 32/128 và năm lượt hoán vị. Bài đo này cung cấp thời gian chạy cho một cấu hình; chọn ngân sách SHAP và B/E vẫn cần kết quả kiểm độ nhạy ở K09–K10. Xem [nhật ký và bằng chứng](PROGRESS.md).
- **Hồ sơ trùng đặc trưng.** Phân tích chính dùng phân hoạch K01 và giữ các ID khác nhau. Diagnostic chia nhóm trong train_pool đã được owner giao bổ sung; xem mục dưới. Audit đã thấy **15 nhóm hồ sơ** chung train/test, không phải số khách: chưa có căn cứ gọi đó là 15/6.000 khách hay 0,25% khách. Giới hạn cross-role vẫn còn, không chuyển khách test vào train hoặc dùng nhãn test để thiết kế.
- **Trước khi chạy chính**, ghi số lượt SHAP, danh sách B/E và bằng chứng đã dùng để chọn; triển khai/kiểm diagnostic hồ sơ trùng đã đặc tả và đối chiếu cấu hình triển khai với bản thiết kế này. Các tệp pilot và các giới hạn của CLI pilot mô tả lần chạy thử. Việc khóa preregistration, chạy chính, đánh giá test cuối và tổng quan 15–25 bài cho Task 2 còn ở phía trước.

## Diagnostic hồ sơ trùng trong phát triển — đặc tả v0.4

Bằng chứng30 fits và review đã có tại [báo cáo](results/evidence/group-diagnostic-20261214/Reportvi.md).
Đợt triển khai pipeline14/12 chỉ đối chiếu split audit mới với bằng chứng cũ bằng0fit,
không chạy lại30 fits. Đặc tả bên dưới giữ phương pháp đã dùng.

Owner đã giao bổ sung phép kiểm ngày 13/12/2026. Coordinator chọn chi tiết routine
dưới đây trước CV để chẩn đoán ảnh hưởng profile overlap giữa train/held-out trong
phát triển. Không thay K01: phân tích chính vẫn chia theo hàng và định lượng overlap.
Không dùng kết quả diagnostic chọn mô hình tốt nhất, sửa main roles/grid hoặc tuyên bố
thắng khoa học. Grouped CV này không chứng minh đã loại trùng cross-role với final test.

**Pool và nhóm.** Dùng đúng train_pool17872 sau loại B128 theo K02, giữ thứ tự
train_pool gốc. Chỉ fold-train/fold-validation tham gia; không dùng calibration,
dev_eval, test, B hoặc E cho fit/chấm/chọn diagnostic. Group key là tuple đúng
23 predictor gốc theo thứ tự cột từ điển dữ liệu, trước preprocessing; bỏ ID và
target khỏi key. Factorize tuple với `sort=False` theo first appearance trong
train_pool gốc; giữ mọi hàng, kể cả groups mixed labels, không dedup/lọc nhãn.
Nhãn chỉ dùng stratify và eval; không dùng để định nghĩa group hoặc lọc hàng.

**Hai split modes dùng chung cho ba mô hình.** Row baseline:
`StratifiedKFold(n_splits=5, shuffle=True, random_state=57721)`; group:
`StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=57721)`.
Group stratification xấp xỉ vì group không chia nhỏ. Báo class counts và fold
size actual cả fit/validation; assert group disjoint cho group mode. Row baseline
báo overlap theo fold: số shared groups, số validation rows và fit rows thuộc
shared groups; không đánh đồng số nhóm với số khách. Lưu local ordered row IDs,
mode/fold/group code và group hash, bảng ánh xạ tuple→group, config/commit/run_id,
nguồn/checksum và môi trường. Group hash: SHA256 bytes 23 giá trị nguyên của tuple
theo thứ tự cột, `<i8` C-order; kiểm không collision giữa tuple khác nhau.
Không commit ID/tuple khách, chỉ đưa số đếm tổng hợp và artifact checksums vào Git.

**Cấu hình chẩn đoán cố định đã benchmark, không phải main CV winner.** LR C=1;
tree max_depth=4/min_samples_leaf=20; XGB max_depth=2/learning_rate=.05/
n_estimators=200. Cả ba dùng PAY numeric, weights uniform, model seed31415,
no early stopping và cùng đầy đủ preprocessor K03, tạo mới mỗi fold, fit chỉ
fold-train. Các tham số estimator còn lại theo `estimator_params_benchmark` trong config declarative
(sao đúng tham số benchmark CPU đã lưu, source e1a9bcf, thư viện theo lock),
resolve đầy đủ và ghi lại trước fit; row/group matched config cho mỗi họ,
không tuning. **30 base fits = 3 models × 2 modes × 5 folds**, budget riêng:
không SHAP, không calibrator fits, không cộng vào CV chính570, 30 bootstrap main
hay tối đa30 fits uniform supplement. Lần sửa tài liệu này không thực hiện fit nào.

**OOF và hai đại lượng báo cáo.** Chấm raw class1 probability float64 cho từng
khách held-out; mỗi `(mode, model, row_id)` đúng một OOF, đủ17872 ID, không
train prediction. Ghi AUC/AP/Brier/ECE10 bins theo K07 từng fold và mean/SD
(`ddof=1`) của năm fold; **aggregate OOF metrics** tính một lần trên toàn bộ
OOF là đại lượng riêng, gắn nhãn rõ, không thay cho mean fold metric.
Mean gap = mean_fold(group) − mean_fold(row) mô tả: AUC/AP giảm bất lợi,
Brier/ECE tăng bất lợi. Hai modes có fold members khác nhau: không paired-test
fold scores, không t-CI theo fold. Có thể báo chênh lệch aggregate OOF trên
matched IDs nhưng không tuyên bố significance. Báo kết quả bất kể chiều điểm,
lỗi/cảnh báo và giới hạn phụ thuộc giữa folds, không chọn cách trình bày thuận lợi.

**Acceptance cho triển khai sau.** Viết strict tests chứng minh group key bất
biến khi đổi ID/y, mixed labels và mọi rows được giữ; group-disjoint thật;
không leakage và preprocessor fit fold-train only; cùng pool/config giữa modes;
đúng một OOF/ID/mode/model, đúng class1 và hữu hạn [0,1]; counts/OOF/metric
aggregation đúng và outcome report bất kể điểm. Lưu assignments/checksums local
để tái lập. Chưa có code/tests main hay kết quả diagnostic mới trong PR này.

## Lịch sử quyết định

Các dòng v0.1–v0.3 giữ trạng thái tại thời điểm lịch sử; trạng thái hiện hành ở v0.4.

| Phiên bản | Ngày | Nội dung |
|---|---|---|
| 0.1 | 13/12/2026 | Đề xuất ban đầu dựa trên audit và pilot giai đoạn 1–5 |
| 0.2 | 13/12/2026 | Chủ sở hữu duyệt từng mục K01–K13 trong Item 108 của Orca. Cập nhật quyết định, lưới CV, phép kiểm SHAP và cách báo cáo độ bất định. |
| 0.3 | 13/12/2026 | Xử lý review I1–I5 theo phương án owner đã đồng ý: recipe B/E; sample weights và uniform đối chiếu; zeros trong stability; thông số đơn trị và quy tắc xuất/handoff. Ordinal tie-break là quyết định routine của coordinator. B128 đã chốt; E512/10 permutations và sensitivity nhóm hồ sơ trùng còn chờ, preregistration/main/test chưa mở. Chưa chạy lại gì; cần triển khai/kiểm trên dev trước CV/lô chính. Bằng chứng pilot/dev cũ giữ nguyên. |
| 0.4 | 13/12/2026 | Owner duyệt E512/10 permutations và bổ sung diagnostic hồ sơ trùng; B128 đã duyệt trước. Coordinator đặc tả row/group CV trên pool17872, fixed benchmark configs, 30 fits riêng, OOF và giới hạn diễn giải; chốt minor RNG/ties/ROC/importance plot từ review. Chỉ sửa docs/config, chưa chạy diagnostic/main/test; preregistration chưa khóa. Không có kết quả chính cần chạy lại; triển khai và kiểm dev là bước sau. |

Mọi điều chỉnh tiếp theo cần ghi ngày, người quyết định, lý do, cấu hình bị ảnh hưởng và đầu ra cần chạy lại trước khi xem điểm test. Nguồn phương pháp S1–S7 nằm trong [ghi chú nguồn](docs/protocol_sources.md). Xem thêm [hướng dẫn pipeline](docs/pipeline_guide.md) và [hướng dẫn bàn giao](docs/handoff.md).
