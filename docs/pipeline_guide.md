# Chạy công cụ chuẩn bị tại máy cục bộ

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

## Ranh giới triển khai main v0.4

Các lệnh và mô-đun phía trên mô tả công cụ **pilot hiện có**, không chứng minh
đã triển khai các quy tắc main mới. Owner đã duyệt phương pháp K01–K13 và B128/E512/10 permutations;
diagnostic nhóm hồ sơ trùng đã được giao bổ sung, chưa chạy; preregistration,
CV chính, main và test chưa được mở. Không đưa experiment.json vào CLI pilot.

Tiêu chí kiểm triển khai: tái tạo đúng ordered-ID hashes B/E theo K02/K10,
train_pool17872; preprocessor unweighted, balanced sample_weight cùng công
thức cho ba estimators; 5-fold shuffle seed57721 và đủ 570 fits, lỗi/convergence
được surfaced; ba refit all-winners dùng debug/devSHAP tách 30 bootstrap main;
uniform supplementary chọn từ CV có sẵn, tối đa 30 base fits thêm và calibrators
riêng, không SHAP. Kiểm PAY hybrid/unknown categories, float64 p_default,
zero/constant/undefined và S_k+ exact-zero, ddof1/bootstrap/jackknife, quy tắc
Table/Figure và serialize/reload ở [thiết kế](../EXPERIMENTAL_DESIGN.md) và
[handoff](handoff.md). Đây là danh sách nghiệm thu tương lai, chưa có code/tests
main tương ứng. Hai ca biên pilot (`stability.csv` một seed và
`validate_predictions`) được review cũ nêu vẫn cần xử lý trong đợt triển khai.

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
