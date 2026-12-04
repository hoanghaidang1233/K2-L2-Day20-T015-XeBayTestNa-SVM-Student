# Lab Ngày 20 · Xưởng nhãn video Road/SVM — Nhóm T015 XeBayTestNa

Gói nộp của nhóm **XeBayTestNa (T015)** cho Lab Ngày 20, AI20K. Nhóm tự thu thập 10 video giao thông Việt Nam quay từ camera phía trước xe, cắt thành 10 clip × 20 frame = **200 frame**, rồi đi hết quy trình gán nhãn: pre-label → gán độc lập → đo đồng thuận → xử lý ca khó → guideline v1 → kiểm tra mẫu → quyết định **Release / Hold / Rework**.

> ⚠️ Ảnh dữ liệu (`frames/`, `contact_sheet.jpg`) **tạm để trên GitHub trong lúc làm** và sẽ được gỡ khi hoàn thành (xem [`CLEANUP_DATA.md`](CLEANUP_DATA.md)); bản lưu chính thức để trên Drive (`XeBayTestNa_frames.zip`). Không đưa video gốc lên đây. Ảnh chưa làm mờ biển số / mặt người: ảnh đưa ra ngoài nhóm (slide, form, bảng chung) phải làm mờ trước (QCD-26).

## Thành viên và vai trò

| Thành viên | Vai Round 1 | Vai Round 2 |
|---|---|---|
| … | Data lead + Annotator 1 | … |
| … | Annotator 2 | … |
| … | Annotator 3 | … |
| … | Reviewer | … |
| … | Guideline owner | … |

## Phân công dữ liệu

Chi tiết từng task nằm trong [`assignments.csv`](assignments.csv) (người · vai · task CVAT · clip · thứ tự làm · tên file export). Điền cột `cvat_user` rồi chạy `python code/cvat_setup.py` để CVAT tự giao task cho đúng người.

| Người | Vai R1 | Overlap (làm trước) | Clip riêng | Frame |
|---|---|---|---|---|
| TV1 | Data lead + Annotator 1 | c03, c10 | **c02** (pre-label SAM3), c01 | 80 |
| TV2 | Annotator 2 | c03, c10 | c04, c05 | 80 |
| TV3 | Annotator 3 | c03, c10 | c06, c07 | 80 |
| TV4 | Reviewer | — | c08 | 20 + kiểm chéo, chốt team-gold |
| TV5 | Guideline owner | — | c09 | 20 + edge case, form, guideline v1 |

Round 2 đổi vai: TV4 → Annotator, TV5 → Reviewer, TV2 → Guideline owner.

## Cấu trúc thư mục

```
.
├── README.md
├── sources.csv              # Nguồn và giấy phép/đồng ý của 10 clip
├── code/                    # Task 0: pick_segments.py, cut_frames.py, check_dataset.py
│                            # Task 2: prelabel_eval.py · Task 4/6: iaa.py · Task 6: qc_tracks.py, qc_decide.py
│                            # cvat_io.py (đọc CVAT XML), test_metrics.py (kiểm bằng ví dụ tính tay)
├── contact_sheet.jpg        # Ảnh ghép xem nhanh 10 clip   ┐ tạm để trên GitHub khi đang làm;
├── frames/                  # 10 clip × 20 frame, 1280 px  ┘ gỡ khi nộp (bản Drive: XeBayTestNa_frames.zip)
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
| Clip | 10 (0 tự quay, 0 camera hành trình người thân, 10 Creative Commons) |
| Nguồn | [Hanoi 4K – Night Drive – Vietnam Driving Tour](https://www.youtube.com/watch?v=ESAeLT-WZdY), kênh Vietnam Silent Routes, giấy phép **CC BY** |
| Frame | 200 (20 frame/clip, 5 fps, đoạn 4 s, rộng 1280 px) |
| Overlap clip | `c03` (hẻm, không vạch, xe máy), `c10` (giao lộ có đèn, xe máy che kín làn) |
| Clip đã loại | Bản tải đầu tiên của video (file tải dở, hỏng dữ liệu AV1) — tải lại bằng yt-dlp |

Loại cảnh: giao lộ có đèn 3/10 (c02, c06, c10) · vạch rõ 3/10 (c01, c07, c08) · hẻm/vạch mờ 2/10 (c03, c05) · nhiều biển 2/10 (c04, c09) · đêm 10/10.

> ⚠️ Cả 10 clip lấy từ **cùng 1 video** (10 đoạn ngẫu nhiên rải đều trên 47 phút), trong khi lab yêu cầu 10 video khác nhau. Đã ghi ở cột `note` của `sources.csv`.

Thời điểm bắt đầu của 10 đoạn (05:01, 08:34, 13:27, 18:36, 20:16, 26:28, 32:11, 36:34, 39:46, 42:30) được chọn bằng `code/pick_segments.py`: chia video thành 10 khoảng bằng nhau, bỏ 1 phút đầu/cuối, chọn ngẫu nhiên 1 đoạn trong mỗi khoảng (seed 20). Chỉ tải về đúng 10 đoạn 5 s, không tải cả video.

Tái tạo dữ liệu:

```bash
python code/pick_segments.py "https://www.youtube.com/watch?v=ESAeLT-WZdY" --duration 2837 \
       --channel "Vietnam Silent Routes" --licence "CC BY (Creative Commons Attribution)"
