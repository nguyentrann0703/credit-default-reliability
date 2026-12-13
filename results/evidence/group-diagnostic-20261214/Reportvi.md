# Diagnostic hồ sơ trùng v0.4 — kết quả ngày 14/12/2026

Đã chạy đúng **30/30 base fits**, không fit lỗi, không retry, **0 cảnh báo**
(gồm 0 cảnh báo hội tụ), 0 calibrator và 0 SHAP. Đây là diagnostic trên train_pool
với cấu hình cố định được chọn trước CV, không phải thực nghiệm chính hoặc chọn
mô hình thắng. Tập test cuối không được dự báo, chấm điểm hay giải thích.

## Thiết kế và nguồn thực chạy

Nguồn frozen `6717e76157cba08014c8f0b5d4723f5e9f1b01ee`, nhánh
`docs/shap-dev-sensitivity`, cây sạch tại lúc chạy; đặc tả
[EXPERIMENTAL_DESIGN](../../../EXPERIMENTAL_DESIGN.md) và
[config gốc](../../../configs/experiment.json) được giữ nguyên.
Nguồn dữ liệu là UCI Default of Credit Card Clients (Yeh, 2009,
DOI 10.24432/C55S3H, CC BY 4.0), tệp XLS chính thức chỉ đọc,
SHA256 `30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933`.
Giữ thứ tự trả về từ partition seed271828 (hai seed bên trong271829/271830).
B128 = first32 seed271833 + extra96 seed271933 từ phần còn lại theo thứ tự;
hash `<i8` là `163273b5e1c902739464310794d973c6ecf202cc840c7178bc92f23219092d9b`.
Loại B128 khỏi train18000, còn pool17872; không fit/score calibration/dev_eval/test/B/E.
E nằm trong dev_eval và vì thế cũng bị loại. Nhãn ngoài pool chỉ được dùng cho
phân hoạch vai trò đã định; verifier chỉ kiểm ID tách rời, không chấm test.

Tuple nhóm gồm đúng 23 biến dự báo theo thứ tự cột gốc X1–X23 theo `FEATURES`
trong `data.py`: LIMIT_BAL, SEX, EDUCATION, MARRIAGE, AGE, PAY_0, PAY_2,
PAY_3, PAY_4, PAY_5, PAY_6, BILL_AMT1, BILL_AMT2, BILL_AMT3, BILL_AMT4,
BILL_AMT5, BILL_AMT6, PAY_AMT1, PAY_AMT2, PAY_AMT3, PAY_AMT4, PAY_AMT5,
PAY_AMT6; bỏ ID/y, giữ mọi hàng
và nhãn hỗn hợp. Factorize sort=False theo xuất hiện đầu; truyền **group_code int**
cho SGKF (minor M1), không truyền hash chuỗi. Hash tuple = SHA256 23 số nguyên
`<i8`, C-order. Pool có **17850 nhóm**, 17828 nhóm đơn, **22 nhóm hai hàng/44 hàng**,
trong đó **6 nhóm nhãn hỗn hợp/12 hàng**; không có collision hash.
Khóa nhóm đã được kiểm bất biến khi đổi ID và y.

Hai bộ chia dùng shuffle=True/seed57721/n_splits5: StratifiedKFold theo hàng và
StratifiedGroupKFold theo nhóm; ba mô hình dùng chung assignments mỗi mode.
LR C1; cây depth4/leaf20; XGB depth2/rate.05/n200, seed31415, CPU4,
không early stopping. PAY numeric, fit không trọng số; đầy đủ tham số benchmark
và actual get_params khớp trong [config.json](config.json).
Sentinel XGB `missing="nan"` được giải mã thành np.nan trước fit (minor M3),
đối chiếu tham số sau chuẩn hóa, không so sánh NaN trực tiếp.
Mỗi fold tạo pipeline mới từ make_models, fit preprocessor chỉ fold-train.
Mean/variance StandardScaler, n_samples_seen và categories OneHot được lưu local
và verifier đối chiếu lại với fold-train. Không grid, CV chọn cấu hình hoặc hiệu chuẩn.

## Kết quả trung bình ± SD qua năm fold

SD dùng ddof=1; bốn chỉ số tính trên raw xác suất lớp1 float64. AUC/AP càng cao
càng tốt; Brier/ECE10 càng thấp càng tốt. ECE dùng 10 bins đều, gồm p=1 ở bin cuối.

