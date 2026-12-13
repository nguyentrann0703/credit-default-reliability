# Pipeline v0.4 — bằng chứng phát triển 14/12/2026

**Sau review I1:** Figure2 PR trace từng seed đã tái xuất từ saved predictions bằng
exporter riêng, zero real-data fits/predictions/SHAP mới. [Correction](figure2-correction.json),
[byte/hash audit](figure2-immutability.json), [suite42 tests](figure2-fix-tests.txt) và
[verifier21487 assertions](figure2-fix-verification.json) lưu riêng; source CV/dev và
các số đo/bảng/grids/models/phi cũ bất biến. Chỉ Figure2 PNG/SVG, manifest và correction sidecar thay đổi.
CLI hiện chỉ cv/dev; stage main/test và reuse selection khi đổi mode/seeds cần PR riêng
sau owner lock/authorization. Các hàm lõi10seed reusable không là pipeline main hoàn tất.

Đã triển khai và kiểm tích hợp dev theo ủy quyền; đang chờ review độc lập và owner nghiệm thu.
Preregistration chưa khóa, main 2101–2110/test cuối chưa chạy; không có kết luận RQ.

| Phép kiểm | Kết quả thực chạy |
|---|---|
| Suite `.venv/bin/python -m pytest -q` | 42 tests đạt, giữ13 pilot cũ và mở rộng one-seed stability header; log tests.txt |
| CV train-only | 114 candidates ×5 folds = 570 fits, 570 attempts, 0 warnings/retries; 37,490 s tổng fit/predict/diagnostics |
| Pool/split | train 18000/cal 3000/dev 3000/test 6000; dành riêng B128 → pool 17872; nested B/E hashes đúng K02 |
| Dev 1101/1102 | 6 selected +4 uniform bổ sung +3 full-pool debug refits; 20 calibrator fits; 6 SHAP runs; 135,467 s toàn driver |
| Predictions | 108.000 dev rows: 2 seeds ×3 models ×2 branches ×3 variants ×3000; class 1 float64; reload max 0 (atol1e-12) |
| SHAP | B128/E512/10perms; 23 cột gốc; 70.656 signed phi rows; max residual 6,932e-11 |
| Verifier độc lập | 21.486 assertions; 0 fit/0 prediction mới; tất cả 1000 customer draws; metric error ≤2,221e-16 |
| Diagnostic | split audit mới khớp 10 historical row/group folds; 0 fit/0 prediction; không chạy lại 30 fits |
| Export | Table 5–8, Figure 2–5 (3 beeswarm panels), importance, CSV grids/bins; xem local report/exports |

Source CV sạch: `1da491c2226c5a5f52ec52ebf947bb7e792e4278`.
Source dev sạch sau sửa metadata: `f2728514217a368ff903d6ab45ce99460aeaf47a`.
Fit/scoring/split/config dependencies của CV giữ nguyên từng byte; delta driver có old/new hashes
trong [manifest-summary](manifest-summary.json). CV không chạy lại.
Môi trường Python 3.11.15/macOS arm64, dependencies pinned theo requirements.lock; matplotlib 3.10.8
được cài trong .venv riêng, không đổi môi trường pilot cũ.

CV winners: LR C0.1/PAY onehot/uniform; tree depth4/leaf50/hybrid/balanced;
XGB depth3/learning_rate0.1/100trees/hybrid/balanced. Uniform phụ chọn từ chính 570fits:
LR reuse; tree depth4/leaf20/hybrid; XGB cùng params/hybrid. Đây là lựa chọn train-CV,
không phải mô hình thắng RQ. Xem [selection](cv-selection.json), [mọi candidate](cv-candidates.json),
[fold scores](cv-fold-scores.csv).

[Table 5](table5.csv), [Table 6](table6.csv), [Table 7](table7.csv), [Table 8](table8.csv),
[metrics từng seed](per-seed-metrics.csv), [reliability/bin counts](per-seed-reliability.csv),
[stability pairs](stability.csv), [flags](stability-flags.csv),
[conditional dev bootstrap](conditional-dev-bootstrap.json), [verification](verification.json).
SD là ddof1 của từng seed; Table 7 mean_seed(mean_E(abs(phi))); hai seeds chỉ 1 cặp/mô hình,
jackknife SE là NA. Hàm 10 seed/45pairs/36 leave-pairs đã kiểm bằng arrays giả lập.
Bootstrap 1000 chỉ có điều kiện trên các mô hình đã fit; không là CI test hoặc confidence cho main.
Fixed Top5/10 có thể gồm zero/ties; positive-set exact-zero và cờ endpoint lưu riêng.
Figure 4 seed1101 chọn trước là diagnostic; không giả thành seed2101.

Lượt đầu `dev-v04-20261214` dừng do metadata `seed` truyền hai lần sau LR1101;
đã thêm test tái hiện driver và sửa trước source freeze dev mới. Giữ nguyên artifacts/log aborted,
không gọi là evidence hoàn tất. Chi phí ngoài run r2: 3 debug refits +1 base +2 calibrator +1SHAP,
không có CV thêm. Không sửa phương pháp hay chọn lại theo điểm dev.
Kiểm cuối bổ sung regression một/hai-seed pilot để giữ đúng14 cột stability v1;
flags mới chỉ thuộc v2, không làm đổi model/SHAP đã đo. Consumer CV cho phép thay riêng
research/reporting/pilot pipeline (tuning không import), fit dependencies vẫn bất biến;
verifier đối chiếu source từ chính executed Git commit, không giả source cũ bằng HEAD mới.

Customer IDs/predictions/phi/models giữ ignored ở `results/runs/dev-v04-20261214-r2`;
CV checkpoint ở `results/runs/cv-v04-20261214`. Báo cáo đầy đủ và 7 hình PNG/SVG đã xem tại
`/Users/nguyentran0703/Downloads/reports/DSAI-pipeline-v04-20261214/exports/report.md`.
Git chỉ có counts/hashes/configs/aggregate tables, không có customer panels/model weights.
Raw checksum đúng manifest, HTML/PDF nguồn không sửa. CLI và hợp đồng tại
[hướng dẫn](../../../docs/pipeline_guide.md), [v2 schema](../../../schemas/artifacts-v2.json).

Phần còn lại: reviewer khác implementer rà soát code/evidence/PR; owner nghiệm thu; chỉ sau
quyết định riêng mới khóa protocol và triển khai/mở đường chạy main/test. Main chưa được thực thi
hoặc kiểm trên test thật. Tổng quan 15–25 bài/Table2, main≥5/khuyến khích10 seeds, kết luận RQ và
bản thảo vẫn chưa hoàn tất. Không có CI/lint chuẩn, không có GitHub formal approval hoặc merge tự động.
