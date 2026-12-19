# DSAI — Nhật ký tiến độ

**Cập nhật đến:** 16/12/2026. Đây là nhật ký thực tế; kế hoạch chi tiết và tiêu chí nghiệm thu nằm trong [PLAN.md](./PLAN.md), nội dung nghiên cứu nằm trong [PROPOSAL.md](./PROPOSAL.md).

Thông tin từ trao đổi được phân biệt với bằng chứng tệp tại thời điểm kiểm kê. Không suy ra việc đã làm ngoài thư mục chỉ vì có ghi trong kế hoạch.

| Hạng mục | Trạng thái có thể xác nhận | Bằng chứng/phạm vi |
|---|---|---|
| Đọc/rà soát đề cương | Đã thực hiện theo trao đổi trước; lần chuẩn bị này đối chiếu bản trích xuất đủ 12 trang | Dàn ý, RQ, chỉ số, seeds, Table/Figure được dùng làm nguồn tài liệu |
| PLAN hiện hành | Đã có trước lần cập nhật này | PLAN lập ngày 12/12/2026, giữ 12 đầu việc và K01–K13 |
| Trang khái niệm | Đã có | DSAI-concepts.html dùng số liệu giả lập; không phải kết quả |
| Học quy trình làm việc FaceTrace | Đã xem theo thông tin trao đổi | Chỉ học cách tổ chức; không đồng nghĩa đã áp dụng pipeline hoặc giấy phép vào DSAI |
| Bộ tài liệu GitHub | Đã chuẩn bị trong lần cập nhật 13/12/2026 | PROPOSAL, PLAN, PROGRESS, README và .gitignore |
| Tổng quan nghiên cứu liên quan | Mới có danh mục nguồn tham khảo ban đầu từ đề cương | Chưa có bằng chứng tổng hợp/đọc đủ 15–25 bài và Table 2 hoàn chỉnh |
| Dữ liệu và kiểm tra dữ liệu | Đã audit bytes gốc UCI ở worktree chuẩn bị | Bản kê/checksum, từ điển dữ liệu 25 cột, audit tổng hợp và đầu vào Table 3/4; dữ liệu gốc được ignore |
| Quy trình thực nghiệm | Phương pháp v0.6 đã khóa nội bộ. Item116 đã nghiệm thu, Item123 đã diễn tập dev và merge PR #14 sau rà soát Neon medium | [Bản khóa](docs/PROTOCOL_LOCK.md), [thiết kế](EXPERIMENTAL_DESIGN.md), [hướng dẫn bàn giao](docs/main_run_guide.md). Main và test thật chưa được ủy quyền |
| Huấn luyện, hiệu chuẩn, SHAP, độ ổn định | CV570/dev v0.4 lịch sử, dev v0.6 Item121 và diễn tập Item123 | 96 kiểm thử đạt sau bản sửa PR #14, 20.093 kiểm độc lập trên hiện vật diễn tập đã lưu. Main 10 seeds và test cuối chưa chạy. [Bằng chứng Item123](results/evidence/main-toolkit-20261214/report.md) |
| Kho mã GitHub | Kho riêng tư. PR #12 đã merge pipeline dev v0.6. PR #14 đã merge bộ chạy theo stage | [PR #15](https://github.com/nguyentrann0703/credit-default-reliability/pull/15) ghi khóa nội bộ và phân vai, đang hoàn tất bàn giao |

## Ghi nhận 16/12/2026 — Bản nộp hội nghị LNCS 12 trang (issue #45)

Đã soạn `paper/lncs/` theo khuôn Springer LNCS, rút gọn từ bản dài theo dàn ý §1.1–§5.4 với Bảng 2–8 và Hình 1–5. Các phần chi tiết được chuyển xuống phụ lục A–F, không bị bỏ. Số liệu, bảng và hình dùng chung nguồn sinh có kiểm hash với bản dài; không có thao tác ML mới.

Build `sh paper/lncs/build.sh` cho PDF 25 trang: thân §1–§5 vừa đủ 12 trang. Mục Disclosure of Interests (2 dòng) và References bắt đầu ở trang 13. Log có 0 lỗi, 0 tham chiếu chưa định nghĩa, 0 overfull. Script đối chiếu dàn ý xác nhận đủ và đúng thứ tự mục, bảng, hình. Checklist 14 cảnh báo phương pháp đạt; bản ẩn danh build được. Đã chạy một vòng phản biện mô phỏng; các sửa câu chữ đã áp dụng, các đề xuất cần quyết định hoặc thí nghiệm mới để lại cho chủ sở hữu.

**Giới hạn:** chưa xác nhận thể lệ hội nghị (ẩn danh, phụ lục, mục Disclosure có tính vào 12 trang hay không). Hình 4 là bản tái tạo cục bộ. Hình 2/3 chưa vẽ lại được ở cỡ gọn vì thiếu aggregate của run gốc.

**Tiếp theo:** chủ sở hữu gửi thầy bản 12 trang kèm phụ lục để xin góp ý; quyết định các điểm (b)/(c) của vòng phản biện mô phỏng.

## Ghi nhận 16/12/2026 — Bản thảo paper LaTeX tiếng Anh (issue #42)

Đã soạn bản thảo tiếng Anh đầy đủ trong [paper/](paper/README.md), theo dàn ý §1–§5 của đề cương, trên lớp Springer SVMult (lựa chọn làm việc, chưa vendor vào Git). Bảng 2–8, Hình 1–5, Appendix Table 1 và phụ lục balanced đều có. Mọi số kết quả lấy qua macro sinh từ CSV bằng chứng đã kiểm SHA-256. Hình 2/3/5 và hình importance được vẽ lại bằng tiếng Anh từ aggregate đã lưu, chỉ là trình bày lại. Không có thao tác ML mới.

Build `sh paper/build.sh` (pdflatex + bibtex, không shell escape) cho PDF 40 trang: 0 lỗi, 0 tham chiếu hoặc trích dẫn chưa định nghĩa, 0 overfull box. Các trang bảng/hình đã được xem trực quan.

**Giới hạn:** Hình 4 (beeswarm SHAP) vẫn là placeholder vì chưa có quyền dùng. Tác giả, đơn vị, ORCID và các phần tuyên bố còn ở dạng TODO. Tổng quan chỉ dựa trên 22 công trình theo phạm vi đã đọc. Thư mục run riêng chứa curve grids/reliability không còn trên máy tại thời điểm hoàn tất, nên muốn tái tạo Hình 2/3 cần khôi phục bản sao của thư mục đó.

**Tiếp theo:** chủ sở hữu bổ sung tác giả và tuyên bố, quyết định về Hình 4 và template, rồi rà soát nội dung.

## Ghi nhận 16/12/2026 — Thực nghiệm chính v0.6 đã chấm và xuất bằng chứng

Run `main-v06-20261216-r01` dùng source sạch
`8abc721fc4c15d05a7404cc8400a723fe89ca3f2` và bản khóa v0.6 cùng amendment
triển khai đã review trước main. Đã chạy 60 base fits (30 uniform, 30 balanced),
120 calibrators, 30 SHAP raw uniform và chấm test 6.000 khách sau checkpoint
A/B, với bản ghi riêng ràng buộc đúng model manifest. Không có CV mới. Tập
test được dự báo 180 lượt wrapper, xuất 1.080.000 dòng riêng tư và 1.000
lượt bootstrap khách ghép cặp ở 18 panels.

Saved-only verifier đạt 5.187 phép kiểm, gồm toàn bộ khóa ID/panel, metric
theo seed và reliability bins. Verifier tái tạo hash của đủ 1.000 draws,
tính lại metric độc lập ở sáu draws, kiểm đại số toàn bộ 153 paired
contrasts và 171 bộ CI. [Bằng chứng tổng hợp](results/evidence/main-v06-20261216/README.md)
giữ các bảng, hình phù hợp và provenance. Figure 3 có bản trình bày lại từ
saved reliability và giữ nguyên sản phẩm frozen. Figure 4 và đầu ra mức
khách lưu nội bộ.

**Tiếp theo:** review độc lập kết quả và review kỹ thuật của chủ sở hữu.
Mốc này chưa hoàn tất các issue nghiên cứu liên quan và chưa soạn bài nộp.

## Ghi nhận 16/12/2026 — Chuẩn bị chạy chính v0.6

