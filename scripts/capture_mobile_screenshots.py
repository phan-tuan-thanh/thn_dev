#!/usr/bin/env python3
"""Chụp ảnh màn hình các chức năng theo vai trò Maker, Checker 1, Checker 2 ở chế độ điện thoại."""

import functools
import http.server
import os
import socketserver
import threading
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots"
LANG = "vi"

MOBILE_CTX = {
    "viewport": {"width": 390, "height": 844},
    "device_scale_factor": 2,
    "is_mobile": True,
    "has_touch": True,
}


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def wait_ui(page, ms=350):
    page.wait_for_timeout(ms)


def shot(page, folder: Path, name: str, full_page: bool = False):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.png"
    page.screenshot(path=str(path), full_page=full_page)
    print(f"  [OK] {path.relative_to(ROOT)}")


def reset_and_switch(page, user_id: str):
    page.evaluate("() => localStorage.clear()")
    page.reload(wait_until="load")
    wait_ui(page, 250)
    page.evaluate(
        """([uid, lang]) => {
            if (lang === 'en') {
                DB.prefs[uid] = { ...(DB.prefs[uid] || {}), lang: 'en' };
            }
            switchUser(uid);
            hideBanner();
            const t = document.getElementById('toast');
            if (t) t.className = 'toast';
            render();
            window.scrollTo(0, 0);
        }""",
        [user_id, LANG],
    )
    wait_ui(page, 350)


def open_bell(page):
    page.locator("#bellBox summary.bell-btn").click()
    wait_ui(page, 250)


def close_pops(page):
    page.evaluate(
        """() => {
            document.querySelectorAll('details[open]').forEach(d => d.open = false);
            const m = document.getElementById('modalRoot');
            if (m) m.innerHTML = '';
        }"""
    )
    wait_ui(page, 150)


