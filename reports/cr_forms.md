# Form đề xuất sửa guideline (Task 5) — nộp kèm gói của nhóm

Mỗi form theo đúng các cột của lab: `cr_id · team · proposer · evidence · current_rule · problem · proposed_rule · impact`.
Lớp không mở Google Form, nên file này là bản form chính thức của nhóm (nộp trong gói Drive).
`status / coach_note` do coach điền — **đã nộp, chờ coach duyệt**. Ảnh đính kèm phải làm mờ biển số, mặt người (QCD-26).
Đã áp vào guideline v1: **CR-01, CR-04, CR-05, CR-06**. CR-02, CR-03 còn mở (cần thêm bằng chứng).

---

## CR-T015-01 · Cụm đèn tín hiệu và ô đếm ngược (EC-01, EC-08)

| Cột | Nội dung |
|---|---|
| team / proposer | T015 XeBayTestNa / TV5 (Guideline owner) |
| evidence | c10 f001–f020 (overlap). Ảnh f014: cụm đèn mũi tên xanh + ô đếm ngược dưới cầu vượt. Số liệu: TV1, TV3 vẽ 1 box/cụm (box trung vị ~1 300 px², 6 track, 79–80 nhãn); TV2 vẽ từng bóng + ô đếm ngược riêng (~242 px², 11 track, 145 nhãn; 140/145 box nằm trong box của TV1). **F1 traffic_light TV1–TV2 = 0,330, TV2–TV3 = 0,356** (TV1–TV3 = 0,943) |
| current_rule | Guideline v0 mục 4.1 để ngỏ: "Đèn đếm ngược gộp chung bbox traffic_light hay bỏ qua?" |
| problem | Hai cách hiểu: (a) 1 bbox bao cả khung đèn; (b) mỗi bóng đèn / ô số là 1 bbox. Cách (b) làm số nhãn gấp ~1,8 lần và F1 giảm còn ~0,33 |
| proposed_rule | **Mỗi khung đèn tín hiệu (các bóng đỏ–vàng–xanh/mũi tên gắn chung một vỏ) = 1 bbox `traffic_light`**, bbox ôm sát vỏ khung. **Ô đếm ngược không gộp vào bbox và không gán** (Road v2.0 không có lớp cho nó). `color` = màu bóng đang sáng. Kiểm tra được: số bbox đèn trong 1 frame = số vỏ đèn nhìn thấy |
| impact | `traffic_light` trên c10: TV2 gộp 11 track → ~6 track (≈145 → ≈80 nhãn); TV1, TV3 thu bbox nếu đang ôm cả ô đếm ngược. Clip riêng có đếm ngược: c06 (f01–f08), c02 → kiểm lại khoảng 20 track |
| *Phương án thay thế* | *Ghi chú EC-08 của nhóm đề xuất gán riêng đèn và số đếm. Nếu nhóm chọn phương án này thì phải ghi rõ ô số gán lớp nào — Road v2.0 không có lớp countdown, nên dễ bị Reject* |

## CR-T015-04 · Biển quay lưng (EC-06)

| Cột | Nội dung |
|---|---|
| team / proposer | T015 XeBayTestNa / TV5 |
| evidence | c10 f005–f015: 2 biển tròn quay lưng ngay dưới đèn mũi tên (x≈465–540, y≈325–412, ảnh f010). TV1, TV3 giữ làm `traffic_sign` group=cam (3 track); TV2 xoá. **c10 traffic_sign: TV2 20 nhãn, TV1 62, TV3 60 → F1 TV1–TV2 = 0,488, TV2–TV3 = 0,421**. Mặt sau biển cũng có ở c09 f08–f15 |
| current_rule | v0 không nói tới biển quay lưng; mục 3 (vùng không gán) chỉ liệt kê overlay, bộ phận xe, nhiễu ống kính, vật < 12 px |
| problem | Người thì gán vì "là biển", người thì xoá vì không đọc được nội dung → không xác định được `group` |
| proposed_rule | **Biển chỉ thấy mặt sau (không thấy hình vẽ/chữ) không gán `traffic_sign`** — thêm vào mục 3 Vùng không gán. Biển nhìn nghiêng nhưng còn đọc được hình vẽ vẫn gán. Kiểm tra được: mọi bbox `traffic_sign` phải chọn được `group` từ hình vẽ |
| impact | c10: TV1 xoá ~3 track, TV3 xoá ~3 track (~40 nhãn mỗi người); c09 f08–f15: TV5 kiểm lại |

