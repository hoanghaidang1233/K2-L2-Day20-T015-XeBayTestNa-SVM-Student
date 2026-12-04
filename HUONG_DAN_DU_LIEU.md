# Hướng dẫn dữ liệu — Nhóm T015 XeBayTestNa (Lab Ngày 20)

Gói `XeBayTestNa_frames.zip` chứa **ảnh dữ liệu** của nhóm — tải tại Google Drive: <https://drive.google.com/file/d/1PENu3Ir4z0qDJkQzGRUbxk7jU6ihbAgN/view?usp=drive_link>. Repo GitHub chỉ có báo cáo, nhãn CVAT và code:
<https://github.com/hoanghaidang1233/K2-L2-Day20-T015-XeBayTestNa>

> ⚠️ **Chỉ dùng nội bộ lớp.** Ảnh **chưa làm mờ** biển số xe và mặt người. Không đăng lại ảnh lên mạng, slide hay bảng chung
> nếu chưa làm mờ (QCD-26).

## 1. Trong gói có gì

```
XeBayTestNa_frames.zip
├── HUONG_DAN_DU_LIEU.md       # file này
├── sources.csv                # nguồn + giấy phép của 10 clip (12 cột theo mẫu lab)
├── checksums_sha256.txt       # mã SHA-256 của từng ảnh, để kiểm gói không hỏng
├── contact_sheet.jpg          # ảnh ghép xem nhanh cả 10 clip
└── frames/
    ├── c01/ XeBayTestNa_c01_001.jpg … XeBayTestNa_c01_020.jpg
    ├── …
    ├── c10/ XeBayTestNa_c10_001.jpg … XeBayTestNa_c10_020.jpg
    └── contact_c01.jpg … contact_c10.jpg   # lưới 5 × 4 của từng clip
```

| | |
|---|---|
| Số ảnh | 200 frame (10 clip × 20) + 10 contact sheet theo clip + 1 contact sheet chung |
| Quy cách | JPEG, 1280 × 720 px, 5 fps (20 frame = 4 s liền nhau), tên `XeBayTestNa_cXX_NNN.jpg` (NNN = 001…020 theo thời gian) |
| Đã kiểm | đủ 20 frame/clip, đúng kích thước, đúng tên và thứ tự, không có frame trùng (so mã băm) — `code/check_dataset.py` đạt QCD-25 / QCD-27 |

## 2. Nguồn và giấy phép

Cả 10 clip cắt từ **một** video YouTube giấy phép **Creative Commons Attribution (CC BY)**:
[Hanoi 4K – Night Drive – Vietnam Driving Tour](https://www.youtube.com/watch?v=ESAeLT-WZdY), kênh *Vietnam Silent Routes*.
Khi dùng lại phải ghi nguồn như trên. Không có clip tự quay, không có camera hành trình người thân. Video gốc không nằm trong gói.

| Clip | Bắt đầu | Loại cảnh | Điều kiện | Overlap |
|---|---|---|---|---|
| c01 | 00:05:01 | vạch rõ (vạch qua đường cuối clip) | đêm | |
| c02 | 00:08:34 | giao lộ có đèn | đêm | |
| c03 | 00:13:27 | hẻm – vạch mờ (phố hẹp, không vạch, xe máy đỗ) | đêm | **có** |
| c04 | 00:18:36 | nhiều biển (phố đông người) | đêm | |
| c05 | 00:20:16 | hẻm – vạch mờ (phố cửa hàng, không vạch) | đêm | |
| c06 | 00:26:28 | giao lộ có đèn (vạch qua đường, biển) | đêm | |
| c07 | 00:32:11 | vạch rõ (vạch đứt mờ, đèn trang trí) | đêm | |
| c08 | 00:36:34 | vạch rõ (dải phân cách, đèn xanh xa) | đêm | |
| c09 | 00:39:46 | nhiều biển (dưới đường sắt trên cao) | đêm | |
| c10 | 00:42:30 | giao lộ có đèn (cầu vượt, xe máy che kín làn) | đêm | **có** |

Đủ 4 loại cảnh bắt buộc: giao lộ có đèn 3 · vạch rõ 3 · hẻm/vạch mờ 2 · nhiều biển 2. Hạn chế: cả 10 clip cùng một video ban đêm.

## 3. Dùng cùng repo

1. Clone repo và giải nén gói vào **thư mục gốc của repo** (để có `frames/` cạnh `code/`):
   ```powershell
   git clone https://github.com/hoanghaidang1233/K2-L2-Day20-T015-XeBayTestNa
   cd K2-L2-Day20-T015-XeBayTestNa
   Expand-Archive $HOME\Downloads\XeBayTestNa_frames.zip -DestinationPath . -Force
   ```
2. Kiểm gói:
   ```powershell
   python code/check_dataset.py --team XeBayTestNa
   ```
   Kết quả đúng: `10 clip, 200 frame` và `OK: đạt QCD-25 / QCD-27`. Muốn so từng ảnh với `checksums_sha256.txt`:
   ```powershell
   Get-Content checksums_sha256.txt | ForEach-Object { $h, $f = $_ -split '  ', 2; if ((Get-FileHash $f -Algorithm SHA256).Hash -ne $h.ToUpper()) { "SAI: $f" } }
   ```
   Không in ra dòng nào là gói nguyên vẹn.
3. Xem nhãn trên ảnh: nhãn nằm trong `cvat_export/` của repo (CVAT for video 1.1). Tạo task trên CVAT máy mình và nạp nhãn:
   ```powershell
   python code/cvat_member.py --member TV1          # task Round 1 của một thành viên (xem assignments.csv)
   python code/cvat_review_upload.py                # Round 2 overlap + team-gold c03, c10
   ```
   Hoặc tạo task tay: tải 20 ảnh của một clip (sắp xếp theo tên) → Upload annotations → định dạng **CVAT 1.1** → chọn file XML cùng clip.
4. Tính lại số liệu trong báo cáo: xem lệnh trong `reports/iaa_report.md` và `reports/decision.md`
   (`code/iaa.py`, `code/qc_decide.py`; `code/test_metrics.py` kiểm code bằng ví dụ tính tay).

## 4. Tạo lại dữ liệu từ video gốc

Cần ffmpeg và yt-dlp. Chỉ tải đúng 10 đoạn, không tải cả video:
```powershell
python code/pick_segments.py "https://www.youtube.com/watch?v=ESAeLT-WZdY" --duration 2837 --channel "Vietnam Silent Routes" --licence "CC BY (Creative Commons Attribution)"
python code/cut_frames.py --team XeBayTestNa --pre-cut
```
Mỗi clip: `ffmpeg -ss <start> -i raw/cXX.mp4 -vf "fps=5,scale=1280:-2" -frames:v 20 -q:v 2 frames/cXX/XeBayTestNa_cXX_%03d.jpg`.
Ảnh tạo lại có thể khác vài bit (bản mã hoá của YouTube), nên mã SHA-256 có thể không khớp.

---
AI20K · Lab Ngày 20 · Nhóm T015 XeBayTestNa