python code/cut_frames.py --team XeBayTestNa --pre-cut   # 20 frame/clip + contact sheet
python code/check_dataset.py --team XeBayTestNa          # kiểm QCD-25, QCD-27, loại cảnh
```

Lệnh ffmpeg mà `cut_frames.py` chạy cho mỗi clip:

```bash
ffmpeg -ss <start> -i raw/c01.mp4 -vf "fps=5,scale=1280:-2" \
       -frames:v 20 -q:v 2 frames/c01/XeBayTestNa_c01_%03d.jpg
```

## Lớp nhãn đã chọn (guideline v0)

Lớp chính (5/9): `lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk` — lý do: vạch rõ 3/10 clip, hẻm/vạch mờ 2/10, giao lộ có đèn 3/10, nhiều biển 2/10, vạch qua đường 3/10; cả 10 clip là cảnh đêm nên vạch làn mờ, cần `drivable` bổ trợ cho `lane`. Chi tiết: [`guideline/guideline_v0.pdf`](guideline/guideline_v0.pdf).

Vùng không gán: chữ giờ/tốc độ/GPS in trên hình, nắp capo, vết bẩn trên kính.

## Kết quả

### Pre-label

SAM 3 (text prompt, nuclio function trên CVAT) cho `traffic_light`, `traffic_sign`, `drivable`; `lane`, `crosswalk` vẽ tay. Chi tiết: [`reports/prelabel_report.md`](reports/prelabel_report.md).

| Model | Lớp | Giữ | Sửa | Xoá | Bỏ sót | ID switch trước sửa |
|---|---|---|---|---|---|---|
| SAM 3 | c02, 10 track đầu (Task 2) | 7 (70%) | 2 (20%) | 1 (10%) | 2 | 0 |
| SAM 3 | c02, cả 19 track | 13 (68%) | 4 (21%) | 2 (11%) | 2 | 0 |

### Đồng thuận trên 2 overlap clip

3 người gán (TV1, TV2, TV3) trên c03 + c10. Chi tiết: [`reports/iaa_report.md`](reports/iaa_report.md).

| Chỉ số | v0 | v1 |
|---|---|---|
| F1 (IoU ≥ 0,5), trung bình 3 cặp | 0,645 (TV1–TV3 0,931 · TV1–TV2 0,503 · TV2–TV3 0,500) | … |
| Độ lệch đường vạch (px, đạt ≤ 5) | — (Round 1 không vẽ lane) | … |
| Cohen's kappa `traffic_light.color` | 0,00 (TV1–TV2, TV2–TV3) | … |
| ID switch (tổng 3 cặp) | 8 | … |
| Flicker | 5 (TV2) | … |

### Edge case và form

- Số ca trong `edge_cases.csv`: 12 (A: 3 · B: 8 · C: 0 · D: 0 · EC-11 chưa điền)
- Form (nháp trong [`reports/cr_forms.md`](reports/cr_forms.md)): CR-T015-01 (cụm đèn / đếm ngược), CR-T015-04 (biển quay lưng), CR-T015-05 (biển điểm dừng xe buýt), CR-T015-06 (`drivable` xuyên qua xe) — *chờ gửi / chờ coach*; CR-02, CR-03 cần thêm bằng chứng
- Guideline v1 nháp: [`guideline/guideline_v1_draft.md`](guideline/guideline_v1_draft.md) · nhật ký: [`guideline/changelog.md`](guideline/changelog.md)

### Kiểm tra mẫu và quyết định

Phiếu: [`reports/qc2_sheet.csv`](reports/qc2_sheet.csv) (60 nhãn từ 8 clip riêng, kèm cờ tự dò) · memo: [`reports/decision.md`](reports/decision.md).

| Mẫu kiểm | Lỗi nặng | Lỗi chính | Lỗi nhẹ | Lỗi dữ liệu (QCD) |
|---|---|---|---|---|
| 60 nhãn | … | …% | … | QCD-26 (repo công khai, frame chưa làm mờ) |

**Quyết định: …** — chờ Reviewer chấm phiếu và Round 2 (`python code/qc_decide.py reports/qc2_sheet.csv`).

Rủi ro còn lại: 10 clip cùng 1 video đêm; `lane`/`crosswalk` chưa có ở Round 1.

## Bài học

- …

---
AI20K · Lab Ngày 20 · Nhóm T015 XeBayTestNa
