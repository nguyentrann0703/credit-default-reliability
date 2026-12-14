# Chạy công cụ chuẩn bị tại máy cục bộ

**Thiết kế và driver dev [v0.6](../EXPERIMENTAL_DESIGN.md):** owner Item120 duyệt onehot/uniform chung primary RQ1–RQ3, balanced bổ sung RQ1/RQ2 tune params riêng theo K04. Driver `research_v06` chỉ mở `select` và `dev`1101/1102; giữ runtime/config/schema v0.4 và pilot riêng. PR #12 đã merge và chủ sở hữu đã nghiệm thu Item116. CLI batch Item123 có [hướng dẫn riêng](main_run_guide.md) cho các stage và bàn giao. PR #14 đã merge; phương pháp v0.6 đã [khóa nội bộ](PROTOCOL_LOCK.md), main và test thật chờ ủy quyền riêng. [Phụ lục PAY](pay_encoding_cv.md) giữ bytes/provenance lịch sử.

## Dev v0.6 — hợp đồng và lệnh

`configs/dev-v06.json` đọc `experiment-v06.json`, được kiểm toàn bộ scientific config,
không chỉ version. `schemas/artifacts-v3.json` dùng branch `uniform` primary và
`balanced` supplemental. Cả hai onehot sáu PAY, fit/calibrate độc lập kể cả params
trùng; cùng ordered draw/cal3000/dev3000, model seed31415; uniform có B128/E512/10
permutations, balanced không SHAP. Dev đầy đủ:12 base fits,24 calibrators,6 SHAP,
0 full-pool debug refits. Không chấp nhận main/test seeds hoặc thay budget.

```sh
PYTHONPATH=src .venv/bin/python -m credit_reliability.research_v06 select --config configs/dev-v06.json --data /path/to/uci_credit_default.xls --cv results/runs/cv-v04-20261214 --output results/runs/selection-v06-new.json
PYTHONPATH=src .venv/bin/python -m credit_reliability.research_v06 dev --config configs/dev-v06.json --data /path/to/uci_credit_default.xls --selection results/runs/selection-v06-new.json --output results/runs/dev-v06-new
PYTHONPATH=src .venv/bin/python scripts/verify_dev_v06.py --raw /path/to/uci_credit_default.xls --cv results/runs/cv-v04-20261214 --dev results/runs/dev-v06-new --report /path/to/private-report/verification.json
.venv/bin/python -m pytest -q
```

`derive_selection(cv_dir,config,pool,source_hash)` kiểm measured context/570
checkpoints, hashes, raw/pool content/ordered IDs, folds, grid114 và scores/means
so với Git evidence tại design base863cc061. Toàn bộ dependency fit/scoring gồm
tuning/models/preprocessing/split/data/calibration/evaluation/artifacts và lock/
pyproject phải byte-equal measured source1da491c; versions/Python phải khớp.
Config_id dev mới khác CV cũ được ghi trong compatibility; không miễn kiểm
dependency. K04 chọn sáu subsets model/onehot/weight, giữ IDs/indices gốc,0 CV mới.
Selection lịch sử ràng buộc config dev v0.6. CLI batch kiểm lại selection với đúng config đó rồi ràng buộc kết quả vào config execution riêng.

Bootstrap gọi chung một lần cho18 panels;1000 customer draws seed271835,
per-seed metric rồi seed mean; canonical sorted panel keys, explicit
`balanced/model/variant-uniform/model/variant`. Hash positions `<i8` chung và
linear percentiles được lưu. Đây là conditional uncertainty trên dev, không CI
hiệu năng test hoặc suy luận giữa hai quy trình với chỉ hai dev seeds.

Table5/6 và Figure2/3 chính chỉ uniform; `supplemental-*` chỉ balanced. Table7/8,
Figure4/5/importance chỉ uniform. Figure2 raw ROC/PR, PR descending seed traces
post-step và ascending mean grid pre-step; Figure3 đủ raw/Platt/isotonic.
Verifier độc lập không import implementation metrics/selector/bootstrap; kiểm
all1000 draws/deltas, reload trusted local joblib trên dev/E, reliability,
SHAP/importance/stability, source lineage và all-artifact hashes; không fit/test.