def capture_maker(page):
    print("\n=== ROLE: MAKER (nghia.dt02) ===")
    d = OUT / "01_maker"
    reset_and_switch(page, "nghia.dt02")

    # 1. Trang chủ
    shot(page, d, "01_trang_chu", full_page=True)

    # 2. Chuông thông báo
    open_bell(page)
    shot(page, d, "02_thong_bao")
    close_pops(page)

    # 3. Tuỳ chỉnh hiển thị
    page.locator('#main details[data-pop="pref"] summary').click()
    wait_ui(page, 250)
    shot(page, d, "03_tuy_chinh_hien_thi")
    close_pops(page)

    # 4-7. Các danh sách khách hàng
    for idx, tab, fname in [
        ("04", "normal", "ds_kh_no_thong_thuong"),
        ("05", "overdue", "ds_kh_no_qua_han"),
        ("06", "pending", "ds_kh_cho_phe_duyet"),
        ("07", "approved", "ds_kh_da_phe_duyet"),
    ]:
        page.locator(f'#side [data-tab="{tab}"]').click()
        wait_ui(page, 300)
        shot(page, d, f"{idx}_{fname}", full_page=True)

    # 8-10. Chi tiết hồ sơ KH nợ quá hạn (130050090 - DRAFT)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='130050090'; VIEW.dt='chung'; render(); }")
    wait_ui(page, 350)
    shot(page, d, "08_chitiet_no_qua_han_tab1_chung")

    page.locator('.mtabs [data-dt="tsbd"]').click()
    wait_ui(page, 300)
    shot(page, d, "09_chitiet_no_qua_han_tab2_tsbd")

    page.locator('.mtabs [data-dt="danhgia"]').click()
    wait_ui(page, 300)
    shot(page, d, "10_chitiet_no_qua_han_tab3_danhgia")

    # 11-15. Chi tiết hồ sơ KH nợ thông thường (121376360 - DRAFT, nhóm 1)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121376360'; VIEW.dt='kh'; render(); }")
    wait_ui(page, 350)
    shot(page, d, "11_chitiet_no_thong_thuong_tab1_kh")

    page.locator('.n1tabs [data-n1s="tc"]').click()
    wait_ui(page, 300)
    shot(page, d, "12_chitiet_no_thong_thuong_tab2_taichinh")

    page.locator('.n1tabs [data-n1s="td"]').click()
    wait_ui(page, 300)
    shot(page, d, "13_chitiet_no_thong_thuong_tab3_khoanno")

    page.locator('.n1tabs [data-n1s="tsbd"]').click()
    wait_ui(page, 300)
    shot(page, d, "14_chitiet_no_thong_thuong_tab4_tsbd")

    page.locator('.n1tabs [data-n1s="dg"]').click()
    wait_ui(page, 300)
    shot(page, d, "15_chitiet_no_thong_thuong_tab5_danhgia")

    # 16-19. KHDN (130050090): nhập text, bottom sheet, date, number, textarea
    page.evaluate(
        """() => {
            const c = getC('130050090');
            c.data.dn_dai_dien = 'Nguyễn Hoàng Long';
            c.data.dn_tinh_trang = 'Đang hoạt động';
            c.data.hop_tac = 'Hợp tác';
            c.data.rui_ro_kh = ['Đổi người đại diện'];
            c.data.phap_ly_hs = 'Đầy đủ';
            c.data.tien_do_ht = '11_THA_Đang bán đấu giá';
            c.data.ngay_ht = '2026-11-20';
            c.data.buoc_tt = '12_THA_Đã bán đấu giá thành công, chờ thu nợ';
            c.data.han_tt = '2027-03-15';
            c.data.cb_xln = 'nghia.dt02';
            c.data.thu_hoi_goc = 'Có';
            c.data.nguon_tra_no = 'Bán tài sản';
            c.data.tg_du_kien = '2027-06';
            c.data.thu_goc = 27.3;
            c.data.thu_lai = 1.85;
            VIEW.page = 'detail';
            VIEW.cif = '130050090';
            VIEW.dt = 'chung';
            render();
        }"""
    )
    wait_ui(page, 350)
    # Cuộn xuống phần Thông tin doanh nghiệp (input text + select)
    page.locator('#sec-dn').scroll_into_view_if_needed()
    wait_ui(page, 200)
    shot(page, d, "16_khdn_nhap_text_thong_tin_dn")

    # Mở bottom sheet cho trường Tình trạng hoạt động (select)
    page.locator('#sec-dn [data-path="dn_tinh_trang"]').click()
    wait_ui(page, 300)
    shot(page, d, "17_khdn_bottom_sheet_tinh_trang_dn")
    page.locator('#sheetRoot .sh-h [data-sheet-x]').click()
    wait_ui(page, 250)

    # Chuyển sang tab Đánh giá KHDN và cuộn tới phần Tiến độ XLN (date) + Số tiền (number)
    page.locator('.mtabs [data-dt="danhgia"]').click()
    wait_ui(page, 300)
    page.locator('#sec-xln').scroll_into_view_if_needed()
    wait_ui(page, 200)
    shot(page, d, "18_khdn_nhap_date_tien_do_xln")

    page.locator('#sec-tien').scroll_into_view_if_needed()
    wait_ui(page, 200)
    shot(page, d, "19_khdn_nhap_number_so_tien_thu")

    # 20-23. KHCN (121388002 gán tạm cho nghia.dt02 ở trạng thái DRAFT): nhập liệu & bottom sheet
    page.evaluate(
        """() => {
            const c = getC('121388002');
            c.officer = 'nghia.dt02';
            c.status = 'DRAFT';
            c.data.hop_tac = 'Không hợp tác';
            c.data.rui_ro_kh = ['Không liên hệ được', 'KH bỏ trốn'];
            c.data.phap_ly_hs = 'Hợp lệ';
            c.data.tien_do_ht = '02_KK_Đã nộp đơn';
            c.data.ngay_ht = '2026-10-15';
            c.data.buoc_tt = '03_KK_Đã có thông báo thụ lý';
            c.data.han_tt = '2027-01-20';
            c.data.cb_xln = 'nghia.dt02';
            c.data.thu_hoi_goc = 'Không';
            c.data.ly_do_kt = 'KH không hợp tác, đã rời khỏi nơi cư trú, chưa có tài sản bảo đảm.';
            c.data.tg_du_kien = '2028-06';
            c.data.thu_goc = 0.25;
            c.data.thu_lai = 0.05;
            VIEW.page = 'detail';
            VIEW.cif = '121388002';
            VIEW.dt = 'danhgia';
            render();
        }"""
    )
    wait_ui(page, 350)

    # Mở bottom sheet multi-select (Các rủi ro liên quan đến KH)
    page.locator('#sec-dg [data-path="rui_ro_kh"]').click()
    wait_ui(page, 300)
    shot(page, d, "20_khcn_bottom_sheet_multi_rui_ro")
    page.locator('#sheetRoot [data-sheet-ok]').click()
    wait_ui(page, 250)

    # Mở bottom sheet có ô tìm kiếm (Tiến độ xử lý nợ hiện tại - 16 lựa chọn)
    page.locator('#sec-xln [data-path="tien_do_ht"]').click()
    wait_ui(page, 300)
    shot(page, d, "21_khcn_bottom_sheet_tim_kiem_xln")
    page.locator('#sheetRoot .sh-h [data-sheet-x]').click()
    wait_ui(page, 250)

    # Cuộn tới phần Khả năng thu hồi (textarea + month) và Số tiền dự kiến thu (number)
    page.locator('#sec-kn').scroll_into_view_if_needed()
    wait_ui(page, 200)
    shot(page, d, "22_khcn_nhap_textarea_month_thu_hoi")

    page.locator('#sec-tien').scroll_into_view_if_needed()
    wait_ui(page, 200)
    shot(page, d, "23_khcn_nhap_number_du_kien_thu")


