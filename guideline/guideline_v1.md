# GUIDELINE GÁN NHÃN VIDEO ROAD v1 — NHÓM T015 (XeBayTestNa)

**Khóa:** AI20K · Lab Ngày 20 (Xưởng nhãn video Road/SVM) | **Phiên bản:** `v1` (từ v0 + CR-T015-01, 04, 05, 06 — nhóm chốt) | **Chuẩn tham chiếu:** Guideline Road v2.0 & QCVN 41  
**Phạm vi dữ liệu:** 10 clip giao thông Việt Nam × 20 frame (5 fps, 4 s/clip, rộng 1280 px) = **200 frame** (2 overlap clip + 8 clip riêng).

---

## 1. Lớp nhãn đã chọn (5/9 lớp từ Road v2.0) & Lý do

> **Nguyên tắc chung:** Chỉ gán **phần tử đường**. **Không gán** xe máy, ô tô, xe buýt, xe tải, người đi bộ, người đi xe đạp. Khi phương tiện/người che phần tử đường, đánh dấu thuộc tính `occluded = true`.

| # | Lớp nhãn | Hình vẽ | Thuộc tính bắt buộc | Lý do chọn theo dữ liệu nhóm (10 clip) |
|---|---|---|---|---|
| 1 | `lane` | Polyline | `color` (`white`/`yellow`), `style` (`solid`/`dashed`/`double`), `occluded` (`true`/`false`) | Phủ các đoạn đường lớn có vạch rõ (`3/10` clip: c01, c07, c08) và kiểm soát độ lệch vạch ≤ 5 px. |
| 2 | `drivable` | Polygon | `occluded` (`true`/`false`) | Phủ các đoạn hẻm nhỏ, vạch mờ hoặc không có vạch (`2/10` clip: c03, c05) — xác định vùng xe chạy được. |
| 3 | `traffic_light` | BBox | `color` (`red`/`yellow`/`green`/`off`/`unknown`), `occluded` (`true`/`false`) | Bắt buộc cho các đoạn giao lộ có đèn (`3/10` clip: c02, c06, c10 — c10 là overlap clip) và theo dõi lỗi `flicker` màu đèn. |
| 4 | `traffic_sign` | BBox | `group` (`cam`/`nguy_hiem`/`hieu_lenh`/`chi_dan`/`phu`), `occluded` (`true`/`false`) | Phủ các đoạn nhiều biển báo (`2/10` clip: c04, c09), đặc trưng giao thông VN (biển cũ/mới, biển phụ). |
| 5 | `crosswalk` | Polygon | `occluded` (`true`/`false`) | Xuất hiện tập trung tại giao lộ đô thị (`3/10` clip: c01, c02, c06), giúp đo ổn định polygon trên chuỗi frame. |

*4 lớp không chọn ở v0 (`road_curb`, `stop_line`, `road_arrow`, `road_text`):* xuất hiện không đồng đều trên 10 clip của nhóm hoặc thường bị xe máy che khuất hoàn toàn; ưu tiên tập trung chất lượng cho 5 lớp cốt lõi trên. Cả 10 clip là **cảnh đêm** (đèn đường, biển hiệu phản chiếu trên mặt đường ướt), nên vạch làn nhìn chung mờ hơn ban ngày — lý do chọn `drivable` song song với `lane`. *(Số liệu `x/10` lấy từ `sources.csv` và `contact_sheet.jpg`.)*

---

## 2. Năm quy tắc bắt buộc cho gán nhãn video (CVAT Tracks)

1. **Giữ ID xuyên suốt (Track Consistency – `QCV-21`, `QCV-23`):** Mỗi phần tử đường mang **1 ID duy nhất** suốt thời gian xuất hiện trong clip; không gộp 2 vật vào 1 ID. Vẽ ở **keyframe** rồi dùng tính năng nội suy (interpolation) của CVAT; chỉ chỉnh frame bị lệch > 5 px (polyline) hoặc giật > 10 px giữa 2 frame liền nhau.
2. **Xử lý khi bị xe máy/phương tiện che khuất (Occlusion):** Nếu vật bị che một phần nhưng vẫn nhận ra liên tục thì giữ nguyên ID và đặt `occluded = true`. Nếu bị che hoàn toàn **≤ 3 frame liên tiếp** (≤ 0,6 s) rồi hiện lại đúng vị trí cũ thì nối giữ ID cũ (bật `outside = 1` ở các frame bị che khuất hoàn toàn rồi bật lại).
3. **Khi nào kết thúc một track (`QCV-24`):** Kết thúc track (`outside = 1`) ngay tại frame đầu tiên vật ra khỏi khung hình, đi vào vùng không gán, hoặc bị che khuất hoàn toàn **> 3 frame liên tiếp** không còn thấy dấu vết.
4. **Khi nào mở track mới:** Tạo ID mới khi: (a) vật mới đi vào khung hình; (b) vạch làn thay đổi cấu trúc rõ qua giao lộ không nối tiếp; hoặc (c) vật hiện lại sau khi bị che hoàn toàn > 3 frame và không chắc chắn là cùng vật cũ *(ghi ngay vào `edge_cases.csv`)*.
5. **Đổi thuộc tính theo thời gian – Chống flicker (`QCV-22`):** Chỉ đổi thuộc tính (`color` đèn, `style` vạch, `occluded`) **đúng tại frame thực tế thay đổi**. Không để thuộc tính nhảy qua lại giữa 2 frame liền nhau. Nếu đèn quá chói/mờ không đọc rõ màu thì đặt `color = unknown`, không đoán.