Preflight đối chiếu từ XLS gốc, CV570 và selection đã lưu. Trong
[issue #31](https://github.com/nguyentrann0703/credit-default-reliability/issues/31),
kiểm thử synthetic tái hiện lỗi gán khoảng ECE ngay dưới biên 0,9 và xếp hạng
đồng điểm Table 7. Bản sửa dùng biên K07 tường minh cho batch và bootstrap
v0.6, và thứ tự tên biến gốc cho các điểm hòa ở Table 7 theo K13. Bộ kiểm
local `.venv/bin/python -m pytest -q` đạt 100 bài. Hai thay đổi là sửa triển
khai trước khi chấm test. Thiết kế, bản khóa và số liệu CV570 lịch sử giữ nguyên.

**Tiếp theo:** review độc lập bản sửa và amendment triển khai, sau đó áp dụng
các cổng ủy quyền hiện hành cho lô chính và test 6.000 khách. Mốc này chỉ có
preflight và kiểm thử, chưa đo các kết quả main.

## Ghi nhận 14/12/2026 — Khóa nội bộ phương pháp v0.6

Chủ sở hữu xác nhận trực tiếp trong chat và phân công Phúc Lâm (A) huấn luyện,
hiệu chuẩn và bàn giao nguyên gói models. Đăng Khôi (B) dùng đúng gói A để
chạy SHAP raw uniform và tính độ ổn định. Chủ sở hữu giữ quyết định chấm test
và tổng hợp. Item116 đã nghiệm thu. Neon medium đã rà soát và kiểm lại ba Minor
của Item123. PR #14 đã squash merge thành `1dd6098901bf61c97adf9f81920f89e1411c7817`.

[Bản khóa nội bộ](docs/PROTOCOL_LOCK.md) lập lúc `2026-12-14T16:30:46+07:00`
sau audit/CV/dev và trước main/test. Plan-only tại commit sạch
`808d1649242c0a38b2ba739b2203020a86b0ef29` đối chiếu XLS, saved CV570,
selection, phiên bản môi trường, thiết kế, cấu hình và hash ID theo thứ tự.
Draft và bằng chứng tại mốc diễn tập giữ trạng thái lịch sử. Lượt này có
0 fit/refit, 0 hiệu chuẩn, 0 dự báo, 0 SHAP, 0 CV/diagnostic và không chấm test.
Hồ sơ khóa có `actions: []`; main 2101–2110 và test 6.000 khách chưa được ủy quyền.

**Tiếp theo:** PR bản khóa chờ rà soát độc lập, merge và đối chiếu bindings tại
merge commit trước khi hoàn tất bàn giao. Related Work 15–25 bài và Table 2
vẫn mở.

## Ghi nhận 14/12/2026 — Chuẩn bị bộ chạy chính và bàn giao Item123

Chủ sở hữu đã nghiệm thu dev Item116 sau PR #12. Item123 sửa bốn điểm Minor từ Neon medium review PR #12 và tách CLI thành `plan`, `train`, `explain`, `evaluate`, `report`. Gói A lưu model/calibrators và ordered draws, gói B kiểm manifest từ A trước khi giải thích uniform. Đánh giá test tương lai cần ủy quyền riêng ràng buộc đúng manifest A.

Đã diễn tập toàn luồng trên dev 1101/1102 từ source sạch `14655d8b9c7a9cee516f09b2d58f3d958b3b9de7`, run `item123-rehearsal-20261214`. Đo 12 base fits, 24 calibrators, 6 SHAP uniform với B128/E512/10 permutations, 0 CV mới, 0 dự đoán trên test. Verifier đối chiếu 20.093 điều kiện, gồm reload dev/B/E, chỉ số, SHAP, stability, 1.000 lượt bootstrap chung 18 panels và hình/bảng. Replay bốn stage giữ manifest nguyên byte, bản sao gói có file lạ hoặc joblib đổi bytes bị từ chối. Corrected Supplemental Figure 2 từ artifacts cũ có lineage riêng và giữ nguyên grid số.

Đăng Khôi và Phúc Lâm nhận chung [hướng dẫn](docs/main_run_guide.md), A/B chờ chủ sở hữu phân công. Coordinator nhận PR để Neon medium review. Protocol chính là nháp pending, main 2101–2110 và final test chưa chạy. Hạng mục Related Work 15–25 bài và Table 2 vẫn mở. [Bảng kiểm và giới hạn](results/evidence/main-toolkit-20261214/report.md).

**Sau review PR #14:** Neon medium đã hoàn tất review chính. Bản sửa ba Minor cập nhật trạng thái thiết kế, dùng mã `đợt-chạy/stage` cho các bản xuất batch mới và kiểm tra khóa, tập ID, nhãn theo từng panel dự báo dev/test. Figure 4 ghi rõ seed đại diện định trước cho bản chính. Bộ kiểm sau sửa đạt 96 bài, với các ca âm dùng dữ liệu giả lập. Bằng chứng diễn tập và draft pending tại commit đo giữ nguyên. Tạo draft mới tại commit merge trước khi khóa. Bản sửa đang chờ Neon medium rà soát lại, main/test thật vẫn chưa chạy.

## Ghi nhận lịch sử 14/12/2026 — Triển khai và kiểm dev v0.6 theo Item121

**Đã làm:** nhánh mới từ main863cc061; config `*-v06.json`, artifacts-v3 và selector riêng
kiểm raw/pool content/ordered IDs/folds/grid114/scores/570 checkpoint hashes và dependency bytes
trước derive sáu model/onehot/weight winners. Indices8/32/32 uniform và9/33/33 balanced;
giữ CV ID1065c0dc/source1da491c và toàn bộ evidence cũ,0 CV/diagnostic mới.

**Đo thật:** source sạch `39f84e751825e51551d4bb2f356974afde4da4c1`, run `dev-v06-20261214`,
dev1101/1102/pool17872/cal3000/dev3000, full B128/E512/10 permutations.12 base fits riêng,
24 calibrators riêng,6 SHAP primary uniform,0 SHAP balanced/debug refits/errors/retries/warnings.
Cùng ordered draw/draw_index/cal/dev IDs giữa weights; không reuse cross-weight.
18 panels ghép chung1000 customer draws, explicit balanced−uniform deltas. Table5/6 và Figure2/3
primary/supplemental tách riêng; Table7/8/Figure4/5/importance uniform only.

**Kiểm:**76 tests trước dev,77 sau regression verifier;23.071 assertions độc lập,
all1000 bootstrap draws/all18 panels/deltas, metrics/reliability/reload/SHAP/importance/stability/no-test.
Metric error≤2,22e−16, reload≤1,11e−16, SHAP residual≤6,93e−11. Verifier đầu tiên dừng vì
float32 arithmetic khi đọc XGB trực tiếp; adapter reload error0. Sửa riêng verifier ở
`b79713316621f272680f75fb215ec0b431d2d022`, có RED→GREEN float32→float64, không sửa model/artifact
hoặc fit lại.9 PNG thực đã xem;745 historical files local và70 tracked protected files không đổi byte.
Elapsed267,083s, peak process RSS420429824bytes; CPU pools/n_jobs≤4, không đo RAM riêng từng estimator.

**Đầu ra/giới hạn:** [evidence tổng hợp](results/evidence/pipeline-v06-20261214/report.md),
[lệnh và hợp đồng](docs/pipeline_guide.md); customer artifacts ở ignored results/runs, external report/handoff
tại `DSAI-pipeline-v06-20261214` trong Downloads/reports. Git chỉ aggregates/provenance;
hai dev seeds không đủ kết luận RQ hoặc thay main≥5/10seeds; stability một cặp/model, jackknife SE=NA;
bootstrap conditional dev, không test CI. Không đổi scientific design sau test; test chưa chấm.

**Tiếp theo/người nhận:** coordinator tổ chức Neon medium review PR mới trước quyết định squash merge;
implementer không approve/merge/pushmain. Item116/preregistration/main2101–2110/testfinal chưa mở;
không đánh dấu toàn Task nghiên cứu hoàn tất từ lần chạy dev này.

## Ghi nhận 14/12/2026 — Thiết kế v0.6 uniform chung primary, balanced bổ sung (trước Item121)

**Owner Item120 duyệt:** onehot sáu PAY giữ nguyên, uniform (w=1) cho cả LR/tree/XGB primary RQ1–RQ3; balanced bổ sung RQ1/RQ2. Quyết định sau CV/dev trước test, không là preregistered trước development hoặc giảng viên duyệt riêng. Params tune riêng từng subset model/onehot/weight bằng K04 từ saved570, cố định10seed; không chọn weight riêng mỗi model bằng AUC/AP. Cùng draw/calibration/dev-or-test IDs/model seed; fit/calibrator độc lập từng nhánh dù params trùng, không SHAP phụ/hybrid10seed. 30 primary base fits, tối đa30 supplemental riêng, mỗi basefit hai calibrators trên calibration3000 uniform/natural prevalence; không đổi splits/prior correction/threshold tuning/SMOTE.

**Đầu ra:** thiết kế v0.6 K03/K04/K06/K11, roles bảng/hình/budget/lịch sử và pointers đồng bộ; sáu cấu hình thiết kế dự kiến kèm full candidate IDs/params/provenance trong K04, đối chiếu saved scores không cần fit. Bảng PAY12conditions/6deltas và metadata/script giữ nguyên bytes. CV570 và dev cũ vẫn v0.4 lịch sử; onehotuniform95 và onehotbalanced95 đều đã có, không tính là fits mới. Không sửa src/tests/schema/runtime configs hoặc scientific evidence. PR10 đã merge tại6a962ba; hai Minor đã đọc: M1 assert/UTF-8 để bảo trì sau, M2 cập nhật pointers và nhãn historical Table4 bên ngoài CSV.

**Kiểm/giới hạn:** verifier tài liệu ngoài repo đạt: 12 Markdown render, 118 local links/anchors, 21 bảng chữ nhật, 109 tracked protected hashes nguyên bytes so main6a962ba; các mục K01/K02/K05/K07–K10/K12/K13 và dòng lịch sử0.1–0.5 không đổi. Tính độc lập mean570foldscores từ saved CSV lệch tối đa2.221e-16 so saved summaries; sáu IDs/params khớp K04 và bảng thiết kế. Đã đọc bản render trong Orca browser; `git diff --check` sạch. Báo cáo/lệnh tại `/Users/nguyentran0703/Downloads/reports/DSAI-weight-design-20261214/report.md`. Raw/PDF/customer artifacts không có ở workspace này, không đọc/ghi owner checkout. Không chạy ML tests vì không đổi ML; 0 fit/refit/predict/SHAP/CV/calibrator mới, không mở test. Code/config/driver vẫn v0.4, main CLI chưa có; cần PR selector/reuse selection và kiểm dev mới theo ủy quyền, review khác người viết. Item116/preregistration/main/test là bước riêng chưa mở; chưa hoàn tất toàn bộ Task nghiên cứu.

## Ghi nhận 14/12/2026 — Thiết kế v0.5 one-hot PAY chung và bảng phụ TRAIN-CV (lịch sử, trước Item120)

**Được owner quyết định (LinkedItem119):** one-hot cho sáu PAY ở cả LR/tree/XGB, thêm bảng phụ so hybrid. Sửa thiết kế sau khi đã xem CV/dev nhưng trước test, dựa RQ/control; không tự gán phê duyệt riêng của giảng viên. Giữ 23 original SHAP units/mask groups, B128/E512/10 permutations, splits/seeds/calibration/bootstrap. **Weight chính chờ quyết định riêng**; không chốt uniform chung hoặc lấy weight khác nhau giữa encoding khi lập bảng. K06 uniform comparison cũ đã duyệt nhưng scope/roles cần đối chiếu sau weight decision.

**Đầu ra routine trong phạm vi được giao:** cập nhật K03/K04/K06 và các mục liên quan trong thiết kế v0.5; đồng bộ README/PROPOSAL/PLAN/protocol/handoff/pipeline guide. [Phụ lục](docs/pay_encoding_cv.md) gồm script stdlib đọc saved evidence, [bảng Markdown](results/evidence/pay-encoding-cv-20261214/table.md), CSV12conditions, CSV6deltas, metadata và hashes. Từng model/encoding/weight chọn params riêng theo EXACT K04 (AUC tolerance0.0001, AP, complexity, stable index), giữ matched weights và mean/SD ddof=1 từ năm fold. Đây là exploratory TRAIN-CV có retuning; không t-test/CI độc lập folds, không main/test results, không calibration/SHAP10seed hybrid hoặc claim robustness RQ2/RQ3.

**Kiểm thực chạy:** `python3 docs/pay_encoding_cv.py --evidence results/evidence/pipeline-v04-20261214 --config configs/experiment.json --registry-commit 953094368f34dd084bc4f25ce49c4f3e007ddc16 --output /tmp/pay-cv-reproduce-20261214` đạt; `diff -ru` với evidence mới không có delta. Script kiểm114candidates/570folds, đúng grid/candidateID/fitID, năm folds/candidate, finite scores, means khớp saved≤1e-15, historical K04 winners đúng, đủ12conditions/6deltas và input hashes giữ nguyên. Kiểm độc lập bằng NumPy và AST của helper `tuning.select`/`simplicity` không đổi: 12 candidate IDs/params trùng, mean/SD max error1.1102230246251565e-16; 570 private checkpoint hashes đúng, năm train/validation signatures chung mọi condition và preprocess fit samples đúng fold-train. Script verifier/report nằm ngoài repo tại `/Users/nguyentran0703/Downloads/reports/DSAI-pay-common-design-20261214/`. Không chạy ML tests vì không sửa mã ML/runtime; không fit/refit/predict/SHAP/CV mới.

**Giới hạn và tiếp theo:** CV570/source `1da491c2226c5a5f52ec52ebf947bb7e792e4278`, dev/source `f2728514217a368ff903d6ab45ce99460aeaf47a` và các hiện vật v0.4 giữ nhãn lịch sử. Subset onehot×2weights có190foldfits đã có; uniform-only95 chỉ là phép đếm nếu được chọn sau, chưa áp dụng. Giữ nguyên runtime `configs/experiment.json` và code v0.4; cần weight decision, cập nhật selector/code và new dev check trước preregistration/main/test; cập nhật này không triển khai main CLI. Bảng/thiết kế đang chờ reviewer khác người viết và owner nghiệm thu; chưa đánh dấu toàn bộ Task nghiên cứu hoàn tất.

Kiểm bổ sung đạt: năm ca lỗi input (NaN JSON, duplicate key, thiếu fold, lặp fold, sai candidate ID) đều bị từ chối trước khi tạo output; AST chỉ có imports stdlib và không gọi fit/predict. Hai CSV rectangular đúng12/6rows; 100 liên kết local hợp lệ; `git diff --check` sạch. Đã render11tài liệu Markdown và đọc bảng/thiết kế trong Orca browser. 106 tracked files ngoài phạm vi sửa giữ nguyên bytes so9530943, gồm source/config/data manifest/HTML/bằng chứng cũ; 95 saved dev artifact hashes khớp và checksum XLS gốc khớp manifest. PDF gốc không mở/ghi/stage. Không có CI/lint chuẩn được tuyên bố đạt.

## Ghi nhận 14/12/2026 — Pipeline v0.4 và evidence nghiệm thu dev

**Bản sửa I1 sau review PR9:** đã sửa hình học PR từng seed trên recall giảm dần
(`post`), giữ mean curve trên grid tăng dần (`pre`). Regression test dùng dự báo rời rạc/
đồng hạng và vertices Line2D thật, thất bại ở exporter frozen5936 rồi đạt với bản sửa;
suite giả lập42 tests đạt. Tái xuất riêng Figure2 PNG/SVG từ saved predictions r2 với
zero real-data fits/predictions/SHAP mới. Audit bảo toàn92 tệp dev và574 tệp CV; chỉ
Figure2 PNG/SVG, manifest và correction sidecar mới thay đổi. Provenance measured CV1da491c/
devf272851 giữ nguyên, exporter sửa có commit/hash riêng; xem
[correction record](results/evidence/pipeline-v04-20261214/figure2-correction.json).
M1–M4 được ghi để xử lý sau; chưa tự coi là resolved. CLI hiện chỉ cv/dev, chưa có
stage main/test hoặc cơ chế dùng selection cũ khi đổi mode/seeds làm đổi config_id.
Cần PR riêng sau owner lock/authorization; các thuật toán lõi10seed reusable không là
xác nhận đã hoàn tất hoặc chạy main pipeline.

**Ủy quyền:** owner giao merge PR8, implementation, kiểm dev và chuẩn bị nghiệm thu.
Coordinator đã merge PR8/sync main sạch `dc456ec5327cdb26486571d8daa31bdaed850eb9`;
đợt này làm trên nhánh/worktree riêng, không tự merge. Task 4–9/10A trong PLAN chỉ tiến
triển implementation/kiểm phát triển; không đánh dấu toàn bộ nghiên cứu hoàn tất.

**Đầu ra:** typed ResearchConfig đọc spec v0.4; nested B/E và bootstrap draw_index;
PAY numeric/onehot/hybrid, unknown diagnostics đủ 9 cột khi onehot, balanced sample_weight
cả 3 estimators, fold-only fit. CV cùng 5 fold shuffle57721 đủ 570, selector K04 và uniform
từ ứng viên đã chấm; checkpoint atomic/fit ID/hash, failure/retry/convergence surfaced.
Driver lưu winner/model/callable calibrators trusted joblib/hash/reload; schema v2 thêm
branch/full signed phi/base/residual, zero/constant/boundary-tie và positive Top-k exact0.
K13 paired customer bootstrap, jackknife leave-one-seed; Table 5–8/Figure 2–5/importance
dùng thư viện plotting và nhãn phát triển, counts thực. CLI pilot/schema v1 giữ tương thích.

**Kiểm thực chạy:** `.venv/bin/python -m pytest -q`: **42 tests đạt**, giữ 13 tests pilot
cũ, tests logic/leakage/weights cả 3/PAY/selector/resume/corruption/calibration serialization,
2/10-seed arrays, NA/jackknife/CI/curve ties/export và driver assembly. Python 3.11.15,
macOS arm64, môi trường `.venv` riêng theo requirements.lock; thêm matplotlib 3.10.8 cùng
6 pins transitive mới đã cài và kiểm thực tế (không đổi old environment).

- CV `cv-v04-20261214`: pool17872, 114 candidates ×5=**570 fits/570 attempts**, 0 warnings,
  0 retry; tổng fit/predict/diagnostic 37,490s, source sạch `1da491c2226c5a5f52ec52ebf947bb7e792e4278`.
- Winners train-CV: LR C0.1/onehot/uniform; tree depth4/leaf50/hybrid/balanced;
  XGB depth3/learning_rate0.1/100trees/hybrid/balanced. Uniform LR reuse; tree leaf20/hybrid;
  XGB cùng model params/hybrid. Không gọi đây là thuật toán thắng RQ hoặc hiệu năng test.
- Dev `dev-v04-20261214-r2`: source sạch `f2728514217a368ff903d6ab45ce99460aeaf47a`,
  seeds1101/1102, mỗi draw17872, cal3000/dev3000, B128/E512/10perms. **6 selected +4 uniform
  base fits +3 full-pool debug refits**, 20 calibrators, 6 SHAP runs; 135,467s toàn driver.
  108.000 dự báo dev, 70.656 signed phi rows; class1 float64; reload max0 (atol1e-12/rtol0).
  Max SHAP residual6,932e-11, dưới1e-5; B/E hashes đúng K02. Test6000 chỉ membership/audit,
  `test_scored=false`, không predict/SHAP test hoặc main seeds2101–2110.
- Verifier độc lập từ saved artifacts: **21.486 assertions**, 0 fits/0 predictions mới,
  kiểm toàn bộ 1000 paired customer draws, rank/tie AUC/AP/Brier/ECE riêng rồi mean seed,
  paired differences và linear percentiles; max metric error2,221e-16. Không dùng lại hàm
  metrics production để tự khẳng định. Diagnostic entrypoint mới chỉ 0 fit split audit,
  khớp cả 10 historical folds; không chạy lại diagnostic30 đã review.
- Đã xem 7 PNG thật (Figure2/3/4 ba models/5/importance), giữ SVG/CSV grids/bins và nhãn
  dev rõ. Hai seeds chỉ 1 cặp/mô hình; jackknife SE=NA; 10seed/45pairs/36leave-pairs kiểm
  bằng arrays giả lập, không giả thành 10 lượt huấn luyện thật hoặc seed2101 beeswarm.
- Kiểm tài liệu bằng render Markdown, local links/anchors, CSV hình chữ nhật, strict JSON
  và `git diff --check`; đã xem README và báo cáo evidence trong Orca browser, 7 hình bằng
  image viewer. Bản kiểm đếm/lệnh lưu ở external `docs-check.json`/`check_docs.py`.
  HTML khớp bytes với base, raw checksum đúng; PDF owner chỉ đọc băm
  `75d57f1f828940e380a2de13e819041528d37d861c7c7dce75c2dd6aaaa1715a`, không sửa.

**Lỗi và hồi phục:** lượt `dev-v04-20261214` đầu dừng sau LR1101 vì metadata `seed` truyền
hai lần; giữ artifacts/log riêng (3debug refits +1base +2calibrators +1SHAP ngoài r2).
Đã viết test tái hiện driver nhỏ và sửa trước freeze source mới; CV không chạy lại.
Fit/scoring/split/config dependencies CV giữ nguyên từng byte; selection consumer chỉ
cho delta research/reporting/pilot pipeline không được tuning import, lưu exact old/new hashes.
Resume CV vẫn đòi source package frozen ban đầu, dev đòi source run đó; không sửa hiện vật
lịch sử để hợp thức hóa source mới. Toàn bộ customer artifacts/models ignored.
Kiểm cuối phát hiện K12 flags v2 lọt vào CSV pilot version1; test tái hiện đã thất bại
trước sửa, sau sửa giữ đúng 14 cột v1 cho một/hai seeds. Không thay giá trị model/SHAP
hoặc chạy lại CV/dev; verifier source kiểm bytes từ chính executed Git commit để đối chiếu
artifact lịch sử dù HEAD có sửa riêng pilot/docs sau đó.

**Bằng chứng và tiếp theo:** [báo cáo an toàn](results/evidence/pipeline-v04-20261214/report.md),
[hướng dẫn CLI](docs/pipeline_guide.md), [schema v2](schemas/artifacts-v2.json),
[bàn giao A/B](docs/handoff.md). External report:
`/Users/nguyentran0703/Downloads/reports/DSAI-pipeline-v04-20261214/`;
local customer outputs `results/runs/dev-v04-20261214-r2/`, CV checkpoints
`results/runs/cv-v04-20261214/`. [PR9](https://github.com/nguyentrann0703/credit-default-reliability/pull/9)
đã mở, coordinator bố trí reviewer khác
implementer; owner nghiệm thu sau review. Preregistration chưa khóa, main/test chưa mở;
Task2/Table2/tổng quan15–25bài, nghiên cứu ≥5/khuyến khích10seeds, kết luận RQ và bản thảo
vẫn còn. Không cấu hình CI/Actions/cloud/settings, không self-approve hoặc tự merge.

## Ghi nhận 13/12/2026 — Chuẩn bị tài liệu

**Đầu vào:** PDF gốc, PLAN hiện hành, HTML khái niệm và bản trích xuất nội dung đề cương đã có. Kiểm kê ban đầu chỉ thấy ba tệp PDF/PLAN/HTML. Trong quá trình làm, đường dẫn thư mục DSAI không còn tồn tại; tìm thấy cùng ba tệp ở thư mục `credit-default-reliability` với cả ba SHA256 khớp trước khi tiếp tục. Không thay tên thư mục hoặc thông tin mô tả dự án trong lần chuẩn bị tài liệu này; việc thư mục đổi tên không chứng minh đã tạo kho mã GitHub.

**Đầu ra:** PROPOSAL tiếng Việt đọc độc lập, README làm điểm vào, nhật ký này, PLAN cập nhật đặc tả/liên kết/trạng thái và .gitignore giữ riêng PDF cục bộ. PLAN vẫn giữ nguyên 12 đầu việc, phân biệt yêu cầu dàn ý/cách tổ chức/chi tiết còn mở. Chưa đánh dấu hoàn thành các đầu việc thực nghiệm.

**Kiểm tra:** đối chiếu nguyên văn ba RQ với nguồn, kiểm các mô hình/chỉ số/seeds và Table 1–8/Figure 1–5; kiểm liên kết cục bộ, quy tắc ignore và mã băm PDF/HTML. Đây là kiểm tài liệu, không phải kiểm chứng pipeline hay kết quả ML. Chi tiết kiểm chứng lưu ngoài thư mục dự án để không lẫn với sản phẩm lưu nghiên cứu.

**Giới hạn/trở ngại:** chưa có kết quả khoa học để báo cáo; thông tin mô tả tài liệu tham khảo chưa audit đủ. Không có lịch trình, người phụ trách hoặc ngày giảng viên duyệt chính xác được cung cấp để ghi thêm.

**Tiếp theo:** bắt đầu Task 1 và Task 3 trong PLAN: lập hồ sơ yêu cầu/đầu ra, ghi các quyết định khi đủ căn cứ, rồi tải nguồn UCI và audit dữ liệu. Đồng thời phát triển Task 2 từ danh mục tham khảo thành bảng tổng hợp các bài đã đọc. Lần cập nhật này chưa thực hiện các bước đó.

## Ghi nhận 13/12/2026 — Thiết lập GitHub

**Đã thực hiện:** theo yêu cầu chủ sở hữu, khởi tạo Git tại thư mục `credit-default-reliability`, tạo kho mã riêng tư [nguyentrann0703/credit-default-reliability](https://github.com/nguyentrann0703/credit-default-reliability) và nối `origin`; nhánh cục bộ là `main`. Bản ghi chuẩn bị tài liệu phía trên là lịch sử trước khi có Git.

**Phạm vi:** chỉ đưa README.md, PROPOSAL.md, PLAN.md, PROGRESS.md, .gitignore và DSAI-concepts.html vào phiên bản. PDF gốc được ignore và giữ nguyên cục bộ; không tải dữ liệu hoặc chạy thực nghiệm ML.

**Push và kiểm tra:** đã commit và push bộ sáu tệp lên `origin/main`; GitHub API xác nhận commit và cây thư mục gốc khớp, không có PDF. Trước commit đã kiểm tra index đúng danh sách cho phép, PDF được ignore, các liên kết Markdown cục bộ hợp lệ, mã băm PDF/HTML và nội dung PLAN/PROPOSAL không đổi. Bằng chứng kiểm tra được lưu ngoài dự án tại `../reports/DSAI-github-2026-12-13/`; cập nhật nhật ký này sẽ được commit và push tiếp theo.

## Ghi nhận 13/12/2026 — Chuẩn bị nghiên cứu giai đoạn 1–5

**Task trong PLAN:** Task 1/3 chuẩn bị hồ sơ và audit; Task 4–9 dựng giao diện và kiểm nhỏ;
Task 10A pilot tích hợp. Không đánh dấu 12 đầu việc nghiên cứu đã hoàn thành. Tổng quan nghiên cứu liên quan
Task 2, lô chạy chính, Tables/Figures khoa học, bản thảo và khóa quy trình thực nghiệm vẫn chưa làm.

**Đầu ra:** [audit](docs/data_audit_report.md), từ điển dữ liệu, Tables 3/4 CSV đầu vào;
[thiết kế đề xuất](EXPERIMENTAL_DESIGN.md) v0.1 với K01–K13 cụ thể nhưng đề xuất;
cấu trúc dữ liệu (schema)/cấu hình/ví dụ giả lập; [bàn giao](docs/handoff.md) cho vai trò chưa biết tên,
chưa gửi phân công; mã nguồn nạp/kiểm tra dữ liệu/tiền xử lý/chia dữ liệu/huấn luyện/hiệu chuẩn/đánh giá/giải thích/
độ ổn định/báo cáo, môi trường cục bộ có requirements.lock và kiểm thử.

**Audit:** 30.000 × 25, 23 biến dự báo; 6.636 vỡ nợ (22,12%); không thiếu dữ liệu/trùng ID.
Có 56 hàng thừa trùng biến dự báo, 35 hàng thừa trùng biến dự báo+nhãn và 21 nhóm hồ sơ
có cả hai nhãn. Giá trị âm/0/cực trị và mã chưa rõ nghĩa giữ nguyên; trùng hồ sơ giữa các vai trò dữ liệu được báo cáo, không tự xóa. Hash XLS khớp `30c6be3a…700933`.

**Pilot:** cấu hình `configs/pilot.json`; tập huấn luyện 1200, hiệu chuẩn 800, dev_eval 240;
hai seeds lấy lại mẫu huấn luyện 1101/1102; B=8, E=16 cố định; một lượt hoán vị SHAP;
LR/cây/XGB với gốc (raw)/Platt/isotonic. Tập kiểm tra cuối 6000 khách hàng chỉ dùng cho audit/
phân tầng, không dự báo/dò siêu tham số/SHAP. Chỉ số pilot là chẩn đoán, không chọn mô hình thắng.
Lần chạy và kiểm chứng thực tế được ghi trong `results/evidence/` và báo cáo ngoài kho mã.

**Kiểm tra/giới hạn:** bộ kiểm thử `.venv/bin/python -m pytest -q`: 13 kiểm thử đạt. Lần chạy cuối
`pilot-20261213-03` chạy từ commit mã nguồn sạch `56dd3d0`, 2,576 giây, RSS đỉnh tiến trình
359.514.112 bytes, 0 cảnh báo; 4.320 dự báo phát triển, 18 hàng chỉ số,
2.208 hàng phi có dấu, 138 hàng mức quan trọng và 3 cặp độ ổn định. Sản phẩm lưu/cấu trúc dữ liệu (schema)/mã băm/
ID/chỉ số/SHAP/strict-JSON được kiểm đạt; [bằng chứng](results/evidence/pilot-20261213-03/report.md).
Lỗi thông tin mô tả XGBoost `NaN` ở pilot trước được kiểm thử tái hiện rồi sửa thành strict JSON;
ba lần chạy pilot kỹ thuật đều nhỏ, không phải lô chạy chính. Python 3.11.15/macOS arm64
đã chạy; không hứa hỗ trợ OS/Python chưa kiểm thử.
Chế độ chạy chính bị CLI chặn; pilot ≤2 seeds và ≤4 luồng CPU. SHAP cộng tính không chứng
minh hội tụ thứ hạng; hiệu chuẩn nhỏ, khoảng cách số học giữa các mã PAY và hồ sơ lặp cần
chủ sở hữu xem xét. Không tạo PREREGISTRATION đã khóa, không liên hệ thành viên, không dùng tài nguyên đám mây.

**Tiếp theo:** rà soát độc lập PR chuẩn bị; chủ sở hữu xem xét/điều chỉnh K01–K13 trước giai đoạn 6.
Không lấy điểm pilot hoặc tập kiểm tra cuối để đổi RQ/mô hình/bộ dữ liệu hay viết kết luận khoa học.

## Ghi nhận 13/12/2026 — Việt hóa thiết kế thực nghiệm

**Đầu ra:** chuyển [EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md) sang tiếng Việt theo
yêu cầu chủ sở hữu; diễn giải ba RQ và giữ liên kết tới nguyên văn trong PROPOSAL.
Giữ các lựa chọn K01–K13, thông số và giới hạn pilot; thiết kế vẫn là đề xuất v0.1,
chưa khóa hoặc phê duyệt. Đây là thay đổi tài liệu, không chạy lại ML hoặc mở giai đoạn 6.

**Kiểm tra:** kiểm đủ 13 mã K theo thứ tự, cấu trúc bảng, liên kết cục bộ, các thông số chính
và `git diff --check`. Kiểm hiển thị Markdown và rà soát tương đương nội dung được ghi trong PR.

## Ghi nhận 13/12/2026 — Việt hóa các tài liệu Markdown còn lại

**Đầu ra:** rà soát đủ 16 tệp Markdown được Git theo dõi, kể cả mẫu PR ẩn và báo cáo
bằng chứng pilot; Việt hóa phần diễn giải còn lại. README, PROPOSAL và PLAN dùng bản
dịch RQ, liên kết tới ba câu tiếng Anh nguyên văn trong PROPOSAL. Giữ nguyên
CLAUDE và EXPERIMENTAL_DESIGN; không thay lựa chọn nghiên cứu, số liệu hoặc trạng thái
phê duyệt, không chạy lại pilot.

**Kiểm tra:** đối chiếu diff với bản nguồn, mã Task/K, trạng thái ô đánh dấu, số liệu,
mã băm, định danh lần chạy, tài liệu tham khảo và lệnh; kiểm liên kết gồm neo mục,
cấu trúc và bản hiển thị bảng Markdown, cùng `git diff --check`. Bằng chứng kiểm tra
lưu ngoài kho mã tại `/Users/nguyentran0703/Downloads/reports/DSAI-markdown-vi-2026-12-13/`.
Kiểm thử ML không áp dụng cho thay đổi chỉ gồm tài liệu.

**Giới hạn và tiếp theo:** đây chỉ là bản dịch; các ghi nhận trước giữ ý nghĩa lịch sử.
PR dịch cần người khác rà soát độc lập trước khi người có quyền merge; không đánh dấu
thêm đầu việc nghiên cứu hoàn tất.

## Ghi nhận 13/12/2026 — Đo CPU một seed với ngân sách SHAP đề xuất

**Phạm vi được giao:** thử đúng một seed trên CPU để đo chi phí, vượt kích thước pilot cũ;
không CV, không khóa thiết kế, không chạy lô chính hoặc dự báo/chấm điểm/giải thích final test.
Đây là bằng chứng chi phí hỗ trợ Task 10A, chưa hoàn tất Tasks 6–9.

**Thực đo:** seed bootstrap 2101, ba fit gốc dùng chung 17.968 lượt train;
calibration/dev_eval đầy đủ 3.000/3.000; B=32/E=128, năm lượt SHAP trên xác suất thô lớp 1.
Cấu hình chưa tuning: LR C=1; cây depth=4/leaf=20; XGB depth=2/rate=.05/**200 cây**.
Apple M3 Pro, tối đa bốn luồng mỗi pool, chạy tuần tự: LR **2,846 s**, cây **0,848 s**,
XGB **1,174 s** gồm fit/hiệu chuẩn/dự báo/chỉ số/SHAP. Đồng hồ tiến trình ngoài **60,177 s**,
trong đó import đầu tiên **54,464 s**; RSS đỉnh **410.337.280 bytes (391,33 MiB)**.
Cài gói từ cache ghi nhận real 0,53 s trong setup.log. Chưa có log timer thô cho bước tạo venv
nên không xác nhận tổng thời gian setup; setup được đo tách khỏi benchmark. CPU khả thi trong cấu hình vừa đo.

**Đầu ra/kiểm:** [bằng chứng tổng hợp](results/evidence/benchmark-cpu-20261213-s2101/report.md);
harness/config/timings/verification ngoài kho tại
`/Users/nguyentran0703/Downloads/reports/DSAI-cpu-benchmark-2026-12-13/`;
artifacts theo hàng chỉ ở `results/runs/benchmark-cpu-20261213-s2101/` được ignore.
Kiểm đọc outputs đạt 21/21: đúng một seed/ba mô hình, tham số thực, ID/lớp/đặc trưng,
27.000 dự báo/9 hàng chỉ số/8.832 SHAP, không có final-test ID trong phần dùng/dự báo/SHAP,
strict JSON/hashes, pool≤4; sai số cộng tính từ CSV tối đa 9,86×10⁻¹⁶; 0 cảnh báo.
Source sạch `e1a9bcf`; giữ nguyên source/config/schema/data/PDF/HTML và chặn pipeline.

**Giới hạn/tiếp theo:** chưa đo liên tục CPU occupancy hoặc tách JIT; không lặp làm nóng,
không CI/độ ổn định/hội tụ SHAP từ một seed. Ngoại suy 10 seeds cùng cấu hình khoảng 48,68 s
phần mô hình (~1,7 phút nếu một tiến trình), hoặc 10,03 phút nếu trả overhead tiến trình mười lần;
loại trừ 33 fit CV, ba refit, CI, hội tụ/độ nhạy và cấu hình được chọn khác.
Người nhận tiếp là coordinator để rà soát; chủ sở hữu vẫn cần xem K01–K13 trước giai đoạn 6.

## Ghi nhận 13/12/2026 — Duyệt phương pháp K01–K13

Chủ sở hữu đã duyệt đủ 13 quyết định cho Task 4. [Thiết kế thực nghiệm v0.2](EXPERIMENTAL_DESIGN.md)
ghi lại lưới 570 lần fit CV, quy trình 10 seed, cách đánh giá xác suất và độ ổn định SHAP.
Số lượt hoán vị, cỡ tập nền và tập giải thích cuối cùng cần kết quả kiểm trên dev_eval.
Phép kiểm theo nhóm hồ sơ trùng còn mở. Cập nhật lần này chỉ ghi nhận phương pháp;
chưa khóa preregistration, chạy lô chính hoặc chấm test cuối.

## Kiểm độ nhạy SHAP trên dev_eval sau khi merge PR #7

Trên commit `ae102fe`, đã kiểm K09–K10 bằng ba mô hình cố định và seed lấy mẫu 2101.
Khi tăng từ 5 lên 10 lượt hoán vị, thành viên Top-5 và Top-10 giống nhau ở cả 9 phép so.
Khi tăng E, Top-5 của cây nông thay một biến. Khi tăng B, Top-5 của XGBoost và Top-10 của
LR mỗi nhóm thay một biến. Đã kiểm lại 21 phép so và 414 giá trị mức quan trọng từ mảng SHAP.
[Báo cáo và dữ liệu tổng hợp](results/evidence/shap-dev-s2101/report.md) ghi phương pháp,
thời gian, giới hạn và cấu hình đề xuất chờ chủ sở hữu duyệt. Tập test cuối vẫn được giữ kín.

Chủ sở hữu đã chốt B=128 sau khi đọc kết quả kiểm trên dev_eval. E=512 và 10 lượt hoán vị
đang chờ xác nhận cuối. Đang tổ chức review toàn bộ kế hoạch và K01–K13 bằng Antigravity Carbon medium.

## Ghi nhận 13/12/2026 — Sửa review thiết kế I1–I5, PR8

**Đã làm:** thiết kế v0.3 và config declarative đồng bộ recipe nested B/E cùng
hash `<i8`, trọng số fit chung ba họ, RQ2 uniform đối chiếu không thêm CV, cờ
zero/constant/undefined và Jaccard tích cực phụ, thông số CV/tie-break/SD/SE,
quy tắc Figure2–5/Table5–8 và serialize/checksum local trong handoff. Cập nhật
điểm vào, trạng thái PLAN/AGENTS/CONTRIBUTING và CSV mô tả. Giữ CLAUDE, PDF,
HTML, raw, code/CLI và mọi bằng chứng/config pilot/dev cũ.

**Kiểm:** tái tạo B128/E512 từ bytes XLS chính thức và recipe, đối chiếu hash và
ordered IDs local, pool17872; JSON strict parse, CSV rectangular, grid
19×3×2×5=570, đọc Markdown render và kiểm links/anchors, git diff --check.
Chi tiết lệnh/kết quả và đối chiếu I1–I5 ở report ngoài repo
`/Users/nguyentran0703/Downloads/reports/DSAI-review-fixes-20261213/report.md`.
Đây là kiểm đặc tả/dữ liệu chỉ đọc; không train, không CV570, không dự báo/chấm
test, không khẳng định code/tests main đã đạt.

**Quyết định và giới hạn:** phương pháp K01–K13 đã owner duyệt, khác duyệt phạm
vi đề cương của giảng viên. B128 chốt; E512/10 permutations và sensitivity nhóm
hồ sơ trùng còn chờ. Ordinal tie-break là quyết định routine của coordinator;
chi tiết xuất/serialization là đặc tả triển khai trong phạm vi được giao.
Preregistration/main/test chưa mở. Không sửa thiết kế sau điểm test; không có
đầu ra chính cần chạy lại vì chưa chạy; cần triển khai/kiểm main trên dev trước
lô chính. Không đánh dấu Task nghiên cứu hoàn tất từ lần sửa này.

**Tiếp theo:** coordinator tổ chức review độc lập PR8; owner chốt các mục còn
mở, rồi giao triển khai/kiểm main theo v0.3 trước ủy quyền chạy chính/test.

## Ghi nhận 13/12/2026 — Duyệt SHAP cuối và thiết kế diagnostic hồ sơ trùng

**Quyết định:** owner đã duyệt B128 trước đó, E512/10 lượt hoán vị ngày
13/12/2026 và giao bổ sung diagnostic nhóm. Thiết kế/config/docs v0.4 ghi đủ
row-stratified vs StratifiedGroupKFold5 trên cùng pool17872, tuple23 gốc, giữ
mixed labels; coordinator chọn fixed benchmark configs trước CV, matched giữa
modes, 30 base fits riêng. Giữ I1–I5 đã review resolved; chốt minor RNG bootstrap,
boundary ties, ROC và biểu đồ importance. Các ghi nhận pending của
v0.3/bằng chứng cũ là lịch sử; không còn là quyết định SHAP đang chờ hiện hành.

**Kiểm/giới hạn:** JSON strict, grid570 giữ nguyên và diagnostic30 riêng;
kiểm policy/status, Markdown render/bảng/liên kết, CSV và git diff --check;
báo cáo lệnh/kết quả ở `/Users/nguyentran0703/Downloads/reports/DSAI-group-design-20261213/report.md`.
Không sửa code/pilot/evidence/PDF/raw/HTML. Diagnostic chưa triển khai/chạy,
không fit/predict/test; preregistration chưa locked, main chưa triển khai/chạy.
Audit15 groups train/test không xác định số khách, limitation vẫn còn.

**Tiếp theo/người nhận:** coordinator tổ chức review delta PR8 rồi giao A/B triển
khai/kiểm dev theo v0.4; không merge hoặc mở main/test trong lần sửa này.
Không có kết quả chính cần chạy lại; không đánh dấu Task nghiên cứu hoàn tất.

## Ghi nhận 14/12/2026 — Diagnostic hồ sơ trùng v0.4

**Đã làm:** theo giao việc của owner, dùng nguồn frozen
`6717e76157cba08014c8f0b5d4723f5e9f1b01ee`, nested B128 đúng hash,
pool17872, tuple23 factorize first-appearance và group_code nguyên.
Chạy tuần tự đúng30 base fits =3 mô hình×2 modes×5 folds, benchmark configs
đã định trước, PAY numeric/uniform/seed31415, CPU≤4, không calibration/SHAP.
Harness ngoài repo và bản sao an toàn, aggregate CSV/config/verification tại
[bằng chứng diagnostic](results/evidence/group-diagnostic-20261214/Reportvi.md).
ID/tuple/prediction chỉ local trong
`/Users/nguyentran0703/Downloads/reports/DSAI-group-diagnostic-20261214/`.

**Kết quả/kiểm:** 30/30 hoàn tất,0 lỗi/retry/cảnh báo;107232 OOF float64 lớp1,
mỗi ID đúng một dự báo/mode/model. Pool có17850 nhóm,22 nhóm đôi,6 nhóm nhãn
hỗn hợp; row mode shared groups từng fold5/7/9/5/8, group mode0 cả năm.
Verifier logic riêng tái tạo từ XLS và artifacts qua490 assertions,
sai số metric tối đa3,06×10⁻¹⁶; kiểm preprocessor fold-train-only, hashes,
không ID ngoài pool/test, counts và strict JSON. Unit harness không fit3/3 đạt;
không chạy suite pilot có fit vì ngân sách30. Fit+predict tổng1,586735s,
runner sau import4,253554s, RSS đỉnh304726016 bytes, không đo tổng startup.

**Diễn giải/giới hạn:** Δmean-fold AUC(group−row) LR−0,0003851270,
cây+0,0001429824, XGB+0,0005170161; bảng đầy đủ AP/Brier/ECE và aggregate OOF
tách riêng trong báo cáo. Thay đổi nhỏ và khác chiều, không kết luận “không
ảnh hưởng”, significance hoặc nhân quả, không chọn lại mô hình/grid.
Diagnostic chỉ train_pool/cấu hình cố định/một split seed, không giải quyết
trùng cross-role train/test; main chưa triển khai/chạy, test vẫn niêm phong.
Giữ nguyên source/config/schema/CLI cap và bằng chứng lịch sử; không có
kết quả chính cần chạy lại, không đánh dấu toàn Task nghiên cứu hoàn tất.

**Người nhận tiếp:** coordinator tổ chức review Carbon medium riêng trên
PR8; chưa formal approval hoặc merge. Kiểm Markdown render/bảng/liên kết,
CSV/JSON và git diff --check ghi cùng hồ sơ ngoài repo.

## Ghi nhận 14/12/2026 — Sửa review diagnostic I1/I2, không fit

**Đã sửa:** verifier nhận `--runner`; mặc định dùng runner trong OUT nếu có,
nếu không dùng runner cạnh verifier. Manifest chỉ giữ 41 tệp khoa học được
liệt kê rõ, bỏ `.DS_Store`, scripts và logs; fit-log vẫn được kiểm nội dung
và ghi SHA256 riêng. Runner tương lai tự băm script đang chạy, không phụ thuộc
vị trí OUT. Báo cáo và harness tạo báo cáo ghi đúng thứ tự cột gốc X1–X23
theo FEATURES trong data.py, không dùng cụm có thể hiểu là sắp chữ cái.

**Provenance/giới hạn:** giữ config.runner_sha256 của runner gốc đã thực chạy
`4365f9f5454c336b0a084a6f7c33d7618427303fd4f77972c2d6385c66ab83b5`;
runner/manifest/verification gốc từ Git `8de85b2` được giữ local trong
`historical-8de85b2/`. Verifier mới kiểm lần chạy cũ bằng `--runner` trỏ đúng
runner gốc, ghi hash scripts hiện tại và record sửa manifest riêng.
Không coi runner đã vá là harness đã tạo số đo cũ; 0 fit/refit/predict mới.
42/42 artifacts đo cũ giữ nguyên byte, gồm 107232 dự báo và log 30 fit;
metrics/timings/assignments/config/source/schema/owner main không thay đổi.

**Kiểm và bàn giao:** hồi quy không-fit trên bản sao artifacts trong OUT mới,
script đặt nơi khác; runner explicit/fallback, metadata ẩn thay đổi/xóa,
hash khoa học sai và mismatch runner được kiểm riêng, guard chặn fit/predict.
Verifier mới kiểm lại toàn bộ chỉ số/overlap/no-test, đạt 488 assertions
(thay kiểm metadata/scripts/log trong manifest bằng coverage và correction
audit; log vẫn được kiểm riêng), sai số metric tối đa 3,06×10⁻¹⁶.
[Báo cáo](results/evidence/group-diagnostic-20261214/Reportvi.md) ghi lệnh cũ/mới;
hồ sơ sửa ngoài repo tại `DSAI-group-diagnostic-20261214/fix-report.md`.
Coordinator nhận delta để Carbon tái kiểm, chưa formal approval/merge;
không đánh dấu thêm Task nghiên cứu hoàn tất hoặc mở main/test.

## Mẫu ghi nhận tiếp theo (mẫu trống)

Sao chép mẫu ngắn sau khi có việc thực sự hoàn tất; ghi cả kiểm tra thất bại hoặc trở ngại, không chuyển dự định thành kết quả.

```text
Ngày:
Task trong PLAN:
Đầu ra (tệp/sản phẩm lưu thực có):
Kiểm tra (cách kiểm, kết quả và giới hạn):
Trở ngại:
Tiếp theo:
```

## Ghi nhận 16/12/2026 — Item157 P1 hồ sơ diễn giải trước bản thảo

Issue #34: thêm docs/prereport/v06/{contrasts.csv,rank-notes.csv,interpretation-vi.md,claims-checks.json,prepare-claims.py} và mirror kế hoạch. Từ main mới nhất, đọc E tại PR33 SHA1fc7077 và C tại PR32 SHA8abc721; không chép E hoặc sửa hai PR nguồn. P0 kiểm 21/21 artifact hashes và 4/4 manifest bytes khớp. PR32/33 đang mở, chưa báo checks.

Kiểm saved aggregate mới: 60 contrasts với đổi dấu CI, 36 weight deltas, 72 điểm và SD mẫu, 144 nhóm metric/bảng (mean và SD), 684 point/CI chỉ có ECE uniform/tree/isotonic ngoài khoảng; 690 importance keys nối 69 mean/SD Table7. Dung sai tuyệt đối 1e−12. Ba ca âm thiếu/trùng khóa/sai hash bị chặn. Lệnh prepare-claims.py và nguồn hash trong interpretation; không chạy verifier ML/fullsuite. Note Jensen chỉ giới hạn kỳ vọng bootstrap; không sửa review frozen.

Đây là chuẩn bị sau đo, 0 ML mới, chưa bản thảo cuối hoặc nghiệm thu Item156. P2 hình/bảng và P3 nguồn còn tiếp; coordinator nhận review độc lập, implementer không approve/merge. Các trạng thái trước thực nghiệm ở phần lịch sử vẫn giữ nguyên.

## Ghi nhận 16/12/2026 — Item157 sửa I1 sau review Astra

PR35/issue34: diễn đạt fits/calibrators có ID riêng và fit riêng trên cùng10orderedtraindraw ghép cặp,calibration3000 dùng chung; không60statisticalindependentreplicates. Không đổi aggregate/CI/script hoặc thiết kế; quét wording còn lại phân biệt kiểm số độc lập với giả định độc lập thống kê.

Kiểm diff/Markdown và hash các outputsP1 giữ nguyên;0MLnew. Chờ Neonmediumrecheck quaCoordinator theo chỉ đạo mới, reviewAstra giữ lịch sử, chưa viết finalmanuscript/nghiệmthu156/approve/merge.

## Ghi nhận 16/12/2026 — Item157 P3 xác minh nguồn và Table2 chuẩn bị

Issue #38: source-log.csv36records gồm20mục gốc PROPOSAL, nguồn bổ sung và dataset/docs tách riêng; related_work_matrix.csv24công trình và table2-vi.md liên kết hai chiều. 20công trình trong ma trận đã đọc đoạn toàn văn chỉ rõ,4abstract/preview-only; trong20originals:14selectedfulltext,4abstract,2metadata-only. Không tự gọi đã đọc hết bài hoặc hoàn tất Task2/tổng quan.

Kiểm Crossref metadata và publisher/proceedings/institutional/arXiv theo locator;20webqueries và OpenAlex5discoveryrecords (không screening hết kết quả) lưu ngoài repo. DOI thiếu P20 đã match title/metadata; năm online/volume phân biệt; Hlongwane sửa tên Ramaboa theo correction2025. Đọc ECE method sections Roelofs/Kumar và Hesterbergpreprint nhưng không viện để chứng minh CI run. Thêm Chen/Ballegeer/Lin và integrated2026 để không claim đầu tiên hoặc ép SOTA.

Kiểm CSVrectangular,24unique work/sourcekeys,36logkeys,20originalIDs,scope counts và PROPOSAL nguyên byte; Markdowntable render và link mục tiêu. Giới hạn nguồn: P15PDF403,P17HALAnubis,S29furtherPDFfailed; P16/P20metadata-only không đưa vàoTable2; S31SSRNcandidate chưa xác minh. Gate nguồn partial; coordinator nhận Astrareview sauP4; PR35/37heads giữ nguyên,0MLmới,không finalmanuscript/approve/merge/pushmain.

## Ghi nhận 16/12/2026 — Item157 sửa nguồn sau review Astra

PR39/issue38: I2 bổ sung locator Guo§4.2/Eq9 vàKumarv2§4–4.1 sau Sol tự đọc đúng đoạn; M3 bổ sungP10p1 vàP11p3/4000train+1000cal riêng. Source-log timestamp/version/pages, matrix/Table2 đồng bộ. S29primaryAbstract/Highlights đã mở và kiểm trực tiếp; không nâng fulltextscope. P15/P17 publisher/OA thử lại lỗi nên bỏ khỏi ma trận hoạt động, giữ mục gốc/lịch sửreadscope trong log. Ma trận còn22công trình=20selectedfulltext+2abstract(P14/S29); G5tổng thểpartial, không đủ điều kiện claim tổngquan hoàn tất hoặc firstness/SOTA.

Kiểm CSV/keys/locator/scope vàdiff; evidence đọc/timestamp/access-attempts trong correctionrecord ngoài repo. GiữC/E/số đo/CI/protocol,0MLnew; chưa viết báo cáo cuối, chưa ownernghiệmthu156. Coordinator tổ chức Neonmediumrecheck theo chỉ đạo mới, reviewAstra trước giữ lịch sử; không tựapprove/merge/pushmain.

## Ghi nhận 16/12/2026 — Item157 P2 bảng và hình tiếp nối v0.6

Issue #36: thêm artifacts.csv24mappings, table1-data.csv và table4-preprocessing.csv theo audit/thiết kế/source đo C; captions T1–8/F1–5, Figure1/5 SVG và3script trình bày cùng render-receipt.json. Giữ bản đồ/Table4 v0.4 lịch sử, E frozen heatmap và F4 nội bộ. P1 ở PR35 riêng; Table2/P3 còn mở.

Kiểm thực chạy: render.py thành công; tái tạo2SVG+receipt trong thư mục tạm khớp byte3/3, input/script/output hashes, CSV/JSON và privacy markers. Figure5 đọc15mean savedTable8; thiếu/trùng khóa bị chặn. Đã mở localHTML trong Orca, xem Figure1 ở rộng1100px và Figure5, dời legend khỏi điểm Spearman rồi xem lại. Theo mũi tên: test chỉ vào evaluation; B/E chỉ SHAP, calibration chỉ calibratorfit. Nguồn UCI kiểm landing/variableinformation ngày16/12. Không chạyML/fullsuite;0MLmới.

Coordinator nhận review độc lập; owner chưa nghiệmthuItem156, chưa viết finalmanuscript hoặc quyếtđịnh côngbốF4. Giới hạn: renderFigure1 là bố cụcSVG tĩnh vì không có dot; P3sourceverification và gateowner còn mở.

Kiểm P2 bổ sung: lượt kiểm tổng hợp đầu dừng vì bộ quét bắt literal marker trong mã kiểm; git diff --check phát hiện whitespace ở SVG Matplotlib. Shell tiếp tục commit/push nhánh dù hai kiểm chưa đạt; chưa mở PR tại mốc đó. Đã sửa xuất SVG strip cuối dòng và quét private path thực thay vì literal guard; cần lượt kiểm lại trước PR.

Lượt kiểm lại P2 đã đạt: CSV15/14/24hàng rectangular, JSON/SVG parse, hashes script/output khớp, reprotemp3/3byte,3negativecases thiếu/trùng/hash chặn, đích artifact tồn tại tạiGitSHA hoặc local. git diff --check sạch; SVG chỉ chuẩn hóa whitespace không đổi hình học.

## Ghi nhận 16/12/2026 — Item157 sửa I1 và Minor trình bày sau review Astra

PR37/issue36: Figure1 đổi nhãn60fitsriêng theo10drawghép vàcalibration3000chung, không giảđịnh60replicatesđộc lập; tăngfont19SVGunits. Figure5 tăngnhãnmean9→12SVGunits,giữ15means/45dependentpairs/noCIerrorbars/Table8SE. Render lạiSVG+receipts vàkiểm640CSSpx/printwidth170mm; không sửaheatmapfrozen. Table2mapping/captions chuyểnpartial vàpermalinkPR39head59db3be thaypendingcheckpoint;nguồn22hàngbounded,khôngtổngquan hoàn tất.

Recheck chờNeonmedium theo chỉđạo mới; reviewAstra giữlịch sử. PROGRESSheader cậpnhật16/12,cácappend3PRvẫn cóthểconflictkhimerge,cầnngườicóquyềngiữđủmục; khôngtựmerge/dựngsourceđokếthợp.0MLnew,ownerItem156chưanghiệmthu,bảnthảocuốichưaviết.

## Ghi nhận 16/12/2026 — Owner cho phép tích hợp Item156/Item157

Owner yêu cầu squash merge sau Neon medium recheck PASS. PR32, PR33, PR35 và PR39 đã merge theo phụ thuộc; PR37 đang tích hợp phần trình bày cuối. Review độc lập nằm ngoài repo: DSAI-full-run-fix-review-20261216/fix-review-vi.md, DSAI-final-results-review-20261216/final-results-review-vi.md và DSAI-prereport-neon-recheck-20261216/review-vi.md; không giả lập formal GitHub approval. Các ghi chú chờ review ở mốc trước giữ nguyên như lịch sử.

Chỉ xử lý tích hợp branch và PROGRESS, giữ đủ các mục của cả năm PR; source khoa học/tests/config/protocol vẫn khớp frozen C8abc721, bằng chứng E1fc7077 nguyên byte. Mỗi merge kiểm lại GitHub state, threads, checks và nội dung main. Không có checks được cấu hình, không gọi là CI xanh. G5 vẫn partial: 22 công trình, 20 đọc đoạn toàn văn chọn lọc và 2 abstract-only. Không ML mới, chưa viết/nộp báo cáo, không tự khởi công drafting hoặc nghiệm thu Item156. Receipt và kiểm sau merge lưu ngoài repo tại DSAI-prereport-merge-20261216; coordinator xác nhận đóng các mục phù hợp sau khi kiểm xong.

## Ghi nhận 17/12/2026 — Item166 sửa bản thảo và hình trình bày

Tiếp quản WIP đã sao lưu ngoài Git, tiếp nối PR43/issue42 và PR46/issue45 stacked. Sửa mô tả calibrator fit riêng trên calibration3000 cố định, CI chỉ resample test với models/maps cố định, tình trạng mất artifacts gốc và reconstruction Figure4 riêng. Giới hạn lại ECE/Jensen, literature gap/citations, balanced fits và SHAP zero/ties; giữ đủ ba RQ và ba mô hình. Headings được làm sạch, danh sách câu hỏi đầy đủ giữ nguyên và nhãn RQ in đậm.

Figure1 sửa dataflow; các đường cong còn giữ được tách panel vector có kiểm hash/overlay, không suy lại CSV đã mất. Figure5/importance vẽ từ CSV còn giữ. Figure4 chỉ render saved phi thành tên dẫn xuất mới, đủ ba mô hình, top5 theo cùng quy tắc trong thân và đủ23 ở phụ lục; ba PNG/receipt gốc không đổi. PDF chứa Figure4 chỉ local review, không upload hoặc nộp. Source C8abc721, evidence E1fc7077, protocol và số liệu/CI/SD giữ nguyên; 0 fit, predict, calibration, SHAP compute, CV hoặc bootstrap mới.

Kiểm: generator tái tạo11/11 tệp khớp byte; hai hash-negative guards chặn đúng; các câu hỏi RQ nguyên nghĩa/nguyên câu và macro keys hợp lệ. Cả hai build thành công; không overfull, undefined citations/refs, duplicate anchors, missing glyphs hoặc oversized floats. PDF dài55trang, thân kết thúc35; LNCS40trang, thân kết thúc15, vượt mục tiêu12 ba trang. Còn cảnh báo underfull và khoảng trắng được ghi trong audit, không ép font/lề để đạt12. Hai bảng related-work bản dài dùng trang landscape sau khi kiểm PDF phát hiện caption bị cắt; không đổi nội dung bảng.

Checklist31finding + headings, PDF hashes, build logs, renders và receipts ở hồ sơ local `DSAI-paper-sol-fixes-20261216` ngoài Git. Coordinator nhận frozen heads để tổ chức Neon high review; chưa tự approve/merge hoặc nghiệm thu nghiên cứu. Còn chờ owner chốt metadata/declarations, quyền phát hành Figure4 và venue/thể lệ; reviewer cần xem kích thước kỹ thuật/ngoại lệ theo CONTRIBUTING. Không gọi bản thảo submission-ready hoặc hoàn tất toàn bộ Task nghiên cứu.


## Ghi nhận 17/12/2026 — Item166 polish sau Neon high

Sửa 4 Important và 8 Minor từ review frozen PR43 73106ed1 / PR46 5ea216fd: dấu AP/AUC, nhãn/tham chiếu mọi panel tách, caption theo đúng mô hình, routing Figure1, phạm vi đọc chọn lọc 20 toàn văn/2 abstract, lỗi biên tập và fallback Appendix F. Figure4 ghép ba hàng từ phi đã lưu, một trục x/colorbar; Figure5 gọn từ CSV với tên dẫn xuất mới. Giữ ảnh/receipt/phi gốc, source C/evidence E/protocol/generated nguyên byte; 0 model load hoặc ML mới.

Hai bản private local và bản sao public không có paper/local đều được build/kiểm riêng. Không ép font/lề, không chuyển sản phẩm thân bài sang phụ lục; mục tiêu LNCS 12 trang chưa đạt. Hồ sơ `DSAI-paper-sol-fixes-20261216/neon-high-polish` ngoài Git ghi PDF/hash/số trang, log, visual tất cả trang, receipt, checklist12finding và delta diff cho Neon high recheck. Ngoại lệ400 được reviewer đồng ý cho frozen heads cũ; delta mới chờ review riêng, không coi là PR approval hoặc quyền merge. Metadata/declarations, quyền phát hành Figure4 và venue vẫn chờ owner.

## Ghi nhận 18/12/2026: sửa bản thảo theo phản biện độc lập (issue #45, PR #46)

Một lượt phản biện độc lập đề nghị major revision và không thấy số liệu nào sai. Đợt này sửa kết luận ở cả bản LNCS và bản dài:

- RQ3: XGBoost ổn định nhất; chênh lệch giữa LR và cây tối đa 1,5 sai số chuẩn jackknife nên không xếp hạng hai mô hình này. Thêm bảng hiệu ghép cặp tính từ `leave_means` trong `table8.csv`.
- RQ2: trả lời thẳng là phân biệt tốt hơn không nhất quán đi kèm hiệu chuẩn tốt hơn. Nêu cách đọc khoảng ECE nhỏ và cái giá về AP của isotonic.
- Đưa vào bài kiểm tra độ nhạy SHAP đã lưu ở giai đoạn dev, biên lưới siêu tham số và 15 hồ sơ trùng giữa train và test.
- Bảng đánh số lại từ 1 (trước đây bắt đầu từ 2 theo dàn ý). Hình 5 có thanh sai số.

Kiểm: `make_tables.py` tái tạo các bảng cũ không đổi số; SE jackknife từng mô hình tính lại khớp bảng đã lưu; hai bản build sạch. Không fit, dự đoán, hiệu chuẩn, SHAP hay bootstrap mới. Mô hình và dự đoán gốc vẫn không còn; việc chạy lại cấu hình đã khóa chờ chủ sở hữu và giảng viên quyết.

Đợt hai cùng ngày: viết lại Related Work và phần so sánh ở §4.5.

- Đọc toàn văn Chen et al. (2024), đọc lại toàn văn Lin & Wang (2025), Vakrani et al. (2026), Bulut & Arslan (2024) và Hlongwane et al. (2024); kiểm phát biểu về hiệu chuẩn của Ballegeer et al. (2025). Các ô "not checked" đã được điền; phạm vi đọc ghi trong `docs/related_work_matrix.csv`.
- Thêm Yeh & Lien (2009) và Bequé et al. (2017). Đã đọc toàn văn cả hai (chủ sở hữu cung cấp PDF) và bổ sung vào Related Work, các bảng so sánh và §4.5. Yeh & Lien báo cáo 25.000 khách hàng, còn tệp UCI có 30.000; cây của họ xếp hạng tốt hơn LR, ngược với kết quả của nhóm.
- Bản ẩn danh không còn in mã commit.
- Không tìm thấy bản đầy đủ của tóm tắt hội nghị KU Leuven (Sepúlveda et al., 2025). Phát hiện thêm Mofokeng et al. (2026), đăng 08/12/2026. Cả hai mới đọc tóm tắt và được trích đúng mức đó; cần toàn văn Mofokeng trước khi nộp.

Đợt ba cùng ngày: sửa theo lượt phản biện độc lập thứ hai (cả hai bản).

- Sửa một phát biểu sai về quy trình: sai số chuẩn jackknife của hiệu độ ổn định được thêm ngày 18/12, sau khi đã chấm test. Bài nay ghi rõ điều này.
- Thêm bảng CV train-pool theo cách mã hóa PAY (từ `pipeline-v04-20261214`, kiểm hash): với mã dạng số, cây có AUC cao hơn LR ở 5/5 fold; với one-hot thì ngược lại. Kết luận RQ1 nêu điều kiện one-hot.
- RQ2 trả lời ở mức ước lượng điểm. Thêm bảng hậu nghiệm so khoảng percentile với khoảng basic cho hiệu ECE: riêng XGBoost − LR đổi kết luận theo phương pháp.
- Bỏ phép so R² của Yeh & Lien; thu hẹp research gap; thêm hai công trình chỉ đọc tóm tắt vào các bảng so sánh. Hình và bảng kết quả của bản dài được đặt theo từng mục.

Kiểm: `make_tables.py` không đổi số nào trong các tệp sinh cũ, hai bản build sạch, bảng thay đổi đã xem bằng ảnh.

Đợt bốn cùng ngày: chạy lại chính xác cấu hình đã khóa và vẽ lại hình reliability.

- Chủ sở hữu đồng ý chạy lại, gồm chấm lại test. 60 fit, 120 calibrator, 30 lượt SHAP; mọi giá trị đã lưu được tái tạo với chênh lệch 0. Biên bản ở [results/evidence/main-v06-rerun-20261218](results/evidence/main-v06-rerun-20261218/README.md). Các ghi chú cũ nói mô hình và dự đoán gốc đã mất vẫn đúng với lần chạy gốc; nay có bản tương đương giữ ngoài Git.
- Các hình reliability tách theo mô hình và có số khách mỗi bin, vẽ từ dữ liệu trùng SHA-256 với bản gốc. Số liệu trong bài không đổi.
- Còn lại: toàn văn Mofokeng et al. (2026) và các mục TODO của tác giả.

## Ghi nhận 19/12/2026: sửa theo phản biện vòng 3 và kiểm độ nhạy của ECE (issue #45, PR #46)

Phản biện độc lập vòng 3 đề nghị minor revision với ba điểm lớn. Cả ba đã xử lý ở hai bản:

- **Khoảng trống nghiên cứu:** đọc nốt toàn văn Mallireddy, Ballegeer (bản arXiv) và Bussmann. Sửa mô tả Mallireddy: hiệu chuẩn được so trên tập test thường, tách khỏi stress test.
- **One-hot:** nêu lý do và thời điểm chọn (sau CV, trước khi chấm test), và nói rõ đây là mã hóa cho cây AUC thấp nhất khi CV.
- **RQ2:** thêm kiểm hậu nghiệm với 8 cách chia bin, slope và intercept ([bằng chứng](results/evidence/ece-sensitivity-20261219/README.md)). Cây có ECE thấp hơn LR ở cả 8 cách; XGBoost chỉ thấp hơn cây ở 3/8 cách; theo slope thì cây xa giá trị lý tưởng nhất. Kết luận đã viết lại theo cả ba điểm.

Các lỗi nhỏ về diễn giải, tài liệu, đánh số bảng hình phụ lục và trình bày cũng đã sửa. Chủ sở hữu cho phép đọc dự đoán đã lưu của lần chạy lại. Không fit, hiệu chuẩn, dự đoán, SHAP hay bootstrap mới; chỉ số chính vẫn là ECE 10 bin đều nhau.

**Còn lại:** các mục TODO của tác giả; đọc toàn văn Mofokeng et al. khi có; gắn tag cho commit `8abc721` và `1fc7077` để không mất khi xóa nhánh; người khác người viết rà soát PR #43 và #46.

## Ghi nhận 19/12/2026: bản nộp 12 trang tính cả References (issue #47)

Giảng viên báo hội nghị chỉ nhận tối đa 12 trang, tính cả phụ lục và References. Đã soạn bản riêng `paper/lncs12/`, kèm Appendix 1 (dữ liệu) dạng gọn theo đề cương; `paper/lncs/` (38 trang) và bản dài giữ làm bản đầy đủ. Số liệu, hình và tài liệu tham khảo dùng chung nguồn có kiểm hash; không có thao tác ML hay phân tích mới.

Bản ngắn có 6 bảng (1 ở phụ lục), 3 hình và 19 tài liệu (11 bài từ 2021–2026), giữ đủ 28 tiểu mục theo danh sách chủ sở hữu gửi. So với dàn ý, đã bỏ đường ROC/PR, hình độ ổn định (số nằm trong bảng) và bảng tiền xử lý; gộp bảng phân biệt với hiệu chuẩn, và bảng SHAP với độ ổn định. Đã điền tuyên bố không có xung đột lợi ích ở cả ba bản. Sau một lượt phản biện độc lập, đã đưa lại điều kiện one-hot, cảnh báo về ECE của cây, tiêu chí chọn siêu tham số và định nghĩa slope.

Đối chiếu với `01_De_cuong.docm`: đã bổ sung tác giả thứ sáu (Minh Dan Phan) bị sót và đổi tên bài theo đề cương ở cả ba bản.

Đã kiểm 18 tài liệu tham khảo với bản tải về máy (14 toàn văn, thêm Chen et al. 2024), đọc toàn văn Mofokeng et al., và sửa theo một lượt review mạch bài: nêu đủ các khoảng ECE trong RQ2, viết lại §2.1, §2.3 và §4.6, nêu chi phí AP ở trọng số cân bằng.

**Còn lại:** giảng viên xác nhận các phần đã bỏ so với dàn ý, yêu cầu ẩn danh và hạn nộp; sáu tác giả xác nhận tuyên bố xung đột lợi ích.
