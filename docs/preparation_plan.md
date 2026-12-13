# Kế hoạch triển khai chuẩn bị giai đoạn 1–5

## Đợt triển khai v0.4 — 14/12/2026

**Goal:** triển khai K01–K13 và kiểm tích hợp dev theo ủy quyền, không mở main/test.
**Architecture:** giữ CLI pilot, tái sử dụng các module hiện có; thêm config typed,
CV checkpoint từng fold và driver dev dùng winner đã lưu. Không framework đa nhánh.
**Spec:** EXPERIMENTAL_DESIGN v0.4 và configs/experiment.json; base dc456ec.
**Tech stack:** Python/sklearn/XGBoost/SHAP pinned, joblib, matplotlib cho hình thật.
Kế hoạch được tự thực hiện theo yêu cầu owner; review cuối do coordinator bố trí.

- [x] Config/split/preprocessing/calibration: `config.py`, `split.py`, `preprocessing.py`,
  `models.py`, `calibration.py`, `schema.py`; config typed xác nhận grid114/570,
  nested B/E hashes; bootstrap draw_index; fit weights cả ba; hybrid flags không scale;
  serializable callable giữ API pilot. Tests fixture nhỏ và source gốc chỉ đọc.
- [x] CV: `tuning.py`; `candidates(spec)`, `select(rows)`, `run_cv(pool,config,out)`;
  cùng 5 folds, checkpoint atomic theo fit ID gắn config/source/code/data hash,
  5 scores đầy đủ trước selection; retry convergence có lý do, không bỏ candidates.
  Regression tests tie-break, resume và không fit fold-validation.
- [x] Stability/uncertainty: `stability.py`, `uncertainty.py`, `evaluation.py`;
  exact-zero flags, positive sets, leave-one-seed jackknife và paired customer bootstrap;
  tests constant/ties/2 và10 seeds, float64 và empty/bad inputs.
- [x] Integration/export: `research.py`, `reporting.py`, schema v2;
  train/cal/dev only; saved winners, ba full-pool debug refits riêng, hai shared draws
  1101/1102, model+calibrator hashes/reload, B128/E512/10 permutations, Table5–8/Figure2–5.
  Main/test bị gate; export ghi development-only và actual seed counts.
- [x] Chạy suite; freeze source commit sạch; CV570 train_pool17872 một lần;
  dev full sizes; verifier độc lập từ artifacts; inspect hình; tài liệu/handoff/evidence,
  commit/push/PR để reviewer kiểm. Không merge hoặc khóa preregistration.

