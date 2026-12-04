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

## v1 — Round 2 (quy tắc v1 áp bằng code + sửa tay trên CVAT)

Cách làm Round 2:
1. `code/round2_auto.py` áp quy tắc v1 lên file Round 1 của từng người → `cvat_export/round2_auto/*_r2auto.xml`:
   - **CR-T015-01**: box `traffic_light` cùng frame chạm nhau / cách nhau < 25 % cạnh box nhỏ → gộp thành 1 box cụm đèn, nối lại track.
   - **`color`**: đọc từ điểm ảnh (HSV: điểm sáng + bão hoà → đỏ / vàng / xanh, quá ít → `unknown`), làm mượt đa số 3 frame/track.
2. Nạp lên CVAT (`code/cvat_review_upload.py`), **kiểm và sửa tay**, rồi tải về (`--export`). Những gì đã sửa tay:
   - c10 TV2: sửa box đèn còn tách bóng (128 → 112 nhãn, 20 nhãn đổi hình).
   - c03 TV3: xoá 2 track biển điểm dừng xe buýt + bảng tuyến (15 nhãn).
   - Không sửa: `group` biển, CR-04 (biển quay lưng của TV1/TV3 ở c10 vẫn còn), `lane`/`crosswalk` vẫn chưa vẽ.

| Chỉ số | v0 (Round 1) | v1 (Round 2) |
|---|---|---|
| F1 trung bình 3 cặp | 0,645 (TV1–TV2 0,503 · TV1–TV3 0,931 · TV2–TV3 0,500) | **0,700** (TV1–TV2 0,559 · TV1–TV3 0,974 · TV2–TV3 0,566) |
| F1 `traffic_light` (TB 3 cặp) | 0,543 | 0,587 (0,400 · 0,952 · 0,409) |
| F1 `traffic_sign` (TB 3 cặp) | 0,595 | 0,657 (0,488 · 0,984 · 0,500) |
| Kappa `color` (TV1–TV2) | 0,000 | 1,000 ⚠️ *màu do máy điền cho cả hai người từ cùng điểm ảnh → kappa 1 là đương nhiên, không đo được người* |
| Độ lệch đường vạch (px) | — (chưa vẽ lane) | — (chưa vẽ lane) |
| ID switch (tổng 3 cặp) | 8 | 2 |
| Flicker (tổng) | 5 (TV2) | 0 |

Đọc kết quả: TV1–TV3 gần như trùng (0,974). TV2 vẫn lệch vì (1) còn box theo bóng đèn ở nhiều frame — đèn 0,40;
(2) TV2 đã bỏ 2 biển quay lưng đúng CR-04 nhưng TV1, TV3 chưa bỏ — biển 0,49–0,50. Nới ngưỡng gộp tự động lên 60 % thì gộp nhầm
2 cụm đèn chồng nhau ở c10 f001 và F1 giảm, nên giữ 25 %. Muốn TV2 ↔ người khác ≥ 0,8 cần sửa tay nốt đèn của TV2 và xoá biển quay lưng ở TV1, TV3.

## Team-gold (c03, c10) và F1 từng người so với gold

Lập bằng `code/make_gold.py` (từ 3 file `_r2auto`, mỗi frame × lớp gom nhãn khớp nhau IoU ≥ 0,5; cụm có **≥ 2/3 người** vẽ thì vào gold,
box = trung bình, thuộc tính = đa số; c10 bỏ 2 biển quay lưng theo CR-T015-04: `--drop 3 --drop 4`), rồi **kiểm trên CVAT** và tải về:
c03 chỉ còn `drivable` (đã xoá track biển xe buýt), c10 giữ nguyên. Gold: c03 1 track / 20 nhãn, c10 8 track / 112 nhãn.
File: `cvat_export/XeBayTestNa_c03_gold.xml`, `XeBayTestNa_c10_gold.xml`.

| Người | F1 so với gold — Round 1 | F1 so với gold — Round 2 | Ghi chú |
|---|---|---|---|
| TV1 | 0,824 | 0,847 | đèn 0,966; thừa 2 biển quay lưng (biển 0,488) |
| TV2 | 0,552 | 0,651 | biển 1,000; đèn 0,424 vì còn box theo bóng |
| TV3 | 0,801 | 0,863 | đèn 0,986; thừa 2 biển quay lưng (biển 0,500) |

Gold lập từ chính nhãn của 3 người nên F1 so với gold cao hơn thực tế.
