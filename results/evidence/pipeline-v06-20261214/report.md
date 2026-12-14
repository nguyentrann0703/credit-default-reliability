# Pipeline v0.6 — kiểm tích hợp dev ngày 14/12/2026

Đã triển khai và kiểm dev theo Item121; đang chờ Neon medium review do coordinator tổ chức.
Đây là bằng chứng kỹ thuật trên dev, không nghiệm thu Item116, không hoàn tất Task nghiên cứu và không trả lời RQ từ hai seeds.

- Base thiết kế: `863cc0617fbda01753a305ed1c914e81614dd7ce`; measured CV source: `1da491c2226c5a5f52ec52ebf947bb7e792e4278`.
- Selection/dev/exporter source sạch: `39f84e751825e51551d4bb2f356974afde4da4c1`; verifier sửa riêng ở `b79713316621f272680f75fb215ec0b431d2d022`.
- Run mới: `dev-v06-20261214`; config `a6003d81edfda8b6f069f5c41050e9840187f89e03b306c31865502766fc88dd`; selection `c1ee8a0c1e62974af0114ba898c534d0425529b452d780a112cb2ccf08e92343`; preserved CV `1065c0dc2ff5385f5a8cbc041f1e6885b306d566fc05bcfd1d57f69add3efd9f`.
- Raw SHA256: `30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933`; XLS chỉ đọc ở owner cache; Python3.11.15 và31 lock pins khớp.
- Giữ train18000/cal3000/dev3000/test6000; pool17872 ngoài B128, fixed E512. Seeds1101/1102, model31415, SHAP161803, bootstrap271835.

## Lựa chọn và tương thích

K04 đọc đúng570 checkpoints,114 candidates; chọn riêng model/onehot/weight, không chạy CV mới.
Indices uniform LR/tree/XGB=8/32/32; balanced=9/33/33. Cả hai tình cờ cùng params:
LR C0.1; tree depth4/leaf50; XGB depth3/lr0.05/n200. Candidate IDs gốc và dependency bytes
được lưu ở selection-summary; config_id mới không được dùng để bỏ qua kiểm tương thích.
Raw/pool content/ordered IDs, fold train/validation, grid, scores và candidate means đều đã kiểm.
Tuning/models/preprocessing/data/split/calibration/evaluation/artifacts, lock và pyproject byte-equal measured CV;
config mới đóng băng đầy đủ scientific hash. Không retune theo dev.

## Fit, uncertainty và đầu ra thực

Hoàn tất12 base fits riêng=6 primary uniform+6 supplemental balanced,24 calibrators độc lập,
6 SHAP uniform,0 balanced SHAP,0 full-pool debug refits,0 CV mới. 12 base attempts,
0 lỗi base, 0 retries, 0 warnings;
không có run dev thật bị bỏ dở. Fits giả lập của kiểm thử/fault injection không là fits dữ liệu thật và không gộp vào ngân sách này.
Train ordered draw/draw_index, cal/dev IDs giống giữa hai weights; không reuse model/calibrator.
Cal3000 dùng uniform/natural prevalence. Có108000 dev predictions và70656 signed phi rows local ignored.

Một lần bootstrap chung18 panels,1000 stratified customer draws. Mỗi lượt tính metric từng seed rồi seed mean;
mọi panel dùng chung ordered draw bytes, canonical keys và cross-weight sign `balanced - uniform` rõ ràng.
Intervals chỉ có điều kiện trên fitted models/dev customers; không diễn giải thành significance hoặc CI test.
Table5/6 và Figure2/3 chính chỉ uniform; supplemental-* chỉ balanced, đủ raw/Platt/isotonic và bốn metrics.
Table7/8, Figure4/5/importance chỉ uniform. Figure2 chỉ raw; descending PR traces post-step, ascending mean pre-step.
Stability chỉ2 dev seeds, một cặp/mô hình, jackknife SE=NA; không thay bằng chứng≥5/10 seeds.

## Kiểm chứng

Trước dev full suite76 passed; sau sửa verifier77 passed, giữ42 tests pilot/v0.4 và35 ca mới. RED→GREEN có log ngoài repo cho config gate,
selection/tamper, paired driver, bootstrap order/sign, export geometry, failure accounting và complete-only resume.
Verifier độc lập `019f317bbc96ee70a735306583c5645a58bde71532dd6e9c0cf04a647a1877ac` đạt23071 assertions:
metrics/reliability, trusted model/calibrator reload, signed SHAP/additivity/B128 base/importance,
stability, all1000 draws cùng all18 panels/deltas/percentiles, source hashes và không test.
Sai số metric tối đa2.220e-16; reload1.110e-16;
SHAP additivity6.931e-11≤1e-5. Không fit trong verifier;
chỉ predict lại dev/E/B bằng trusted local artifacts để kiểm reload, không testpredict.
Verifier lần đầu dừng vì arithmetic float32 khi đọc XGB.predict_proba trực tiếp, gây sai khác Platt≈3.2e-8;
adapter reload khớp0. Đã tái hiện và sửa riêng verifier: chuyển float64 trước logit/mean B128,
thêm regression test với float32 input đối chiếu Python scalar64. Không sửa estimator/calibrator,
không refit/retry dev, không sửa bytes artifacts hoặc exporter thực đo; verifier có source/hash riêng.
`history-protection.json`: 745 tệp lịch sử local và70 tệp lịch sử tracked không đổi byte.
Config/schema/strict JSON và `git diff --check` đã kiểm; không có CI/lint chuẩn được thêm hay tuyên bố xanh.

## Thời gian, bộ nhớ và giới hạn

Run elapsed267.083s; peak process RSS420429824bytes trên macOS,
không là RAM riêng từng estimator; chưa đo occupancy liên tục. Threadpoolctl và XGB n_jobs≤4,
các env OMP/BLAS/MKL/NUMEXPR/VECLIB đặt4. Timings từng fit ở model-timings.csv;
shap_seconds của helper lịch sử gồm cả phần ghi/thu thập artifacts sau SHAP, balanced không có SHAP.
Không hạ B/E/permutations. SHAP additivity không tự chứng minh convergence.

## Tiếp theo và bàn giao

Coordinator giao Neon medium review PR mới, xử lý blocker rồi mới quyết định squash merge theo quyền owner đã giao.
Không tự approve/merge/pushmain; preregistration/main2101–2110/testfinal chưa mở; không Kaggle/cloud/member contact.
Customer arrays/IDs/predictions/phi/models chỉ ở ignored results/runs; Git chỉ chứa aggregates/provenance.
Lệnh thực và đường dẫn local đầy đủ ở report/handoff ngoài repo; hướng dẫn dùng lại ở docs/pipeline_guide.md.

[Hướng dẫn và lệnh generic](../../../docs/pipeline_guide.md), [timings](model-timings.csv), [verifier correction](verifier-correction.json), [kiểm PNG](visual-inspection.json).