Resume chỉ nhận context/code/environment/data/selection đúng và complete records
có self-hash cùng đủ bốn serialized/scientific payload hashes. Manifest có self-hash.
Tập tệp và mã băm của manifest hoàn chỉnh phải khớp toàn bộ. Lượt resume một phần ghi fit newly fitted/reused và attempts cộng dồn riêng. Folder fit dở/lỗi bị chặn trước mọi fit tiếp; giữ nguyên failure metadata và dùng
run mới sau chẩn đoán, không tự retry hoặc đưa failure/tmp vào success evidence.
Lỗi sau calibration ghi cả completed base/calibrator counts và SHAP attempts;
lỗi giữa calibration ghi completion unknown để không giả số fit đã xong.
RSS là high-water toàn tiến trình macOS, timings từng model trong fit-records;
không diễn giải RSS thành memory riêng từng estimator. Source phải clean committed
trước real run; exporter/verifier sửa sau chạy phải ghi source riêng, không relabel.

Lần kiểm thực14/12/2026: [evidence v0.6](../results/evidence/pipeline-v06-20261214/report.md),
run `dev-v06-20261214`, measured source39f84e7, verifier-only correction b797133.
77 tests và23.071 independent checks đạt;12 base/24 calibrators/6 SHAP,0 errors/
warnings/retries/debug refits/CV mới; main/test vẫn đóng. Verifier cần `PYTHONPATH=src`
để reload trusted calibrator classes; arithmetic độc lập promote float64 trước
logit/mean B128. Bản sửa verifier không sửa artifacts hay đo lại dev.

## Tương thích lịch sử

Đã kiểm trên macOS arm64 với Python **3.11.15**, `.venv` riêng của worktree. Chưa kiểm
tổ hợp Python/OS khác. `pyproject.toml` khai báo Python tối thiểu 3.11; điều này không
khẳng định mọi phiên bản mới hơn đã được kiểm. `requirements.lock` cố định môi trường
thực chạy, gồm cả phụ thuộc gián tiếp. Không cần cài toàn cục.

```sh
uv venv --python 3.11.15 .venv
uv pip install --python .venv/bin/python -r requirements.lock
PYTHONPATH=src .venv/bin/python -m credit_reliability.audit_cli
.venv/bin/python -m pytest -q
PYTHONPATH=src .venv/bin/python -m credit_reliability.pipeline --config configs/pilot.json --output results/runs/pilot-unique-name
```

Lấy XLS chính thức theo URL trong [bản kê dữ liệu](../data/manifest.json), giải nén tệp
được chỉ định và đặt tại `data/raw/uci_credit_default.xls`. Bộ nạp yêu cầu SHA256 đã ghi.
Không đưa XLS/tệp nén hoặc `.venv` vào Git. Lần chuẩn bị này dùng lại bytes cục bộ đã kiểm,
không tải lại. Các công cụ này không bao giờ sửa bytes gốc.

CLI pilot áp đặt giới hạn nhỏ cho chuẩn bị và từ chối chế độ chạy chính. Cần thư mục đầu ra
mới (đường dẫn đã có sẽ bị từ chối); tệp đầu ra không bao giờ âm thầm ghi đè lần chạy.
`configs/experiment.json` là đặc tả **main v0.4 declarative** dạng máy đọc, không phải lô có
thể thực thi. Không đưa cấu hình chứa đường dẫn tuyệt đối riêng của máy vào Git.
Đối số dữ liệu có thể tham chiếu bộ nhớ đệm cục bộ bên ngoài khi cần.

Các module tách nạp/audit, tiền xử lý, chia dữ liệu, huấn luyện cơ sở, hiệu chuẩn, chỉ số,
giải thích, độ ổn định và báo cáo. Pipeline sklearn của từng mô hình chỉ học thang đo số/
danh mục trong model.fit trên một mẫu huấn luyện. Platt và isotonic chỉ dùng dự báo của
mô hình đã cố định trên tập hiệu chuẩn. SHAP che cột gốc trước phép biến đổi đã khớp,
nên các nhóm đặc trưng đã mã hóa vẫn là một đơn vị giải thích.
Mọi họ mô hình dùng `p_default`, cùng tập nền độc lập và tập tham chiếu cố định.

