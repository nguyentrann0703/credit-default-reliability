# Bằng chứng rà soát chuẩn bị giai đoạn 1–5

Commit mã nguồn: 56dd3d0040539933ad651dfee20ff2d22e84d4a7; chạy từ worktree sạch; SHA256 mã nguồn chính xác 30a94f6098e44f9c874333e1e89377b203c93e5302400aefe0b0ea5428a42f88.
Kiểm chứng: 13 kiểm thử đạt trong 4.01s; kiểm artifacts/schema/ID/xác suất/SHAP/mã băm đạt.
Pilot thực mất 2.576s; RSS đỉnh của tiến trình 359514112 bytes; không có cảnh báo.
Hai mẫu lấy lại × LR/cây nông/XGBoost × raw/Platt/isotonic; 4320 dự báo phát triển, 18 hàng chỉ số, 2208 hàng phi có dấu, 138 hàng mức quan trọng, 3 cặp độ ổn định.
Test cuối: 6000 khách hàng chưa chấm điểm. Các tập con train/calibration/dev_eval=1200/800/240, B=8 E=16, một lượt hoán vị SHAP, tối đa bốn luồng CPU.

Audit: 30000 hàng, 23 biến dự báo, 6636 ca vỡ nợ (22.12%), không thiếu dữ liệu/trùng ID/trùng toàn hàng; 56 hàng thừa trùng biến dự báo, 35 hàng thừa trùng biến dự báo+nhãn, 21 hồ sơ có nhãn mâu thuẫn. Giữ mọi giá trị gốc.

K01–K13 vẫn là đề xuất. Chủ sở hữu cần xem xét trước giai đoạn 6: độ nhạy theo nhóm hồ sơ, giả định mã PAY là số, điểm logit hiệu chuẩn, cách chia ngoài cố định/biến thiên có điều kiện, ngân sách/hội tụ SHAP và đại lượng cần ước lượng bằng CI.
Pilot không thể xác lập mô hình thắng, hội tụ thứ hạng SHAP hoặc câu trả lời khoa học cho RQ. Chưa chạy CV/dò tham số chính, thực nghiệm >=5-seed, đánh giá test cuối, ước lượng bất định và tổng quan tài liệu đầy đủ.

Sản phẩm lưu khách hàng cục bộ: `results/runs/pilot-20261213-03/`. Báo cáo rà soát cục bộ đầy đủ nằm ngoài kho mã. Tại thời điểm báo cáo gốc, rà soát độc lập/merge còn chờ.
