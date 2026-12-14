# Bàn giao nhóm — đã chuẩn bị, chưa gửi

**Thiết kế v0.6, 14/12/2026 (owner Item120):** onehot sáu PAY + uniform primary chung đủ RQ1–RQ3; balanced bổ sung RQ1/RQ2, params tune riêng theo K04 trong mỗi model/onehot/weight từ saved570 và cố định10seed. Cùng train draw/calibration/dev-or-test IDs/model seed; không reuse model/calibrator giữa weights, không SHAP phụ/hybrid10seed. Tối đa30 balanced base fits riêng ngoài30 primary, hai calibrators/basefit. Quyết định sau CV/dev trước test, không claim preregistered trước development hoặc giảng viên duyệt riêng. [Bảng PAY TRAIN-CV](pay_encoding_cv.md) giữ bytes/provenance; selected/uniform artifacts bên dưới là v0.4 lịch sử, không relabel thành v0.6. Selector/config/schema/dev v0.6 riêng đã triển khai theo Item121 và kiểm đủ hai seeds; xem evidence v0.6 bên dưới. PR #12 đã merge và chủ sở hữu đã nghiệm thu Item116. Protocol v0.6 đã [khóa nội bộ](PROTOCOL_LOCK.md). Main và test thật chờ các quyết định ủy quyền riêng. B128/E512/10permutations và23 đơn vị SHAP giữ nguyên.

**Phúc Lâm (A)** phụ trách 30 fit uniform, 30 fit balanced và 120 calibrators khi được giao chạy. A bàn giao nguyên gói model/calibrators/draws và manifest. **Đăng Khôi (B)** nạp đúng gói đó để chạy 30 SHAP raw uniform và tính độ ổn định, với 0 refit và 0 SHAP balanced. **Chủ sở hữu** giữ quyết định chấm test và tổng hợp. [Lệnh và hợp đồng bàn giao Item123](main_run_guide.md).

## Bối cảnh triển khai trước khi phân vai

**Cập nhật implementation14/12/2026:** pipeline v0.4 đã có driver dev và CV570,
schema [v2](../schemas/artifacts-v2.json), lệnh/giới hạn tại [hướng dẫn](pipeline_guide.md).
Nội dung mô tả “cần triển khai” bên dưới là checklist bàn giao trước main, nay có
code/tests/evidence phát triển; không là xác nhận main/test đã chạy. Trạng thái thực
của run xem PROGRESS và manifest, không lấy status lịch sử trong spec làm kết quả.
Coordinator sẽ bố trí reviewer khác implementer, nhận báo cáo và trình owner nghiệm thu;
không tự gửi phân công, approve hoặc merge.

## Hồ sơ bàn giao lịch sử v0.4

| Người nhận | Nhận hiện vật nào | Kiểm trước khi dùng |
|---|---|---|
| Thành viên A | CV selection/candidates/fold records; fits/model.joblib và calibrators.joblib; arrays.npz/dev predictions; draws.csv | Dùng đúng candidate_id/source/config, không CV lại mỗi resample; raw/Platt/isotonic cùng dev IDs; branch selected và uniform tách biệt; chỉ nạp trusted local joblib đúng SHA256/môi trường |
| Thành viên B | model đã fit, B/E IDs+hashes, arrays.npz phi/base/residuals, importance/stability/flags; Figure4 diagnostic1101 | Không fit lại hoặc thay B/E; raw class1/23cột gốc; additivity≤1e-5; seed thực2 chỉ mô tả1cặp/mô hình, jackknife NA; Table7 tổng hợp từng seed |
| Coordinator/owner | Báo cáo tổng hợp, verifier saved-artifact0fit, Table5–8/Figure2–5 dev, source commits và limits | Review kỹ thuật trước nghiệm thu; preregistration/main10/testfinal là quyết định riêng; không dùng số dev để trả lời RQ |

Sản phẩm có ID/prediction/phi chỉ local ở `results/runs/`; bản external report ở
`/Users/nguyentran0703/Downloads/reports/DSAI-pipeline-v04-20261214/`.
Nhánh tên `main` trong CSV là pipeline winner selected, **không** phải experiment main.
Version1 pilot được giữ, version2 thêm branch/flags/NA và mapping rõ, không rename run cũ.

