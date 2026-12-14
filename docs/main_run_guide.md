# Bàn giao bộ chạy chính v0.6

Người nhận là **Đăng Khôi** và **Phúc Lâm**. Chủ sở hữu sẽ phân công hai vai trò A/B. Item116 đã nghiệm thu dev sau PR #12. Item123 chuẩn bị lệnh và bàn giao trên dev 1101/1102. Preregistration vẫn chờ khóa, main 2101–2110 và test 6.000 khách đang đóng.

## Chuẩn bị trên máy cục bộ

Checkout commit đã được rà soát trong PR Item123. Giữ lịch sử Git đầy đủ để đối chiếu blob tại hai commit CV/design. Dùng cùng Python 3.11.15 và lock package trên cả hai máy. Môi trường đã kiểm là macOS arm64. Các lệnh dưới đây dùng Bash hoặc Zsh và công cụ dùng khóa tệp POSIX.

```sh
uv venv --python 3.11.15 .venv
uv pip install --python .venv/bin/python -r requirements.lock
export PYTHONPATH=src
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
export VECLIB_MAXIMUM_THREADS=4 NUMEXPR_NUM_THREADS=4
mkdir -p data/raw results/runs
```

Nếu đã có XLS chính thức, dùng trực tiếp tệp đó ở chế độ chỉ đọc. Nếu cần tải, lưu ZIP và giải nén sang tệp mới theo [bản kê UCI](../data/manifest.json).

```sh
curl --fail --location \
  'https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip' \
  --output data/raw/uci-credit-default.zip
if test ! -e data/raw/uci_credit_default.xls; then
  unzip -p data/raw/uci-credit-default.zip 'default of credit card clients.xls' \
    > data/raw/uci_credit_default.xls
fi
shasum -a 256 data/raw/uci_credit_default.xls
```

XLS phải có SHA256 `30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933`. Nhận **toàn bộ** thư mục CV570 lịch sử và JSON selection v0.6 qua nơi lưu riêng của nhóm. CV bao gồm `context.json`, `selection.json`, `candidates.json`, `scores.csv` và 570 tệp trong `folds/`. Đặt theo các đường dẫn dưới đây hoặc cập nhật biến. `--cv` chỉ đổi vị trí đọc, identity CV được kiểm với artifacts và Git. Nếu thiếu JSON selection, tạo bản mới bằng `research_v06 select` theo [hướng dẫn pipeline](pipeline_guide.md) và giữ chính bản đó xuyên suốt các stage.

```sh
RAW=data/raw/uci_credit_default.xls
CV=results/runs/cv-v04-20261214
SELECTION=results/runs/selection-v06-20261214.json
CFG=configs/main-v06.json
RUN=results/runs/main-v06-run01
mkdir -p "$RUN"
batch() { .venv/bin/python -m credit_reliability.batch "$@"; }
inputs=(--config "$CFG" --data "$RAW" --selection "$SELECTION" --cv "$CV")
batch plan "${inputs[@]}" --output "$RUN/plan"
```

`plan` xuất `protocol-draft.json` với trạng thái `pending`, bindings của dữ liệu, khoa học, cấu hình, selection, mã nguồn, môi trường, ID theo thứ tự, sáu candidate và ngân sách dự kiến. Có thể chạy lệnh này bây giờ để kiểm đầu vào. Tạo thư mục plan mới nếu cần kiểm lại. Bốn lệnh sau dành cho đợt được chủ sở hữu cho phép.

## Sau khi chủ sở hữu khóa protocol

Tạo draft mới bằng `plan` tại commit đã merge trước khi chủ sở hữu khóa protocol. Draft trong bằng chứng diễn tập giữ hashes tại thời điểm đo, kể cả hash văn bản thiết kế. Chủ sở hữu xác nhận `bindings` của draft mới; file JSON ủy quyền cục bộ lấy nguyên đối tượng này. Khi đã quyết định thực thi, ghi `status: "approved"`, `protocol_status: "locked"`, `approved_by` là người xác nhận, `approved_at` theo ISO-8601 có múi giờ và `actions: ["train", "explain"]`. Giữ nguyên config main. Lưu bản ghi quyết định tại `$RUN/main-authorization.json` ngoài Git.

### A · Huấn luyện và hiệu chuẩn

```sh
batch train "${inputs[@]}" --authorization "$RUN/main-authorization.json" --output "$RUN/models"
```