| Mô hình | Mode | AUC | AP | Brier | ECE10 |
| --- | --- | --- | --- | --- | --- |
| Logistic Regression | row | 0.72587621 ± 0.02018111 | 0.50443059 ± 0.02352740 | 0.14502549 ± 0.00333655 | 0.04790437 ± 0.00980497 |
| Cây nông | row | 0.74238088 ± 0.01837311 | 0.48740530 ± 0.02515844 | 0.13920156 ± 0.00415480 | 0.01634727 ± 0.00513928 |
| XGBoost | row | 0.77779326 ± 0.01409510 | 0.55417815 ± 0.01993608 | 0.13526747 ± 0.00358549 | 0.01604830 ± 0.00577908 |
| Logistic Regression | group | 0.72549109 ± 0.00634209 | 0.50390839 ± 0.01141513 | 0.14507984 ± 0.00101609 | 0.04764861 ± 0.00398277 |
| Cây nông | group | 0.74252387 ± 0.00404090 | 0.49044990 ± 0.01475642 | 0.13894573 ± 0.00117451 | 0.01315221 ± 0.00432392 |
| XGBoost | group | 0.77831027 ± 0.00506034 | 0.55276030 ± 0.01505090 | 0.13515561 ± 0.00085715 | 0.01466686 ± 0.00227266 |

Chênh lệch **mean-fold(group) − mean-fold(row)** (số tuyệt đối trên thang 0–1):

| Mô hình | Δ AUC | Δ AP | Δ Brier | Δ ECE10 |
| --- | --- | --- | --- | --- |
| Logistic Regression | -0.0003851270 | -0.0005221954 | +0.0000543455 | -0.0002557576 |
| Cây nông | +0.0001429824 | +0.0030446019 | -0.0002558338 | -0.0031950595 |
| XGBoost | +0.0005170161 | -0.0014178465 | -0.0001118584 | -0.0013814410 |

LR có AUC/AP giảm nhẹ, Brier tăng nhẹ và ECE giảm. Cây có bốn chỉ số mean-fold
dịch theo chiều thuận lợi. XGBoost có AUC tăng, AP giảm, Brier/ECE giảm.
Những thay đổi nhỏ và khác chiều này chỉ mô tả lần chia đã định; không kết luận
“không ảnh hưởng”, không quy nguyên nhân riêng cho overlap và không ép kết quả
theo giả thuyết giảm điểm. Chuyển mode đồng thời thay toàn bộ thành viên fold.
Các tập fit giữa fold chồng lấn; không kiểm định ghép cặp theo fold, không t-CI,
không tuyên bố ý nghĩa thống kê hay nhân quả và không chọn lại mô hình/grid.

## Audit split và đơn vị overlap

Fold đánh số 0–4. Mỗi hàng khách có đúng một held-out/mode; train/validation
không giao ID. Mỗi tuple group chỉ nằm trong một held-out fold ở group mode.
Cột ảnh hưởng là số hàng khách thuộc nhóm chung, không phải số nhóm.

| Mode/fold | Fit n (y0/y1) | Held-out n (y0/y1) | Nhóm fit/held-out | Nhóm chung | Hàng fit bị ảnh hưởng | Hàng held-out bị ảnh hưởng |
| --- | --- | --- | --- | --- | --- | --- |
| row/0 | 14297 (11134/3163) | 3575 (2784/791) | 14281/3574 | 5 | 5 | 5 |
| row/1 | 14297 (11134/3163) | 3575 (2784/791) | 14285/3572 | 7 | 7 | 7 |
| row/2 | 14298 (11135/3163) | 3574 (2783/791) | 14285/3574 | 9 | 9 | 9 |
| row/3 | 14298 (11135/3163) | 3574 (2783/791) | 14281/3574 | 5 | 5 | 5 |
| row/4 | 14298 (11134/3164) | 3574 (2784/790) | 14285/3573 | 8 | 8 | 8 |
| group/0 | 14299 (11127/3172) | 3573 (2791/782) | 14280/3570 | 0 | 0 | 0 |
| group/1 | 14298 (11131/3167) | 3574 (2787/787) | 14280/3570 | 0 | 0 | 0 |
| group/2 | 14298 (11125/3173) | 3574 (2793/781) | 14280/3570 | 0 | 0 | 0 |
| group/3 | 14296 (11136/3160) | 3576 (2782/794) | 14280/3570 | 0 | 0 | 0 |
| group/4 | 14297 (11153/3144) | 3575 (2765/810) | 14280/3570 | 0 | 0 | 0 |

