# Bàn giao viết paper LaTeX — Item160

Mục tiêu tiếp theo của owner là viết **paper tiếng Anh bằng LaTeX, không giới hạn số trang**, theo đúng khung giảng viên đã duyệt trong [PROPOSAL](../PROPOSAL.md) và PDF gốc `02_Mo_ta.pdf` (12 trang, chỉ cục bộ, được ignore). Tên đề tài: *Beyond Discrimination: An Empirical Evaluation of Predictive Performance, Probability Calibration, and Explanation Stability in Credit Default Prediction*. Bộ dữ liệu là UCI Default of Credit Card Clients; ba mô hình là Logistic Regression, Shallow Decision Tree và XGBoost. [Ba RQ nguyên văn](../PROPOSAL.md#rq-original-english) là nguồn đặt câu hỏi, không phải các kết luận đã định trước.

Đây là file bàn giao, chưa phải lệnh bắt đầu viết hay bản thảo. Không thêm dàn ý chi tiết, subheading, word budget hoặc thứ tự lập luận ngoài outline của thầy. Người viết tự chọn cách diễn đạt và tổ chức nội dung trong khung đó theo bằng chứng thực tế. [PLAN](../PLAN.md) chỉ giúp tra mapping công việc hiện có; hướng dẫn từ skills không thay outline đã duyệt.

## Điểm bắt đầu và trạng thái

Repo làm việc của owner là `~/Downloads/credit-default-reliability`. Receipt tích hợp ngày 16/12/2026 ghi PR #32/#33/#35/#39/#37 đều đã merge; owner local đã fast-forward, nhánh `main` sạch tại `ec8283064a76c6a906e76702c0fe604649bacf0b` lúc 14:32:32 UTC. Đây là checkpoint có thời điểm, cần kiểm `git status` và HEAD hiện tại trước khi làm. File bàn giao này có PR riêng, không tự coi đã có ở owner repo trước khi được tích hợp. Receipt và đường dẫn đầy đủ nằm trong phụ lục local nêu cuối file.

Khi owner giao bắt đầu, làm trên nhánh `paper/<slug>` theo quy trình issue/PR ở [CONTRIBUTING](../CONTRIBUTING.md); đề xuất đặt bản thảo tại `paper/`. Đầu ra cần có PDF, LaTeX sources, bibliography và assets truy vết được tới nguồn/phiên bản/receipt. Chờ owner review tài liệu và cho phép merge/phát hành; không tự submit. [CLAUDE.md](../CLAUDE.md) và [AGENTS.md](../AGENTS.md) áp dụng, kể cả không thêm ghi công AI vào commit/PR/tài liệu/mã.

Các dòng “main/test chưa được phép/chưa chạy” trong tài liệu ngày 14/12 là **lịch sử trước thực nghiệm**, không phải trạng thái run hiện tại. Run `main-v06-20261216-r01` đã được thực hiện và review kỹ thuật; xem provenance đã lưu. Neon recheck kết luận ready for owner review, 0 blockers; điều đó không tự là owner nghiệm thu Item156 hoặc hoàn tất tổng quan/bài báo. Không đổi nội dung bản khóa hay review frozen để cập nhật lịch sử.

## Bản đồ đọc ngắn

Sau quy tắc repo, có thể bắt đầu từ năm nhóm dưới đây; chỉ mở nguồn chi tiết khi cần, không cần toàn bộ chat/history.

| Cần biết | Điểm vào chuẩn và nguồn tra tiếp |
|---|---|
| Khung bài, tên và RQ | [PROPOSAL](../PROPOSAL.md), đối chiếu PDF local của thầy; không dùng abstract dự kiến trong PDF như abstract kết quả cuối. |
| Phương pháp thực tế | [EXPERIMENTAL_DESIGN v0.6](../EXPERIMENTAL_DESIGN.md), [protocol lock](PROTOCOL_LOCK.md) và [bản khóa JSON](protocol/lock-v06-20261214.json); provenance run bên dưới ghi thực thi sau khóa/amendment. |
| Số đo và diễn giải | [interpretation v0.6](prereport/v06/interpretation-vi.md): CI, admissible claims và giới hạn; [contrasts](prereport/v06/contrasts.csv), [rank notes](prereport/v06/rank-notes.csv). [Evidence README](../results/evidence/main-v06-20261216/README.md) dẫn aggregate đã review, [provenance](../results/evidence/main-v06-20261216/provenance.json), [72 điểm/CI](../results/evidence/main-v06-20261216/final-metrics-ci.csv) và các bảng 5–8. |
| Bảng/hình theo outline | [artifacts](prereport/v06/artifacts.csv) và [captions](prereport/v06/captions-vi.md); [Table1](prereport/v06/table1-data.csv), [Table3](table3_dataset_characteristics.csv), [Table4 v0.6](prereport/v06/table4-preprocessing.csv), Figure1/5 và receipt cùng thư mục. Uniform chính và balanced bổ sung phải giữ đúng nhãn. |
| Nguồn học thuật | [Table2](prereport/v06/table2-vi.md), [source log](prereport/v06/source-log.csv), [related-work matrix](related_work_matrix.csv): locator, version, mức đã đọc và claim được phép theo từng nguồn. |

Nguồn đo lịch sử **C = `8abc721fc4c15d05a7404cc8400a723fe89ca3f2`**, bằng chứng **E = `1fc7077d3fd658b6b2c0f20989ee8ae7f6e96667`**. Merge SHA hoặc head bản thảo không thay thế C/E. Permalinks C/E trong hồ sơ vẫn đúng provenance dù tệp đã có trên main. Một số nhãn “pending recheck/open PR” trong captions/artifacts/interpretation là checkpoint cũ; đối chiếu receipt tích hợp và Neon recheck local, không suy ra gate nguồn đã hết partial.

## Hai template thầy gửi

Đã kiểm đệ quy các tệp, header class, mẫu `.tex`, styles, README/history và quickstart; không compile hoặc chạy mã template, không sửa bản gốc. Inventory/checksum đầy đủ giữ ngoài Git.

| Thư mục local | Nhận diện thực tế |
|---|---|
| `~/Downloads/latex-single-column/single column/` | Hai tệp: `sample (single col).tex` gọi `singlecol-new.cls`; class tự khai báo `singlecol`, header `1998/05/05 v1.3y`. Mặc định letterpaper, 10pt, twoside, onecolumn; text block 30pc × 576pt. Có dấu copyright Inderscience và sample bài biomedical đã điền nội dung, không phải skeleton sạch. Class-name mismatch cần kiểm khi bắt đầu; chưa chứng minh compile được hoặc đây là phiên bản phát hành chính thức nào. |
| `~/Downloads/Springer LaTeX Template/` | **SVMult 5.4, 25-Jun-2007**, class `styles/svmult.cls` cho multi-authored books, kế thừa article. `templates/author.tex` là mẫu contribution; `editor/` là mẫu ghép sách, không phải yêu cầu viết cả sách. Quickstart quy định text block 117 × 191mm, trim 155 × 235mm, có ba BibTeX styles `spbasic/spmpsci/spphys`. |

Không tìm thấy `llncs`, `sn-jnl`, ZIP lồng hoặc `.bib` trong hai cây. Bộ Springer có các bản sample/reference/figure ở cả `templates/` và `editor/templates/`; chúng phục vụ hai vai trò, không phải hai lần cài LNCS. Mẫu có references minh họa cần thay bằng nguồn của nghiên cứu.

**Đề xuất để owner chọn:** ưu tiên template thầy gửi hơn giả định LNCS trước đây; trong hai bộ, đề xuất SVMult contribution làm điểm xuất phát vì có README/quickstart và class/style đi kèm rõ ràng. Đây là đề xuất kỹ thuật, không khẳng định thầy ưu tiên Springer hay venue đã chốt. Câu hỏi còn mở cho owner: thầy muốn mẫu single-column Inderscience hay SVMult? Chưa cần câu trả lời để đọc nguồn và chuẩn bị approach.

Không có LICENSE riêng; ba `.bst` ghi LPPL version 1 hoặc mới hơn, nhưng chưa thấy điều khoản phân phối lại rõ ràng cho hai class. README SVMult hướng dẫn copy mẫu vào working directory, không tự suy ra cùng quyền cho toàn bộ gói hoặc public. Handoff không chép class/template vào Git. Khi bắt đầu, kiểm quyền dùng, giữ notices cần thiết và chỉ copy boilerplate/dependencies phù hợp; không mang sample prose, tác giả mẫu hay dòng copyright/nộp của publisher thành thông tin nghiên cứu. Máy có `latexmk`, `pdflatex`, `xelatex`, `bibtex`; không thấy `biber` trên PATH lúc kiểm. Chưa kiểm package availability hay compile; không dùng shell escape với template chưa kiểm.

## Ranh giới khoa học khi viết

- Giữ ba RQ mở, một dataset/ba mô hình; không firstness, SOTA xuyên protocol, causal claims hoặc kết luận phải có trade-off. Interpretation là cơ sở claim có kiểm, không phải lời cấm phê bình: nếu phát hiện lỗi/mâu thuẫn thật, ghi rõ bằng chứng và báo owner; không tự rerun hoặc sửa historical measurement.
- Primary là onehot sáu PAY + uniform cho RQ1–RQ3. Balanced chỉ bổ sung RQ1/RQ2, tune riêng theo lock; params tình cờ trùng giữa weights không biến thành isolated causal weighting effect. Các fit riêng dùng cùng 10 ordered train draws ghép cặp; calibrators dùng chung calibration 3.000, không phải 60 replicates thống kê độc lập. Không dùng test để chọn lại mô hình, threshold, calibration hay thiết kế.
- SD mẫu mô tả 10 train seeds; CI là customer bootstrap phân tầng có điều kiện trên split/models/calibrators đã fit, không bao phủ refit. Metric từng seed rồi mean, không pooled probabilities. Trong 684 cặp point/CI đã kiểm có đúng một điểm ngoài CI: uniform/Tree/isotonic ECE `0.00636 [0.00700, 0.01403]`; giữ quantiles và phân biệt CI điểm với CI hiệu. Jensen chỉ ràng buộc kỳ vọng bootstrap, không chứng minh phân vị 2,5% vượt điểm hay độ phủ.
- SHAP raw class-1, 23 biến gốc, B128/E512 cố định, 10 permutations; 45 cặp dùng chung seeds phụ thuộc. Jackknife SE chỉ thăm dò; không biến thành CI/significance từ 45 quan sát độc lập. Tree chỉ 7–12 nonzero, 5/10 seeds có zero ở Top-10; đọc fixed và positive Top-k cùng flags/rank notes, không bỏ trường hợp bất lợi. Mean absolute SHAP không là hiệu ứng nhân quả.
- Không thay score/protocol/metrics theo test; không chạy fit/refit/predict/calibration/SHAP/CV/evaluate/bootstrap mới trong công việc viết. Không đọc raw IDs/predictions/phi/draws/joblib hoặc authorization để lấy nội dung bài; aggregate và metadata đã bàn giao đủ cho việc viết thông thường. CV570/dev/pilot/HTML giả lập không relabel thành kết quả main.

Nguồn hiện có **22 active works: 20 selected full-text passages + 2 abstract-only (P14/S29)**; không có nghĩa đã đọc trọn 20 bài. Source gate vẫn partial, Task2 chưa tự hoàn tất. Không benchmark ngang điểm của nghiên cứu khác split/prevalence/protocol. Dùng exact locator/version trong log; có thể đọc bổ sung primary sources để hợp thức hóa claim, không buộc dùng đủ mọi citation. P15/P17 removed-active, P16/P20 metadata-only và S31 unverified không được trình bày như nguồn đã đọc xác minh đầy đủ. Không bịa authors/affiliations/ORCID/student IDs/funding/ethics/legal declarations hoặc yêu cầu nộp; thiếu thì TODO/ask owner, kể cả khi PDF cũ có danh sách tên.

**Figure4 vẫn cần theo outline:** beeswarm human-readable ở seed2101 chọn trước trên dev_eval, hiện giữ riêng local vì có điểm SHAP mức khách. Không public cho tới khi owner cho phép; không thay bằng importance rồi coi đã đủ. Local annex chỉ vị trí hình, không cấp quyền phát hành. Các hình aggregate primary/balanced phải dùng đúng caption/source. Trước owner document review, đối chiếu số trong bài với bảng gốc, citation–bibliography với locator/version, figure/table numbering với outline và provenance/license/visibility của mọi asset; không áp số trang hay budget từ sample.

## Skills và tài nguyên cục bộ

Bảy nguồn hướng dẫn là `~/.codex/skills/{scientific-writing,literature-review,citation-management,scientific-critical-thinking,statistical-analysis,scientific-visualization,scientific-schematics}/SKILL.md`. Claude Code không tự discover Codex root; có thể đọc explicit paths. Lần kiểm ban đầu trong yêu cầu chưa có chúng ở `~/.claude/skills`; **lần kiểm bàn giao 16/12 thấy cả bảy symlink đã tồn tại, trỏ về Codex sources**. Worker bàn giao không cài/link/copy hay sửa settings và chưa khởi Claude Code; tồn tại symlink không chứng minh skills đã load trong phiên Claude. Skills là guidance, owner instructions và outline đã duyệt ưu tiên; nếu máy khác thiếu thì owner quyết định cách tích hợp theo tài liệu Claude.

Phụ lục ngoài Git: `~/Downloads/reports/DSAI-claude-latex-handoff-20261216/local-resources.md`, kèm `template-inventory.json` và `report-vi.md`. Phụ lục định vị exact owner repo, PDF gốc, hai template, review kỹ thuật/Neon, selected-source PDF cache, Figure4 nội bộ và receipt sync. Đây là nguồn tra local khi cần, không buộc đọc hàng trăm tệp hay lịch sử chat. Không commit phụ lục chứa đường dẫn cá nhân hoặc tài nguyên riêng.

## Prompt ngắn để owner dùng khi sẵn sàng

> Hãy đọc CLAUDE.md, AGENTS.md và docs/PAPER_HANDOFF.md; đối chiếu outline giảng viên trong PROPOSAL/PDF gốc, hai template thầy gửi và các nguồn số liệu đã bàn giao. Hãy tự thực hiện trọn quy trình viết paper tiếng Anh bằng LaTeX, không giới hạn số trang, bám đúng khung thầy duyệt: tự chọn approach và cách diễn đạt theo bằng chứng, chuẩn bị bibliography/bảng/hình, kiểm citation/số/caption, compile và xem trực quan PDF, rồi bàn giao sources + PDF + các khoảng trống còn lại qua PR. Không cần dừng xin duyệt plan; tự xử lý lựa chọn thường lệ, chỉ hỏi thiếu dữ kiện thực sự chặn và tiếp tục việc độc lập khi chờ. Không bịa thông tin tác giả, có thể TODO chờ owner. Giữ provenance, giới hạn khoa học và privacy; không chạy lại thực nghiệm, tự merge/push main, public Figure4 hoặc submit. Không thêm dàn ý chi tiết mới thay outline của thầy.

Owner đã yêu cầu chuẩn bị prompt để Claude tự làm từ đầu đến cuối; worker Item160 chỉ chuẩn bị tài liệu, chưa khởi Claude hoặc viết paper. Bản paste đầy đủ ở `CLAUDE_META_PROMPT.md` cùng thư mục phụ lục local.