A chuyển nguyên thư mục `models/` cho B theo kênh lưu trữ riêng được nhóm chọn, cùng giá trị `manifest_sha256` của `models/manifest.json`, commit mã nguồn, config và selection đã dùng. Gói gồm pipeline đã fit, hai calibrators riêng mỗi fit, `fit-records.json`, dữ liệu tiền xử lý và `ordered-ids-private.json`. Trong `draws-private.npz`, mỗi khóa là seed, mỗi vị trí mảng là `draw_index` theo thứ tự dùng chung cho sáu fit. Kỳ vọng main có 30 base uniform, 30 base balanced, 120 calibrators trên calibration 3.000 khách với tỷ lệ tự nhiên. Kiểm `reload_max_error ≤ 1e-12` trên dev_eval, kế toán attempts và số CV mới bằng 0.

### B · SHAP và độ ổn định

```sh
batch explain "${inputs[@]}" --authorization "$RUN/main-authorization.json" --models "$RUN/models" --output "$RUN/explanations"
```

B đối chiếu manifest nguồn do A giao trước khi dùng. Chỉ nạp joblib từ thành viên tin cậy. CLI kiểm mã băm, provenance, candidates và ordered draws trước khi nạp. B bàn giao nguyên thư mục `explanations/` với manifest liên kết gói A, `shap-records.json`, `importance.csv`, `stability.csv` và `stability_summary.csv`. Kỳ vọng 30 SHAP raw uniform, B128/E512 cố định, 10 permutations, 23 đơn vị đặc trưng gốc và sai số cộng tính tối đa `1e-5`. E luôn lấy từ dev_eval. Mỗi mô hình có 45 cặp nominal dùng chung seeds và mỗi lần bỏ một seed còn 36 cặp nominal. Báo riêng số hợp lệ và số NA. Jackknife SE chỉ thăm dò có điều kiện trên B/E.

### Chủ sở hữu · Chấm và tổng hợp

Sau quyết định riêng cho test, dùng JSON với các trường ủy quyền như trên, `actions: ["evaluate_test"]` và `model_manifest_sha256` đúng trường trong `models/manifest.json` đã nghiệm thu. Lưu ở `$RUN/test-authorization.json`. Chỉ dùng gói đã cố định trước khi xem điểm test.

```sh
batch evaluate "${inputs[@]}" --partition test --authorization "$RUN/test-authorization.json" --models "$RUN/models" --output "$RUN/evaluation"
batch report "${inputs[@]}" --models "$RUN/models" --explanations "$RUN/explanations" --evaluation "$RUN/evaluation" --output "$RUN/report"
```

`evaluation/` lưu dự báo cục bộ 1.080.000 dòng cho 10 seeds × 6 nhánh/mô hình × 3 biến thể × 6.000 khách, chỉ số và reliability theo seed. Cùng 1.000 lượt rút khách dùng cho 18 panels. Tính chỉ số riêng theo seed rồi lấy trung bình, với chênh lệch ghép cặp balanced − uniform. CI test 95% có điều kiện trên các mô hình đã fit. `report/` đọc hai gói đã đo, xuất Table 5–8, Figure 2–5 và biểu đồ importance. Figure 4 dùng seed 2101 được ghi trước trong thiết kế. Không dùng test để chọn tham số, ngưỡng, calibrator hay seed trình bày.

## Kiểm bàn giao và phục hồi

- So đầy đủ hash, số lượng/artifacts từng stage và upstream manifest, nhận đủ thư mục trước khi chạy bước sau. Giữ nguyên từng stage output sau khi hoàn tất.
- Gọi lại cùng lệnh train/explain để dùng lại checkpoint hoàn chỉnh nếu quá trình ngắt giữa hai checkpoint. `new_*` và `reused_*` trong manifest cho biết công việc ở lượt hoàn thành gói, `base_fit_attempts` là cộng dồn của các checkpoint trong gói. Nếu manifest hoàn chỉnh đã có, gọi lại chỉ kiểm và trả về bản cũ.
- Nếu có `failure.json`, payload thiếu/thừa, mã nguồn hoặc môi trường khác, giữ thư mục lỗi và log để chẩn đoán. Sau khi xử lý, dùng run ID mới. Evaluate/report dở cần output mới. Giữ nguồn đã khóa và quyết định test tương ứng. Không xóa tệp để qua kiểm hay thay gói test khi đã xem kết quả.
- XLS/ZIP, joblib, phi, ID khách hàng và predictions chỉ lưu cục bộ trong đường dẫn ignore. Git chỉ nhận bảng tổng hợp thích hợp và provenance đã rà soát. Mọi ảnh dùng dữ liệu từng khách cần được rà soát trước khi chia sẻ.
- Để diễn tập trên dev, dùng `CFG=configs/rehearsal-v06.json`, run ID riêng, cập nhật mảng `inputs`, bỏ các đối số `--authorization` và chỉ dùng `--partition dev_eval`. Kỳ vọng 12 base, 24 calibrators, 6 SHAP uniform và một cặp/mô hình. Đọc nhãn development_only và báo cáo riêng với kết quả chính.
