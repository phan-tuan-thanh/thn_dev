# Lưu file và giữ dữ liệu hồ sơ thực tế: kế hoạch thực hiện

**Mục tiêu:** nạp 1 hồ sơ thực tế vào app public, giữ lại qua lần mở sau, tự lưu file khi Lưu nháp / Gửi duyệt.
**Thiết kế:** `docs/superpowers/specs/2026-12-08-luu-file-va-giu-du-lieu-design.md`
**Kiến trúc:** toàn bộ nằm trong `index.html` (app 1 file, không thư viện). Cờ `c.real` đánh dấu hồ sơ dán vào.
**Kiểm thử:** `/usr/bin/python3 scripts/test_ho_so_thuc_te.py` (Chrome headless, chỉ dùng dữ liệu giả).

## Ràng buộc
- Không có dữ liệu thật trong repo. Không thêm thư viện, không gọi mạng.
- Không commit / push khi chưa được yêu cầu.
- `local/build.py` vẫn phải chạy được sau thay đổi.

## Việc 1: tạo file .xlsx / CSV và tự lưu
- [ ] `xlsxBlob(rows: any[][]): Blob`: zip không nén, mọi ô là chuỗi.
- [ ] `hoSoRows(c, masked): any[][]`: dùng cho cả N1 và M3; `exportN1` dùng chung.
- [ ] `offerFile(c, 'nhap' | 'chuyenduyet')`: tự tải `THN_<CIF>_<loại>_<yyyymmdd-hhmm>.xlsx`, hộp thoại "Lưu lại file" và "Tải CSV".
- [ ] Gọi sau Lưu nháp và Gửi duyệt thành công; gửi duyệt lỗi thì không tạo file.

## Việc 2: nạp hồ sơ thực tế
- [ ] `parseHoSo(text): {row} | {error}`: dò dòng tiêu đề theo tên cột, thứ tự tuỳ ý; chỉ 1 dòng dữ liệu; số, ngày sai thì nêu tên cột; chỉ nhận `Non_NPL`.
- [ ] `loadRealCase(row, {name, email, branch})`: 1 khách, 1 Maker (`EXPORT`, `EXPORT_PII`), trường thiếu là `—`.
- [ ] Nút trong Thiết lập: "Nạp hồ sơ thực tế", "Xoá dữ liệu trên máy này".

## Việc 3: giữ dữ liệu
- [ ] `persistReal()` / `restoreReal(): boolean`, khoá `thn.hoSoThucTe.v1`. Lưu sau mỗi change / click và khi trang bị ẩn.
- [ ] Lưu lỗi thì báo. "Đặt lại" ở chế độ thực tế = xoá và tải lại.

## Kiểm thử phải đạt
Dán dòng giả (2 thứ tự tiêu đề); lỗi cột số; NPL bị từ chối; lưu rồi `location.reload()` còn đủ giá trị; xoá về demo; .xlsx giải nén được và có giá trị đã nhập (kể cả ký tự `<&"` và dòng bắt đầu bằng `=`); demo không ghi `localStorage`.