Sản phẩm lưu: dự báo khách hàng, danh sách lượt lấy mẫu bootstrap và CSV SHAP có dấu nằm trong
`results/runs/<run>/` được ignore; các chỉ số tổng hợp, khoảng xác suất của biểu đồ độ tin cậy (reliability bins),
mức quan trọng/thứ hạng, độ ổn định, thông tin mô tả khớp mô hình, thời gian, cảnh báo và bản kê được tạo cùng nơi.
Bản kê cục bộ lưu mã băm cấu hình/mã nguồn/nguồn/artifacts, phiên bản chính xác, commit Git
và trạng thái thay đổi chưa commit, vai trò dữ liệu và ID tập mẫu, thời gian và RSS đỉnh tiến trình.
RSS là mức bộ nhớ cao nhất của tiến trình, không đo cấp phát riêng từng mô hình.
Threadpoolctl giới hạn nhóm luồng CPU ở ≤4; XGB cũng có n_jobs≤4 và tham số hist/device CPU.
SHAP chạy tuần tự. Giá trị đánh dấu không hữu hạn trong cấu hình estimator (missing=`nan`
mặc định của XGBoost) được mã hóa thành chuỗi trong thông tin mô tả JSON nghiêm ngặt; giá trị
không hữu hạn trong dự báo/SHAP bị từ chối khi kiểm tra.

Đường dẫn của bản kê tương đối với thư mục lần chạy. Bảng mã băm chủ ý bao phủ các tệp
CSV/cấu hình/thông tin khớp/cảnh báo; báo cáo và bản kê được tạo cuối, không là đầu vào
băm đệ quy. Một bản tóm tắt bằng chứng đã lược thông tin nhạy cảm riêng có thể commit mã băm
và số đếm tổng hợp mà không có ID khách hàng. Tái tạo báo cáo lần chạy cho người đọc từ CSV
và bản kê bằng `credit_reliability.reporting.write_report`; không cần notebook/máy chủ/dashboard.

Diễn giải và việc còn lại: [thiết kế đề xuất](../EXPERIMENTAL_DESIGN.md),
[audit](data_audit_report.md), [bàn giao](handoff.md). Không dùng giá trị pilot làm kết quả
khoa học cho Tables 5–8 cuối cùng. Thông tin gốc Table 3 và đầu vào tiền xử lý đề xuất
Table 4 có CSV riêng đã commit. Không sửa dàn ý/PDF được bảo toàn hoặc HTML khái niệm
giả lập, cũng không điền điểm pilot thật vào chúng.

## Pipeline v0.4 — triển khai và nghiệm thu dev

Các lệnh pilot phía trên giữ tương thích. Driver mới `credit_reliability.research`
dùng `configs/dev.json`, đọc đặc tả `experiment.json` qua `ResearchConfig` typed.
`experiment.json` tiếp tục là đặc tả main chưa được phép chạy; các status lịch sử
trong spec không là trạng thái đo của run. Manifest và evidence ghi trạng thái thực.
Owner đã giao full CV570 và dev1101/1102. Preregistration/main/test vẫn đóng;
CLI từ chối mode main, seeds2101–2110 và không có đường chấm final test.

Ranh giới triển khai: CLI hiện chỉ có `cv`/`dev`, chưa có stage `main`/final-test.
Đổi mode/seeds sang main cũng đổi `config_id`, nên consumer hiện chưa tái sử dụng được
selection CV cũ cho cấu hình main đó. Sau owner lock/authorization cần PR riêng tách
identity spec/CV khỏi mode/seeds, thêm driver/validator partition test và nhãn/legend main;
giữ E512 ở dev_eval. Các hàm lõi hỗ trợ10 seeds không có nghĩa toàn pipeline main đã hoàn tất.