---

## 3. Vùng không gán (Ignore Regions)

- **Chữ in trên hình (Overlay):** Giờ, ngày tháng, tốc độ, logo camera, toạ độ GPS cố định ở góc/mép ảnh *(che toạ độ GPS khi đưa ảnh ra ngoài nhóm theo `QCD-26`)*.
- **Bộ phận xe quay:** Nắp capo ô tô, gương chiếu hậu, cần gạt nước, đầu xe/kính chắn gió của xe gắn camera.
- **Nhiễu ống kính/môi trường:** Vết bẩn cố định, giọt nước mưa lớn trên kính, vùng chói nắng trắng xoá mất chi tiết.
- **v1 · Biển quay lưng** (CR-T015-04): chỉ thấy mặt sau, không thấy hình vẽ/chữ → không gán `traffic_sign`.
- **v1 · Biển điểm dừng xe buýt và bảng tuyến** (CR-T015-05): biển hiệu dịch vụ xe buýt, không điều khiển giao thông → không gán `traffic_sign`.
- **Vật quá nhỏ/quá xa:** Biển báo hoặc đèn ở đường chân trời có cạnh nhỏ hơn `12 px`, không thể nhận diện màu hoặc nhóm biển.

---

## 4. Danh sách ca còn chưa rõ (Open Edge Cases — cần chốt sau gán thử & Task 5)

1. **Đèn đếm ngược (countdown timer)** gắn cạnh cụm đèn tín hiệu: gộp chung vào khung `traffic_light` hay bỏ qua không gán?
2. **Vạch làn mờ > 50% hoặc bị xe máy che kéo dài:** ngưỡng mờ nào thì bỏ qua không vẽ; bị che bao nhiêu frame thì nên mở track mới thay vì giữ ID cũ?
3. **Biển báo phụ** (nền trắng chữ đen) treo ngay dưới biển chính: vẽ khung `traffic_sign` (`group = phu`) riêng hay gộp chung 1 khung với biển chính?
4. **Vùng `drivable` ở hẻm nhỏ không vạch / có xe đỗ lấn lề:** polygon có cắt vòng tránh xe đang đỗ cố định và hàng quán lấn lề, hay phủ xuyên qua xe đang lưu thông?
5. **Đèn giao thông của hướng cắt ngang** tại ngã tư (xoay ngang/quay lưng): chỉ gán đèn dành cho hướng xe mình chạy hay gán mọi đèn thấy rõ mặt trước?

---

## 5. Quy trình gán thử 3 frame (Hoàn thành Task 1)

- Mỗi thành viên gán thử **1 frame khác nhau** trong CVAT theo bản `v0` này (ưu tiên chọn frame khó từ 2 overlap clip: giao lộ có đèn & đoạn vạch mờ/xe máy che).
- Mọi điểm phân vân hoặc hiểu khác nhau ghi ngay vào [`reports/edge_cases.csv`](../reports/edge_cases.csv) (**≥ 3 dòng** ở Task 1, nâng lên **≥ 5 ca** và gửi **≥ 3 form** ở Task 5).


---

## 6. Thay đổi so với v0 (nhóm chốt — xem [`changelog.md`](changelog.md))

| Mã form | Mục | Quy tắc mới | Trạng thái |
|---|---|---|---|
| CR-T015-01 | 1 · `traffic_light`, 4.1 | **Mỗi vỏ đèn tín hiệu (các bóng đỏ–vàng–xanh/mũi tên chung một vỏ) = 1 bbox** ôm sát vỏ. **Ô đếm ngược không gộp vào bbox và không gán.** `color` = màu bóng đang sáng; `unknown` chỉ khi không đọc được màu | nhóm chốt |
| CR-T015-04 | 3 · Vùng không gán | **Biển chỉ thấy mặt sau** (không thấy hình vẽ/chữ) → không gán `traffic_sign` | nhóm chốt |
| CR-T015-05 | 3 · Vùng không gán | **Biển điểm dừng xe buýt và bảng thông tin tuyến** → không gán `traffic_sign` (biển hiệu của dịch vụ xe buýt, không điều khiển giao thông) | nhóm chốt |
| CR-T015-06 | 1 · `drivable`, 4.4 | **`drivable` phủ xuyên qua xe/người đang di chuyển**; chỉ cắt bỏ xe đỗ cố định, hàng quán lấn lề, dải phân cách | nhóm chốt |

### Nhắc lại từ v0 (lỗi loại A ở Round 1, không đổi quy tắc)

- **Bắt buộc điền thuộc tính**: `traffic_light.color` (Round 1: 6/7 file có đèn để toàn bộ `unknown`; chỉ c10_ann2 điền `green`) và `traffic_sign.group` (Round 1: 9/10 file có biển để toàn bộ mặc định `cam`; chỉ c04_ann2 đổi `chi_dan`).
- **`lane` và `crosswalk` là lớp chính, phải vẽ tay** — SAM 3 không tạo được; Round 1 có 0 track trên cả 14 file.
