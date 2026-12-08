"""Update Beta 1 của V3.2: áp, gỡ, sao lưu.
  python -I -X utf8 tools/v32/beta1.py sao_luu   # chụp bản trước Beta 1 (chỉ 1 lần, không ghi đè)
  python -I -X utf8 tools/v32/beta1.py ap        # nối mục Beta 1 vào cuối V3.2
  python -I -X utf8 tools/v32/beta1.py go        # gỡ mục, giữ mọi chỉnh sửa khác của V3.2
  python -I -X utf8 tools/v32/beta1.py kiem      # băm lại bản sao lưu
"""
import hashlib, json, pathlib, shutil, sys
G = pathlib.Path(__file__).resolve().parents[2]
MD = G / 'Roblox_Story_Director_Prompt_V3_2_Ro.md'
B = G / 'cap_nhat_v32/beta1'
P = G / '29.11 BAO TEST V3.2 RUA XE MOI'
DAU, CUOI = b'## UPDATE BETA 1 ', '*(Hết Update Beta 1)*'.encode()


def bam(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def ap(md, muc):
    if DAU in md:
        raise SystemExit('Beta 1 đã áp, gỡ trước rồi áp lại')
    nl = b'\r\n' if b'\r\n' in md else b'\n'
    muc = muc.replace(b'\r\n', b'\n').strip().replace(b'\n', nl)
    return md + muc + nl + nl + CUOI


def go(md):
    i, j = md.find(DAU), md.find(CUOI)
    if i < 0 or j < i:
        raise SystemExit('không thấy mục Beta 1')
    return md[:i] + md[j + len(CUOI):]


def sao_luu():
    d = B / 'goc'
    if d.exists():
        raise SystemExit('đã có bản sao lưu, không ghi đè')
    ds = [MD] + sorted((G / 'tools/kiem_kich_ban').glob('*.py')) + [f for f in (G / 'tools/v32').iterdir() if f.is_file() and f.name != 'beta1.py']
    ds += [f for f in P.rglob('*') if f.is_file() and (f.suffix in ('.md', '.json', '.luau', '.py') and 'anh' not in f.parts and 'tam' not in f.parts)]
    ds += [P / 'Rua xe moi V3.2 PHIM.rbxl', P / 'b9/phim_ban_xuat_b9.mp4', P / 'km/video_nhap_v2.mp4']
    so = {}
    for f in ds:
        r = f.relative_to(G)
        t = d / r
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, t)
        so[r.as_posix()] = bam(t)
    (B / 'bam.json').write_text(json.dumps(so, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(so), 'file', round(sum((d / k).stat().st_size for k in so) / 1e6, 1), 'MB')


def kiem():
    so = json.loads((B / 'bam.json').read_text(encoding='utf-8'))
    x = [k for k, v in so.items() if not (B / 'goc' / k).exists() or bam(B / 'goc' / k) != v]
    print(len(so) - len(x), '/', len(so), 'file khớp', x)
    return bool(x)


if __name__ == '__main__':
    v = sys.argv[1] if len(sys.argv) == 2 else ''
    if v == 'sao_luu': sao_luu()
    elif v == 'kiem': sys.exit(kiem())
    elif v == 'ap': MD.write_bytes(ap(MD.read_bytes(), (B / 'UPDATE_BETA1.md').read_bytes())); print('đã áp')
    elif v == 'go': MD.write_bytes(go(MD.read_bytes())); print('đã gỡ')
    else: sys.exit(__doc__)
