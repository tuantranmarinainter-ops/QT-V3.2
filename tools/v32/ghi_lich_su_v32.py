"""Ghi lịch sử test V3.2 (cây phiên A.1.x) vào v32_test_2811/lich_su_v32.json, rồi đẩy lên db artifact "Quy trình V3.2".

Cách dùng (python -I):
  # thêm việc mới (in ra id V<n>); --id để sửa việc đã có
  python -I tools/v32/ghi_lich_su_v32.py viec --buoc B1 --phien A.1.2 --ten "Viết 1A–1C" \
      --input "Người dùng yêu cầu gì" --output "Ra cái gì" [--trang-thai dang_lam|cho_duyet|dat|loi] [--phut 12] [--token 85]
  # ghi một lần sửa (yêu cầu sửa → đã sửa gì → kết quả)
  python -I tools/v32/ghi_lich_su_v32.py sua --id V3 --yeu-cau "Thoại câu 4 dài" --sua "Cắt còn 9 chữ" --ket-qua dat|chua_dat [--phut 3] [--token 20]
  # chốt việc đạt (cộng thêm giờ/token nếu có)
  python -I tools/v32/ghi_lich_su_v32.py xong --id V3 [--phut 5] [--token 30]
  # nạp số liệu lần chạy V3.2 trước (Tập 1) từ logs/timing_report.md
  python -I tools/v32/ghi_lich_su_v32.py tap1
  python -I tools/v32/ghi_lich_su_v32.py db     # in lệnh đẩy lên db
Đẩy lên db: ArtifactData action=set, url=<URL>, collection=lich_su, doc_id=hien_tai, file_path=<file json>
  (if_version = version lần get trước). Trang bấm "Cập nhật" là thấy.
Bước hợp lệ: B0 B1 B2 B6 KM B3 B4 B5 B7 B8 B9 TONG (TONG = việc của phiên cha).
"""
import argparse, datetime, json, os, re, sys

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILE = os.path.join(GOC, 'v32_test_2811', 'lich_su_v32.json')
URL_FILE = os.path.join(GOC, 'tools', 'v32', 'artifact_url.txt')
BUOC = ['B0', 'B1', 'B2', 'B6', 'KM', 'B3', 'B4', 'B5', 'B7', 'B8', 'B9', 'TONG']
TT = ['dang_lam', 'cho_duyet', 'dat', 'loi']


def bay_gio():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def so(x):
    return None if x is None else (int(x) if float(x).is_integer() else round(float(x), 1))


def cong(a, b):
    if b is None:
        return a
    return so((a or 0) + b)


def nap(f):
    if os.path.exists(f):
        return json.load(open(f, encoding='utf-8'))
    return {'cap_nhat': None, 'viec': [], 'tap1': []}


