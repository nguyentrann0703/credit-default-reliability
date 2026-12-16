# Bằng chứng thực nghiệm chính DSAI v0.6

Run `main-v06-20261216-r01` được đo tại commit sạch `8abc721fc4c15d05a7404cc8400a723fe89ca3f2`, là đầu PR #32. Nhánh bằng chứng này nối tiếp commit đó. Thực nghiệm chính sử dụng 10 seed 2101–2110, 6.000 khách test, 30 fit gốc uniform và 30 balanced, 120 calibrators và 30 giải thích SHAP raw uniform. Biến thể raw, Platt và isotonic đều được giữ theo protocol. Nhánh balanced là phân tích bổ sung cho RQ1–RQ2.

[Tóm tắt kết quả](interpretation-vi.md) · [Chỉ số, độ lệch chuẩn mẫu và CI](final-metrics-ci.csv) · [Chênh lệch balanced − uniform](cross-weight-deltas.csv) · [Provenance và mã băm](provenance.json)

## Bảng và hình

| Phạm vi | Bảng | Hình |
|---|---|---|
| RQ1/RQ2 chính, uniform | [Table 5](table5.csv), [Table 6](table6.csv) | [Figure 2](figure2.png), [Figure 3](figure3.png) |
| RQ1/RQ2 bổ sung, balanced | [Table 5 bổ sung](supplemental-table5.csv), [Table 6 bổ sung](supplemental-table6.csv) | [Figure 2 bổ sung](supplemental-figure2.png), [Figure 3 bổ sung](supplemental-figure3.png) |
| RQ3, uniform | [Table 7](table7.csv), [Table 8](table8.csv), [cờ K12](stability-flags.csv) | [Importance](importance.png), [Figure 5](figure5.png) |

Bảng [chỉ số từng seed](per-seed-metrics.csv) dùng SD mẫu khi tổng hợp. [CI có điều kiện](conditional-test-bootstrap.json) dùng 1.000 lượt bootstrap khách phân tầng chung cho 18 panels. Với SHAP, 45 cặp theo model dùng chung seed và còn 36 cặp khi bỏ một seed. Việc kiểm Table 8 giữ cả Jaccard Top-5/10 cố định và Jaccard trên tập dương, cùng số cặp hợp lệ và NA.

Figure 3 dùng legend rút gọn với đúng các điểm và đường từng seed đã lưu. [Script trình bày](render-reliability-figure3.py) nhận CSV reliability đã kiểm lại, SHA256 dự kiến và thư mục xuất mới. [Receipt](figure3-render-receipt.json) ghi SHA256 đầu vào, script và PNG/SVG. [Provenance](provenance.json) ghi hash của hai hình frozen và các manifest gói nguồn. Figure 4 dùng seed 2101 đã định trước trên dev_eval và giữ nội bộ vì mỗi điểm biểu diễn đóng góp SHAP mức khách. Prediction rows, các ID, draws, joblib, arrays SHAP, các bins reliability thưa và bản ghi quyền runtime cũng giữ nội bộ.

[Phụ lục PAY](../../../docs/pay_encoding_cv.md) dùng 12 điều kiện và 6 matched deltas từ TRAIN-CV570 lịch sử. Kết quả test được chấm đúng seal A đã duyệt với 180 lượt predict wrapper. Saved-only verifier kiểm đủ 1.080.000 dòng, 180 chỉ số theo panel/seed và 1.800 reliability rows. Verifier kiểm hash đủ 1.000 lượt bootstrap, tính lại metric độc lập ở 6 lượt định trước và kiểm đại số toàn bộ 153 paired contrasts, 171 bộ CI và 36 matched weight deltas.
