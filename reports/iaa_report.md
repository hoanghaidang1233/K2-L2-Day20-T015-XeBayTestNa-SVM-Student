# Báo cáo đồng thuận (Task 4 / Task 6) — Nhóm T015 XeBayTestNa

Overlap clip: **c03** (hẻm, không vạch, xe máy đỗ) và **c10** (giao lộ có đèn dưới cầu vượt, xe máy che kín làn).
Người gán: TV1 (ann1), TV2 (ann2), TV3 (ann3) — gán độc lập trên CVAT của từng máy, cùng pre-label SAM 3.

Cách đo ([`code/iaa.py`](../code/iaa.py)): ghép nhãn 1–1 theo từng frame và lớp (box/polygon IoU ≥ 0,5; polyline khoảng cách TB ≤ 15 px);
precision = khớp / nhãn của A, recall = khớp / nhãn của B; kappa trên các cặp đã ghép; ID switch = số lần
một track đổi track ghép cặp ở bên kia; flicker = thuộc tính đổi rồi quay lại trong ≤ 2 frame.

```powershell
python code/iaa.py --pair cvat_export/XeBayTestNa_c03_ann1.xml cvat_export/XeBayTestNa_c03_ann2.xml `
                   --pair cvat_export/XeBayTestNa_c10_ann1.xml cvat_export/XeBayTestNa_c10_ann2.xml
```

## v0 — Round 1 (guideline v0)

### F1 theo cặp người gán (gộp c03 + c10)

| Cặp | drivable | traffic_light | traffic_sign | **F1 tổng** | ID switch | Flicker (A / B) |
|---|---|---|---|---|---|---|
| TV1 – TV2 | 1,000 | 0,330 | 0,488 | **0,503** | 0 | 0 / 5 |
| TV1 – TV3 | 1,000 | 0,943 | 0,876 | **0,931** | 4 | 0 / 0 |
| TV2 – TV3 | 1,000 | 0,356 | 0,421 | **0,500** | 4 | 5 / 0 |
| **Trung bình 3 cặp** | 1,000 | 0,543 | 0,595 | **0,645** | 2,7 | — |

### F1 theo clip

| Clip | TV1 – TV2 | TV1 – TV3 | TV2 – TV3 |
|---|---|---|---|
| c03 | 1,000 | 0,727 | 0,727 |
| c10 | 0,445 | 0,966 | 0,464 |

### Số nhãn mỗi người (track × frame)

| Clip / lớp | TV1 | TV2 | TV3 |
|---|---|---|---|
| c03 `drivable` | 20 | 20 | 20 |
| c03 `traffic_sign` | 0 | 0 | 15 |
| c10 `drivable` | 20 | 20 | 20 |
| c10 `traffic_light` | 79 (6 track) | **145 (11 track)** | 80 (6 track) |
| c10 `traffic_sign` | 62 (5 track) | **20 (1 track)** | 60 (4 track) |
| `lane`, `crosswalk` | 0 | 0 | 0 |

### Cohen's kappa (thuộc tính trên các cặp đã ghép)

| Cặp | `traffic_light.color` | `traffic_sign.group` | `occluded` |
|---|---|---|---|
| TV1 – TV2 | **0,000** ❌ (37 cặp) | 1,000 (20) | 1,000 |
| TV1 – TV3 | 1,000* (75) | 1,000* (60) | 1,000 |
| TV2 – TV3 | **0,000** ❌ (40) | 1,000* (20) | 1,000 |

\* **Kappa = 1 không có nghĩa là tốt**: TV1 và TV3 để `color = unknown` cho 100% đèn và mọi người để `group = cam`
(giá trị mặc định của pre-label) — hai người "đồng ý" vì đều chưa điền. Chỉ TV2 điền màu đèn (109 nhãn `green`).

### Độ lệch đường vạch

Chưa đo được: **không ai vẽ `lane`** trên overlap clip (0 cặp polyline).

## 3 chỗ đồng thuận thấp nhất (đưa vào Task 5)

| # | Chỗ | Số liệu | Nguyên nhân (đã kiểm trên XML) | Loại | Edge case |
|---|---|---|---|---|---|
| 1 | c10 `traffic_light`, f014–f020 | F1 TV2 với TV1/TV3 = 0,33–0,36; 8–9 nhãn không khớp mỗi frame | TV2 **tách mỗi cụm đèn thành từng bóng + ô đếm ngược** (box trung vị 242 px² so với ~1 300 px²); 140/145 box của TV2 nằm gọn trong box của TV1 | **B** | EC-01, EC-08 |
| 2 | c10 `traffic_light.color` | kappa = 0,00 | TV1, TV3 để `unknown`; TV2 điền `green` | **A** (bỏ trống thuộc tính bắt buộc) | — |
| 3 | c10 `traffic_sign` | TV2 20 nhãn so với 60–62; F1 0,42–0,49 | TV2 xoá 3 track mà TV1, TV3 giữ: 2 biển tròn **quay lưng** ngay dưới đèn mũi tên (x≈400–540, y≈326–412; đã xem ảnh f010) | **B** | EC-06 |

Thêm: c03 `traffic_sign` — chỉ TV3 giữ 2 track (biển điểm dừng xe buýt kèm bảng tuyến, x≈920–993; đã xem ảnh f015) → F1 0,727 với hai người còn lại → **B**, EC-07.
`drivable` F1 = 1,000 ở mọi cặp vì **cả 3 người giữ nguyên polygon của SAM 3** (không ai sửa) — đồng thuận cao nhưng chưa chắc đúng (EC-04).

## v1 — Round 2 (guideline v1)

*Điền sau Round 2: chạy lại đúng lệnh trên với file Round 2 / team-gold.*

| Chỉ số | v0 | v1 |
|---|---|---|
| F1 trung bình 3 cặp | 0,645 | … |
| F1 `traffic_light` | 0,543 | … |
| F1 `traffic_sign` | 0,595 | … |
| Kappa `color` (TV1–TV2) | 0,000 | … |
| Độ lệch đường vạch (px) | — (chưa vẽ lane) | … |
| ID switch (tổng 3 cặp) | 8 | … |
| Flicker (tổng) | 5 | … |
