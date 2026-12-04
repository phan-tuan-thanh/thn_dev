# Release Notes (v1.15.4 – v1.17.1)

> Nguồn: `index.html` (THN Phase 1 – Mô phỏng luồng nghiệp vụ M3)  
> Ngày cập nhật: 04/12/2026

## Tổng hợp thay đổi từ v1.15.4 đến v1.17.1

- **SLA & Phân giao công việc:**
  - Bổ sung SLA theo từng giai đoạn (`S1` Phân giao → `S2` Nhập liệu → `S3` Duyệt → `S4` Bổ sung sau từ chối) tính theo ngày làm việc T2–T6, hiển thị hạn xử lý và cảnh báo 3 cấp.
  - Luồng phân giao ghi rõ người giao, người nhận, ngày giao; lọc nhanh *Do tôi giao / Quá hạn / Sắp đến hạn*; hỗ trợ mô phỏng chuyên viên *Nghỉ việc* (đẩy hồ sơ vào *Cần phân giao lại*) và nhóm *Quá hạn SLA* trên Trang chủ.

- **Lịch sử, Version & So sánh thay đổi:**
  - Chuẩn hoá phân cấp *Kỳ dữ liệu → Lần cập nhật → Version → SLA*.
  - Bổ sung bảng phụ **Lịch sử** (mobile dạng bottom sheet) gồm 3 thẻ: **Version**, **Dòng thời gian**, **Lịch sử SLA**.
  - Hỗ trợ mở cập nhật mới có lý do, chỉ tạo version khi có trường thay đổi, xem toàn bộ dữ liệu hoặc so sánh thay đổi so với version trước (Gộp / Song song) và mở thẳng từng version từ *Dòng thời gian*, bảng phụ hoặc màn hình KH đã chuyển đi.

- **Trường tải tệp & So sánh tài liệu:**
  - Tích hợp trường tệp vào đúng nhóm nghiệp vụ của M3 và Nhóm 1.
  - Hỗ trợ Xem, Tải (tạo PDF/JPG minh hoạ), Thay thế (giữ bản cũ trong version), Xoá / Khôi phục, gắn nhãn **Mới / Đã thay / Đã xoá**, so sánh cũ–mới (diff nội dung PDF, Song song, Trượt chồng ảnh) và ghi nhật ký thao tác.

- **Giao diện, Đa ngôn ngữ & Trải nghiệm sử dụng:**
  - Thêm chuyển đổi ngôn ngữ **Tiếng Việt / English** (`user_preference.locale`), `%` tiến độ nhập, watermark theo tài khoản/ngày và phân trang danh sách.
  - Sửa lỗi icon/nhãn/nút `+ Thêm` không nhảy dòng, thanh thao tác mobile tự xuống hàng, thu gọn *Thông tin chung* trên màn hình hẹp và bố cục field thích ứng với canh lề thống nhất.

- **Dữ liệu mẫu & Tài liệu:**
  - Mở rộng bộ dữ liệu mẫu **200 KH** (13 KH kịch bản + 187 KH sinh tất định) trải đều **6 kỳ import** (`L-2026-06`…`L-2026-11`) với vòng đời SLA, version, từ chối và tệp đính kèm khớp nhau.
  - Bổ sung hướng dẫn SLA, phân giao, lịch sử và trường tệp vào tab *Quy trình* và *Kịch bản thử*.
