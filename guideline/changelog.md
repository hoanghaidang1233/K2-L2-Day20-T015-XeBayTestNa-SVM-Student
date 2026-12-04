# Nhật ký thay đổi Guideline — Nhóm T015 (XeBayTestNa)

> Quy tắc: Mọi thay đổi từ `v0` sang `v1` đều phải đi qua Google Form đề xuất sửa guideline của lớp và ghi rõ mã form (`CR-T015-XX`) cùng trạng thái duyệt của Coach.

| Phiên bản | Ngày | Mã form (`cr_id`) | Trạng thái Coach | Mục sửa trong Guideline | Nội dung thay đổi | Ảnh hưởng đến nhãn đã gán |
|---|---|---|---|---|---|---|
| `v0` | 2026-12-04 | — (Bản khởi tạo) | — | Toàn bộ | Khởi tạo Guideline v0 (1 trang): chọn 5 lớp Road v2.0 (`lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk`), 5 quy tắc video, vùng không gán và 5 ca chưa rõ. | Áp dụng cho gán thử 3 frame và Round 1. |
| `v1` | 2026-12-04 | `CR-T015-01` | Đã nộp (`cr_forms.md`) — chờ coach | 1 (traffic_light), 4.1 | Mỗi vỏ đèn tín hiệu = 1 bbox ôm sát vỏ; ô đếm ngược không gộp, không gán; `color` = màu bóng đang sáng | c10 traffic_light: TV2 11 → ~6 track; TV1, TV3 thu bbox nếu ôm ô đếm; kiểm c02, c06 |
| `v1` | 2026-12-04 | `CR-T015-04` | Đã nộp (`cr_forms.md`) — chờ coach | 3 (Vùng không gán) | Biển chỉ thấy mặt sau → không gán `traffic_sign` | c10: TV1, TV3 xoá ~3 track; c09 f08–f15 kiểm lại |
| `v1` | 2026-12-04 | `CR-T015-05` | Đã nộp (`cr_forms.md`) — chờ coach | 3 (vùng không gán) | Biển điểm dừng xe buýt và bảng tuyến → **không gán** `traffic_sign` (biển hiệu dịch vụ, không điều khiển giao thông). Bản nháp đầu đề xuất gán `chi_dan`; nhóm đổi sau khi Reviewer kiểm gold c03 trên CVAT | c03: TV3 xoá 2 track (15 nhãn); TV1, TV2 không đổi |
| `v1` | 2026-12-04 | `CR-T015-06` | Đã nộp (`cr_forms.md`) — chờ coach | 1 (drivable), 4.4 | `drivable` phủ xuyên qua xe đang chạy; chỉ cắt xe đỗ cố định, hàng quán lấn lề, dải phân cách | drivable cả 10 clip (10 track, 200 nhãn) |
| `v1` | — | `CR-T015-02` | *chưa gửi (cần bằng chứng lane)* | 4.2 | — | — |
| `v1` | — | `CR-T015-03` | *chưa gửi (c09 chỉ 1 người gán)* | 4.3 | — | — |

> Lớp không có Google Form: form nộp dưới dạng [`reports/cr_forms.md`](../reports/cr_forms.md). Khi coach trả lời, đổi "chờ coach" thành Approve / Reject / Need info; dòng bị Reject phải gỡ khỏi `guideline_v1`.