| Vai trò | Đối chiếu PLAN | Đầu vào / phụ thuộc | Đầu ra / nghiệm thu |
|---|---|---|---|
| Điều phối viên / chủ sở hữu | Task 1, 2, 3, 10–12 | PROPOSAL, audit, thiết kế đề xuất, rà soát độc lập về mã nguồn/khoa học | Duy trì phương pháp K01–K13 đã duyệt; giữ B128/E512/10 permutations đã duyệt; giữ diagnostic v0.4 đã review, bố trí Neon medium review implementation/evidence dev v0.6 và nghiệm thu Item116, khóa preregistration riêng trước giai đoạn 6; duy trì mã băm chung của dữ liệu/phân hoạch/cấu hình; tổng quan tài liệu Table 2, các bảng tích hợp và dàn ý trung thực. Chưa bắt đầu chạy lô chính. |
| Thành viên A — mô hình/khả năng phân biệt/hiệu chuẩn | Task 4–7, 10A | Bản kê XLS đã kiểm; vai trò dữ liệu/lưới giữ nguyên; thiết kế v0.6 onehot/uniform primary và balanced bổ sung, runtime dev v0.6 đã kiểm, main chưa mở | CV chỉ học trên phần huấn luyện; mô hình đã khớp/tham số/lượt lấy mẫu; dự báo, ROC-AUC/AP/Brier/ECE/biểu đồ độ tin cậy cho mọi biến thể. Không dò tham số trên test; cố định mô hình gốc khi hiệu chuẩn; cùng đầy đủ ID hàng và bằng chứng phiên bản/lần chạy thực tế. |
| Thành viên B — SHAP/độ ổn định | Task 8–9, 10A | Pipeline/hàm gọi mô hình đã cố định từ A; ID B/E và đơn vị đặc trưng cố định; quy tắc SHAP giữ nguyên B128/E512/10 permutations, chỉ primary onehot/uniform v0.6; runtime dev v0.6 đã kiểm, main chưa mở | Giá trị phi có dấu/giá trị nền lưu cục bộ; mức quan trọng/thứ hạng tổng hợp, Top-10 và độ ổn định từng cặp. Xác suất lớp=1; cùng B/E và 23 cột gốc; kiểm sai số cộng tính và đánh giá hội tụ sau này; không tính CI coi các cặp là độc lập. |
| Điều phối viên + hai thành viên | Task 10B–12, sau khi được cho phép chạy chính trong tương lai | Sản phẩm lưu từ A/B đã rà soát, 10 seeds chính theo thiết kế hiện hành, tài liệu nghiên cứu | Tái tạo bảng/hình và nguồn gốc lần chạy→khách hàng→chỉ số; rà soát nhận định khoa học và bất định. Không tuyên bố mô hình thắng từ pilot. |

Giao diện nằm trong [artifacts.json](../schemas/artifacts.json), kèm
[ví dụ được ghi rõ là giả lập](../examples/schema_examples.json). A/B có thể viết phần xử lý
phân tích theo giao diện trước khi chốt quyết định khoa học. Ghép dự báo với nhãn bằng
`row_id` gốc; ghép giữa các lần chạy cần `model`, `run_id`, `variant`, `class_id`
và `partition`. Không bao giờ ghép theo vị trí hàng CSV. `seed` là seed mẫu huấn luyện,
không phải seed mô hình hoặc bộ giải thích. Danh sách mẫu bootstrap có `draw_index` để
phân biệt các lượt lặp ID khách hàng. Bản kê cục bộ ghi tập mẫu cố định theo thứ tự và mã băm nội dung.

CLI pilot giữ cấu hình nhỏ cố định; driver research đã có CV train-only570 và kiểm dev.
Thành viên A nhận selection/models/calibrators đã lưu, kiểm nguồn và không dò lại mỗi resample;
test cuối vẫn cần quyết định riêng sau giai đoạn 6. Thành viên B dùng SHAP/stability v0.4 với B128/E512/10 permutations đã duyệt;
SE jackknife chỉ thăm dò, chưa có thiết kế CI stability 95%. Giữ phiên bản cấu trúc dữ liệu hoặc chuyển đổi rõ các phần sử dụng nếu giao diện thay đổi.

## Hồ sơ bàn giao kiểm dev v0.6 — Item121

[Evidence tổng hợp](../results/evidence/pipeline-v06-20261214/report.md): source selection/dev/exporter
`39f84e751825e51551d4bb2f356974afde4da4c1`, verifier sửa riêng ở
`b79713316621f272680f75fb215ec0b431d2d022`; CV giữ measured source1da491c và ID1065c0dc.
Config `configs/dev-v06.json`/`experiment-v06.json`, schema `artifacts-v3.json`;
uniform/onehot indices8/32/32, balanced/onehot9/33/33, params/IDs từ saved570 có kiểm.
Không CV mới; hai branches fit/calibrate riêng, cùng ordered draw/cal/dev IDs.

Run ignored `results/runs/dev-v06-20261214`: seeds1101/1102, fullpool17872/cal3000/dev3000,
B128/E512/10 permutations,12 base fits/24 calibrators/6 uniform SHAP,0 balanced SHAP,
0 debug fits/errors/retries/warnings.1000 customer draws ghép chung18 panels,
explicit balanced−uniform deltas.77 tests,23.071 independent checks đạt;9 actual PNGs đã xem.
Nguồn XLS chỉ đọc, customer IDs/predictions/phi/joblib ignored; Git chỉ aggregate/provenance.