def capture_checker1(page):
    print("\n=== ROLE: CHECKER 1 (hung.cm) ===")
    d = OUT / "02_checker1"
    reset_and_switch(page, "hung.cm")

    # 1. Trang chủ
    shot(page, d, "01_trang_chu", full_page=True)

    # 2. Chuông thông báo
    open_bell(page)
    shot(page, d, "02_thong_bao")
    close_pops(page)

    # 3. Danh sách KH nợ quá hạn
    page.locator('#side [data-tab="overdue"]').click()
    wait_ui(page, 300)
    shot(page, d, "03_ds_kh_no_qua_han", full_page=True)

    # 4. Danh sách KH chờ phê duyệt
    page.locator('#side [data-tab="pending"]').click()
    wait_ui(page, 300)
    shot(page, d, "04_ds_kh_cho_phe_duyet", full_page=True)

    # 5. Modal phân giao hồ sơ (121388002 chưa có chuyên viên)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121388002'; VIEW.dt='danhgia'; render(); assignModal([getC('121388002')]); }")
    wait_ui(page, 300)
    shot(page, d, "05_modal_phan_giao")
    close_pops(page)

    # 6. Chi tiết hồ sơ chờ duyệt (121376604 - chờ Tiếp nhận kiểm tra)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121376604'; VIEW.dt='danhgia'; render(); }")
    wait_ui(page, 350)
    shot(page, d, "06_chitiet_cho_tiep_nhan_kiem_tra")

    # 7. Sau khi bấm Tiếp nhận kiểm tra -> hiện Phê duyệt / Từ chối
    page.locator('[data-act="claim"]').click()
    wait_ui(page, 350)
    shot(page, d, "07_chitiet_dang_kiem_tra_duyet")

    # 8. Modal Từ chối phê duyệt
    page.locator('[data-act="return"]').click()
    wait_ui(page, 300)
    reason = (
        "Please supplement collateral re-valuation and a specific debt collection plan."
        if LANG == "en"
        else "Bổ sung thông tin định giá lại TSBĐ và kế hoạch thu nợ cụ thể."
    )
    page.locator('#rr').fill(reason)
    wait_ui(page, 150)
    shot(page, d, "08_modal_tu_choi_phe_duyet")

    # Xác nhận từ chối để chụp danh sách 4. KH từ chối phê duyệt
    page.locator('#modalRoot [data-m="ok"]').click()
    wait_ui(page, 350)
    page.locator('#side [data-tab="rejected"]').click()
    wait_ui(page, 300)
    shot(page, d, "09_ds_kh_tu_choi_phe_duyet", full_page=True)


