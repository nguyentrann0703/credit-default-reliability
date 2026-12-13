# Benchmark CPU một seed — chỉ đo thời gian

Ngày 13/12/2026, theo yêu cầu thử một seed trên CPU, chạy riêng một benchmark vượt
kích thước pilot cũ bằng harness ngoài kho mã. Thiết kế nghiên cứu vẫn đề xuất;
không CV, không khóa quy trình, không chạy lô chính hoặc đánh giá tập kiểm tra cuối.
Đầu ra phục vụ coordinator rà soát chi phí; chưa hoàn tất Tasks 6–9.

**Đồng hồ ngoài đo 60,177 giây**, trong đó import đầu tiên 54,464 giây.
Tổng phần việc của ba mô hình 4,868 giây; nạp/chia dữ liệu/bootstrap 0,509 giây;
ghi artifacts và băm cuối 0,044 giây. Tổng ngoài còn gồm khởi động/thoát Python,
metadata và serialization. Cài gói từ cache ghi nhận real 0,53 s trong setup.log.
Chưa có log timer thô cho bước tạo venv nên không xác nhận tổng thời gian setup;
setup được đo tách khỏi benchmark.
Không bao gồm thời gian viết harness/kiểm chứng/tài liệu.

| Mô hình | Khớp + tiền xử lý (s) | Hiệu chuẩn (s) | Dự báo + chỉ số (s) | SHAP (s) | Tổng (s) |
|---|---:|---:|---:|---:|---:|
| LR | 0,039714 | 0,003623 | 0,009406 | 2,791962 | 2,845922 |
| Cây nông | 0,056621 | 0,002631 | 0,008656 | 0,779431 | 0,848435 |
| XGBoost | 0,082283 | 0,003556 | 0,010849 | 1,076272 | 1,174088 |

Apple M3 Pro, 11 CPU logic, RAM 18 GiB; macOS 26.3 arm64, Python 3.11.15,
scikit-learn 1.7.2, XGBoost 3.1.2, SHAP 0.49.1. RSS đỉnh tiến trình
410.337.280 bytes (391,33 MiB), dùng đơn vị bytes của macOS ru_maxrss.
Threadpoolctl và biến môi trường giới hạn 4, XGB n_jobs=4/device=cpu/hist;
ba mô hình tuần tự. Các pool ghi nhận trước fit/sau SHAP đều ≤4;
không đo liên tục mức chiếm CPU của bộ lập lịch hệ điều hành.

Đúng một bootstrap seed **2101** dùng chung ba mô hình; split/model/explainer
seeds **271828/31415/161803**. Vai trò train/calibration/dev_eval/test:
18.000/3.000/3.000/6.000. B=32 lấy từ train bằng split_seed+5 rồi loại khỏi pool;
bootstrap đủ **17.968** lượt, giữ số mẫu từng lớp; calibration/dev_eval dùng đủ.
E=128 lấy từ dev_eval bằng split_seed+6. B/E và thứ tự ID dùng chung.

Cấu hình **chưa dò siêu tham số**, lấy từ grid đề xuất: LR C=1; cây depth=4,
leaf≥20; XGB depth=2, learning_rate=0.05, **200 cây thực khớp**, tắt early stopping.
Các tham số khác theo make_models. Harness chỉ đặt tham số estimator trước fit;
không sửa pipeline hoặc vô hiệu hóa chặn pilot/main.

PermutationExplainer/Independent masker/identity link trên xác suất thô lớp 1,
23 cột gốc, B=32/E=128, năm lượt xuôi/ngược (max_evals=235).
Giữ thời gian JIT đầu tiên nếu có trong SHAP LR, không lặp làm nóng.
Không tách thời gian JIT riêng hoặc xóa cache máy/đĩa.

Kiểm đọc artifacts **21/21 đạt**: đúng một seed/ba fit gốc; 27.000 dự báo,
9 hàng chỉ số, 8.832 giá trị SHAP; thứ tự ID/đặc trưng/lớp chính xác; không có ID
final test trong dữ liệu được dùng hoặc outputs dự báo/SHAP; B tách bootstrap;
chỉ số/SHAP hữu hạn, strict JSON/hashes hợp lệ. Kiểm cộng tính từ CSV có sai số
tối đa 9,86×10⁻¹⁶; 0 cảnh báo trong các giai đoạn mô hình. Không tính CI/độ ổn định,
không chọn mô hình theo điểm dev; cộng tính không chứng minh hội tụ thứ hạng SHAP.

Ngoại suy thô 10 seeds cùng cấu hình/ngân sách: **48,68 giây phần mô hình**,
khoảng **1,7 phút** nếu dùng một tiến trình và trả import một lần; khoảng
**10,03 phút** nếu mở 10 tiến trình, mỗi tiến trình chịu overhead như lần này.
Đây chưa phải số đo 10 seeds; **loại trừ 33 fit CV, 3 refit, CI, kiểm hội tụ/độ nhạy
và thay đổi cấu hình được chọn**. CPU cục bộ khả thi trong phạm vi vừa đo;
không hứa thời gian toàn nghiên cứu hoặc suy ra cần GPU/cloud.

Source commit `e1a9bcffb6d1ece90e4717e73ec2e9b566af9fdb`, cây Git
`852613ce191a9eb79950224f29be990859c9897e`, sạch lúc chạy. SHA256 source Python
`30a94f6098e44f9c874333e1e89377b203c93e5302400aefe0b0ea5428a42f88`;
harness `883778e257ec0d8966451b39c133598d4a572f9a7a5b19a9aa7c58d1e6e006ef`.
XLS UCI tái sử dụng bytes cục bộ, SHA256
`30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933`.
Raw/PDF/HTML/pipeline giữ nguyên hash; dữ liệu và artifacts theo hàng được ignore.

Hồ sơ cục bộ đầy đủ: `/Users/nguyentran0703/Downloads/reports/DSAI-cpu-benchmark-2026-12-13/`:
report.md, timings.csv, config.json, verification.json, benchmark.py, launch.py,
verify.py, walltime.json, logs và checksums.json. ID/outputs theo hàng chỉ ở
`results/runs/benchmark-cpu-20261213-s2101/`, được ignore.
Lệnh thực chạy: `.venv/bin/python <thư-mục-hồ-sơ>/launch.py`, rồi
`.venv/bin/python <thư-mục-hồ-sơ>/verify.py` (chỉ đọc để kiểm, không fit thêm).
Launcher timeout 1800 giây, gọi đúng một child; thời gian ngoài gồm load/prep/serialization.

Tiếp theo: người khác rà soát bằng chứng và PR; chủ sở hữu xem K01–K13 trước giai đoạn 6.
