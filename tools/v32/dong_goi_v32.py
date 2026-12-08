"""ĐÓNG GÓI SKILL V3.2 sang máy khác (08/12/2026).

Chép đúng các file skill phim-v32 cần (giữ nguyên đường dẫn từ gốc kho) vào một thư mục gói,
bỏ ảnh, video, __pycache__, dữ liệu tập; kèm CAI_DAT.md, requirements.txt, .gitignore.

  python -I -X utf8 tools/v32/dong_goi_v32.py --ra <thư mục gói>   # chép (xoá file cũ trong gói, giữ .git)
  python -I -X utf8 tools/v32/dong_goi_v32.py --ra <gói> --kiem    # thêm: kiểm tĩnh import trong gói (không chạy tool)

Sau đó vào <gói>: git add -A, git commit, git push.
"""
import argparse, fnmatch, pathlib, shutil, sys

G = pathlib.Path(__file__).resolve().parents[2]

# (đường dẫn từ gốc kho, có chép cả cây con không)
NGUON = [
    '.claude/skills/phim-v32/SKILL.md',
    '.claude/agents/cham-ab.md',
    'tools/v32/', 'tools/kiem_kich_ban/', 'tools/kho_kit/', 'tools/mat_dong/tfe_chung/',
    'tools/mat_dong/kiem_hien/render_ok.json',
    'tools/tap_phim/duong_dan.py', 'tools/chup_studio.py', 'tools/to_tinh/',
    'tools/buoc_timer.py', 'tools/timing_report.py',
    'Roblox_Story_Director_Prompt_V3_2_Ro.md',
    'cap_nhat_v32/beta1/UPDATE_BETA1.md', 'cap_nhat_v32/beta1/BUOC_BAT_BUOC.json',
    'cap_nhat_v32/beta1/BUOC_BAT_BUOC.md', 'cap_nhat_v32/beta1/NHAT_KY.md', 'cap_nhat_v32/beta1/bam.json',
    'quy_trinh_v4_lauren/B6_layout_shot.md',
    'logs/v32_so_do/bang_doi_chieu.md', 'logs/v32_so_do/artifact/index.html',
]
BO = ['__pycache__', '*.pyc', '*.png', '*.jpg', '*.jpeg', '*.webp', '*.gif', '*.mp4', '*.mp3', '*.wav',
      '*.rbxl', '*.rbxm', '*.zip', 'artifact_rua_xe', 'artifact', 'rua_xe_mau.html', 'artifact_url.txt',
      'tap/*.json', '_kiem', '.pytest_cache', 'tao_artifact_*.py', 'so_do_loi_rua_xe.py']
GIU = ['tap/_mau.json', 'logs/v32_so_do/artifact/index.html']
LOC_TEN = ['.env', '*token*', '*secret*', 'credentials*', '*.key', '*.pem']
TRAN_FILE = 2 * 1024 * 1024

def bo(rel):
    if any(rel.endswith(g) for g in GIU): return False
    parts = rel.split('/')
    for g in BO:
        if '/' in g:
            if fnmatch.fnmatch('/'.join(parts[-2:]), g): return True
        elif any(fnmatch.fnmatch(p, g) for p in parts): return True
    return any(fnmatch.fnmatch(parts[-1].lower(), g) for g in LOC_TEN)

def chep(ra):
    ra.mkdir(parents=True, exist_ok=True)
    for c in ra.iterdir():
        if c.name == '.git': continue
        shutil.rmtree(c) if c.is_dir() else c.unlink()
    n = 0; tong = 0
    for s in NGUON:
        src = G / s
        if not src.exists(): sys.exit(f'THIẾU nguồn: {s}')
        fs = [src] if src.is_file() else [p for p in src.rglob('*') if p.is_file()]
        for f in fs:
            rel = f.relative_to(G).as_posix()
            if bo(rel): continue
            if f.stat().st_size > TRAN_FILE: print(f'  bỏ (quá 2 MB): {rel}'); continue
            d = ra / rel; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, d)
            n += 1; tong += f.stat().st_size
    (ra / 'requirements.txt').write_text('pillow\nnumpy\nzstandard\npytest\n', encoding='utf8')
    (ra / '.gitignore').write_text('__pycache__/\n*.pyc\n.pytest_cache/\n', encoding='utf8')
    (ra / '.gitattributes').write_text('* -text\n', encoding='utf8')  # giữ nguyên byte: bam.json băm file luật, đổi CRLF là lệch
    shutil.copy2(G / 'tools/v32/CAI_DAT_GOI.md', ra / 'CAI_DAT.md')
    # Bộ giữ lượt giu_luot là của V4.2 (kéo cả pipeline V4.2), gói V3.2 không mang: trong bản chép, có thì gọi, thiếu thì bỏ qua
    import re
    for rel in ('tools/chup_studio.py', 'tools/to_tinh/chup_nhanh.py', 'tools/to_tinh/chup_lich.py'):
        cs = ra / rel; t = cs.read_text(encoding='utf8')
        t2, k = re.subn(r'import giu_luot; giu_luot\.tu_argv\(("[a-z_]+")\)',
                        r"__import__('importlib.util').util.find_spec('giu_luot') and __import__('giu_luot').tu_argv(\1)", t)
        if k != 1: sys.exit(f'{rel}: không thấy đúng 1 dòng giu_luot, sửa dong_goi_v32.py')
        cs.write_text(t2, encoding='utf8')
    print(f'Đã chép {n} file, {tong/1024/1024:.1f} MB vào {ra}')

def kiem(ra):
    """Kiểm tĩnh (không chạy tool): mọi import không thuộc thư viện chuẩn/pip phải có file .py trong gói."""
    import ast
    pip = {'PIL', 'numpy', 'zstandard', 'pytest', 'cv2', 'giu_luot'}  # giu_luot: tuỳ chọn (V4.2), xem vá trong chep()
    co = {p.stem for p in ra.rglob('*.py')} | {p.name for p in ra.rglob('*') if p.is_dir()}
    loi = 0
    for f in sorted(ra.rglob('*.py')):
        try: t = ast.parse(f.read_text(encoding='utf8'))
        except SyntaxError as e: loi += 1; print(f'LỖI cú pháp {f.relative_to(ra)}: {e}'); continue
        for n in ast.walk(t):
            if isinstance(n, ast.Import): ms = [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0: ms = [n.module]
            elif isinstance(n, ast.Call) and getattr(n.func, 'id', '') == '__import__' and n.args and isinstance(n.args[0], ast.Constant): ms = [n.args[0].value]
            else: continue
            for m in ms:
                r = m.split('.')[0]
                if r in sys.stdlib_module_names or r in pip or r in co: continue
                loi += 1; print(f'THIẾU {r} <- {f.relative_to(ra).as_posix()}')
    print('KIỂM: ' + ('ĐẠT, không thiếu import' if not loi else f'{loi} import thiếu'))
    return loi

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--ra', required=True); ap.add_argument('--kiem', action='store_true')
    A = ap.parse_args(); ra = pathlib.Path(A.ra).resolve()
    if ra == G or G in ra.parents: sys.exit('--ra phải nằm ngoài kho dự án')
    chep(ra)
    if A.kiem: sys.exit(1 if kiem(ra) else 0)
