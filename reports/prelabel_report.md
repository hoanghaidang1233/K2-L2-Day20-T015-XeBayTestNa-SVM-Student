# Báo cáo pre-label (Task 2) — Nhóm T015 XeBayTestNa

## Model đã dùng

| Mục | Giá trị |
|---|---|
| Model | **SAM 3** (facebookresearch/sam3), text prompt, chạy dạng nuclio function `pth-facebookresearch-sam3` trên CVAT 2.83 (GPU RTX 3050 4 GB, ~6 s/frame) |
| Script | [`code/prelabel_sam3.py`](../code/prelabel_sam3.py): gọi SAM 3 từng frame → nối thành track → CVAT for video 1.1 |
| Prompt → lớp | `traffic light` → `traffic_light` (box = bbox của mask) · `traffic sign` → `traffic_sign` (box) · `road` → `drivable` (polygon, rút gọn ε = 3 px) |
| Không có pre-label | `lane` (SAM 3 chỉ trả mask, không ra polyline) · `crosswalk` (không có trong danh sách prompt của function) → **vẽ tay** |
| Thuộc tính | Không có: đèn để `color = unknown`, biển để `group = cam` (mặc định) → người gán phải điền |
| Nối track | Dự đoán vị trí theo vận tốc, ghép theo khoảng cách tâm / cỡ box < 1,0 (IoU giữa 2 frame chỉ ~0,3 vì xe chạy) · mất ≤ 3 frame vẫn giữ ID · bỏ track chỉ có 1 frame |
| Phạm vi | Cả 10 clip / 200 frame → 105 track (10 drivable, 47 traffic_light, 48 traffic_sign); 100 phát hiện 1-frame bị bỏ như nhiễu |

## Đánh giá trên clip c02 (giao lộ có đèn, 10 track đầu — theo yêu cầu lab)

`python code/prelabel_eval.py cvat_export/XeBayTestNa_c02_prelabel.xml cvat_export/XeBayTestNa_c02_ann1.xml --limit 10`

| Giữ | Sửa | Xoá | Bỏ sót | ID switch trước sửa |
|---|---|---|---|---|
| **7 (70%)** | **2 (20%)** | **1 (10%)** | **2** | **0** |

| Track pre-label | Lớp | Kết luận |
|---|---|---|
| 0 | `drivable` | giữ |
| 1, 3, 4 | `traffic_sign` | giữ |
| 2, 9 | `traffic_sign` | sửa |
| 5 | `traffic_sign` | xoá |
| 6, 7, 8 | `traffic_light` | giữ |

Toàn bộ 19 track của c02: giữ 13 (68%) · sửa 4 (21%) · xoá 2 (11%) · bỏ sót 2.

## Toàn bộ dữ liệu Round 1 (pre-label so với bản người gán)

| File | Giữ | Sửa | Xoá | Bỏ sót | ID switch |
|---|---|---|---|---|---|
| c01_ann1 | 2 (100%) | 0 | 0 | 1 | 0 |
| c02_ann1 | 13 (68%) | 4 (21%) | 2 (11%) | 2 | 0 |
| c03_ann1 | 1 (33%) | 0 | 2 (67%) | 0 | 0 |
| c03_ann2 | 1 (33%) | 0 | 2 (67%) | 0 | 0 |
| c03_ann3 | 3 (100%) | 0 | 0 | 0 | 0 |
| c04_ann2 | 1 (33%) | 1 (33%) | 1 (33%) | 0 | 0 |
| c05_ann2 | 1 (100%) | 0 | 0 | 0 | 0 |
| c06_ann3 | 16 (80%) | 3 (15%) | 1 (5%) | 1 | 0 |
| c07_ann3 | 1 (17%) | 3 (50%) | 2 (33%) | 1 | 1 |
| c08_ann4 | 20 (100%) | 0 | 0 | 0 | 0 |
| c09_ann5 | 8 (67%) | 3 (25%) | 1 (8%) | 0 | 0 |
| c10_ann1 | 3 (16%) | 5 (26%) | 11 (58%) | 4 | 3 |
| c10_ann2 | 3 (16%) | 5 (26%) | 11 (58%) | 5 | 1 |
| c10_ann3 | 5 (26%) | 3 (16%) | 11 (58%) | 3 | 3 |

- **SAM 3 tốt ở giao lộ có biển/đèn rõ** (c02, c06, c09: giữ 67–80%).
- **SAM 3 kém ở c10** (giao lộ dưới cầu vượt, xe máy che kín): cả 3 người gán đều xoá 11/19 track (58%) và vẽ thêm 3–5 track.
- **Hẻm/phố không vạch** (c01, c03, c04, c05): SAM 3 gần như chỉ ra `drivable`, rất ít biển.
- ⚠️ **c08 (100% giữ), c01, c05, c03_ann3: tỉ lệ sửa = 0.** Lab cảnh báo đây thường là dấu hiệu chưa xem kỹ từng track → Reviewer kiểm lại ở Task 6.

## 3 chỗ model bỏ sót (đã đưa vào edge case / QC)

1. **Đèn tín hiệu nhỏ, xa hoặc bị cây che** — c02 track 13 (f014–f018, box 38×37 px tại x≈557, y≈122) và track 18 (f001–f003, 31×27 px ở mép phải); c06 track 19 (f001–f020, 32×32 px) có mặt cả clip nhưng SAM 3 không phát hiện.
2. **Biển báo nhỏ ở mép hình / bị che một phần** — c01 track 2 (f001–f008, 30×15 px); c10 3 biển (track 3, 7, 10) người gán vẽ thêm.
3. **`lane` và `crosswalk` hoàn toàn không có** — SAM 3 (text prompt → mask) không tạo được polyline vạch làn, và function không có prompt `crosswalk`. Đây là 2/5 lớp của guideline v0.

Ngoài bỏ sót, SAM 3 còn **nhận nhầm**: biển số xe buýt / bảng tuyến xe buýt → `traffic_sign` (EC-07), đèn trang trí trên toà nhà → `traffic_light`, và **đèn đếm ngược** được gộp vào cụm đèn (EC-01, EC-08). `drivable` bị khoét bỏ phần xe đang chạy vì function tô vật thể ưu tiên hơn mặt đường (EC-04).

## Chốt pre-label cho Round 1

Dùng SAM 3 cho `traffic_light`, `traffic_sign`, `drivable` trên cả 10 clip vì giữ được 67–80% track ở giao lộ và ID ổn định (ID switch trước sửa = 0 trên c02).
`lane`, `crosswalk` và mọi thuộc tính (màu đèn, nhóm biển) phải gán tay vì SAM 3 không hỗ trợ.
