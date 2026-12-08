"""Danh sách bước bắt buộc, chép NGUYÊN VĂN từ V3.2 (không rút gọn).
  python -I -X utf8 tools/v32/sinh_buoc_bat_buoc.py          # ra cap_nhat_v32/beta1/BUOC_BAT_BUOC.md và .json
  python -I -X utf8 tools/v32/sinh_buoc_bat_buoc.py kiem     # V3.2 đổi mà chưa sinh lại, hoặc sót dòng: mã thoát 1
Mỗi đoạn cấp ngoài cùng (gạch đầu dòng, số, hàng bảng, câu) là một mục; dòng thụt vào đi kèm mục cha. Không mục nào bị bỏ; mục không áp dụng chỉ được gắn nhãn.
"""
import hashlib, json, pathlib, re, sys
G = pathlib.Path(__file__).resolve().parents[2]
MD = G / 'Roblox_Story_Director_Prompt_V3_2_Ro.md'
RA = G / 'cap_nhat_v32/beta1'
# tiêu đề '## ' -> mã nhóm; theo thứ tự chạy
NHOM = [('CÁCH BẠN LÀM VIỆC', 'L'), ('KẾ THỪA', 'KT'), ('THỨ TỰ DỰNG', 'TT'), ('CỔNG KIỂM SỚM', 'CS'), ('NÓI VỚI TÔI MỘT LẦN', 'NV')] + \
       [(f'BƯỚC {k} ', f'B{k}') for k in range(10)] + [('KIỂM MÁY SAU BƯỚC 6', 'KM'), ('LUẬT GHI THÊM', 'LT')]


def doc():
    L = MD.read_text(encoding='utf-8').split('\n')
    i = next(k for k, x in enumerate(L) if x.startswith('## UPDATE BETA 1'))
    L = L[:i]
    muc, nhom, con, n, dem, dong, hang_dau = [], None, '', {}, 0, {}, False
    for k, x in enumerate(L, 1):
        x = x.rstrip('\r')
        if x.startswith('## '):
            nhom = next((m for t, m in NHOM if x[3:].startswith(t)), None); con = x[3:].strip(); continue
        if x.startswith('### '):
            con = x[4:].strip(); continue
        if not nhom or not x.strip() or re.match(r'^\s*\|[\s:|-]+\|\s*$', x) or x.strip() in ('---', '```') or x.strip().startswith('```'): continue
        dem += 1
        if muc and x[0] in ' \t' and muc[-1]['nhom'] == nhom and muc[-1]['con'] == con:
            muc[-1]['chu'] += '\n' + x; muc[-1]['den'] = k; continue
        n[nhom] = n.get(nhom, 0) + 1
        muc.append(dict(ma=f'{nhom}.{n[nhom]:03d}', nhom=nhom, con=con, dong=k, den=k, chu=x))
    for m in muc: m['nhan'] = nhan(m)
    phu = sum(len(m['chu'].split('\n')) for m in muc)
    assert phu == dem, (phu, dem)
    return L, muc, dem


def bang_b118():
    """Bảng nhãn B1.18 trong UPDATE_BETA1.md: {mã: nhãn}. Dòng chỉ có mã + nhãn MIỄN → MIỄN hẳn;
    dòng có "ý N" hoặc nhãn "MIỄN phần…" → vẫn LÀM, ghi chú phần miễn (khoá không cho bỏ cả mục)."""
    f = RA / 'UPDATE_BETA1.md'
    if not f.exists(): return {}
    t = f.read_text(encoding='utf-8')
    i = t.find('### B1.18')
    if i < 0: return {}
    kq = {}
    for d in t[i:].splitlines()[1:]:
        if d.startswith('#'): break
        o = [x.strip() for x in d.strip().strip('|').split('|')]
        if len(o) < 2 or not re.search(r'[A-Z]+\d*\.\d{3}', o[0]): continue
        y = re.search(r'ý \d+', o[0])
        for ma in re.findall(r'[A-Z]+\d*\.\d{3}', o[0]):
            if o[1].startswith('MIỄN:') and not y: kq[ma] = o[1]
            elif o[1].startswith('MIỄN'): kq[ma] = f'LÀM ({y.group(0) + " " if y else ""}{o[1]}; B1.18)'
    return kq


B118 = bang_b118()


def nhan(m):
    """LÀM là mặc định. Nhãn khác chỉ theo bảng chốt của người dùng (kể cả bảng B1.18), không suy đoán."""
    if m.get('ma') in B118: return B118[m['ma']]
    c, t = m['con'].lower(), m['chu']
    dau = t.split('\n')[0]
    if m['nhom'] == 'KM': return 'KM'  # từng ý theo bảng B1.14 ý 4
    if m['nhom'] == 'TT' and re.search(r'^\s*[78]\. \*\*(Bước S|Nhập về Roblox)', dau): return 'MIỄN: bỏ SYNC 29/11'
    if re.search(r'(?i)^\W*\**(sfx|nhạc nền|âm thanh|tiếng động)\b', dau): return 'MIỄN: tạm bỏ âm thanh'
    return 'LÀM'


def main():
    L, muc, dem = doc()
    bam = hashlib.sha1('\n'.join(L).encode()).hexdigest()[:12]
    if sys.argv[1:] == ['kiem']:
        f = RA / 'BUOC_BAT_BUOC.json'
        cu = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
        # đối chiếu ngược: mọi dòng có chữ của các mục nhóm phải nằm trong danh sách
        co = {d for m in cu.get('muc', []) for d in range(m['dong'], m['den'] + 1)}
        sot = [k for m in muc for k in range(m['dong'], m['den'] + 1) if k not in co]
        thieu_nhom = [x[1] for x in NHOM if x[1] not in {m['nhom'] for m in cu.get('muc', [])}]
        chu = [m['ma'] for m in cu.get('muc', []) if any(y and y not in '\n'.join(L).replace('\r', '') for y in m['chu'].split('\n'))]
        ok = cu.get('bam') == bam and not sot and not thieu_nhom and not chu
        print('ĐẠT' if ok else 'LỖI', f'{len(cu.get("muc", []))} mục, {dem} dòng, sót {len(sot)}, nhóm thiếu {thieu_nhom}, chữ khác {chu[:5]}, băm {"khớp" if cu.get("bam") == bam else "LỆCH"}')
        sys.exit(0 if ok else 1)
    (RA / 'BUOC_BAT_BUOC.json').write_text(json.dumps(dict(bam=bam, dong=dem, muc=muc), ensure_ascii=False, indent=0), encoding='utf-8')
    o = ['# Danh sách bước bắt buộc của V3.2 (máy chép nguyên văn, cấm sửa tay)', '', f'{len(muc)} mục, {dem} dòng, băm V3.2 {bam}. Sinh lại: `python -I -X utf8 tools/v32/sinh_buoc_bat_buoc.py`. Cách dùng: B1.14.', '']
    n2 = c2 = None
    for m in muc:
        if m['nhom'] != n2: n2 = m['nhom']; o += ['', f'## {n2}']
        if m['con'] != c2: c2 = m['con']; o += ['', f'### {c2}']
        o.append(f'**{m["ma"]}** · {m["nhan"]} · dòng {m["dong"]}\n\n{m["chu"]}\n')
    (RA / 'BUOC_BAT_BUOC.md').write_text('\n'.join(o), encoding='utf-8')
    d = {}
    for m in muc: d.setdefault(m['nhom'], []).append(m['nhan'])
    for k, v in d.items(): print(k, len(v), {x: v.count(x) for x in set(v)})
    print(len(muc), 'mục', dem, 'dòng')


main()
