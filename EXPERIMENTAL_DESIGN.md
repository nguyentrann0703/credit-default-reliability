# Thiết kế thực nghiệm — phiên bản 0.2

**Ngày 13/12/2026, chủ sở hữu đã duyệt phương pháp K01–K13.** Phạm vi nghiên cứu bám [đề cương đã duyệt](PROPOSAL.md). Chủ sở hữu đã chốt B = 128 khách nền sau phép kiểm trên dev_eval. Cỡ E và số lượt hoán vị cuối cùng đang chờ xác nhận dựa trên báo cáo kiểm. Việc khóa preregistration và cho phép chạy thí nghiệm chính là các bước riêng.

## Phạm vi và câu hỏi nghiên cứu

Ba RQ dưới đây được diễn giải sang tiếng Việt; nguyên văn tiếng Anh nằm trong [PROPOSAL](PROPOSAL.md).

1. **RQ1:** Logistic Regression, cây quyết định nông (Shallow Decision Tree) và XGBoost khác nhau như thế nào về khả năng phân biệt khách hàng vỡ nợ với khách hàng không vỡ nợ?
2. **RQ2:** Mô hình có khả năng phân biệt tốt hơn có đồng thời đưa ra xác suất được hiệu chuẩn tốt hơn không? Các phương pháp hiệu chuẩn sau huấn luyện ảnh hưởng như thế nào đến độ tin cậy của xác suất?
3. **RQ3:** Giải thích đặc trưng toàn cục bằng SHAP ổn định đến mức nào khi thay đổi mẫu huấn luyện qua nhiều lần, và độ ổn định đó khác nhau như thế nào giữa các mô hình được đánh giá?

Chỉ dùng một bộ dữ liệu: **UCI Default of Credit Card Clients**. Ba mô hình là Logistic
Regression, Shallow Decision Tree và XGBoost. Các thành phần đánh giá cần có:

- **Khả năng phân biệt:** ROC-AUC và Average Precision (AP).
- **Chất lượng xác suất:** Brier cho bài toán nhị phân, ECE và biểu đồ độ tin cậy (reliability diagram); so sánh xác suất gốc với hai phương pháp Platt và isotonic.
- **Giải thích SHAP:** mức quan trọng bằng trung bình trị tuyệt đối của SHAP và Top-10 đặc trưng.
- **Độ ổn định giải thích:** tương quan thứ hạng Spearman và độ tương đồng Jaccard của Top-5/Top-10.

Đánh giá dự báo chính cần ít nhất **5 seeds**; đánh giá độ ổn định cần ít nhất **5**, ưu tiên
**10 seeds**. Khi so sánh mô hình, phải ghép cặp trên cùng khách hàng, vai trò dữ liệu, mẫu
huấn luyện được lấy lại, tập nền SHAP (background) và tập tham chiếu SHAP (reference).

## Dữ liệu và thiết kế so sánh

### K01 — Bốn vai trò dữ liệu

Chia cố định 30.000 khách theo hàng, phân tầng theo nhãn. Cả ba mô hình dùng cùng ID trong từng tập.

| Tập | Số khách | Vai trò |
|---|---:|---|
| Train | 18.000 (60%) | Dành riêng khách làm nền SHAP, chọn cấu hình bằng CV và lấy mẫu huấn luyện |
| Calibration | 3.000 (10%) | Học hàm Platt và isotonic cho từng mô hình đã huấn luyện |
| Dev_eval | 3.000 (10%) | Kiểm tra trong phát triển và chọn tập khách cần giải thích SHAP |
| Test cuối | 6.000 (20%) | Đánh giá trên cùng khách sau khi khóa quy trình và được phép chạy chính |

Tập test được giữ kín trong quá trình chọn cấu hình, hiệu chuẩn và kiểm độ nhạy SHAP.

### K02 — Seed và nguồn biến thiên

Dùng seed 271828 để chia dữ liệu, hai lần chia bên trong dùng lần lượt 271829 và 271830. Dùng 10 seed lấy mẫu train từ 2101 đến 2110. Seed mô hình là 31415, seed CV là 57721 và seed SHAP là 161803. Bốn tập ở K01 giữ nguyên qua các seed. K11 quy định phần thay đổi giữa các lần huấn luyện.

### K03 — Tiền xử lý, mã PAY và trọng số lớp

Giữ tệp gốc để đối chiếu và dùng ID để ghép kết quả theo khách. Ma trận đầu vào gồm 23 biến dự báo, loại ID và nhãn đích. Giữ các hồ sơ có ID khác nhau dù trùng đặc trưng, các mã chưa rõ nghĩa, hóa đơn âm và giá trị cực trị theo [báo cáo audit](docs/data_audit_report.md). Dữ liệu gốc có 0 ô thiếu. Phân tích chính giữ các giá trị quan sát được, không cắt ngọn hay dùng SMOTE.