Row mode có 34 hàng held-out bị ảnh hưởng, là 34 khách duy nhất (0,19024% pool),
thuộc 17 nhóm bị tách giữa fold. Tổng 34 lượt nhóm chung qua các fold đếm lặp
17 nhóm này hai lần; 34 lượt hàng fit bị ảnh hưởng cũng là số đếm theo vai trò fold,
không cộng hai phía thành 68 khách duy nhất. Group mode có 0 overlap ở mọi fold.
Stratification nhóm là xấp xỉ: số ca dương held-out 782/787/781/794/810;
baseline hàng 791/791/791/791/790. Không suy số khách cross-role từ số nhóm.
Diagnostic này không xóa hồ sơ trùng train/test của thiết kế K01 ban đầu;
15 nhóm cross-role trong audit cũ vẫn là giới hạn cần báo, không chấm lại test.

## Thời gian, môi trường và cảnh báo

Python 3.11.15, macOS-26.3-arm64-arm-64bit; numpy 2.2.6, pandas 2.3.3, scipy 1.15.3, scikit-learn 1.7.2, xgboost 3.1.2, threadpoolctl 3.8.0, xlrd 2.0.2, psutil 7.1.3.

Mốc ghi config sau preflight 2026-12-13T17:53:01.698094+00:00, kết thúc 2026-12-13T17:53:03.711874+00:00 (UTC; ngày địa phương 14/12/2026). Tổng fit + held-out predict **1.586735 s**; runner sau import **4.253554 s** (không gồm import/khởi động, không phải tổng wall-clock tiến trình). RSS đỉnh macOS **304726016 bytes (290.61 MiB)**.

| Mode | Mô hình | 5 fit+predict tổng (s) | Min/max mỗi fit (s) | Cảnh báo |
| --- | --- | --- | --- | --- |
| row | Logistic Regression | 0.139322 | 0.024429/0.035340 | 0 |
| row | Cây nông | 0.280703 | 0.053258/0.061026 | 0 |
| row | XGBoost | 0.385178 | 0.073950/0.083910 | 0 |
| group | Logistic Regression | 0.122674 | 0.022593/0.025688 | 0 |
| group | Cây nông | 0.267158 | 0.052013/0.056793 | 0 |
| group | XGBoost | 0.391700 | 0.077149/0.080315 | 0 |

Thứ tự cố định row→group, LR→cây→XGB, fold0→4, tuần tự.
threadpoolctl giới hạn4, mọi native pool quan sát ≤4, XGB n_jobs4;
không đo occupancy CPU liên tục. [timings.json](timings.json) ghi từng fit,
start UTC/elapsed/classes/dtype/cảnh báo; log append-only local có đúng30 started
và30 completed, attempt1, không lỗi/retry. Thời gian ngắn của dữ liệu nhỏ này
không dùng ngoại suy ngân sách main.

## Kiểm chứng và tái lập

Verifier riêng đã qua **488 assertions**, sai số metric tuyệt đối tối đa **3.0531133177191805e-16**. Không import runner hay hàm split/metrics/group của repo: tự đọc XLS, tái tạo vai trò,
B/pool và dictionary factorization first-appearance; dùng splitter thư viện đã pinned,
kiểm hash/count/overlap/assignments, rồi tính AUC bằng ranks, AP bằng tổng threshold,
Brier bằng dot product và ECE bằng mask bins từ dự báo lưu round-trip float64.
Kiểm30 completions/attempts,0 retry,0 warnings, đầy đủ107232 dự báo =17872×2×3,
đúng một `(mode,model,row_id)`, lớp1 [0,1] hữu hạn, nhãn/ID/fold khớp,
preprocessor fold-only, mọi ID dùng tách test và các vai trò bị loại.
Đối chiếu source/config/runner/artifact hashes, strict JSON không NaN/Infinity.
[verification.json](verification.json) ghi từng kiểm; đây là kiểm độc lập bằng logic
khác do cùng implementer viết. Carbon đã xác nhận các kết quả 30 fit tại
8de85b2 đạt; lần sửa I1/I2 không-fit này chờ coordinator tổ chức tái kiểm delta.
Không refit hoặc replay xác suất từ fitted model; không lưu trọng số mô hình.

