# Phụ lục thăm dò TRAIN-CV: one-hot PAY so với hybrid

Ngày 14/12/2026, owner chốt **one-hot chung** cho sáu PAY ở LR/tree/XGB và yêu cầu bảng phụ so với hybrid (LinkedItem119). Đây là phân tích bổ sung sau khi đã xem CV/dev, trước test, **không phải preregistered encoding sensitivity**. Ở thời điểm lập bảng v0.5, weight chính còn pending; sau đó owner Item120 chốt v0.6 onehot/uniform primary RQ1–RQ3 và balanced bổ sung RQ1/RQ2 (xem [thiết kế hiện hành](../EXPERIMENTAL_DESIGN.md)). Bảng và metadata giữ nguyên bytes/provenance tại thời điểm v0.5, gồm trường pending lịch sử, không sửa để giả hợp thiết kế mới. Bảng không chọn weight và không xác nhận các winners mixed encoding của v0.4 là cấu hình chính mới.

Đọc [bảng đầy đủ](../results/evidence/pay-encoding-cv-20261214/table.md), [12 conditions CSV](../results/evidence/pay-encoding-cv-20261214/conditions.csv), [6 matched deltas CSV](../results/evidence/pay-encoding-cv-20261214/deltas.csv) và [metadata/hash](../results/evidence/pay-encoding-cv-20261214/metadata.json). Đây là điểm TRAIN-CV phục vụ thảo luận RQ1, không phải kết quả test hoặc Tables 5–8 chính.

## Phạm vi và luật chọn

Sử dụng đúng **570 fits v0.4 đã lưu**: 19 cấu hình params × 3 PAY × 2 weights × 5 folds. Nguồn CV commit `1da491c2226c5a5f52ec52ebf947bb7e792e4278`, dev lịch sử `f272851` (không dùng điểm dev để tính bảng). Registry base của cập nhật này là `953094368f34dd084bc4f25ce49c4f3e007ddc16`; commit tạo phụ lục được truy bằng lịch sử Git, không sửa provenance measured. Các SHA256 đầu vào/config/script/CSV đầu ra và context CV nằm trong metadata. Không đọc dữ liệu khách để tính bảng.

Pool train17872 đã loại B128, CV stratified 5 folds/shuffle/seed57721, seed mô hình31415. Cùng folds, scoring raw class1 probability bằng ROC-AUC và sklearn Average Precision, validation không trọng số; không phải diện tích nội suy đường PR. Cùng preprocessing còn lại: onehot SEX/EDUCATION/MARRIAGE, scale continuous train-only, không scale dummy; hybrid scale `max(PAY,0)` và giữ ba cờ −2/−1/0 mỗi tháng. Uniform weight1 hoặc balanced tính riêng trên fold-train; không cân lại validation. Các quy tắc và phạm vi dữ liệu được kế thừa từ context/thiết kế v0.4, script không tái tạo splits hoặc chạy model để suy ra điểm mới.

Tách hai strata **uniform** và **balanced**. Trong mỗi `(model, encoding, weight)` chọn params theo EXACT K04: mean AUC cách max ≤0.0001 (guard số học code cũ `+1e-15`), rồi AP cao nhất, complexity, index ổn định. Complexity: LR C tăng; tree depth tăng rồi leaf giảm; XGB n_estimators, depth, learning_rate tăng. Không chọn AUC tuyệt đối cao nhất nếu candidate khác trong tolerance có AP cao hơn, không làm tròn trước chọn, không trộn weights. Lưới params riêng từng họ giữ nguyên ở [K04](../EXPERIMENTAL_DESIGN.md#k04--dò-cấu-hình-một-lần-bằng-cv).

Báo mean ± sample SD (`ddof=1`) của **năm fold** cho mỗi condition, không phải pooled OOF metric. Params, stable candidate index và full candidate ID cho từng dòng ở CSV. Deltas = mean(hybrid) − mean(onehot) trong cùng model/weight. Hai phía có thể chọn params khác nhau: đây là ảnh hưởng **encoding kèm retuned params**, có điều kiện theo tuning grid và cùng pool/splits; không phải isolated causal effect encoding khi giữ params cố định. Folds dùng chung phần train, không độc lập; không test CI, t-test hoặc tuyên bố significance theo folds.

Không có calibration hoặc SHAP10seed hybrid trong bảng này, không chứng minh robustness RQ2/RQ3. SD mô tả biến thiên fold của candidate đã chọn trên chính CV dùng tuning, không là độ bất định hiệu năng ngoài mẫu sau lựa chọn. Chênh lệch thuận lợi cho hybrid ở một số condition không thay quyết định kiểm soát onehot chung và không mở test.

## Tái lập và kiểm

[Script stdlib](pay_encoding_cv.py) chỉ đọc saved candidate summaries/fold scores/selection và runtime config v0.4, ghi thư mục **mới**. Không import model hoặc nạp XLS/joblib, không có fit/predict/SHAP/calibrator. Chạy từ repo root, đổi `/tmp/pay-cv-reproduce` nếu thư mục đã tồn tại:

```sh
python3 docs/pay_encoding_cv.py \
  --evidence results/evidence/pipeline-v04-20261214 \
  --config configs/experiment.json \
  --registry-commit 953094368f34dd084bc4f25ce49c4f3e007ddc16 \
  --output /tmp/pay-cv-reproduce
diff -ru results/evidence/pay-encoding-cv-20261214 /tmp/pay-cv-reproduce
```

Script kiểm 114 candidates/570 rows, grid/index/hash candidate và fit ID theo cv_id/fold; đúng 5 folds/candidate; finite scores [0,1], đủ cột CSV; means tính lại từ folds khớp summaries ≤1e-15; historical K04 main/uniform winners được tái chọn đúng. Sau đó chọn đủ 12 condition, 6 deltas và xác nhận hashes inputs/config không đổi. Tolerance so means chỉ cho roundoff, không thay tolerance selector. Kiểm độc lập bổ sung bằng NumPy và helper `tuning.select` được ghi trong [PROGRESS](../PROGRESS.md); script không gọi helper đó.

Subset onehot × 2 weights chứa **190 fold fits đã có**: primaryuniform95 + supplementalbalanced95 theo thiết kế v0.6; lịch sử vẫn570. Chọn params trong từng subset từ saved scores không cần fit. Tác vụ phụ lục và cập nhật v0.6 **0 fits/refits/predictions/SHAP/CV mới**, code/config/evidence v0.4 giữ nguyên. Cần PR selector/reuse selection và dev check mới; main CLI chưa có, Item116/preregistration/main/test riêng chưa mở. Hai weights được tune riêng, không diễn giải so sánh là isolated causal weight effect/fixed params experiment dù params tình cờ trùng. Không SHAP bổ sung hoặc hybrid10seed. Review PR10 M1 về assert/UTF-8 của script là bảo trì sau, không sửa script/hash trong lần cập nhật thiết kế.