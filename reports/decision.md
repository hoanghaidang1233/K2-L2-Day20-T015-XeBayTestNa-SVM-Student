# Memo quyết định (Task 6) — Nhóm T015 XeBayTestNa

Lệnh: `python code/qc_decide.py reports/qc2_sheet.csv --qcd QCD-26`
Phiếu [`qc2_sheet.csv`](qc2_sheet.csv) đã được **AI kiểm sơ bộ** từng nhãn trên ảnh (cột `note` ghi rõ). Reviewer (Round 2: TV5) xem lại
ít nhất các dòng có ghi "Reviewer xem lại" (S043, S055) trước khi nộp.

## Memo 5 dòng

```
Nhóm: T015 XeBayTestNa   Guideline: v1   Ngày: 2026-12-04   Dữ liệu: 10 clip / 200 frame (0 tự quay, 10 Creative Commons CC BY — cùng 1 video gốc)
Mẫu kiểm: 60 nhãn · lỗi nặng: 0 · lỗi chính: 28 (46,7%) · lỗi nhẹ: 12 · lỗi dữ liệu (QCD): QCD-26 (repo công khai, frame chưa làm mờ)
Đồng thuận (2 overlap clip): F1 0,645 → 0,700, kappa color 0,00 → 1,00 (màu do máy điền), ID switch 8 → 2 — v1 = quy tắc áp bằng code + sửa tay
Quyết định: Rework — lý do: lỗi chính 46,7% > 5% (22 sai thuộc tính, 4 gán thừa, 2 sai hình); QCD-26 phải sửa trước khi chia sẻ
Rủi ro còn lại: 10 clip từ 1 video đêm; lane/crosswalk chưa vẽ; Round 2 đã sửa tay 2 clip overlap, 8 clip riêng chưa sửa
```

## Lỗi trong mẫu 60 nhãn (8 clip riêng, Round 1)

| Loại | Số | Mức | Ví dụ |
|---|---|---|---|
| `color = unknown` dù đèn đang sáng rõ | 13 | chính | S012, S014 (đỏ), S029–S031, S038–S040, S044, S045, S047, S048 |
| `group = cam` sai: biển tên đường / một chiều (chỉ dẫn), biển phụ | 9 | chính | S001, S002, S007–S010, S015, S057, S058 |
| Gán thừa: bảng đếm ngược, đèn trang trí, mặt sau biển | 4 | chính | S011, S041, S043*, S055* |
| Box không ôm cụm đèn (CR-T015-01) | 2 | chính | S046, S049 |
| `drivable` giật > 10 px giữa 2 frame (QCV-23, tự dò) | 12 | nhẹ | polygon SAM 3 vẽ lại mỗi frame |
| Đúng | 20 | — | biển cấm (`cam`), `drivable` |

\* ảnh mờ, cần Reviewer xác nhận.

**Nếu chỉ sửa màu đèn bằng code** (`round2_auto.py`): còn 15/60 = 25% lỗi chính → vẫn **Rework**. Nguyên nhân gốc: người gán giữ
giá trị mặc định của pre-label (`unknown`, `cam`) — Round 1 coi như chưa đặt thuộc tính.

## Kiểm dữ liệu (QCD)

| Kiểm | Kết quả | Mức |
|---|---|---|
| QCD-25 nguồn / giấy phép | ✅ 10/10 clip có dòng `sources.csv`, CC BY (`check_dataset.py` OK) | — |
| QCD-26 quyền riêng tư | ❌ Repo GitHub công khai với 200 frame + contact sheet **chưa làm mờ** biển số, mặt người | chính |
| QCD-27 quy cách | ✅ 20 frame/clip, rộng 1280 px, đúng tên, không trùng | — |

## Việc Rework — 8 clip riêng (overlap c03, c10 đã sửa tay ở Round 2)

1. Mọi file: đặt `color` cho từng đèn (hoặc chạy `round2_auto.py` rồi người gán kiểm lại), sửa `group` biển (chỉ dẫn 4xx → `chi_dan`, biển phụ → `phu`).
2. Xoá đếm ngược, đèn trang trí, mặt sau biển (CR-01, CR-04); box ôm cả cụm đèn.
3. Vẽ `lane`, `crosswalk` (c06 có vạch qua đường rõ ở f006–f009).
4. Gold c03/c10 đã kiểm trên CVAT; sửa nốt đèn TV2 (còn box theo bóng) và xoá biển quay lưng ở c10 của TV1, TV3.
5. QCD-26: chuyển repo sang Private hoặc gỡ ảnh theo [`CLEANUP_DATA.md`](../CLEANUP_DATA.md).
6. Lấy mẫu QC mới (`python code/qc_tracks.py <8 file clip riêng Round 2> --sample 60 --seed 21 --sheet reports/qc2_sheet_r2.csv`) và chạy lại `qc_decide.py`.

Quy tắc của lab (theo thứ tự): mẫu < 60 → kiểm thêm · ≥ 1 lỗi nặng → Rework (QCD-25 thiếu thông tin → Hold) · lỗi chính > 5% → Rework · còn form chờ coach → Hold · còn lại → Release.
