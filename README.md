# Lab Ngày 20 · Xưởng nhãn video Road/SVM — Nhóm T015 XeBayTestNa

Gói nộp của nhóm **XeBayTestNa (T015)** cho Lab Ngày 20, AI20K. Nhóm tự thu thập 10 video giao thông Việt Nam quay từ camera phía trước xe, cắt thành 10 clip × 20 frame = **200 frame**, rồi đi hết quy trình gán nhãn: pre-label → gán độc lập → đo đồng thuận → xử lý ca khó → guideline v1 → kiểm tra mẫu → quyết định **Release / Hold / Rework**.

> ⚠️ Repo chỉ dùng trong lớp. Không đưa video gốc lên đây. Mọi ảnh trong repo đã làm mờ biển số, mặt người và che toạ độ GPS.

## Thành viên và vai trò

| Thành viên | Vai Round 1 | Vai Round 2 |
|---|---|---|
| … | Data lead + Annotator 1 | … |
| … | Annotator 2 | … |
| … | Annotator 3 | … |
| … | Reviewer | … |
| … | Guideline owner | … |

## Cấu trúc thư mục

```
.
├── README.md
├── sources.csv              # Nguồn và giấy phép/đồng ý của 10 clip
├── contact_sheet.jpg        # Ảnh ghép xem nhanh 10 clip
├── frames/                  # 10 clip × 20 frame, rộng 1280 px
│   ├── c01/ XeBayTestNa_c01_001.jpg … _020.jpg
│   └── … c10/
├── guideline/
│   ├── guideline_v0.pdf
│   ├── guideline_v1.pdf
│   └── changelog.md         # Mỗi dòng thay đổi kèm mã form CR-…
├── cvat_export/             # CVAT for video 1.1
│   ├── XeBayTestNa_c01_ann1.xml, _ann2.xml, …, _gold.xml   # overlap clip
│   └── XeBayTestNa_c03_ann1.xml …                          # clip riêng
├── reports/
│   ├── prelabel_report.md   # Model, giữ/sửa/xoá/bỏ sót, 3 chỗ bỏ sót
│   ├── iaa_report.md        # Đồng thuận v0 và v1
│   ├── edge_cases.csv       # ≥ 5 ca + mã form đã gửi (≥ 3)
│   ├── qc2_sheet.csv        # Phiếu QC 2 mở rộng (≥ 60 nhãn)
│   └── decision.md          # Memo quyết định 5 dòng
└── present.pdf              # Khuôn 5 slide
```

## Dữ liệu

| | Số lượng |
|---|---|
| Clip | 10 (… tự quay, … camera hành trình người thân, … Creative Commons) |
| Frame | 200 (20 frame/clip, 5 fps, đoạn 4 s) |
| Overlap clip | `c..`, `c..` (… giao lộ có đèn, … vạch mờ / bị xe máy che) |
| Clip đã loại | … — lý do: … |

Loại cảnh: giao lộ có đèn …/10 · vạch rõ …/10 · hẻm/vạch mờ …/10 · nhiều biển …/10 · đêm/mưa …/10.

Cắt frame (ví dụ clip c01):

```bash
mkdir -p frames/c01
ffmpeg -ss 00:01:23 -i raw/v01.mp4 -vf "fps=5,scale=1280:-2" \
       -frames:v 20 -q:v 2 frames/c01/XeBayTestNa_c01_%03d.jpg
ls frames/c01 | wc -l   # phải ra 20
```

## Lớp nhãn đã chọn (guideline v0)

Lớp chính: `…`, `…`, `…`, `…` — lý do: …

Vùng không gán: chữ giờ/tốc độ/GPS in trên hình, nắp capo, vết bẩn trên kính.

## Kết quả

### Pre-label

| Model | Lớp | Giữ | Sửa | Xoá | Bỏ sót | ID switch trước sửa |
|---|---|---|---|---|---|---|
| … | … | … | … | … | … | … |

### Đồng thuận trên 2 overlap clip

| Chỉ số | v0 | v1 |
|---|---|---|
| F1 (IoU ≥ 0,5) | … | … |
| Độ lệch đường vạch (px, đạt ≤ 5) | … | … |
| Cohen's kappa | … | … |
| ID switch | … | … |
| Flicker | … | … |

### Edge case và form

- Số ca trong `edge_cases.csv`: … (A: … · B: … · C: … · D: …)
- Form đã gửi: CR-T015-01 (…), CR-T015-02 (…), CR-T015-03 (…)

### Kiểm tra mẫu và quyết định

| Mẫu kiểm | Lỗi nặng | Lỗi chính | Lỗi nhẹ | Lỗi dữ liệu (QCD) |
|---|---|---|---|---|
| … nhãn | … | …% | … | … |

**Quyết định: Release / Hold / Rework** — lý do: …

Rủi ro còn lại: …

## Bài học

- …

---
AI20K · Lab Ngày 20 · Nhóm T015 XeBayTestNa
