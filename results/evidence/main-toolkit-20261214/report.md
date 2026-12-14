# Bằng chứng tổng hợp Item123

PR #12 đã merge, chủ sở hữu đã nghiệm thu dev theo Item116. Item123 triển khai
`plan → train → explain → evaluate → report` và diễn tập trên dev 1101/1102. Preregistration chưa khóa, main 2101–2110 và test 6.000 khách chưa chạy.

## Dòng nguồn và phạm vi đã đo

- Xuất phát từ main `e88ccd62d6c82e33470774d00a465c6309769f3f`. Mã nguồn sạch khi diễn tập là `14655d8b9c7a9cee516f09b2d58f3d958b3b9de7`, run `item123-rehearsal-20261214`.
- Raw UCI XLS đọc cục bộ, SHA256 `30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933`. Phân hoạch K01 18.000/3.000/3.000/6.000, pool 17.872 sau khi giữ B128.
- CV570 giữ ID và measured source `1da491c2226c5a5f52ec52ebf947bb7e792e4278`. Selection v0.6 giữ nguồn `39f84e751825e51551d4bb2f356974afde4da4c1` và ID `c1ee8a0c1e62974af0114ba898c534d0425529b452d780a112cb2ccf08e92343`. Kiểm lại sáu lựa chọn theo K04, không fit CV mới.
- Hai seed dev, cùng ordered draws giữa hai nhánh, calibration 3.000 theo tỷ lệ tự nhiên, E512 từ dev_eval. B xuất raw uniform với 10 permutations và 23 đặc trưng gốc. Môi trường Python 3.11.15, macOS arm64, lock hiện có, tối đa bốn luồng.

## Chi phí và kiểm

| Stage | Thời gian trong stage | RSS đỉnh tiến trình | Base | Calibrators | SHAP | Cảnh báo |
|---|---:|---:|---:|---:|---:|---:|
| train | 3.23 s | 299.3 MiB | 12 | 24 | 0 | 0 |
| explain | 323.74 s | 312.3 MiB | 0 | 0 | 6 | 0 |
| evaluate | 99.90 s | 284.9 MiB | 0 | 0 | 0 | 0 |
| report | 6.83 s | 399.2 MiB | 0 | 0 | 0 | 0 |

Ghi nhận 12 base attempts, 0 retry, 0 base attempt lỗi, 0 SHAP attempt lỗi, 0 cảnh báo. Train gồm kiểm reload trên dev_eval. Explain dùng lại mô hình của A, 0 refit. Evaluate chấm 108,000 dòng dev, trùng xác suất từng hàng với run dev Item121 khi ghép theo khóa. Report dùng artifacts đã lưu. Thời gian bảng tính từ khi mở stage sau preflight, gồm kiểm tra động của đợt diễn tập. RSS là đỉnh theo tiến trình, gồm imports và preflight, không gán cho từng mô hình.

- Bộ kiểm thử đạt 86 bài. Fixture 10 seed kiểm 60 base, 120 calibrators, 30 SHAP và 45 cặp nominal mỗi model. Các lượt fixture thuộc kiểm thử, không tính vào lần đo dev.
- Verifier độc lập kiểm 20,093 điều kiện từ artifacts đã lưu. Sai số tối đa của chỉ số/1000 bootstrap lượt dùng chung 2.22e-16, reload 1.11e-16, dư cộng tính SHAP 6.93e-11. Chấm test bằng 0.
- Kiểm replay bốn stage giữ nguyên manifest và chặn fit/predict/SHAP mới. Bản sao gói A có tệp lạ hoặc joblib đổi bytes bị từ chối trước khi nạp.
- Đã xem chín PNG của đợt diễn tập và PNG correction. Tiêu đề Figure 2 bổ sung trỏ đúng Supplemental Table 5. Correction dùng dự báo cũ, giữ grid số đúng từng byte và ghi riêng dòng nguồn. 794 tệp local đo trước, 96 tệp Git lịch sử và XLS giữ nguyên SHA256.

## Diễn giải

Hai seed dev chỉ kiểm tích hợp. Mỗi mô hình có một cặp và jackknife SE là NA. Bootstrap khách dev dùng chung 1.000 lượt cho 18 panel, tính chỉ số theo từng seed trước khi lấy trung bình. Chênh lệch ghép cặp lấy balanced − uniform. Bản chính sẽ có 45 cặp dùng chung seed và jackknife SE thăm dò. Figure 4 dùng seed 2101 đã ghi trước trong đặc tả chính. Khoảng bootstrap test tương lai có điều kiện trên các mô hình đã fit.

Gói chạy chính có dự toán 60 base, 120 calibrators, 30 SHAP. Draft pending chỉ mô tả đầu vào và ngân sách. Chủ sở hữu sẽ quyết định khóa protocol, phân vai A/B và ủy quyền test riêng sau khi duyệt đúng gói A. Tổng quan 15–25 bài và Table 2 vẫn mở.

[Xem hướng dẫn bàn giao](../../../docs/main_run_guide.md) · [Protocol nháp](main-protocol-draft.json) · [Kết quả kiểm](verification.json)