Suite/CV/dev/verifier/hình và tài liệu đã kiểm; đã push/mở [PR9](https://github.com/nguyentrann0703/credit-default-reliability/pull/9), chờ reviewer.
Chi tiết [evidence](../results/evidence/pipeline-v04-20261214/report.md). Reviewer/owner
nghiệm thu là bước riêng, không đánh dấu các Task nghiên cứu đã hoàn tất.

Review focus: incomplete/corrupt checkpoints phải từ chối; class order/float64;
unknown PAY từng tháng; ties/constant missing uncertainty; artifact order/source hashes.
Mỗi nhóm thực hiện tests đỏ → implementation → tests xanh; dùng suite pilot cũ chống hồi quy.

Nhật ký thực hiện: CV đủ570/570 fits, 0 retry/cảnh báo từ source sạch
`1da491c2226c5a5f52ec52ebf947bb7e792e4278`. Dev lượt đầu dừng khi ghép metadata
`seed` trùng sau LR1101; giữ `dev-v04-20261214` (3 debug refits +1 base +2 calibrators
+1 SHAP) để audit, không gọi là run hoàn tất. Đã thêm test tái hiện driver nhỏ và sửa;
40 tests đạt. Lượt dev mới dùng thư mục khác/source sạch sau sửa. CV fit dependencies
giữ nguyên từng byte; selection consumer chỉ cho phép delta `research.py`/`reporting.py`
(cùng pilot pipeline, không được tuning import) và ghi exact old/new hash, không dò lại CV.
Resume CV vẫn yêu cầu source package đúng frozen commit ban đầu; resume dev yêu cầu
source đúng commit của run đó. Không bỏ qua mismatch hoặc đổi identity hiện vật cũ.

Phạm vi: chỉ chuẩn bị theo ủy quyền; PROPOSAL và PLAN vẫn là nguồn về nội dung khoa học.
Dùng Python trong .venv riêng của worktree, giao diện CSV có quy định kiểu và pipeline CLI nhỏ.
Danh sách giai đoạn 1–5 dưới đây là lịch sử chuẩn bị. Hiện owner đã duyệt phương pháp K01–K13; thiết kế v0.4 và configs là đặc tả main chưa thực thi. B128/E512/10 permutations đã owner duyệt; diagnostic nhóm hồ sơ trùng đã được giao bổ sung, chưa chạy. Preregistration/main/test chưa mở.

- [x] Giai đoạn 1: kiểm mã băm XLS gốc; bộ nạp và audit tổng hợp; từ điển dữ liệu và đầu vào Tables 3/4.
- [x] Giai đoạn 2: điền K01–K13 đề xuất, giữ RQ và mô hình/chỉ số bắt buộc; ghi chú nguồn và các điểm chủ sở hữu cần xem xét.
- [x] Giai đoạn 3: cấu trúc dữ liệu và ví dụ giả lập, cấu hình đề xuất/pilot có phiên bản, bản kê không ghi đè.
- [x] Giai đoạn 4: pipeline chia dữ liệu/tiền xử lý/huấn luyện/hiệu chuẩn/đánh giá/giải thích/độ ổn định/báo cáo đã kiểm và bàn giao vai trò.
- [x] Giai đoạn 5: kiểm tra nhanh giả lập, pilot CPU thực với hai mẫu lấy lại chỉ trên dữ liệu phát triển, ghi đầu ra và giới hạn.
- [ ] Kiểm toàn bộ bộ kiểm thử, xem sản phẩm lưu được theo dõi và mã băm gốc, mở PR và nhờ điều phối viên tổ chức rà soát độc lập.

Viết kiểm thử trước: sai schema/mã băm, rò rỉ ID/căn hàng, vai trò dữ liệu tách biệt,
phạm vi khớp phép biến đổi, mô hình gốc bất biến khi hiệu chuẩn, chọn xác suất lớp 1,
chỉ số trên ví dụ nhỏ, đồng hạng/tương quan thứ hạng không xác định, tính cộng SHAP trong
không gian xác suất và tính toàn vẹn sản phẩm lưu từ đầu đến cuối.
Trọng tâm rà soát: hồ sơ trùng, mã chưa có tài liệu, rò rỉ khi hiệu chuẩn/khớp lại, thang đo
SHAP nhất quán, bất định theo khách hàng so với theo lần chạy và không đánh giá test cuối.

Các đơn vị triển khai: src/credit_reliability/{data,preprocessing,split,models,
calibration,evaluation,explainability,stability,schema,reporting,pipeline}.py;
tests/test_contracts.py và tests/test_pipeline.py. Rà soát được điều phối bên ngoài;
người thực hiện này không tạo người rà soát hoặc merge trước rà soát đó.

## Sau review I1–I5 — 13/12/2026

Đã cập nhật thiết kế/config/bàn giao và quy tắc xuất bảng/hình; chưa triển khai
main hoặc các cờ stability mới. PR8 đang chuẩn bị rà soát độc lập lại, chưa merge.
Trước chạy chính phải triển khai/kiểm recipe nested B/E, sample_weight chung,
CV570 và uniform supplementary, diagnostics, zero/NA và jackknife/export theo
[thiết kế v0.4](../EXPERIMENTAL_DESIGN.md). Chạy kiểm tích hợp dev cần ủy quyền
phù hợp; không dùng lần sửa tài liệu này làm bằng chứng tests main đạt.

## Diagnostic nhóm hồ sơ trùng v0.4 — chưa triển khai/chạy

Theo [thiết kế](../EXPERIMENTAL_DESIGN.md), A triển khai và người khác rà soát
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