Học phép chuẩn hóa biến số và danh mục one-hot chỉ từ phần train của mỗi fold hoặc mẫu bootstrap đang fit. One-hot các cột `SEX`, `EDUCATION`, `MARRIAGE`. Danh mục chưa gặp lúc fit được biểu diễn bằng toàn số 0 trong nhóm cột tương ứng và được ghi nhận khi đánh giá.

Với cả sáu cột **trạng thái trả nợ** (`PAY_0`, `PAY_2` đến `PAY_6`), thử ba cách biểu diễn. Các cột số tiền `PAY_AMT1` đến `PAY_AMT6` vẫn là biến số.

1. **Dạng số gốc** giữ mã nguyên và chuẩn hóa như biến số.
2. **One-hot** học các mức quan sát được riêng cho từng tháng.
3. **Kết hợp** biểu diễn mỗi tháng bằng phần dương `max(PAY, 0)` và ba cờ riêng cho các mã −2, −1, 0. Giữ mã gốc để đối chiếu, không gán ý nghĩa suy đoán cho −2 hoặc 0.

Ghép mỗi cách mã hóa với hai cách huấn luyện: trọng số đều hoặc trọng số lớp nghịch tần suất tính trên phần dữ liệu đang fit. Tập calibration và các tập đánh giá dùng trọng số đều và tỷ lệ lớp tự nhiên. K04 chọn một tổ hợp cho từng họ mô hình.

### K04 — Dò cấu hình một lần bằng CV

Trên train đã dành riêng tập nền, tạo **5 fold phân tầng dùng chung**. Mỗi tổ hợp học trên bốn fold và chấm trên fold còn lại, luân phiên đủ năm lượt. Kết hợp mọi cấu hình trong bảng với ba cách mã hóa PAY và hai chế độ trọng số.

| Họ mô hình | Lưới siêu tham số | Cấu hình mô hình | Lần fit CV |
|---|---|---:|---:|
| Logistic Regression | C ∈ {0.01, 0.1, 1, 10, 100} | 5 | 150 |
| Cây quyết định nông | Độ sâu {2, 3, 4} × số khách tối thiểu ở lá {20, 50} | 6 | 180 |
| XGBoost | Độ sâu {2, 3} × tốc độ học {0.05, 0.10} × số cây {100, 200} | 8 | 240 |
| **Tổng** | **19 × 3 cách PAY × 2 chế độ trọng số × 5 fold** | **19** | **570** |

Chọn riêng trong từng họ. Lấy tất cả tổ hợp có ROC-AUC trung bình cách mức cao nhất tối đa 0,0001. Trong nhóm này, chọn AP trung bình cao nhất. Nếu hòa, ưu tiên C nhỏ hơn với LR; cây nông hơn rồi số khách tối thiểu ở lá lớn hơn với cây đơn; ít cây hơn, độ sâu nhỏ hơn rồi tốc độ học nhỏ hơn với XGBoost. Nếu vẫn hòa, dùng thứ tự liệt kê cố định của lưới, cách mã hóa và trọng số. Lưu điểm từng fold và cấu hình được chọn. Sau CV có ba lần fit lại cấu hình đã chọn và 30 lần fit trong lô 10 seed. Riêng CV chỉ thực hiện một lần cho toàn bộ nghiên cứu.

### K05 — Số vòng XGBoost

Tắt early stopping. Mỗi lần fit học đủ 100 hoặc 200 cây theo cấu hình. Giữ số cây đã chọn qua 10 seed.

## Đánh giá xác suất và giải thích SHAP

### K06 — Hiệu chuẩn sau huấn luyện

Với từng mô hình ở từng seed, giữ cố định mô hình gốc. Dùng dự đoán và nhãn thật của cùng 3.000 khách calibration, với trọng số đều, để học độc lập hai hàm:

- **Platt** dùng hồi quy logistic có hệ số chặn và hệ số góc trên `logit(clip(p_default, 1e-6, 1−1e-6))`, với C = 1e6.
- **Isotonic** nhận trực tiếp xác suất gốc và dùng `out_of_bounds="clip"` ngoài miền đã học.

Lưu và đánh giá cả ba phiên bản (gốc, Platt, isotonic) trên cùng ID đánh giá. Báo cáo ROC-AUC và AP của lớp vỡ nợ cho RQ1, cùng Brier và ECE để đối chiếu khả năng phân biệt với chất lượng xác suất ở RQ2. Ghi đủ bốn chỉ số cho từng phiên bản vì biến đổi có thể tạo đồng hạng hoặc thay đổi thứ tự. Các phép chấm này dùng xác suất trực tiếp.

### K07 — Brier, ECE và biểu đồ độ tin cậy

