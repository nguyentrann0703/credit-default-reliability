# Chạy lại chính xác cấu hình đã khóa, 18/12/2026

Mã lần chạy `main-v06-rerun-20261218-r01`. Lý do: mô hình, dự đoán từng khách và mảng SHAP của `main-v06-20261216-r01` bị mất. Chủ sở hữu yêu cầu và đồng ý chạy lại, gồm cả chấm lại tập test; điểm test cũ đã biết từ trước. Không đổi phương pháp hoặc cấu hình.

- Nguồn: commit `8abc721fc4c15d05a7404cc8400a723fe89ca3f2`, cây sạch; bindings `0a7618dc…42f7` trùng lần chạy gốc; 31/31 gói, Python, hệ điều hành và số luồng trùng `provenance.json` gốc.
- Khối lượng: 60 fit, 120 calibrator, 30 lượt SHAP, 180 lượt dự đoán test. Không CV mới.
- [Tiêu chí khớp](match-criteria.md) được viết trước khi chấm test. [Kết quả đối chiếu](comparison.txt): MATCH, mọi chênh lệch bằng 0.
- Sau khi thay mã lần chạy, các CSV/JSON kết quả trong `main-v06-20261216` và `reliability.csv`, `curve-grids.csv`, `supplemental-curve-grids.csv` gốc có cùng SHA-256 với tệp mới. Mảng SHAP draw 2101 dùng cho Hình 4 trùng từng phần tử.
- Script đối chiếu đầu tiên dừng vì trỏ sai thư mục (`report/` thay vì `report/exports/`); bản sửa chỉ đổi đường dẫn này, không đổi tiêu chí.
- Giới hạn: đây là lặp lại tính toán trong cùng môi trường, không phải tái lập độc lập.

| Gói | manifest_sha256 |
|---|---|
| models | `ac73932c7537037b752d5668ced65c4800bc52cf33cd83dfbab22b1cc5437235` |
| explanations | `2f2e69ca23fbf521342be7a2e31974ca79085e1cdc2d66daf39e79727133c438` |
| evaluation | `313dc555390e19f62b2fc9103cc04b044bf254b4cb759d91da07b33dd4440feb` |
| report | `2cde525503ee0616cd3cad06c745c5bd04da283db9d300cea1a2972525e2c64e` |

Mô hình, dự đoán, mảng SHAP, reliability từng seed và bản ghi ủy quyền giữ ngoài Git.