def luu(f, d):
    d['cap_nhat'] = bay_gio()
    os.makedirs(os.path.dirname(f), exist_ok=True)
    json.dump(d, open(f, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)


def tim(d, vid):
    for v in d['viec']:
        if v['id'] == vid:
            return v
    sys.exit('LỖI: không có việc ' + vid)


def doc_tap1():
    p = os.path.join(GOC, 'logs', 'timing_report.md')
    t = open(p, encoding='utf-8').read()
    i = t.index('## Tập 1: theo bước')
    out = []
    for ln in t[i:].split('\n')[1:]:
        if ln.startswith('## '):
            break
        m = re.match(r'^\| (Bước \d+) \| (\d+) \| (\d+) \| ([\d:]+) \|.*\| ([\d,.]+)k \|$', ln)
        if m:
            out.append({'buoc': m.group(1), 'phien': int(m.group(2)), 'luot': int(m.group(3)),
                        'thoi_gian': m.group(4), 'token_k': float(m.group(5).replace(',', ''))})
    return out


def in_db(f):
    url = open(URL_FILE, encoding='utf-8').read().strip() if os.path.exists(URL_FILE) else '<URL artifact>'
    print('Đẩy db: ArtifactData action=set url=%s collection=lich_su doc_id=hien_tai file_path=%s' % (url, f))


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    ap = argparse.ArgumentParser(description='Ghi lịch sử test V3.2')
    ap.add_argument('--file', default=FILE)
    sub = ap.add_subparsers(dest='lenh', required=True)
    v = sub.add_parser('viec')
    v.add_argument('--id')
    v.add_argument('--buoc', choices=BUOC)
    v.add_argument('--phien')
    v.add_argument('--ten')
    v.add_argument('--input')
    v.add_argument('--output')
    v.add_argument('--trang-thai', choices=TT)
    v.add_argument('--phut', type=float)
    v.add_argument('--token', type=float, help='nghìn token')
    v.add_argument('--t', help='giờ bắt đầu ISO (mặc định: bây giờ)')
    s = sub.add_parser('sua')
    s.add_argument('--id', required=True)
    s.add_argument('--yeu-cau', required=True)
    s.add_argument('--sua', required=True)
    s.add_argument('--ket-qua', required=True, choices=['dat', 'chua_dat'])
    s.add_argument('--phut', type=float)
    s.add_argument('--token', type=float)
    x = sub.add_parser('xong')
    x.add_argument('--id', required=True)
    x.add_argument('--phut', type=float)
    x.add_argument('--token', type=float)
    sub.add_parser('tap1')
    sub.add_parser('db')
    a = ap.parse_args()
    d = nap(a.file)

    if a.lenh == 'viec':
        if a.id:
            r = tim(d, a.id)
        else:
            if not (a.buoc and a.phien and a.ten):
                sys.exit('LỖI: việc mới cần --buoc --phien --ten')
            n = max([int(q['id'][1:]) for q in d['viec']] + [0]) + 1
            r = {'id': 'V%d' % n, 'bat_dau': a.t or bay_gio(), 'ket_thuc': None, 'phut': None, 'token_k': None,
                 'trang_thai': 'dang_lam', 'lan_sua': []}
            d['viec'].append(r)
        for k, val in (('buoc', a.buoc), ('phien', a.phien), ('ten', a.ten), ('input', a.input),
                       ('output', a.output), ('trang_thai', a.trang_thai)):
            if val is not None:
                r[k] = val
        if a.phut is not None:
            r['phut'] = so(a.phut)
        if a.token is not None:
            r['token_k'] = so(a.token)
        if r.get('trang_thai') == 'dat' and not r.get('ket_thuc'):
            r['ket_thuc'] = bay_gio()
        print('Đã ghi', r['id'], '·', r.get('buoc'), r.get('phien'), r.get('ten'))
    elif a.lenh == 'sua':
        r = tim(d, a.id)
        r['lan_sua'].append({'lan': len(r['lan_sua']) + 1, 't': bay_gio(), 'yeu_cau': a.yeu_cau, 'sua': a.sua,
                             'ket_qua': a.ket_qua, 'phut': so(a.phut), 'token_k': so(a.token)})
        r['phut'] = cong(r.get('phut'), a.phut)
        r['token_k'] = cong(r.get('token_k'), a.token)
        if a.ket_qua == 'dat':
            r['trang_thai'] = 'dat'
            r['ket_thuc'] = bay_gio()
        print('Đã ghi lần sửa %d cho %s (%s)' % (len(r['lan_sua']), a.id, a.ket_qua))
    elif a.lenh == 'xong':
        r = tim(d, a.id)
        r['phut'] = cong(r.get('phut'), a.phut)
        r['token_k'] = cong(r.get('token_k'), a.token)
        r['trang_thai'] = 'dat'
        r['ket_thuc'] = bay_gio()
        print('Đã chốt đạt', a.id)
    elif a.lenh == 'tap1':
        d['tap1'] = doc_tap1()
        print('Đã nạp %d bước Tập 1' % len(d['tap1']))
    if a.lenh != 'db':
        luu(a.file, d)
    in_db(a.file)


if __name__ == '__main__':
    main()