Figure2 I1 đã được sửa bằng export-only từ predictions dev đã lưu: recall giảm dần dùng
`post` cho trace từng seed, grid tăng dần vẫn `pre`. `scripts/correct_figure2_v04.py` kiểm
vertices thực, byte-identical curve grids, guard không fit/predict/SHAP, archive manifest/hình cũ
và ghi correction sidecar/old-new exporter hashes. Không gọi lại driver dev để sửa hình.

```sh
uv venv --python 3.11.15 .venv
uv pip install --python .venv/bin/python -r requirements.lock
.venv/bin/python -m pytest -q
PYTHONPATH=src .venv/bin/python -m credit_reliability.research cv \
  --config configs/dev.json --data /path/to/uci_credit_default.xls \
  --output results/runs/cv-v04-new
PYTHONPATH=src .venv/bin/python -m credit_reliability.research dev \
  --config configs/dev.json --data /path/to/uci_credit_default.xls \
  --selection results/runs/cv-v04-new/selection.json \
  --output results/runs/dev-v04-new
.venv/bin/python scripts/verify_dev_v04.py \
  --raw /path/to/uci_credit_default.xls --cv results/runs/cv-v04-new \
  --dev results/runs/dev-v04-new --report /path/to/private-report/verification.json
```

Không chạy CV lại để xem điểm khác. Với run đang dở, dùng lại nguyên CLI/output
và đúng frozen source/environment: completed folds được đọc từ checkpoint, không fit lại.
Checkpoint gắn config ID, source/checksum, pool content/order, library versions,
candidate ID/index và fold; mỗi record có SHA256 nội dung. Mismatch/corruption bị từ chối.
`--retry-failed` chỉ archive checkpoint lỗi và thử lại folds lỗi, giữ folds hoàn tất.
Fit lỗi được thử tối đa3 lần, ghi từng attempt; chỉ LR convergence mới tăng max_iter
1000→5000→25000. Không đổi grid hoặc bỏ candidate. Cần xử lý lỗi chưa hồi phục trước selection.

CV source sạch đầu tiên: `1da491c2226c5a5f52ec52ebf947bb7e792e4278`,
570/570 fits, 0 retry, 0 warning. Dev driver đã vá lỗi metadata ở source sạch
`f2728514217a368ff903d6ab45ce99460aeaf47a`; mọi CV fit/scoring dependencies bất biến.
Selection consumer cho phép delta riêng research/reporting/pilot pipeline (không được tuning import),
ghi old/new hashes trong manifest; đổi fit dependency/environment bị từ chối.
CV resume đòi đúng package hash frozen ban đầu; dùng source đó khi cần resume CV cũ.
Không sửa context hoặc đổi mã nguồn hiện vật lịch sử cho khớp source mới.
Verifier dùng bytes từ executed Git commit ghi trong manifest, không giả source cũ bằng
HEAD sau sửa pilot/docs. Bản vá cuối giữ CSV stability pilot v1 đúng14 cột (kể cả một
seed chỉ header); v2 flags chỉ thuộc driver nghiên cứu. 42 tests đã kiểm một/hai-seed pilot.

`run_fit` lưu pipeline model và callable calibrators module-level bằng trusted local
joblib; kiểm SHA256, class1 float64 và reload atol1e-12/rtol0 trên toàn dev3000.
Uniform dùng lại LR winner, hoặc fit/calibrate riêng trên cùng draw. Driver lưu ba
full-pool debug refits riêng và sáu bootstrap fits chính của **nhánh dev**, không là main10.
SHAP chỉ nhánh selected/raw, B128/E512 lồng theo hashes cố định, 23 cột gốc, 10 permutations.
Danh sách test chỉ có trong membership local để kiểm tách vai trò; không đưa vào predict/SHAP.

Hợp đồng [v2](../schemas/artifacts-v2.json) bổ sung branch, full phi/base/residual,
flags K12 và uncertainty; [v1](../schemas/artifacts.json) vẫn dành cho pilot cũ.
`results/runs/` và joblib luôn ignored; chỉ commit tổng hợp không chứa ID/prediction/phi.
`draws.csv` lưu ID theo occurrence và draw_index. CSV float64 xuất17 chữ số;
đọc bằng `float_precision='round_trip'` khi cần so bit; JSON strict, NA hợp đồng là null,
còn NaN/Inf bất ngờ trong số đo bị lỗi, không âm thầm thay bằng NA.