Brier nhị phân là trung bình `(p_default − y)²`, không nhân hệ số 2. ECE dùng 10 khoảng rộng 0,1 trên [0, 1]. Mỗi khoảng chứa biên trái, riêng khoảng cuối chứa cả 1. Trong từng khoảng, lấy độ lệch tuyệt đối giữa xác suất trung bình và tỷ lệ vỡ nợ quan sát. ECE là trung bình các độ lệch này, có trọng số theo số khách. Khoảng rỗng có số khách bằng 0, trung bình là NA và đóng góp bằng 0. Vẽ biểu đồ độ tin cậy với số khách mỗi khoảng cho mọi mô hình, phiên bản và seed.

### K08 — Đại lượng được SHAP giải thích

RQ3 giải thích pipeline gốc đã fit, gồm cả tiền xử lý. Dùng xác suất vỡ nợ lớp 1 trước hiệu chuẩn và hàm liên kết đồng nhất cho cả ba họ mô hình. Giá trị nền cộng các đóng góp SHAP cho ra xác suất gốc của khách. Cách chọn này tách biến thiên của mô hình gốc khỏi tác động của Platt và isotonic ở RQ2.

### K09 — Phép hoán vị và độ nhạy của thứ hạng

Dùng `PermutationExplainer` với `Independent` masker trên 23 cột gốc. Che một cột bằng giá trị từ khách nền trước khi chạy toàn bộ pipeline. Kiểm sai số cộng tính tối đa 1e-5. Phép che có thể tạo ra tổ hợp ít gặp giữa các biến tương quan, đặc biệt với hóa đơn và lịch sử trả nợ.

Trước khi cố định ngân sách, so **5 và 10 lượt hoán vị xuôi/ngược** trên cùng mô hình đã fit, cùng B, E và seed bộ giải thích. Đối chiếu thứ hạng và Top-5/Top-10 theo K12. Phép kiểm cộng tính đạt vẫn có thể đi kèm thay đổi thứ hạng. Ghi kết quả kiểm và số lượt cuối cùng trước khi khóa quy trình.

### K10 — Chọn khách nền B và khách được giải thích E

Lấy B phân tầng từ train và E từ dev_eval. Nhãn chỉ hỗ trợ chọn mẫu phân tầng. Dùng các mẫu lồng nhau để kiểm riêng ảnh hưởng của mỗi cỡ mẫu trên tập phát triển:

| So sánh | Giữ cố định | Thay đổi |
|---|---|---|
| Quy mô nhóm được giải thích | B = 32 | E từ 128 lên 512, giữ 128 khách ban đầu |
| Quy mô nhóm nền | E = 512 | B từ 32 lên 128, giữ 32 khách nền ban đầu |

Trong phép so sánh, giữ nguyên mô hình, số lượt hoán vị và seed. Để toàn bộ khách nền ứng viên nằm ngoài dữ liệu học, dành riêng danh sách B lớn nhất trước khi tạo fold hoặc fit mô hình dùng cho phép kiểm. Ghi rõ ID dành riêng và tập train thực dùng khi bàn giao. So thứ hạng và thành phần Top-5/Top-10. Ghi kết quả để chủ sở hữu xem xét nếu thứ hạng còn thay đổi nhiều. **Chủ sở hữu đã chốt B = 128.** Tập train còn 17.872 khách sau khi dành riêng B. Cỡ E = 512 và 10 lượt hoán vị là đề xuất sau kiểm tra, đang chờ xác nhận cuối. Xem [báo cáo kiểm độ nhạy](results/evidence/shap-dev-s2101/report.md). Sau khi chọn, lưu ID theo thứ tự và mã băm, dùng cùng B/E cho cả ba mô hình và 10 seed. Kaggle là môi trường có thể sử dụng khi thực hiện các phép kiểm phát triển.

### K11 — Tạo 10 mẫu huấn luyện

Sau khi dành riêng B, lấy mẫu khách train có hoàn lại trong từng lớp, giữ số lượt rút bằng số khách của mỗi lớp trong tập được lấy mẫu. Cả ba họ dùng cùng danh sách và số lần xuất hiện của từng ID ở cùng seed. Lưu chỉ số lượt rút để phân biệt các lượt trùng ID. Fit lại tiền xử lý và mô hình theo cấu hình đã chọn, rồi fit lại hai hàm hiệu chuẩn trên tập calibration cố định. Giữ B, E, seed mô hình và seed SHAP cố định qua các lần huấn luyện.

### K12 — Xếp hạng 23 biến và so độ ổn định

Cho từng mô hình và seed, lấy trung bình độ lớn đóng góp SHAP của từng biến trên cùng E rồi xếp giảm dần. Một cột gốc là một đơn vị giải thích, kể cả khi đã được one-hot bên trong pipeline. Lưu đóng góp có dấu, giá trị nền và sai số cộng tính cho từng khách ở local.