## CR-T015-05 · Biển điểm dừng xe buýt và bảng tuyến (EC-07)

| Cột | Nội dung |
|---|---|
| team / proposer | T015 XeBayTestNa / TV5 |
| evidence | c03 f011–f020 (overlap), ảnh f015: biển "Điểm dừng xe buýt" kèm bảng tuyến trên cột (x≈920–993, y≈315–379). TV3 giữ 2 track `traffic_sign` (15 nhãn); TV1, TV2 xoá. **F1 c03 TV1–TV3 = TV2–TV3 = 0,727** (TV1–TV2 = 1,000) |
| current_rule | v0 không nói tới biển điểm dừng xe buýt / bảng thông tin |
| problem | Không rõ biển điểm dừng xe buýt (biển chỉ dẫn trong QCVN 41) có thuộc `traffic_sign` không, và bảng thông tin tuyến thuần chữ có gán không |
| proposed_rule | **Biển hiệu điểm dừng xe buýt và bảng thông tin tuyến/lịch trình → không gán `traffic_sign`**, đưa vào vùng không gán (biển hiệu của dịch vụ xe buýt, không điều khiển giao thông). *Nháp đầu đề xuất gán `chi_dan`; nhóm chốt không gán sau khi kiểm gold c03.* |
| impact | c03: TV3 xoá 2 track (15 nhãn) — đã làm ở Round 2; TV1, TV2 không đổi. Kiểm thêm c04, c05 (phố có điểm dừng) |

## CR-T015-06 · `drivable` không bị khoét bởi xe đang chạy (EC-04)

| Cột | Nội dung |
|---|---|
| team / proposer | T015 XeBayTestNa / TV1 (Data lead) |
| evidence | Mọi clip: polygon `drivable` của SAM 3 bị khoét đúng hình xe máy/ô tô đang chạy (function tô vật thể ưu tiên hơn mặt đường). Cả 3 người giữ nguyên → F1 drivable = 1,000 nhưng vùng xe chạy được bị thiếu. Ảnh c02 f005, f013 |
| current_rule | v0 mục 4.4 để ngỏ: "cắt vòng tránh xe đỗ cố định hay phủ xuyên qua xe đang lưu thông?" |
| problem | Đồng thuận cao vì cùng giữ lỗi của model, không phải vì quy tắc rõ |
| proposed_rule | **`drivable` phủ cả phần mặt đường bị xe/người đang di chuyển che (vẽ xuyên qua); chỉ cắt bỏ xe đỗ cố định, hàng quán lấn lề, dải phân cách.** Polygon là 1 vùng liền theo mép đường/bó vỉa |
| impact | `drivable` trên cả 10 clip (10 track, 200 nhãn) phải sửa ở Round 2 — sửa ở keyframe f001, f010, f020 rồi nội suy |

## CR-T015-02 · Vạch làn mờ / bị che (EC-02) — *cần bằng chứng*

Chưa đủ bằng chứng: **Round 1 không ai vẽ `lane`** (0 track trên 14 file) nên chưa có bất đồng đo được. Gửi sau khi Round 2 có lane trên c07, c10.
Đề xuất dự kiến: chỉ vẽ đoạn vạch nhìn thấy ≥ 50% chiều dài trong frame; bị che > 3 frame liên tiếp thì kết thúc track, hiện lại mở track mới.

## CR-T015-03 · Biển phụ dưới biển chính (EC-03) — *cần bằng chứng*

c09 chỉ có 1 người gán (TV5) nên chưa có bất đồng đo được. Đề xuất dự kiến: biển phụ vẽ bbox riêng `group = phu` kể cả khi nền đỏ chữ trắng.

---

**Không cần form** (loại A — người gán sai, guideline v0 đã đúng): EC-09, EC-10, **EC-12** (màu đèn để `unknown` dù nhìn rõ — quy tắc 5 của v0 đã yêu cầu).
