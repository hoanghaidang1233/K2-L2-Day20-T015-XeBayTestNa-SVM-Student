# Memo quyết định (Task 6) — Nhóm T015 XeBayTestNa

> **NHÁP.** Các ô "…" điền sau khi Reviewer chấm xong [`qc2_sheet.csv`](qc2_sheet.csv) và đo đồng thuận v1. Quyết định chạy bằng:
> `python code/qc_decide.py reports/qc2_sheet.csv --pending-cr <số form chưa duyệt> --qcd QCD-26`

## Memo 5 dòng (mẫu của lab)

```
Nhóm: T015 XeBayTestNa   Guideline: v1   Ngày: 2026-12-04   Dữ liệu: 10 clip / 200 frame (0 tự quay, 10 Creative Commons CC BY — cùng 1 video gốc)
Mẫu kiểm: 60 nhãn (≥ 60) · lỗi nặng: … · lỗi chính: …% · lỗi nhẹ: … · lỗi dữ liệu (QCD): QCD-26 (repo GitHub công khai, frame chưa làm mờ)
Đồng thuận (2 overlap clip): F1 0,645 → …, kappa color 0,00 → …, ID switch 8 → …
Quyết định: … — lý do: …
Rủi ro còn lại: cả 10 clip từ 1 video đêm (thiếu cảnh ngày/mưa, nguồn không đa dạng); lane/crosswalk chưa có ở Round 1
```

## Đã biết trước khi chấm (số liệu từ Round 1)

| Kiểm | Kết quả | Mức |
|---|---|---|
| QCD-25 nguồn / giấy phép | ✅ 10/10 clip có dòng `sources.csv`, CC BY (`check_dataset.py` OK) | — |
| QCD-26 quyền riêng tư | ❌ **Repo GitHub đang công khai** (truy cập ẩn danh HTTP 200) với 200 frame + contact sheet **chưa làm mờ** biển số, mặt người. README dòng 5 ghi "đã làm mờ" — chưa đúng | chính |
| QCD-27 quy cách | ✅ 20 frame/clip, rộng 1280 px, đúng tên, không trùng | — |
| QCV-23 hình giật (tự dò, 8 clip riêng) | 125 chỗ, **104 ở `drivable`** (polygon SAM 3 vẽ lại mỗi frame) · 11 đèn · 10 biển | nhẹ |
| QCV-24 track đứt (tự dò) | 21 chỗ (13 đèn, 8 biển) — kiểm có đúng là bị che không | chính nếu sai |
| Thuộc tính mặc định | 42/60 nhãn mẫu còn `color = unknown` / `group = cam` từ pre-label → Reviewer quyết có phải lỗi không | chính nếu sai |
| Lớp chính bị thiếu | `lane`, `crosswalk`: 0 track trên 14 file Round 1 | — (ghi rủi ro) |

## Việc cần làm trước khi ra quyết định

1. **Sửa QCD-26 ngay**: chuyển repo sang **Private** (GitHub → Settings → General → Danger Zone → Change visibility), hoặc làm mờ ảnh trước khi để công khai; sửa câu ở README dòng 5 cho đúng.
2. Reviewer (Round 2: TV5) mở từng dòng `qc2_sheet.csv`, xem nhãn trên CVAT, điền `qc_code` (để trống nếu đúng), `severity`, `note`.
3. Chạy `qc_decide.py` (lệnh ở đầu file) và điền memo 5 dòng.

Quy tắc của lab (theo thứ tự): mẫu < 60 → kiểm thêm · ≥ 1 lỗi nặng → Rework (QCD-25 thiếu thông tin → Hold) · lỗi chính > 5% → Rework · còn form chờ coach → Hold · còn lại → Release.
