#!/usr/bin/env python3
"""Quay video thao tác các chức năng theo từng vai trò Maker, Checker 1, Checker 2 ở chế độ điện thoại."""

import argparse
import shutil
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "videos"
LANG = "vi"

MOBILE_CTX = {
    "viewport": {"width": 390, "height": 844},
    "device_scale_factor": 2,
    "is_mobile": True,
    "has_touch": True,
    "record_video_size": {"width": 390, "height": 844},
}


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


def find_ffmpeg_executable():
    cache = Path.home() / "Library" / "Caches" / "ms-playwright"
    candidates = [
        cache / "ffmpeg-1013" / "ffmpeg-mac",
        cache / "ffmpeg-1011" / "ffmpeg-mac",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return shutil.which("ffmpeg")


def inject_touch_overlay(page):
    """Nhúng CSS/JS hiển thị vòng tròn chạm (touch indicator) khi thao tác."""
    page.evaluate(
        """() => {
            if (document.getElementById('__touch_style')) return;
            const st = document.createElement('style');
            st.id = '__touch_style';
            st.textContent = `
                .__touch-dot {
                    position: fixed;
                    width: 34px;
                    height: 34px;
                    margin-left: -17px;
                    margin-top: -17px;
                    border-radius: 50%;
                    background: rgba(37, 99, 235, 0.28);
                    border: 2.5px solid rgba(37, 99, 235, 0.9);
                    box-shadow: 0 0 0 0 rgba(37, 99, 235, 0.45);
                    pointer-events: none;
                    z-index: 2147483647;
                    transform: scale(0.75);
                    opacity: 0.95;
                    animation: __touchRipple 620ms cubic-bezier(0.22, 1, 0.36, 1) forwards;
                }
                @keyframes __touchRipple {
                    0%   { transform: scale(0.65); opacity: 1; box-shadow: 0 0 0 0 rgba(37, 99, 235, 0.45); }
                    55%  { transform: scale(1.05); opacity: 0.9; box-shadow: 0 0 0 12px rgba(37, 99, 235, 0); }
                    100% { transform: scale(1.3); opacity: 0; box-shadow: 0 0 0 16px rgba(37, 99, 235, 0); }
                }
            `;
            document.head.appendChild(st);
            window.__showTouch = (x, y) => {
                const d = document.createElement('div');
                d.className = '__touch-dot';
                d.style.left = x + 'px';
                d.style.top = y + 'px';
                document.body.appendChild(d);
                setTimeout(() => d.remove(), 650);
            };
            window.__swipeStart = (x, y) => {
                let d = document.getElementById('__swipe_finger');
                if (!d) {
                    d = document.createElement('div');
                    d.id = '__swipe_finger';
                    d.style.cssText = 'position:fixed;width:30px;height:30px;margin-left:-15px;margin-top:-15px;border-radius:50%;background:rgba(37,99,235,0.34);border:2.5px solid rgba(37,99,235,0.95);box-shadow:0 2px 10px rgba(37,99,235,0.35);pointer-events:none;z-index:2147483647;transition:none;';
                    document.body.appendChild(d);
                }
                d.style.left = x + 'px';
                d.style.top = y + 'px';
            };
            window.__swipeMove = (x, y) => {
                const d = document.getElementById('__swipe_finger');
                if (d) { d.style.left = x + 'px'; d.style.top = y + 'px'; }
                const tr = document.createElement('div');
                tr.style.cssText = 'position:fixed;width:12px;height:12px;margin-left:-6px;margin-top:-6px;border-radius:50%;background:rgba(37,99,235,0.22);pointer-events:none;z-index:2147483646;transition:opacity 320ms, transform 320ms;';
                tr.style.left = x + 'px';
                tr.style.top = y + 'px';
                document.body.appendChild(tr);
                requestAnimationFrame(() => { tr.style.opacity = '0'; tr.style.transform = 'scale(0.4)'; });
                setTimeout(() => tr.remove(), 350);
            };
            window.__swipeEnd = () => {
                const d = document.getElementById('__swipe_finger');
                if (d) d.remove();
            };
        }"""
    )


def pause(page, ms=1200):
    page.wait_for_timeout(ms)


def tap(page, selector: str, pre_delay: int = 320, post_delay: int = 1200, nth: int = 0):
    """Cuộn tới phần tử, hiển thị hiệu ứng chạm rồi mới click."""
    loc = page.locator(selector).nth(nth) if nth else page.locator(selector).first
    loc.scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    box = loc.bounding_box()
    if box:
        cx = box["x"] + box["width"] / 2
        cy = box["y"] + box["height"] / 2
        page.evaluate(f"window.__showTouch && window.__showTouch({cx}, {cy})")
    page.wait_for_timeout(pre_delay)
    loc.click()
    page.wait_for_timeout(post_delay)


def type_field(page, selector: str, text: str, delay_ms: int = 45, post_delay: int = 900):
    """Chạm vào ô nhập liệu và gõ từng ký tự để thấy hiệu ứng nhập."""
    tap(page, selector, pre_delay=280, post_delay=200)
    loc = page.locator(selector).first
    loc.fill("")
    loc.press_sequentially(text, delay=delay_ms)
    page.evaluate("document.activeElement && document.activeElement.blur()")
    page.wait_for_timeout(post_delay)


def smooth_scroll(page, y_end: int, steps: int = 12, delay_ms: int = 90):
    start = page.evaluate("window.scrollY")
    for i in range(1, steps + 1):
        y = int(start + (y_end - start) * i / steps)
        page.evaluate(f"window.scrollTo(0, {y})")
        page.wait_for_timeout(delay_ms)


def swipe_edge(page, direction: str = "next", y: int = 440, steps: int = 16, step_ms: int = 28, post_delay: int = 1100):
    """Mô phỏng thao tác vuốt từ mép màn hình (edge swipe) kèm hiệu ứng ngón tay và vệt vuốt."""
    x1, x2 = (378, 130) if direction == "next" else (12, 260)
    page.evaluate(
        """([x, y]) => {
            window.__swipeStart && window.__swipeStart(x, y);
            const target = document.elementFromPoint(x, y) || document.body;
            const t = new Touch({ identifier: 1, target, clientX: x, clientY: y, pageX: x, pageY: y });
            target.dispatchEvent(new TouchEvent('touchstart', { bubbles: true, cancelable: true, touches: [t], targetTouches: [t], changedTouches: [t] }));
        }""",
        [x1, y],
    )
    page.wait_for_timeout(160)
    for i in range(1, steps + 1):
        xi = int(x1 + (x2 - x1) * i / steps)
        page.evaluate(
            """([x, y]) => {
                window.__swipeMove && window.__swipeMove(x, y);
                const target = document.elementFromPoint(x, y) || document.body;
                const t = new Touch({ identifier: 1, target, clientX: x, clientY: y, pageX: x, pageY: y });
                target.dispatchEvent(new TouchEvent('touchmove', { bubbles: true, cancelable: true, touches: [t], targetTouches: [t], changedTouches: [t] }));
            }""",
            [xi, y],
        )
        page.wait_for_timeout(step_ms)
    page.evaluate(
        """([x, y]) => {
            const target = document.elementFromPoint(x, y) || document.body;
            const t = new Touch({ identifier: 1, target, clientX: x, clientY: y, pageX: x, pageY: y });
            target.dispatchEvent(new TouchEvent('touchend', { bubbles: true, cancelable: true, touches: [], targetTouches: [], changedTouches: [t] }));
            window.__swipeEnd && window.__swipeEnd();
        }""",
        [x2, y],
    )
    page.wait_for_timeout(post_delay)


def open_bell(page):
    tap(page, "#bellBox summary.bell-btn", pre_delay=320, post_delay=1400)


def close_pops(page):
    page.evaluate(
        """() => {
            document.querySelectorAll('details[open]').forEach(d => d.open = false);
            const m = document.getElementById('modalRoot');
            if (m) m.innerHTML = '';
        }"""
    )
    pause(page, 450)


def setup_user(page, url: str, user_id: str):
    page.goto(url, wait_until="load")
    pause(page, 350)
    page.evaluate(
        """([uid, lang]) => {
            localStorage.clear();
            DB = seed();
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
    inject_touch_overlay(page)
    pause(page, 1300)


def flow_maker(page, url: str):
    print("\n=== RECORDING: MAKER (nghia.dt02) ===")
    setup_user(page, url, "nghia.dt02")

    # 1. Trang chủ & cuộn xem tiến độ
    smooth_scroll(page, 520)
    pause(page, 900)
    smooth_scroll(page, 0, steps=8, delay_ms=70)
    pause(page, 700)

    # 2. Chuông thông báo & Tuỳ chỉnh hiển thị
    open_bell(page)
    close_pops(page)
    tap(page, '#main details[data-pop="pref"] summary', post_delay=1300)
    close_pops(page)

    # 3. Các danh sách khách hàng
    for tab in ["normal", "overdue", "pending", "approved"]:
        tap(page, f'#side [data-tab="{tab}"]', post_delay=1200)

    # 4. KHDN (130050090): mở chi tiết, nhập text, mở bottom sheet chọn giá trị, nhập date & number
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='130050090'; VIEW.dt='chung'; render(); }")
    inject_touch_overlay(page)
    pause(page, 1100)

    type_field(page, '#sec-dn [data-path="dn_dai_dien"]', "Nguyễn Hoàng Long", delay_ms=45, post_delay=800)
    tap(page, '#sec-dn [data-path="dn_tinh_trang"]', post_delay=1100)
    tap(page, '#sheetRoot [data-sheet-v="Đang hoạt động"]', post_delay=900)

    tap(page, '.mtabs [data-dt="tsbd"]', post_delay=1200)
    tap(page, '.mtabs [data-dt="danhgia"]', post_delay=1000)

    # Nhập date & number trên tab Đánh giá KHDN
    page.locator('#sec-xln').scroll_into_view_if_needed()
    pause(page, 500)
    page.evaluate(
        """() => {
            const c = getC('130050090');
            c.data.ngay_ht = '2026-11-20';
            c.data.han_tt = '2027-03-15';
            render();
        }"""
    )
    inject_touch_overlay(page)
    page.locator('#sec-xln').scroll_into_view_if_needed()
    pause(page, 1200)

    type_field(page, '#sec-tien [data-path="thu_goc"]', "27.3", delay_ms=70, post_delay=600)
    type_field(page, '#sec-tien [data-path="thu_lai"]', "1.85", delay_ms=70, post_delay=1100)

    # 5. KHCN (121388002): bottom sheet multi-select & tìm kiếm
    page.evaluate(
        """() => {
            const c = getC('121388002');
            c.officer = 'nghia.dt02';
            c.status = 'DRAFT';
            VIEW.page = 'detail';
            VIEW.cif = '121388002';
            VIEW.dt = 'danhgia';
            render();
        }"""
    )
    inject_touch_overlay(page)
    pause(page, 1000)

    tap(page, '#sec-dg [data-path="rui_ro_kh"]', post_delay=1000)
    tap(page, '#sheetRoot [data-sheet-v="Không liên hệ được"]', post_delay=700)
    tap(page, '#sheetRoot [data-sheet-v="KH bỏ trốn"]', post_delay=800)
    tap(page, '#sheetRoot [data-sheet-ok]', post_delay=900)

    tap(page, '#sec-xln [data-path="tien_do_ht"]', post_delay=1200)
    tap(page, '#sheetRoot .sh-h [data-sheet-x]', post_delay=600)

    # 6. KH nợ thông thường nhóm 1 (121376360): tap các tab và demo vuốt mép màn hình (swipe)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121376360'; VIEW.dt='kh'; render(); }")
    inject_touch_overlay(page)
    pause(page, 1100)
    for n1s in ["tc", "td", "tsbd"]:
        tap(page, f'.n1tabs [data-n1s="{n1s}"]', post_delay=900)
    # Vuốt từ mép phải sang trái để sang màn hình Đánh giá, rồi vuốt ngược lại
    swipe_edge(page, "next", post_delay=1200)
    swipe_edge(page, "prev", post_delay=1000)
    swipe_edge(page, "next", post_delay=1100)


def flow_checker1(page, url: str):
    print("\n=== RECORDING: CHECKER 1 (hung.cm) ===")
    setup_user(page, url, "hung.cm")

    # 1. Trang chủ & cuộn xem tiến độ nhóm
    smooth_scroll(page, 520)
    pause(page, 900)
    smooth_scroll(page, 0, steps=8, delay_ms=70)
    pause(page, 600)

    # 2. Thông báo & danh sách
    open_bell(page)
    close_pops(page)
    tap(page, '#side [data-tab="overdue"]', post_delay=1200)
    tap(page, '#side [data-tab="pending"]', post_delay=1200)

    # 3. Modal phân giao (121388002)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121388002'; VIEW.dt='danhgia'; render(); assignModal([getC('121388002')]); }")
    inject_touch_overlay(page)
    pause(page, 1400)
    close_pops(page)

    # 4. Chi tiết hồ sơ chờ duyệt (121376604) -> Tiếp nhận kiểm tra -> Từ chối
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121376604'; VIEW.dt='danhgia'; render(); }")
    inject_touch_overlay(page)
    pause(page, 1200)
    tap(page, '[data-act="claim"]', post_delay=1300)
    tap(page, '[data-act="return"]', post_delay=700)
    reason = (
        "Please supplement collateral re-valuation and a specific debt collection plan."
        if LANG == "en"
        else "Bổ sung thông tin định giá lại TSBĐ và kế hoạch thu nợ cụ thể."
    )
    type_field(page, '#rr', reason, delay_ms=35, post_delay=1000)
    tap(page, '#modalRoot [data-m="ok"]', post_delay=1000)
    tap(page, '#side [data-tab="rejected"]', post_delay=1300)


def flow_checker2(page, url: str):
    print("\n=== RECORDING: CHECKER 2 (minh.nv) ===")
    setup_user(page, url, "minh.nv")

    # 1. Trang chủ & cuộn xem tiến độ toàn đơn vị
    smooth_scroll(page, 520)
    pause(page, 900)
    smooth_scroll(page, 0, steps=8, delay_ms=70)
    pause(page, 600)

    # 2. Thông báo & các danh sách
    open_bell(page)
    close_pops(page)
    for tab in ["normal", "overdue", "approved", "former"]:
        tap(page, f'#side [data-tab="{tab}"]', post_delay=1200)

    # 3. Chi tiết hồ sơ mới chờ tiếp nhận (121400871)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121400871'; VIEW.dt='danhgia'; render(); }")
    inject_touch_overlay(page)
    pause(page, 1400)

    # 4. Chi tiết hồ sơ đã phê duyệt (121369330)
    page.evaluate("() => { VIEW.page='detail'; VIEW.cif='121369330'; VIEW.dt='chung'; render(); }")
    inject_touch_overlay(page)
    pause(page, 1300)

    # 5. Bảng phụ Quy trình
    tap(page, '#hdDock', post_delay=700)
    page.evaluate("() => { openPanel('flow'); }")
    inject_touch_overlay(page)
    pause(page, 1600)


def record_role(browser, url: str, name: str, flow_fn, ffmpeg_bin=None):
    tmp_dir = OUT / "_tmp" / name
    tmp_dir.mkdir(parents=True, exist_ok=True)
    ctx_opts = {**MOBILE_CTX, "record_video_dir": str(tmp_dir)}
    context = browser.new_context(**ctx_opts)
    page = context.new_page()
    page.set_default_timeout(8000)

    flow_fn(page, url)

    video_path = Path(page.video.path())
    context.close()

    webm_out = OUT / f"{name}.webm"
    shutil.move(str(video_path), str(webm_out))
    print(f"  [OK] {webm_out.relative_to(ROOT)}")

    if ffmpeg_bin:
        mp4_out = OUT / f"{name}.mp4"
        res = subprocess.run(
            [
                ffmpeg_bin, "-y", "-i", str(webm_out),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                str(mp4_out),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if res.returncode == 0:
            print(f"  [OK] {mp4_out.relative_to(ROOT)}")


def run_for_lang(lang: str):
    global OUT, LANG
    LANG = lang
    OUT = ROOT / ("videos_en" if lang == "en" else "videos")
    OUT.mkdir(parents=True, exist_ok=True)
    url = (ROOT / "index.html").as_uri()
    exe = find_chromium_executable()
    ffmpeg_bin = find_ffmpeg_executable()
    print(f"Opening {url} (lang={LANG}, out={OUT.relative_to(ROOT)})")
    if ffmpeg_bin:
        print(f"Using ffmpeg: {ffmpeg_bin}")

    with sync_playwright() as p:
        launch_opts = {"headless": True}
        if exe:
            launch_opts["executable_path"] = exe
        browser = p.chromium.launch(**launch_opts)

        record_role(browser, url, "01_maker", flow_maker, ffmpeg_bin)
        record_role(browser, url, "02_checker1", flow_checker1, ffmpeg_bin)
        record_role(browser, url, "03_checker2", flow_checker2, ffmpeg_bin)

        browser.close()

    tmp_root = OUT / "_tmp"
    if tmp_root.exists():
        shutil.rmtree(tmp_root, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description="Quay video thao tác mobile theo role.")
    parser.add_argument("--lang", choices=["vi", "en", "all"], default="vi", help="Ngôn ngữ giao diện (vi, en, hoặc all)")
    args = parser.parse_args()
    langs = ["vi", "en"] if args.lang == "all" else [args.lang]
    for l in langs:
        run_for_lang(l)


if __name__ == "__main__":
    main()