`exports/` có Table5–8, Figure2–5, importance, PNG/SVG, CSV dữ liệu hình và
`export-provenance.json`. Metric từng seed → mean/SD ddof1; bootstrap1000 khách dev
ghép cặp qua mọi models/seeds/variants/branches, statistic từng seed rồi mean, percentile
linear2.5/97.5. Đây là bất định dev có điều kiện trên mô hình cố định, không phải CI test.
Table7 là mean_seed(mean_E(abs(phi)))±SD; Figure4 dev chọn trước1101. Figure5/Table8
dùng tất cả seeds thực có, fixed/positive Top-k cùng flags/valid counts; R=2 jackknife NA.
Hàm jackknife đã kiểm riêng trên10 seeds giả lập (45/36 pairs). Đường ROC giữ
`drop_intermediate=False`, xử lý duplicate FPR=maxTPR, PR duplicate recall=maxprecision;
lưới1001; reliability giữ khoảng rỗng và per-seed counts, không pool khách giả độc lập.

Tiêu chí kiểm triển khai: tái tạo đúng ordered-ID hashes B/E theo K02/K10,
train_pool17872; preprocessor unweighted, balanced sample_weight cùng công
thức cho ba estimators; 5-fold shuffle seed57721 và đủ 570 fits, lỗi/convergence
được surfaced; ba refit all-winners dùng debug/devSHAP tách 30 bootstrap main;
uniform supplementary chọn từ CV có sẵn, tối đa 30 base fits thêm và calibrators
riêng, không SHAP. Kiểm PAY hybrid/unknown categories, float64 p_default,
zero/constant/undefined và S_k+ exact-zero, ddof1/bootstrap/jackknife, quy tắc
Table/Figure và serialize/reload ở [thiết kế](../EXPERIMENTAL_DESIGN.md) và
[handoff](handoff.md). Đây là tiêu chí triển khai v0.4 được kiểm trong dev;
nghiệm thu khoa học main/test vẫn chưa mở. Hai ca biên pilot (`stability.csv` một seed và
`validate_predictions`) đã xử lý và có regression tests; không suy ra main/test đã chạy.

## Diagnostic nhóm hồ sơ trùng v0.4 — bằng chứng lịch sử và audit0fit

Theo [thiết kế](../EXPERIMENTAL_DESIGN.md), bằng chứng 30 fits đã chạy/review ở
[báo cáo](../results/evidence/group-diagnostic-20261214/Reportvi.md). Không chạy lại30 fits
trong đợt này. Entrypoint mới chỉ audit split và group tuple23, cùng config/split contract:

```sh
PYTHONPATH=src .venv/bin/python -m credit_reliability.diagnostic \
  --config configs/dev.json --data /path/to/uci_credit_default.xls \
  --output results/runs/diagnostic-audit-v04-new
```

Đã đối chiếu cả10 fold audit mới với historical evidence, khớp toàn bộ cột chung,
0 fits/0 predictions mới. Phạm vi phương pháp lịch sử:
row/group stratified5fold trên cùng train_pool17872 ngoài B128; tuple23 gốc bỏ
ID/target, giữ mixed labels và mọi rows. Cấu hình benchmark cố định PAY numeric/
uniform, seed57721 splits và31415 model; 30 base fits riêng, không SHAP/calibrator.
Chỉ fit/validation trong pool, không calibration/dev_eval/test/B/E. Kiểm
group-disjoint, row overlap counts, fit-fold-only, invariant ID/y, same pool/config,
mỗi ID một OOF/mode/model; lưu ordered assignments/group hash local. Báo fold
metrics mean/SD ddof1 và aggregate OOF riêng, mean gap group−row mô tả, không
paired fold-test/t-CI/significance; báo bất kể điểm. Không chọn main winner bằng
diagnostic, không đổi K01 hoặc coi cross-role train/test overlap đã được loại bỏ.
Audit15 là số nhóm train/test, chưa phải số khách bị ảnh hưởng. B128/E512/10
permutations đã duyệt; preregistration/main/test vẫn chưa mở.