def capture_checker2(page):
    print("\n=== ROLE: CHECKER 2 (minh.nv) ===")
    d = OUT / "03_checker2"
    reset_and_switch(page, "minh.nv")

    # 1. Trang chủ
    shot(page, d, "01_trang_chu", full_page=True)

    # 2. Chuông thông báo
    open_bell(page)
    shot(page, d, "02_thong_bao")
    close_pops(page)

    # 3-6. Các danh sách khách hàng
    for idx, tab, fname in [
        ("03", "normal", "ds_kh_no_thong_thuong"),
        ("04", "overdue", "ds_kh_no_qua_han"),
        ("05", "approved", "ds_kh_da_phe_duyet"),
        ("06", "former", "ds_kh_da_chuyen_di"),
    ]:
        page.locator(f'#side [data-tab="{tab}"]').click()
        wait_ui(page, 300)
        shot(page, d, f"{idx}_{fname}", full_page=True)

    # 7. Chi tiết hồ sơ mới chờ tiếp nhận (121400871 - NEW, tab Đánh giá để thấy thanh thao tác Tiếp nhận / Phân giao)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121400871'; VIEW.dt='danhgia'; render(); }")
    wait_ui(page, 350)
    shot(page, d, "07_chitiet_ho_so_moi_cho_tiep_nhan")

    # 8. Chi tiết hồ sơ đã phê duyệt (121369330 - APPROVED, có version)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121369330'; VIEW.dt='chung'; render(); }")
    wait_ui(page, 350)
    shot(page, d, "08_chitiet_da_phe_duyet_version", full_page=True)

    # 9. Bảng phụ (Dock) trên điện thoại - Quy trình
    page.evaluate("() => { openPanel('flow'); }")
    wait_ui(page, 350)
    shot(page, d, "09_bang_phu_quy_trinh")


def find_chromium_executable():
    cache = Path.home() / "Library" / "Caches" / "ms-playwright"
    candidates = [
        cache / "chromium_headless_shell-1254" / "chrome-headless-shell-mac-arm64" / "chrome-headless-shell",
        cache / "chromium_headless_shell-1181" / "chrome-mac" / "headless_shell",
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return None


def run_for_lang(lang: str):
    global OUT, LANG
    LANG = lang
    OUT = ROOT / ("screenshots_en" if lang == "en" else "screenshots")
    url = (ROOT / "index.html").as_uri()
    print(f"Opening {url} (lang={LANG}, out={OUT.relative_to(ROOT)})")
    with sync_playwright() as p:
        exe = find_chromium_executable()
        launch_opts = {"headless": True}
        if exe:
            launch_opts["executable_path"] = exe
        browser = p.chromium.launch(**launch_opts)
        context = browser.new_context(**MOBILE_CTX)
        page = context.new_page()
        page.set_default_timeout(8000)
        page.goto(url, wait_until="load")
        wait_ui(page, 500)

        capture_maker(page)
        capture_checker1(page)
        capture_checker2(page)

        browser.close()


def main():
    parser = argparse.ArgumentParser(description="Chụp ảnh màn hình mobile theo role.")
    parser.add_argument("--lang", choices=["vi", "en", "all"], default="vi", help="Ngôn ngữ giao diện (vi, en, hoặc all)")
    args = parser.parse_args()
    langs = ["vi", "en"] if args.lang == "all" else [args.lang]
    for l in langs:
        run_for_lang(l)


if __name__ == "__main__":
    main()