So từng cặp seed của cùng họ mô hình bằng Spearman trên cả 23 hạng và Jaccard trên Top-5/Top-10 (số biến chung chia số biến thuộc hợp hai tập). Spearman dùng hạng trung bình khi đồng hạng. Nếu hòa ở ranh giới Top-k, dùng tên cột gốc tăng dần và ghi số giá trị bằng nhau hoặc bằng 0. Khi mọi mức quan trọng bằng nhau, ghi Spearman là NA kèm lý do và đánh dấu Top-k thiếu thông tin phân biệt.

### K13 — Dao động giữa các seed và độ bất định

1. **Biến thiên theo mẫu train.** Báo cáo điểm từng seed và trung bình, độ lệch chuẩn qua 10 lần huấn luyện, có điều kiện theo phân hoạch, cấu hình, calibration và B/E đã chọn. Mười mẫu train chồng lặp, nên không dùng khoảng tin cậy t với giả định 10 lần chạy độc lập.
2. **RQ1 và RQ2.** Sau khi được phép chấm test cuối, giữ cố định các mô hình và dự đoán. Tạo 1.000 mẫu bootstrap khách test có hoàn lại, phân tầng theo nhãn và giữ số lượt từng lớp. Trong mỗi mẫu, mọi mô hình, seed và phiên bản xác suất dùng cùng lượt rút ID. Tính ROC-AUC, AP, Brier và ECE riêng từng seed rồi lấy trung bình qua seed. Tính chênh lệch ghép cặp trong cùng mẫu. Dùng các phân vị 2,5% và 97,5% cho khoảng tin cậy 95% của điểm và chênh lệch. Quy trình này đo bất định theo mẫu khách test với các mô hình đã fit.
3. **RQ3.** Báo cáo độ ổn định trung bình trên 45 cặp của 10 seed trong từng họ. Jackknife lần lượt bỏ từng seed, mỗi lần tính lại trung bình trên 36 cặp còn lại. Ước lượng độ bất định này mang tính thăm dò và phụ thuộc vào B/E cố định. Các cặp dùng chung seed nên không thể coi 45 cặp là 45 quan sát độc lập.

## Bằng chứng hiện có và việc còn mở

- **Pilot kiểm tra pipeline** dùng hai seed 1101/1102, các tập train/calibration/dev_eval cỡ 1.200/800/240, B/E = 8/16 và một lượt hoán vị. Sáu lần huấn luyện dùng cấu hình cố định: LR C = 1, cây sâu 3 với ít nhất 20 khách mỗi lá, XGBoost sâu 2 với tốc độ học 0,1 và 30 cây. Ba phiên bản xác suất đã chạy trên dữ liệu phát triển.
- **Benchmark một seed trên CPU** dùng B/E = 32/128 và năm lượt hoán vị. Bài đo này cung cấp thời gian chạy cho một cấu hình; chọn ngân sách SHAP và B/E vẫn cần kết quả kiểm độ nhạy ở K09–K10. Xem [nhật ký và bằng chứng](PROGRESS.md).
- **Hồ sơ trùng đặc trưng.** Phân tích chính dùng phân hoạch K01 và giữ các ID khác nhau. Phương án kiểm bổ sung bằng cách chia theo nhóm hồ sơ giống nhau vẫn chờ quyết định riêng trước khi khóa quy trình.
- **Trước khi chạy chính**, ghi số lượt SHAP, danh sách B/E và bằng chứng đã dùng để chọn; ghi quyết định về kiểm hồ sơ trùng và đối chiếu cấu hình triển khai với bản thiết kế này. Các tệp pilot và các giới hạn của CLI pilot mô tả lần chạy thử. Việc khóa preregistration, chạy chính, đánh giá test cuối và tổng quan 15–25 bài cho Task 2 còn ở phía trước.

## Lịch sử quyết định

| Phiên bản | Ngày | Nội dung |
|---|---|---|
| 0.1 | 13/12/2026 | Đề xuất ban đầu dựa trên audit và pilot giai đoạn 1–5 |
| 0.2 | 13/12/2026 | Chủ sở hữu duyệt từng mục K01–K13 trong Item 108 của Orca. Cập nhật quyết định, lưới CV, phép kiểm SHAP và cách báo cáo độ bất định. |

Mọi điều chỉnh tiếp theo cần ghi ngày, người quyết định, lý do, cấu hình bị ảnh hưởng và đầu ra cần chạy lại trước khi xem điểm test. Nguồn phương pháp S1–S7 nằm trong [ghi chú nguồn](docs/protocol_sources.md). Xem thêm [hướng dẫn pipeline](docs/pipeline_guide.md) và [hướng dẫn bàn giao](docs/handoff.md).