Tại mốc bàn giao này, PR chờ Neon medium review và Item116 chưa nghiệm thu.
Main CLI/preregistration/2101–2110/testfinal khi đó chưa mở. Hai dev seeds chỉ mô tả,
jackknife SE=NA, bootstrap có điều kiện trên models đã fit. Hướng dẫn lệnh và resume ở
[pipeline guide](pipeline_guide.md); report/handoff ngoài repo tại
`/Users/nguyentran0703/Downloads/reports/DSAI-pipeline-v06-20261214/` ghi actual PR/base/head.

Minor review v0.4: M1 config reuse được giải quyết bằng transform có kiểm provenance,
future main/legend riêng; M2 chặn incomplete/failure/tmp trước resume, không debug refits;
M3 defensive jackknife/hybrid scaler metadata giữ backlog vì v0.6 chỉ onehot và caller groupby model;
M4 verifier mới kiểm duplicate JSON/checkpoint hashes/reload/SHAP/stability. Giữ verifier/evidence v0.4 nguyên byte.

## Tiêu chí kỹ thuật v0.6 trước Item123

Phân vai theo chức năng, có thể giao cho hai bạn; không bắt buộc ánh xạ sáu tác
giả vào ba vai trò. Người rà soát phải khác người viết. Điều phối viên tổ chức
review; lần sửa này không gửi phân công hoặc tự phê duyệt/merge.

- A bàn giao **pipeline đã fit** (preprocessor + estimator) bằng joblib local
  từ nguồn tin cậy, calibrators Platt/isotonic riêng theo model/seed/branch,
  cùng cấu hình đầy đủ. Không fit lại khi B nhận. Lưu SHA256 từng tệp, phiên
  bản Python/sklearn/XGBoost/SHAP và lock hash; chỉ nạp artifact tin cậy.
- Lưu ordered IDs theo role, B/E và bootstrap draw với draw_index, đúng thứ
  tự và ID gốc. B/E băm bytes `<i8` C-order theo K02; giữ ID khách local, chỉ
  đưa hash/số đếm tổng hợp vào Git. B128 phải cho pool17872 và hash đúng;
  E512/10 permutations đã owner duyệt ngày 13/12/2026. Kiểm đầu vào official XLS hash trước tái tạo.
- Lưu strict-JSON cấu hình resolved local (không secrets), checksum bytes cấu
  hình, run_id, commit, dirty status, seed từng vai trò, nguồn/checksum dữ liệu,
  cảnh báo và bản kê artifact với đường dẫn tương đối. Không đổi config của
  lần pilot/dev cũ thành phiên bản mới.
- Nghiệm thu reload: so p_default float64 [0,1] trên cùng ordered dev IDs với
  trước serialization, tolerance absolute 1e-12/rtol0; kiểm class1, hash, schema,
  căn hàng và SHAP cộng tính <=1e-5. Nếu khác môi trường không đạt thì dừng và
  ghi nguyên nhân, không tự dùng test để debug. Hợp đồng này đã kiểm trong dev, chưa mở main/test.

RQ2 main dùng pipelines onehot/uniform, params tune riêng từng họ; balanced bổ sung tune riêng từ saved CV theo K04 và cố định10seed. Cùng draw/calibration/evaluation IDs; từng nhánh fit estimator và hai calibrators độc lập, không reuse giữa weights dù params trùng. Báo raw/Platt/isotonic ROC-AUC/AP/Brier/ECE tách nhánh, tối đa30 balanced base fits ngoài30 primary; 60 primary và tối đa60 supplemental calibrator fits. B chỉ SHAP primary uniform. Schema v2 giữ nguyên cho v0.4; artifacts-v3 dùng uniform primary/balanced supplemental cho dev v0.6 đã kiểm, cần kiểm consumers riêng trước main. Ba refit debug/devSHAP lịch sử không phải30 bootstrap main.

B xuất theo K12: fixed Top5/10 chính cùng S_k+ exact-zero phụ, flags zero,
nonzero/constant/undefined, NA reasons, valid pair counts. A/B giữ metric từng
seed rồi mean/SD ddof1, không thay bằng metric của xác suất trung bình.
Figure2 mean curve dùng fixed grid theo thiết kế; Figure3 bins K07 và empty
bins rõ; Table7 mean_seed(mean_E(abs(phi))) +SD/rank; Figure4 seed2101 chọn
trước, cùng E, kèm Figure5/Table8 đủ 10 seed. Bootstrap test seed271835 chỉ sau
ủy quyền; jackknife SE thăm dò đúng công thức K13, không tự gọi stability CI95%.

## Diagnostic nhóm hồ sơ trùng v0.4 — evidence đã review

30 fits đã có [báo cáo](../results/evidence/group-diagnostic-20261214/Reportvi.md);
entrypoint mới chỉ đối chiếu split audit0fit, không chạy lại30 fits. Phạm vi bàn giao phương pháp:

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
