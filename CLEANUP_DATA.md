# Gỡ dữ liệu ảnh khỏi GitHub — làm khi nhóm đã xong hết

> **Trạng thái (2026-12-04):** đã làm bước 1, 2, 4 — zip đã kiểm (211 ảnh khớp SHA-256) và để trên Drive: <https://drive.google.com/file/d/1PENu3Ir4z0qDJkQzGRUbxk7jU6ihbAgN/view?usp=drive_link>. Còn bước 3 (ảnh vẫn nằm trong các commit cũ).

Trong lúc làm lab, `frames/` (200 frame + 10 contact sheet) và `contact_sheet.jpg` được để trên GitHub cho cả nhóm
dùng chung. Khi đã xong Round 2, QC, present, làm theo các bước dưới. Người làm: **TV1 (Data lead)**.

## 1. Đảm bảo bản Drive đầy đủ

- Up `XeBayTestNa_frames.zip` (211 ảnh, ~36 MB) lên thư mục Drive của nhóm. Tạo lại nếu ảnh có thay đổi:
  ```powershell
  Compress-Archive -Path frames, contact_sheet.jpg -DestinationPath XeBayTestNa_frames.zip -Force
  ```
- Kiểm tra trên Drive giải nén ra đủ `frames/c01 … c10`, mỗi thư mục 20 ảnh.

## 2. Gỡ ảnh khỏi phiên bản mới nhất

```powershell
git rm -r --cached frames contact_sheet.jpg
Add-Content .gitignore "`nframes/`ncontact_sheet.jpg`n*.jpg`n*.png`n*.zip"
git add .gitignore
git commit -m "Gỡ dữ liệu ảnh khỏi GitHub (bản lưu trên Drive)"
git push
```

Ảnh trên máy vẫn còn (chỉ bỏ khỏi git).

## 3. Xoá ảnh khỏi lịch sử git (nếu repo để công khai)

Bước 2 không xoá ảnh trong các commit cũ. Chọn **một** cách:

- **Chuyển repo sang Private** (đơn giản, không ảnh hưởng ai): GitHub → Settings → General → Danger Zone → Change visibility.
- **Viết lại lịch sử** (xoá triệt để, không hoàn tác được; cả nhóm phải clone lại sau đó):
  ```powershell
  pip install git-filter-repo
  git filter-repo --path frames --path contact_sheet.jpg --invert-paths --force
  git remote add origin https://github.com/hoanghaidang1233/K2-L2-Day20-T015-XeBayTestNa
  git push --force origin main
  ```
  Báo cả nhóm **xoá bản clone cũ và clone lại** — nếu ai push từ bản cũ, ảnh sẽ quay lại.

## 4. Cập nhật tài liệu

- `README.md` dòng cảnh báo đầu trang: đổi "tạm để trên GitHub" thành "không có trên GitHub, tải từ Drive".
- `HUONG_DAN_GAN_NHAN.md` mục 1: bước `Expand-Archive` thành bắt buộc.
