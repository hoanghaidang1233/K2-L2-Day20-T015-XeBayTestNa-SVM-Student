# Hướng dẫn gán nhãn trên máy của bạn

Mỗi người chạy CVAT **trên máy mình**, lấy dữ liệu từ repo này (200 frame + pre-label SAM 3 + phân công).
Không cần mạng chung. Việc của bạn nằm trong [`assignments.csv`](assignments.csv): tìm mã của bạn (TV1 … TV5).

| Mã | Vai | Task (làm theo thứ tự) |
|---|---|---|
| TV1 | Data lead + Annotator 1 | c03_ann1 → c10_ann1 → c02 → c01 |
| TV2 | Annotator 2 | c03_ann2 → c10_ann2 → c04 → c05 |
| TV3 | Annotator 3 | c03_ann3 → c10_ann3 → c06 → c07 |
| TV4 | Reviewer | c08 |
| TV5 | Guideline owner | c09 |

## 0. Cài một lần (bỏ qua nếu đã có)

- Docker Desktop, Git, Python 3.10+.
- CVAT: <https://docs.cvat.ai/docs/administration/basics/installation/>
  ```powershell
  git clone https://github.com/cvat-ai/cvat
  cd cvat
  docker compose up -d
  docker exec -it cvat_server bash -ic "python3 ~/manage.py createsuperuser"
  ```
  Mở <http://localhost:8080> và đăng nhập bằng tài khoản vừa tạo. Không cần SAM 3: pre-label đã có sẵn trong repo.
- Thư viện Python:
  ```powershell
  pip install cvat-sdk numpy pillow
  ```

## 1. Lấy dữ liệu và tạo task của bạn

```powershell
git clone https://github.com/hoanghaidang1233/K2-L2-Day20-T015-XeBayTestNa
cd K2-L2-Day20-T015-XeBayTestNa
python code/cvat_member.py --member TV2 --dry-run
python code/cvat_member.py --member TV2
```

> **Bắt buộc:** ảnh (`frames/`) không có trên GitHub. Tải [`XeBayTestNa_frames.zip`](https://drive.google.com/file/d/1PENu3Ir4z0qDJkQzGRUbxk7jU6ihbAgN/view?usp=drive_link) từ Drive rồi giải nén
> vào thư mục gốc của repo trước khi chạy:
> `Expand-Archive $HOME\Downloads\XeBayTestNa_frames.zip -DestinationPath .`

Thay `TV2` bằng mã của bạn. Lệnh thứ ba hỏi tài khoản CVAT **trên máy bạn**, rồi tạo project
`XeBayTestNa_Road` (5 lớp nhãn) và các task của bạn, mỗi task đã có sẵn pre-label SAM 3.
Chạy lại không sao: task đã có thì giữ nguyên nhãn.

## 2. Gán nhãn (Round 1, 30′)

Đọc [`guideline/guideline_v0.pdf`](guideline/guideline_v0.pdf) trước.

1. **Overlap trước** (c03 rồi c10), **không trao đổi với ai** cho đến Task 5.
2. Với mỗi track pre-label: **giữ** nếu đúng · **sửa** hình/thuộc tính nếu lệch · **xoá** nếu sai
   (biển số xe, đèn trang trí, đèn đếm ngược → xem EC-01).
3. Đặt thuộc tính: **màu đèn** (pre-label để `unknown`) và **nhóm biển** (pre-label để `cam`, sửa cho đúng).
4. **Vẽ tay** những gì SAM 3 không có: `lane` (polyline), `crosswalk` (polygon), đèn/biển bị bỏ sót.
5. Vẽ ở keyframe rồi để CVAT nội suy; chỉ sửa frame bị lệch. Bị xe che → giữ ID, bật `occluded`.
6. Ghi **ít nhất 2 chỗ bạn đã sửa** pre-label và mọi chỗ phân vân vào
   [`reports/edge_cases.csv`](reports/edge_cases.csv) (clip, frame, cách bạn gán).

## 3. Xuất kết quả và nộp

```powershell
python code/cvat_member.py --member TVx --export   (x là số mã thành viên)
git pull
git add cvat_export reports/edge_cases.csv
git commit -m "Round 1: nhãn của TV2"
git push
```

`--export` ghi file `cvat_export/XeBayTestNa_<clip>_ann<N>.xml` đúng tên lab yêu cầu.
Push xong báo nhóm để chạy đo đồng thuận (`code/iaa.py`).
