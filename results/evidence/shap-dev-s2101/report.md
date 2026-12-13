# Kiểm độ nhạy SHAP trên dev_eval

Trên mã nguồn sau PR #7 (`ae102fe`), chạy một mẫu train phân tầng có hoàn lại với seed 2101. Phân tích đo độ nhạy của thứ hạng SHAP đối với ngân sách hoán vị và lựa chọn khách tham chiếu/nền (K09–K10). Các thứ hạng ở đây thuộc ba mô hình cố định trong phép kiểm phát triển.

## Kết quả cho K09–K10

Chín phép so 5 và 10 lượt hoán vị đều giữ nguyên thành viên Top-5 và Top-10. Spearman thấp nhất là 0,9978. Khi tăng E lên 512, cây nông đưa PAY_6 vào Top-5 thay BILL_AMT4. Khi tăng B lên 128, LR thay PAY_AMT2 bằng EDUCATION trong Top-10, còn XGBoost thay BILL_AMT2 bằng PAY_AMT3 trong Top-5. Các thay đổi do B/E đều xuất hiện ở cả hai ngân sách hoán vị.

Đề xuất chủ sở hữu xem xét **B=128, E=512, 10 lượt hoán vị**. Cấu hình này dùng nhóm khách lớn nhất đã đo và ngân sách hoán vị cao hơn đã kiểm. Bằng chứng đến từ một seed huấn luyện, một cách chọn B/E lồng nhau và ba cấu hình chưa qua CV. Chưa đo mức ổn định với B/E lớn hơn hoặc với mẫu khách khác cùng kích thước. Thứ hạng này chỉ phục vụ chọn cấu hình phát triển; kết luận RQ3 cần lô nhiều seed sau khi khóa thiết kế.

## Cách đọc bảng

Spearman so toàn bộ 23 hạng. Jaccard bằng 1 khi hai danh sách có cùng thành viên. Cột ra/vào ghi các biến rời hoặc gia nhập nhóm đầu khi chuyển từ cấu hình trái sang phải. Ký hiệu trong ngoặc là (số khách nền B, số khách giải thích E, số lượt hoán vị).

## Số lượt hoán vị (K09)

| Mô hình | Từ → đến | Spearman | Jaccard Top-5 | Jaccard Top-10 | Ra → vào Top-5 | Ra → vào Top-10 |
|---|---|---:|---:|---:|---|---|
| LR | (32, 128, 5) → (32, 128, 10) | 0.9990 | 1.0000 | 1.0000 | — | — |
| LR | (32, 512, 5) → (32, 512, 10) | 0.9980 | 1.0000 | 1.0000 | — | — |
| LR | (128, 512, 5) → (128, 512, 10) | 0.9990 | 1.0000 | 1.0000 | — | — |
| TREE | (32, 128, 5) → (32, 128, 10) | 0.9989 | 1.0000 | 1.0000 | — | — |
| TREE | (32, 512, 5) → (32, 512, 10) | 0.9978 | 1.0000 | 1.0000 | — | — |
| TREE | (128, 512, 5) → (128, 512, 10) | 0.9989 | 1.0000 | 1.0000 | — | — |
| XGB | (32, 128, 5) → (32, 128, 10) | 1.0000 | 1.0000 | 1.0000 | — | — |
| XGB | (32, 512, 5) → (32, 512, 10) | 1.0000 | 1.0000 | 1.0000 | — | — |
| XGB | (128, 512, 5) → (128, 512, 10) | 1.0000 | 1.0000 | 1.0000 | — | — |

## Số khách được giải thích E (K10)

| Mô hình | Từ → đến | Spearman | Jaccard Top-5 | Jaccard Top-10 | Ra → vào Top-5 | Ra → vào Top-10 |
|---|---|---:|---:|---:|---|---|
| LR | (32, 128, 5) → (32, 512, 5) | 0.9733 | 1.0000 | 1.0000 | — | — |
| LR | (32, 128, 10) → (32, 512, 10) | 0.9674 | 1.0000 | 1.0000 | — | — |
| TREE | (32, 128, 5) → (32, 512, 5) | 0.9957 | 0.6667 | 1.0000 | BILL_AMT4 → PAY_6 | — |
| TREE | (32, 128, 10) → (32, 512, 10) | 0.9968 | 0.6667 | 1.0000 | BILL_AMT4 → PAY_6 | — |
| XGB | (32, 128, 5) → (32, 512, 5) | 0.9960 | 1.0000 | 1.0000 | — | — |
| XGB | (32, 128, 10) → (32, 512, 10) | 0.9960 | 1.0000 | 1.0000 | — | — |