Harness ngoài repo:
`/Users/nguyentran0703/Downloads/reports/DSAI-group-diagnostic-20261214/`.
Các bản sao an toàn [runner.py](runner.py), [verifier.py](verifier.py),
[test_harness.py](test_harness.py) chỉ nhận đường dẫn qua arguments, không chứa ID khách.
Runner yêu cầu checkout nguồn frozen sạch và từ chối chạy lại khi fit-log đã tồn tại.
Runner hiện tại đã vá I1 nhưng **chưa được chạy fit lại**. `config.runner_sha256`
vẫn là hash runner gốc đã thực chạy: `4365f9f5454c336b0a084a6f7c33d7618427303fd4f77972c2d6385c66ab83b5`.
Các hash trong bảng dưới là **scripts hiện tại**, không thay provenance 30 fit cũ.
Manifest sửa chỉ giữ 41 tệp khoa học được liệt kê rõ, loại OS ẩn, scripts và logs;
fit-log vẫn được kiểm nội dung và ghi SHA256 riêng trong verification.
Manifest gốc, runner gốc byte-exact từ Git 8de85b2, verification gốc được giữ local
ở `historical-8de85b2/`. `verification.json` ghi hash runner đã thực chạy,
runner hiện tại, verifier mới, manifest trước/sau và các mục bị loại; không đổi
config/timings/metrics/predictions/assignments hay số 30 fit đã đo.

**Chỉ khi được ủy quyền chạy mới 30 fits**, dùng runner đã vá và OUT mới.
Runner tự ghi hash script đang thực thi; verifier mặc định tìm OUT/runner.py
nếu có, nếu không dùng runner.py cạnh verifier, nên script có thể nằm ngoài OUT:

```sh
PYTHON=/path/to/pinned/.venv/bin/python
FROZEN_REPO=/path/to/clean/6717e761-checkout
RAW=/path/to/uci_credit_default.xls
OUT=/path/to/new/private/output
$PYTHON runner.py --repo "$FROZEN_REPO" --raw "$RAW" --out "$OUT"
$PYTHON verifier.py --repo "$FROZEN_REPO" --raw "$RAW" --out "$OUT"
```

**Tái kiểm lần chạy cũ, 0 fit/refit/predict**, phải dùng runner gốc đúng hash đã đo:

```sh
EVIDENCE=results/evidence/group-diagnostic-20261214
git show 8de85b2c19dc629d9d6e583e654d7fe547e64361:$EVIDENCE/runner.py > /private/runner-original.py
git show 8de85b2c19dc629d9d6e583e654d7fe547e64361:$EVIDENCE/artifact-hashes.json > /private/manifest-original.json
$PYTHON verifier.py --repo "$FROZEN_REPO" --raw "$RAW" --out /private/existing-old-output \
  --runner /private/runner-original.py --original-manifest /private/manifest-original.json
```

OUT cũ dùng manifest 41 tệp đã sửa trong evidence; không chép config.runner_sha256
thành hash runner mới. `--runner` sai phải thất bại; không tự bỏ qua mismatch.
Tệp `.DS_Store` có thể thay đổi/xóa mà không ảnh hưởng kiểm khoa học.

| Script | SHA256 |
| --- | --- |
| runner.py | 6137c3d3295e7e86dcec4434a1012a5972bc8cc171db58ba9869de322449087e |
| verifier.py | d823de63b2a407c28488c5f309923a95e9cac9d30912db2e6fe4fc2e7ede7af9 |
| test_harness.py | c0ae65097ff424ae00c79a94876259c1bc4900012a6d17a237f9f3cb9a418f46 |

