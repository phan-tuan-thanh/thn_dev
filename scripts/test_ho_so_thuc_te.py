#!/usr/bin/env python3
"""Kiểm thử nạp hồ sơ thực tế, giữ dữ liệu và lưu file (Chrome headless, dữ liệu giả).
Chạy: /usr/bin/python3 scripts/test_ho_so_thuc_te.py [đường dẫn index.html]"""
import base64, html, io, json, pathlib, re, subprocess, sys, tempfile, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'index.html'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

TEST = r"""<script>
(async () => {
  const R = [], ok = (n, c, d = '') => R.push([n, !!c, String(d)]);
  const done = extra => {
    const p = document.createElement('pre'); p.id = 'R';
    p.textContent = JSON.stringify({ R: R.concat([['không có lỗi JavaScript', !window.__E.length, window.__E.join(' | ')]]), ...extra });
    document.body.appendChild(p);
  };
  const KEY = 'thn.hoSoThucTe.v1';
  const HEAD = ['Mã ĐVKD','Mã ĐVKD quản lý','Khu vực','Cif_13','Cif','Tên khách hàng','Loại KH nội bộ','Số hợp đồng cha','Loại Hợp đồng cha','Nghiệp vụ','Loại tiền_KW rút gọn','Số khế ước','Số tiền giải ngân quy đổi','Dư nợ quy đổi','Cấp đề xuất tín dụng','Cấp phê duyệt hồ sơ','Ngày giải ngân','Ngày đáo hạn','Phan loai book','Phan loai rui ro','Tiem an','Phan loai no xau'].join('\t');
  const ROW = ['9999','9000','KV THU','1.2E+12','100000001','KHACH <THU> & "A"','Cá nhân','9999LAV0001','Non-Revolving','Cho vay','VND','9999LDS0001','500,000,000 ','450,000,000','GD','1','May 22, 2025 12:00:00 AM','May 22, 2045 12:00:00 AM','Book','Rủi ro','Yes','Non_NPL&VAMC'].join('\t');
  const who = { name: 'Cán Bộ Thử', email: 'can.bo@example.test', branch: 'Chi nhánh Thử' };
  try {
    if (sessionStorage.getItem('phase') !== '2') {
      localStorage.removeItem(KEY);
      document.body.click(); await new Promise(r => setTimeout(r, 50));
      ok('demo không ghi localStorage', localStorage.getItem(KEY) === null);
      ok('dữ liệu demo vẫn che thông tin', piiMasked(DB.customers[0]));
      {
        const got = [], real = window.saveBlob; window.saveBlob = (blob, name) => got.push(name);
        const close = () => document.getElementById('modalRoot').innerHTML = '';
        switchUser('lan.pt'); const d = getC('130045512'); AUTH.reveal = d.cif; VIEW.page = 'detail'; VIEW.cif = d.cif; render();
        document.querySelector('[data-act="save"]').click();
        ok('lưu nháp không tự tải', got.length === 0, got.join());
        document.querySelector('#modalRoot [data-m=ok]')?.click();
        ok('user không có quyền xuất bấm nút thì tải được, đã che', !can.export(ME) && got.length === 1 && got[0].includes('130xxx512'), got.join());
        close(); got.length = 0;
        switchUser('nghia.dt02'); VIEW.page = 'list'; VIEW.tab = 'overdue'; render();
        const two = listRows().filter(x => can.submit(ME, x) && validate(x).errs.length).slice(0, 2); two.forEach(x => VIEW.sel.add(x.cif)); render();
        document.querySelector('[data-bulk="submit"]')?.click();
        ok('chuyển duyệt hàng loạt không hợp lệ thì không tải', two.length === 2 && got.length === 0 && !document.querySelector('#modalRoot .modal'), got.join());
        two.forEach(x => { fillSample(x); VIEW.sel.add(x.cif); }); render();
        document.querySelector('[data-bulk="submit"]')?.click();
        ok('chuyển duyệt hàng loạt hợp lệ tự tải 1 file gộp', got.length === 1 && got[0].includes('2hoso'), got.join() + ' | ' + two.map(x => x.status + ':' + validate(x).errs.length));
        close(); window.saveBlob = real; AUTH.reveal = null; switchUser('nghia.dt02'); VIEW.page = 'home'; render();
      }
      {
        const shared = [], ua = navigator.userAgent;
        Object.defineProperty(navigator, 'userAgent', { configurable: true, get: () => 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)' });
        Object.defineProperty(navigator, 'canShare', { configurable: true, value: () => true });
        Object.defineProperty(navigator, 'share', { configurable: true, value: d => { shared.push(d.files[0].name); return Promise.reject(new DOMException('huỷ', 'AbortError')); } });
        let clicks = 0; const count = e => { if (e.target.download) { clicks++; e.preventDefault(); } }; document.addEventListener('click', count, true);
        saveBlob(new Blob(['x'], { type: 'text/csv' }), 'a.csv');
        ok('iPhone mở bảng Chia sẻ, không mở blob', shared.join() === 'a.csv' && clicks === 0, shared.join() + ' ' + clicks);
        Object.defineProperty(navigator, 'userAgent', { configurable: true, get: () => ua });
        saveBlob(new Blob(['x'], { type: 'text/csv' }), 'b.csv');
        ok('máy khác vẫn tải trực tiếp', shared.length === 1 && clicks === 1, shared.length + ' ' + clicks);
        document.removeEventListener('click', count, true);
      }
      const a = parseHoSo(HEAD + '\n' + ROW), b = parseHoSo(ROW + '\n\n \n' + HEAD);
      ok('đọc tiêu đề trước dữ liệu', a.row, a.error); ok('đọc dữ liệu trước tiêu đề', b.row, b.error);
      ok('số sai nêu tên cột', /Dư nợ/.test(parseHoSo(HEAD + '\n' + ROW.replace('450,000,000', 'abc')).error || ''));
      ok('ngày sai nêu tên cột', /đáo hạn/i.test(parseHoSo(HEAD + '\n' + ROW.replace('May 22, 2045 12:00:00 AM', '31/02/2045')).error || ''));
      ok('NPL bị từ chối', /Non_NPL/.test(parseHoSo(HEAD + '\n' + ROW.replace('Non_NPL&VAMC', 'NPL')).error || ''));
      ok('thiếu tiêu đề báo lỗi', parseHoSo(ROW).error);
      ok('hai dòng dữ liệu báo lỗi', parseHoSo(HEAD + '\n' + ROW + '\n' + ROW).error);
      loadRealCase(a.row, who);
      const c = DB.customers[0], kv = c.data.n1.kv[0];
      ok('đúng 1 hồ sơ', DB.customers.length === 1 && c.cif === '100000001' && c.debt === 450000000);
      ok('maker sửa được', ME.email === who.email && can.edit(ME, c));
      ok('không bịa dữ liệu', c.giayTo === '' && c.dienThoai === '' && c.data.n1.nam_sinh === '' && kv.nghia_vu === '—' && kv.thoi_gian === '20 năm');
      VIEW.page = 'detail'; VIEW.cif = c.cif; VIEW.dt = 'kh'; render(); await new Promise(r => setTimeout(r, 100));
      ok('mở hồ sơ không hỏi mật khẩu', !document.querySelector('input[type=password]') && !!document.querySelector('[data-act="save"]'));
      ok('hiện đầy đủ CIF và tên', document.getElementById('main').textContent.includes('100000001') && document.getElementById('main').textContent.includes('KHACH THU'));
      AUTH.skew += 9 * 60 * 60 * 1000; authTick();
      ok('để lâu không bị khoá', !AUTH.locked && !document.querySelector('[data-idle]'));
      AUTH.skew = 0;
      const files = []; window.saveBlob = (blob, name) => files.push({ blob, name });
      c.data.n1.ks_chuc_vu = '=1+1 <ghi chú>';
      document.querySelector('[data-act="submit"]').click();
      ok('gửi duyệt không hợp lệ thì không tải, không hộp thoại', files.length === 0 && !document.querySelector('#modalRoot .modal') && c.status === 'DRAFT', files.length);
      document.querySelector('[data-act="save"]').click();
      const btn = document.querySelector('#modalRoot [data-m=ok]');
      ok('lưu nháp chỉ hiện nút Lưu file', files.length === 0 && btn && btn.textContent === 'Lưu file', files.length + ' ' + (btn && btn.textContent));
      btn.click();
      ok('bấm Lưu file ra xlsx', files.length === 1 && /^THN_100000001_nhap_\d{8}-\d{4}\.xlsx$/.test(files[0].name), files[0] && files[0].name);
      btn.click(); document.getElementById('xCsv').click();
      ok('lưu lại và tải CSV', files.length === 3 && files[2].name.endsWith('.csv'));
      document.querySelector('#modalRoot [data-m=cancel]').click();
      fillN1(c); c.data.n1.ks_chuc_vu = '=1+1 <ghi chú>'; render();
      document.querySelector('[data-act="submit"]').click();
      ok('gửi duyệt hợp lệ tự tải file chuyenduyet', c.status === 'PENDING' && files.length === 4 && files[3].name.includes('_chuyenduyet_'), c.status + ' ' + files.length);
      const bytes = new Uint8Array(await files[3].blob.arrayBuffer());
      await new Promise(r => setTimeout(r, 50));
      sessionStorage.setItem('phase', '2');
      sessionStorage.setItem('first', JSON.stringify({ R, xlsx: btoa(String.fromCharCode(...bytes)), csv: await files[2].blob.text() }));
      window.ALLOW = true; ALLOW_UNLOAD = true; location.reload(); return;
    }
    const first = JSON.parse(sessionStorage.getItem('first')); R.push(...first.R);
    const c = DB.customers[0];
    ok('mở lại còn hồ sơ và giá trị đã nhập', DB.customers.length === 1 && c.cif === '100000001' && c.status === 'PENDING' && c.data.n1.ks_chuc_vu === '=1+1 <ghi chú>');
    ok('mở lại đúng cán bộ và đơn vị', ME.email === who.email && UNITS[c.unit].name === who.branch);
    ok('không hỏi xác nhận khi đóng trang', !isDirty());
    clearReal(false);
    ok('xoá dữ liệu', localStorage.getItem(KEY) === null);
    done({ xlsx: first.xlsx, csv: first.csv });
  } catch (e) { ok('chạy kiểm thử', false, e.stack || e.message); done({}); }
})();
</script></body>"""