## Số khách nền B (K10)

| Mô hình | Từ → đến | Spearman | Jaccard Top-5 | Jaccard Top-10 | Ra → vào Top-5 | Ra → vào Top-10 |
|---|---|---:|---:|---:|---|---|
| LR | (32, 512, 5) → (128, 512, 5) | 0.9506 | 1.0000 | 0.8182 | — | PAY_AMT2 → EDUCATION |
| LR | (32, 512, 10) → (128, 512, 10) | 0.9476 | 1.0000 | 0.8182 | — | PAY_AMT2 → EDUCATION |
| TREE | (32, 512, 5) → (128, 512, 5) | 0.9892 | 1.0000 | 1.0000 | — | — |
| TREE | (32, 512, 10) → (128, 512, 10) | 0.9849 | 1.0000 | 1.0000 | — | — |
| XGB | (32, 512, 5) → (128, 512, 5) | 0.9802 | 0.6667 | 1.0000 | BILL_AMT2 → PAY_AMT3 | — |
| XGB | (32, 512, 10) → (128, 512, 10) | 0.9802 | 0.6667 | 1.0000 | BILL_AMT2 → PAY_AMT3 | — |

## Phương pháp và kiểm chứng

- Tạo bốn tập theo K01, seed chia 271828. B32 nằm trong B128 lấy từ train. Dành riêng B128 trước khi lấy mẫu huấn luyện chung từ 17.872 khách còn lại. E128 là 128 dòng đầu của E512 được chọn phân tầng từ dev_eval. Các tập con được lồng theo đúng ID và thứ tự.
- Ba pipeline fit một lần trên cùng lượt rút (seed mô hình 31415), mã PAY dạng số và trọng số đều theo benchmark. LR dùng C=1. Cây dùng độ sâu 4 và ít nhất 20 khách mỗi lá. XGBoost dùng độ sâu 2, tốc độ học 0,05 và 200 cây. Đây là cấu hình chẩn đoán trước CV. Tổng số fit mô hình trong phép kiểm là 3.
- Xác suất vỡ nợ gốc, 23 cột đầu vào, Independent masker giữ đủ từng hàng nền, seed SHAP 161803. Ngân sách max_evals tương ứng 235 và 470 với 23 biến. Tại B32, lấy trực tiếp 128 khách đầu trong kết quả E512 để phép so E giữ nguyên cả giá trị SHAP của từng khách chung. 12 lần gọi bộ giải thích tạo 18 bảng xếp hạng. Không fit calibrator, không chạy CV và không chấm 6.000 khách test cuối.
- Xếp theo trung bình trị tuyệt đối SHAP, Spearman hạng trung bình, khi hòa ở Top-k dùng thứ tự tên. Cột đếm hòa và số 0 nằm trong comparisons.csv. Các tệp NPZ và ID khách ở thư mục local riêng.
- Tính lại 414 mức quan trọng và 21 phép so từ mảng SHAP đã lưu. Kiểm dự đoán mô hình giống hệt giữa các cấu hình và giá trị nền khớp trung bình dự đoán trên B. Sai số cộng tính lớn nhất 1.07e-09 so với mức cho phép 1e-5. Tổng thời gian trong 12 bước tính SHAP và lưu mảng là 75.8 giây trên CPU 4 luồng (không gồm import, chuẩn bị dữ liệu và fit).

## Bằng chứng

[Các phép so](comparisons.csv) · [Thứ hạng 23 biến](rankings.csv) · [Thời gian và sai số cộng tính](timings.csv) · [Cấu hình, seed và dấu kiểm dữ liệu](run_config.json) · [Kết quả kiểm lại](verification.json).