Ba kiểm unit gốc không fit đạt 3/3. Sau sửa I1/I2, `python -m unittest test_harness -v`
đạt 9/9 (thời gian lần kiểm cuối trong fix-tests.log), với `DIAGNOSTIC_FIXTURE`, `DIAGNOSTIC_REPO`, `DIAGNOSTIC_RAW`
trỏ artifacts cũ, source và raw. Fixture cần bản runner gốc tại
`historical-8de85b2/runner.py` và manifest sửa. Các kiểm copy artifacts vào OUT mới,
script ở thư mục khác; kiểm explicit runner gốc, fallback sibling, metadata ẩn
thay đổi/xóa, hash khoa học sai và runner mismatch phải thất bại. Guard chặn
fit/fit_transform/predict/predict_proba/partial_fit trước khi thực thi thân hàm;
không gọi runner.main. Red thiếu scientific_artifact_names trước vá, sau vá green.
Không chạy suite pilot có fit
để giữ ngân sách30; không khẳng định tests main hay CI đạt. Bản Markdown đã render,
kiểm bảng/liên kết, CSV rectangular, JSON strict và git diff --check; bằng chứng
kiểm tài liệu lưu ngoài repo trong render-check.json/document-check.log.
Lượt kiểm tài liệu đầu bằng venv pinned thiếu markdown_it; đã dùng Python3.12
cục bộ có sẵn markdown-it-py/BeautifulSoup để render, không cài thêm gói hoặc
thay môi trường ML, không phát sinh fit. Đã đọc bản render trong Orca browser.

Artifacts chứa ID/nhãn/tuple/prediction chỉ ở thư mục local/private nêu trên:
pool-private.csv, roles-private.json, assignments-private.csv, predictions-private.csv,
preprocess-*.json và fit-log.jsonl. Không commit các tệp này. Các CSV tổng hợp,
config, timings, verification và SHA256 artifacts an toàn nằm cùng báo cáo này.
Không sửa src/tests/schema/CLI cap/config thí nghiệm/raw/PDF/HTML hoặc sản phẩm
đo cũ; chỉ manifest và verification dẫn xuất được sửa với bản gốc giữ local.

## Phụ lục: aggregate OOF, tách khỏi mean qua fold

Mỗi metric dưới đây tính một lần trên17872 OOF/mode/model, không phải mean-fold.
Đặc biệt AP của cây và ECE có thể khác rõ do tính phi tuyến và score ties giữa fold.

| Mô hình | Mode | OOF AUC | OOF AP | OOF Brier | OOF ECE10 |
| --- | --- | --- | --- | --- | --- |
| Logistic Regression | row | 0.7256747702 | 0.5023886997 | 0.1450252686 | 0.0471200555 |
| Cây nông | row | 0.7459039026 | 0.5126881197 | 0.1392014906 | 0.0065623506 |
| XGBoost | row | 0.7775049293 | 0.5523525830 | 0.1352672702 | 0.0117094034 |
| Logistic Regression | group | 0.7255955523 | 0.5024644508 | 0.1450798477 | 0.0474415080 |
| Cây nông | group | 0.7449832980 | 0.5147781169 | 0.1389455283 | 0.0063621025 |
| XGBoost | group | 0.7781340023 | 0.5511978477 | 0.1351554683 | 0.0135279184 |

Δ **aggregate-OOF(group) − aggregate-OOF(row)** trên matched pool IDs, chỉ mô tả:

| Mô hình | Δ OOF AUC | Δ OOF AP | Δ OOF Brier | Δ OOF ECE10 |
| --- | --- | --- | --- | --- |
| Logistic Regression | -0.0000792179 | +0.0000757511 | +0.0000545791 | +0.0003214526 |
| Cây nông | -0.0009206046 | +0.0020899973 | -0.0002559623 | -0.0002002481 |
| XGBoost | +0.0006290730 | -0.0011547353 | -0.0001118020 | +0.0018185150 |

OOF ECE của LR/XGB tăng trong khi mean-fold ECE giảm; OOF AUC cây giảm trong khi
mean-fold AUC tăng. Giữ cả hai đại lượng và không chọn đại lượng có chiều thuận lợi.
Các chữ số đầy đủ trong [fold-summary.csv](fold-summary.csv),
[fold-metrics.csv](fold-metrics.csv), [aggregate-oof.csv](aggregate-oof.csv),
[deltas.csv](deltas.csv); [fold-audit.csv](fold-audit.csv) có counts và hash ordered IDs.

## Giới hạn và người nhận tiếp

Một split seed, cấu hình cố định chưa tuning, chỉ pool train, ít nhóm trùng;
chưa phải đánh giá chính tối thiểu5/10 resampling seeds. Không suy ra tổng quát,
không giải quyết duplicates cross-role, không sửa thiết kế theo điểm test.
Preregistration chưa khóa, main chưa triển khai/chạy và test vẫn niêm phong.
Coordinator nhận kết quả để tổ chức review Carbon medium riêng; PR8 tiếp tục
chờ rà soát, không tự phê duyệt/merge và không đánh dấu Task nghiên cứu hoàn tất.
