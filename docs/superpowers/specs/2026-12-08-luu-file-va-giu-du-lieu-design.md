# Thiết kế: nạp hồ sơ thực tế, giữ dữ liệu và lưu file trên điện thoại

Ngày: 08/12/2026. Trạng thái: chờ duyệt.

## Mục đích
Demo một hồ sơ thực tế trên điện thoại (iPhone, Android) khi hệ thống chưa triển khai, và giữ được **file kết quả** những gì cán bộ đã nhập về khách hàng.

## Mục tiêu
1. Bấm **Lưu nháp** hoặc **Gửi duyệt** thành công: tự lưu file, đồng thời hiện nút **Lưu lại file**.
2. Mở lại ứng dụng: thông tin đã nhập tự nạp lại.
3. Chạy trên GitHub Pages.

## Không làm
- Không nạp ngược file CSV / Excel vào ứng dụng.
- Không đồng bộ giữa các máy, không có máy chủ.
- Không lưu nội dung tệp đính kèm (ảnh, PDF); chỉ giữ tên tệp.
- Không thay đổi luồng duyệt.

## Bổ sung sau khi duyệt (08/12/2026)
Hồ sơ thực tế không hỏi mật khẩu để xem đầy đủ và không khoá màn hình khi để lâu (yêu cầu cho việc demo). Dữ liệu demo giữ nguyên.

Quy định lưu file (thay mục 3 và mục tiêu 1): bỏ nút Lưu nháp / Lưu. Chỉ Gửi duyệt thành công mới tạo file và tự tải; không hợp lệ thì chỉ báo lỗi, không có hộp thoại. User không có quyền xuất nhận file che thông tin cá nhân. iPhone / iPad lưu qua bảng Chia sẻ.

## Điều không được xảy ra
Dữ liệu thật của khách hàng hoặc cán bộ nằm trong mã nguồn, tài liệu hay lịch sử git. Repo là public.

Giữ dữ liệu (thay mục 2): cả dữ liệu demo lẫn hồ sơ thực tế đều lưu trên máy; tải lại hay mở tab mới đều thấy bản mới nhất, các tab đang mở tự đồng bộ, tab cũ không ghi đè. Dữ liệu demo bị bỏ khi lên phiên bản mới.

## Cách làm đã cân nhắc
| Cách | Được | Mất |
|------|------|-----|
| A. Máy Mac phát app qua Wi-Fi | Ít việc, dữ liệu không lên internet | Phải mang Mac, cùng mạng, không HTTPS |
| **B. GitHub Pages, dán hồ sơ lúc demo (đã chọn)** | Không cần Mac, có HTTPS | Phải làm chức năng nạp hồ sơ |
| C. Gửi file HTML sang điện thoại | Không cần mạng | iPhone không chạy được: loại |

## Thiết kế

### 1. Nạp hồ sơ thực tế
- Mục mới trong **Thiết lập**: "Nạp hồ sơ thực tế".
- Người dùng dán dòng tiêu đề và 1 dòng dữ liệu copy từ Excel (22 cột như file trích xuất hiện có), rồi nhập họ tên, email cán bộ và tên chi nhánh.
- Ứng dụng thay toàn bộ dữ liệu demo bằng đúng 1 hồ sơ đó, tạo 1 Maker KHCN phụ trách, hồ sơ ở trạng thái Đang cập nhật.
- Trường không có trong dữ liệu dán vào để `—`. Không tự sinh CCCD, điện thoại, ngày sinh, số tiền kỳ trả.
- Thiếu cột bắt buộc hoặc số, ngày không đọc được: báo rõ cột nào, không nạp.
- Không dán gì: ứng dụng chạy dữ liệu demo như hiện nay.

### 2. Giữ dữ liệu trên máy
- Chỉ áp dụng cho chế độ hồ sơ thực tế, lưu vào `localStorage`. Dữ liệu demo 200 khách không lưu (quá sát giới hạn của Safari).
- Lưu sau mỗi lần sửa trường, Lưu nháp và Gửi duyệt, để điện thoại tự đóng tab cũng không mất.
- Mở lại: tự nạp hồ sơ, cán bộ và trạng thái.
- Lưu không được (đầy bộ nhớ, chế độ riêng tư): báo ngay, nhắc tải file.
- Nút **Xoá dữ liệu trên máy này** (có xác nhận) đưa ứng dụng về dữ liệu demo. Nút "Đặt lại" hiện có làm tương tự.

### 3. Lưu file
- Sau Lưu nháp / Gửi duyệt thành công: tự tải **1 file Excel (.xlsx)**, rồi hiện hộp thoại có **Lưu lại file** (.xlsx) và **Tải CSV**.
- Gửi duyệt còn thiếu trường bắt buộc: giữ cách báo lỗi hiện tại, không tạo file.
- Nội dung: đủ 5 màn hình, thông tin khoản vay, trạng thái, người lập, thời điểm.
- Tên file: `THN_<CIF>_<nhap|chuyenduyet>_<yyyymmdd-hhmm>.xlsx`.
- Chế độ hồ sơ thực tế: file chứa **đầy đủ** thông tin cá nhân. Chế độ demo: che theo quyền như hiện nay.
- Nút "Xuất Excel" hiện có dùng chung bộ tạo file này.
- Tạo .xlsx ngay trong trang, không thêm thư viện hay dịch vụ ngoài.

## Giới hạn cần biết khi demo
- Điện thoại có thể hỏi xác nhận trước khi tải; trang web không ghi file âm thầm được.
- Dữ liệu trong `localStorage` không mã hoá, ai cầm máy đều xem được. Demo xong hãy bấm xoá.
- Các trang khác cùng tên miền `<tài khoản>.github.io` đọc được vùng lưu này.
- Safari có thể tự xoá dữ liệu nếu nhiều ngày không mở lại. File đã tải mới là bản giữ lâu.

## Kiểm tra
- Tự động (Chrome headless, dữ liệu giả): nạp dòng dán; nhập, lưu, tải lại trang còn đủ; xoá dữ liệu; file .xlsx giải nén được và đúng giá trị.
- Bằng tay: tải file và mở được trên 1 iPhone và 1 máy Android.

## Phát hành
Đẩy lên `main` (GitHub Pages) chỉ sau khi người chủ repo đồng ý.
