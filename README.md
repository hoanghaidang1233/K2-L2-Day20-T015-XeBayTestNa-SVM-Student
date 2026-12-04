# Lab Ngày 20 · Xưởng nhãn video Road/SVM — Nhóm T015 XeBayTestNa

Gói nộp của nhóm **XeBayTestNa (T015)** cho Lab Ngày 20, AI20K. Nhóm tự thu thập 10 video giao thông Việt Nam quay từ camera phía trước xe, cắt thành 10 clip × 20 frame = **200 frame**, rồi đi hết quy trình gán nhãn: pre-label → gán độc lập → đo đồng thuận → xử lý ca khó → guideline v1 → kiểm tra mẫu → quyết định **Release / Hold / Rework**.

> ⚠️ Ảnh dữ liệu (`frames/`, `contact_sheet.jpg`) **không có trên GitHub**: tải [`XeBayTestNa_frames.zip`](https://drive.google.com/file/d/1PENu3Ir4z0qDJkQzGRUbxk7jU6ihbAgN/view?usp=drive_link) (Google Drive, 36 MB) rồi giải nén vào thư mục repo (`Expand-Archive XeBayTestNa_frames.zip -DestinationPath .`). Repo chỉ chứa báo cáo, nhãn CVAT và code. Hướng dẫn dữ liệu: [`HUONG_DAN_DU_LIEU.md`](HUONG_DAN_DU_LIEU.md) (kèm [`checksums_sha256.txt`](checksums_sha256.txt) để kiểm gói). Không đưa video gốc lên đây. Ảnh chưa làm mờ biển số / mặt người: ảnh đưa ra ngoài nhóm (slide, form, bảng chung) phải làm mờ trước (QCD-26).

## Thành viên và vai trò

| Thành viên | Vai Round 1 | Vai Round 2 |
|---|---|---|
| TV1 · Hoàng Hải Đăng | Data lead + Annotator 1 | Annotator — sửa overlap c03, c10 trên CVAT, kiểm team-gold |
| TV2 · Nguyễn Khánh Trình | Annotator 2 | Guideline owner |
| TV3 · Trịnh Vinh Khánh | Annotator 3 | Annotator |
| TV4 · Trần Ngọc Quân | Reviewer | Annotator |
| TV5 · Nguyễn Thiên Phúc | Guideline owner | Reviewer — xác nhận phiếu QC 2 |

Mã TV1–TV5 khớp với [`assignments.csv`](assignments.csv).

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
│                            # cvat_io.py (đọc/ghi CVAT XML), test_metrics.py (kiểm bằng ví dụ tính tay)
│                            # Task 6: round2_auto.py (áp quy tắc v1 tự động), make_gold.py (gold đề xuất),
│                            #         cvat_review_upload.py (nạp r2auto + gold lên CVAT để kiểm)
├── contact_sheet.jpg        # Ảnh ghép xem nhanh 10 clip   ┐ KHÔNG có trên GitHub —
├── frames/                  # 10 clip × 20 frame, 1280 px  ┘ tải XeBayTestNa_frames.zip từ Drive
│   ├── c01/ XeBayTestNa_c01_001.jpg … _020.jpg
│   └── … c10/
├── guideline/
│   ├── guideline_v0.pdf
│   ├── guideline_v1.pdf
│   └── changelog.md         # Mỗi dòng thay đổi kèm mã form CR-…
├── cvat_export/             # CVAT for video 1.1
│   ├── XeBayTestNa_c03_ann1/2/3.xml, _c03_gold.xml, c10 tương tự   # overlap clip
│   ├── XeBayTestNa_c01_ann1.xml … c09_ann5.xml                     # clip riêng
│   └── round2_auto/*_r2auto.xml                                     # Round 2 overlap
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

**v1 = Round 2**: Round 1 của từng người + quy tắc v1 áp bằng code (`code/round2_auto.py`: gộp box cụm đèn theo CR-T015-01, đọc màu đèn từ ảnh), rồi kiểm và sửa tay trên CVAT (`code/cvat_review_upload.py`, `--export`) → `cvat_export/round2_auto/`.
Team-gold (`code/make_gold.py`, đa số 2/3 + bỏ biển quay lưng theo CR-04, đã kiểm trên CVAT): `cvat_export/XeBayTestNa_c03_gold.xml`, `XeBayTestNa_c10_gold.xml` — F1 so với gold (Round 2): TV1 0,847 · TV2 0,651 · TV3 0,863.

| Chỉ số | v0 | v1 |
|---|---|---|
| F1 (IoU ≥ 0,5), trung bình 3 cặp | 0,645 (TV1–TV3 0,931 · TV1–TV2 0,503 · TV2–TV3 0,500) | 0,700 (0,974 · 0,559 · 0,566) |
| Độ lệch đường vạch (px, đạt ≤ 5) | — (Round 1 không vẽ lane) | — |
| Cohen's kappa `traffic_light.color` | 0,00 (TV1–TV2, TV2–TV3) | 1,00 (màu do máy điền — không đo người) |
| ID switch (tổng 3 cặp) | 8 | 2 |
| Flicker | 5 (TV2) | 0 |

### Edge case và form

- Số ca trong `edge_cases.csv`: 12 (A: 3 · B: 8 · C: 0 · D: 0 · EC-11 chưa điền)
- Form ([`reports/cr_forms.md`](reports/cr_forms.md)): CR-T015-01 (cụm đèn / đếm ngược), CR-T015-04 (biển quay lưng), CR-T015-05 (biển điểm dừng xe buýt), CR-T015-06 (`drivable` xuyên qua xe) — đã áp vào v1, **form nộp dạng file** (lớp không có Google Form), chờ coach duyệt; CR-02, CR-03 còn mở
- Guideline v1: [`guideline/guideline_v1.pdf`](guideline/guideline_v1.pdf) · nhật ký: [`guideline/changelog.md`](guideline/changelog.md)

### Kiểm tra mẫu và quyết định

Phiếu: [`reports/qc2_sheet.csv`](reports/qc2_sheet.csv) (60 nhãn từ 8 clip riêng Round 1, AI kiểm sơ bộ trên ảnh — Reviewer xác nhận) · memo: [`reports/decision.md`](reports/decision.md).

| Mẫu kiểm | Lỗi nặng | Lỗi chính | Lỗi nhẹ | Lỗi dữ liệu (QCD) |
|---|---|---|---|---|
| 60 nhãn | 0 | 28 (46,7%) | 12 | QCD-26 (repo công khai, frame chưa làm mờ) |

**Quyết định: Rework** — lỗi chính 46,7% > 5%: 13 đèn sáng rõ vẫn `color = unknown`, 9 biển sai `group`, 4 gán thừa (đếm ngược, đèn trang trí, mặt sau biển), 2 box không ôm cụm đèn (`python code/qc_decide.py reports/qc2_sheet.csv --qcd QCD-26`).

Rủi ro còn lại: 10 clip cùng 1 video đêm; `lane`/`crosswalk` chưa vẽ; Round 2 đã sửa tay trên 2 clip overlap (c03, c10); 8 clip riêng chưa sửa — phiếu QC chấm trên bản Round 1 của 8 clip này. Overlap còn: đèn TV2 còn box theo bóng, biển quay lưng của TV1/TV3 chưa xoá.

## Bài học

- Giá trị mặc định của pre-label (`unknown`, `cam`) bị giữ nguyên là lỗi lớn nhất. Thuộc tính bắt buộc không nên có giá trị mặc định.
- Đồng thuận cao chưa chắc đã đúng: `drivable` F1 = 1 chỉ vì không ai sửa polygon SAM 3.
- Quy tắc "1 vật = 1 box" cần ví dụ ảnh ngay trong v0. Một người hiểu khác (bóng đèn thay vì cụm) là F1 giảm còn một nửa.
- Đa số 2/3 vẫn có thể đi ngược guideline (2 biển quay lưng được 2/3 người giữ), nên gold cần Reviewer kiểm trên CVAT.
- Chọn nguồn đa dạng (ngày, mưa, nhiều video) ngay từ đầu.

Slide: [`present.pdf`](present.pdf) (nguồn `present.html`).

---
AI20K · Lab Ngày 20 · Nhóm T015 XeBayTestNa