def main():
    s = SRC.read_text(encoding='utf-8')
    s = s.replace('<head>', "<head><script>window.__E=[];addEventListener('error',e=>__E.push(e.message+' @'+e.lineno));</script>", 1)
    i = s.rindex('</body>')
    with tempfile.TemporaryDirectory() as d:
        page = pathlib.Path(d) / 'index.html'
        page.write_text(s[:i] + TEST + s[i + 7:], encoding='utf-8')
        out = subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={d}/profile',
                              '--virtual-time-budget=15000', '--dump-dom', page.as_uri()],
                             capture_output=True, text=True, timeout=90).stdout
    m = re.search(r'<pre id="R">(.*?)</pre>', out, re.S)
    if not m:
        print('KHÔNG CÓ KẾT QUẢ'); return 1
    data = json.loads(html.unescape(m.group(1)))
    R = data['R']
    if data.get('xlsx'):
        z = zipfile.ZipFile(io.BytesIO(base64.b64decode(data['xlsx'])))
        R.append(['xlsx: zip đúng CRC', z.testzip() is None, ''])
        from xml.dom import minidom
        for n in z.namelist():
            minidom.parseString(z.read(n))
        cells = [t.firstChild.data if t.firstChild else '' for t in
                 minidom.parseString(z.read('xl/worksheets/sheet1.xml')).getElementsByTagName('t')]
        for v in ['KHACH THU & A', '=1+1 <ghi chú>', '9999LDS0001', '100000001']:
            R.append([f'xlsx có giá trị {v}', v in cells, ''])
        R.append(['csv chặn công thức', "'=1+1" in data['csv'] or '=1+1' not in data['csv'], ''])
    for name, passed, detail in R:
        print(('ĐẠT ' if passed else 'LỖI ') + name + ('' if passed or not detail else f' → {detail}'))
    failed = sum(not r[1] for r in R)
    print(f'{len(R) - failed}/{len(R)} đạt')
    return 1 if failed else 0

sys.exit(main())
