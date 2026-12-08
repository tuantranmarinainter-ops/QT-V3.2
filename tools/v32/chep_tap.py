# -*- coding: utf-8 -*-
"""CHÉP BẢN TẬP cho làn sửa nhanh V3.2 (B1.17, hội đồng 07/12 N5).

  python -I -X utf8 tools/v32/chep_tap.py --phim <tập thật> --cfg tools/v32/tap/<tập>.json --ra <scratchpad>/<tên> [--place <tập>/<place>.rbxl] [--de]

Chép MỌI tệp/thư mục mà nguồn tập đọc:
  - module[].tep, shot_data, dope_sheet, hoi_tu.dau_vao/theo_doi, va_goc, các khoá đường dẫn trong mục sinh_dien/chon_may/sinh_b6;
  - script trong các lệnh sinh / hoi_tu (đối số đuôi .py/.json/.luau có thật trong tập);
  - dò đệ quy mọi .py đã chép: chuỗi hằng trông như đường dẫn (thử theo gốc tập, thư mục script, cha, ông), tên thư mục gốc
    đứng riêng ('doan3', 'b5'…), và import (tìm <tên>.py trong thư mục script và các thư mục anh em);
  - khoá cfg `chep_them`: danh sách tệp/thư mục tính từ gốc tập, chép bắt buộc (không lọc).
Bỏ ảnh/video/tiếng/place (.jpg .png .mp4 .mp3 .wav .rbxl …), tệp > 5 MB, __pycache__, logs/ban_moi.json.
Tạo tệp dấu `.ban_chep` ở gốc bản chép (vong_nhanh_v32 chỉ chạy khi có dấu này). Giữ mtime (copy2).
--place: chép place sang <ra>_place/ (không mở, không lưu place thật).
--de: cho phép ghi đè thư mục --ra đã có (mặc định chặn nếu --ra có tệp mà không có .ban_chep).
"""
import argparse, ast, json, os, shutil, sys, time
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
BO_DUOI = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tga", ".mp4", ".mov", ".mkv", ".webm", ".avi", ".wav", ".mp3",
           ".m4a", ".ogg", ".flac", ".rbxl", ".rbxlx", ".rbxm", ".zip", ".7z", ".psd", ".exr", ".pyc"}
TRAN_CO = 5 * 1024 * 1024
DUOI_DUONG = (".py", ".json", ".luau", ".lua", ".md", ".txt", ".ass", ".sh", ".jsonl", ".csv")


def loc(p: Path) -> bool:
    """True = được chép."""
    if p.suffix.lower() in BO_DUOI or "__pycache__" in p.parts: return False
    try: return p.stat().st_size <= TRAN_CO
    except OSError: return False


def trong(p: Path, phim: Path):
    try:
        r = p.resolve().relative_to(phim)
        return r if str(r) != "." else None
    except (ValueError, OSError):
        return None


def chuoi_trong_py(f: Path):
    """(chuỗi hằng, tên import) của một tệp .py; lỗi cú pháp thì bỏ qua."""
    try: cay = ast.parse(f.read_text(encoding="utf-8", errors="replace"))
    except (SyntaxError, ValueError): return [], []
    s, im = [], []
    for n in ast.walk(cay):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):  # X / 'b2' / 'do_ghe.json' → 'b2/do_ghe.json'
            ds, x = [], n
            while isinstance(x, ast.BinOp) and isinstance(x.op, ast.Div): ds.append(x.right); x = x.left
            ds.append(x); ds.reverse(); duoi = []
            for o in reversed(ds):
                if isinstance(o, ast.Constant) and isinstance(o.value, str): duoi.insert(0, o.value)
                else: break
            if len(duoi) > 1: s.append("/".join(duoi))
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and 0 < len(n.value) < 260 and "\n" not in n.value:
            s.append(n.value)
        elif isinstance(n, ast.Import): im += [a.name.split(".")[0] for a in n.names]
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level: im.append(n.module.split(".")[0])
    return s, im


def duong_cfg(C):
    """mọi chuỗi đường dẫn tương đối trong cfg (tính từ gốc tập)."""
    ra = [m["tep"] for m in C.get("module", [])]
    for k in ("shot_data", "dope_sheet"):
        if isinstance(C.get(k), str): ra.append(C[k])
    H = C.get("hoi_tu") or {}
    ra += H.get("dau_vao", []) + ([H["theo_doi"]] if H.get("theo_doi") else [])
    for v in C.get("va_goc", []):
        ra += [v.get("goc", ""), v.get("nguon", "")] if isinstance(v, dict) else list(v[:2])
    lenh = [l for ds in (C.get("sinh") or {}).values() for l in ds]
    if H.get("chon_may"): lenh.append(H["chon_may"])
    lenh += H.get("sinh_b6", [])
    for l in lenh:
        ra += [a for a in l if isinstance(a, str) and a.endswith((".py", ".json", ".luau")) and "{" not in a]

    def quet(o):  # khoá đường dẫn trong mục tool chung
        if isinstance(o, str):
            if "/" in o or o.endswith(DUOI_DUONG): ra.append(o)
        elif isinstance(o, dict): [quet(v) for k, v in o.items() if not k.startswith("ghi_chu")]
        elif isinstance(o, list): [quet(v) for v in o]
    for k in ("sinh_dien", "chon_may", "sinh_b6"):
        if isinstance(C.get(k), dict):
            quet({kk: vv for kk, vv in C[k].items() if kk not in ("sua", "shot", "may_tay", "anh_sang_vai", "anh_sang_neo", "tieu_de", "ghi_chu_dope")})
    return ra


def do(phim: Path, C):
    """trả (tệp lẻ, thư mục chép cả cây) dạng đường dẫn tương đối."""
    tep, cay, ly_do = set(), set(), {}

    def them(r: Path, vi):
        p = phim / r
        if p.is_dir():
            if r not in cay: cay.add(r); ly_do[str(r)] = vi; return True
        elif p.is_file():
            if r not in tep: tep.add(r); ly_do[str(r)] = vi; return True
        return False

    for s in duong_cfg(C):
        r = trong(phim / s, phim)
        if r: them(r, "cfg")
    da_quet = set()
    while True:
        pys = {r for r in tep if r.suffix == ".py"}
        for c in cay:
            for d, _, fs in os.walk(phim / c):
                if "__pycache__" not in d: pys |= {(Path(d) / f).relative_to(phim) for f in fs if f.endswith(".py")}
        moi = sorted(r for r in pys if r not in da_quet)
        if not moi: break
        for r in moi:
            da_quet.add(r); f = phim / r; nen = [phim, f.parent, f.parent.parent, f.parent.parent.parent]
            ss, im = chuoi_trong_py(f)
            for s in ss:
                s2 = s.strip().replace("\\", "/").lstrip("./") if not s.startswith("../") else s.strip()
                if not s2 or s2.startswith(("http", "-", "{")) or len(s2) > 200: continue
                if "/" in s2 or s2.endswith(DUOI_DUONG):
                    for b in nen:  # thử mọi gốc (ví dụ 'b0/loi_chuan.json' có cả ở gốc tập lẫn doan4/)
                        rr = trong(b / s2, phim)
                        if rr: them(rr, f"chuỗi trong {r}")
                elif "." not in s2:  # tên thư mục đứng riêng ('doan3', 'b5'): thử gốc tập, thư mục script, cha, ông
                    for b in nen:
                        rr = trong(b / s2, phim)
                        if rr and (phim / rr).is_dir(): them(rr, f"tên thư mục trong {r}")
            for n in im:
                for d in [f.parent] + [x for x in f.parent.parent.iterdir() if x.is_dir()] + ([f.parent.parent] if f.parent != phim else []):
                    c = d / f"{n}.py"
                    rr = trong(c, phim) if c.is_file() else None
                    if rr: them(rr, f"import {n} trong {r}"); break
    # bỏ tệp lẻ đã nằm trong cây
    tep = {r for r in tep if not any(c in r.parents for c in cay)}
    cay = {c for c in cay if not any(o in c.parents for o in cay)}
    return tep, cay, ly_do


def chep1(a: Path, b: Path, ep=False):
    if not ep and not loc(a): return 0
    b.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(a, b); return a.stat().st_size


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Chép bản tập (+ place) cho làn sửa nhanh V3.2; tạo dấu .ban_chep")
    ap.add_argument("--phim", required=True); ap.add_argument("--cfg", required=True); ap.add_argument("--ra", required=True)
    ap.add_argument("--place", default=""); ap.add_argument("--de", action="store_true", help="cho ghi đè --ra đã có")
    A = ap.parse_args()
    T0 = time.perf_counter()
    phim = Path(A.phim).resolve(); C = json.loads(Path(A.cfg).read_text(encoding="utf-8")); ra = Path(A.ra).resolve()
    if (phim / ".ban_chep").exists(): print("⚠️ --phim đã là bản chép (có .ban_chep): chép tiếp từ bản chép.")
    if ra == phim or phim in ra.parents: sys.exit("CHẶN: --ra nằm trong tập nguồn.")
    if ra.exists() and any(ra.iterdir()):
        if not (ra / ".ban_chep").exists(): sys.exit(f"CHẶN: {ra} đã có tệp mà không phải bản chép (thiếu .ban_chep).")
        if not A.de: sys.exit(f"CHẶN: {ra} đã có bản chép. Thêm --de để chép đè, hoặc chọn --ra khác.")
    tep, cay, ly = do(phim, C)
    n = co = 0
    for r in sorted(tep):
        c = chep1(phim / r, ra / r); n += bool(c); co += c
    for c_ in sorted(cay):
        for d, ds, fs in os.walk(phim / c_):
            ds[:] = [x for x in ds if x != "__pycache__"]
            for f in fs:
                a = Path(d) / f; c = chep1(a, ra / a.relative_to(phim)); n += bool(c); co += c
    them = C.get("chep_them", [])
    for s in them:  # chép bắt buộc, không lọc
        a = phim / s
        if a.is_dir():
            for d, ds, fs in os.walk(a):
                for f in fs: p = Path(d) / f; co += chep1(p, ra / p.relative_to(phim), True); n += 1
        elif a.is_file(): co += chep1(a, ra / s, True); n += 1
        else: print(f"⚠️ chep_them không có: {s}")
    (ra / "logs/ban_moi.json").unlink(missing_ok=True)
    (ra / ".ban_chep").write_text(json.dumps({"nguon": str(phim), "cfg": str(Path(A.cfg).resolve()), "luc": time.strftime("%Y-%m-%d %H:%M:%S"),
                                              "tep": sorted(map(str, tep)), "cay": sorted(map(str, cay)), "chep_them": them}, ensure_ascii=False, indent=1),
                                  encoding="utf-8")
    place = ""
    if A.place:
        p = Path(A.place)
        if not p.is_absolute(): p = (phim / p) if (phim / p).exists() else p.resolve()
        if not p.is_file(): sys.exit(f"Không thấy place: {p}")
        dp = ra.parent / (ra.name + "_place"); dp.mkdir(parents=True, exist_ok=True)
        place = dp / p.name; shutil.copy2(p, place)
    print(f"BẢN CHÉP: {ra}  ({n} tệp, {co / 1e6:.1f} MB, {round(time.perf_counter() - T0, 2)} s)")
    print(f"  cây chép nguyên: {', '.join(sorted(map(str, cay)))}")
    print(f"  tệp lẻ: {len(tep)} · chep_them: {len(them)} · dấu .ban_chep đã tạo")
    if place: print(f"  PLACE CHÉP: {place}\n  mở: Start-Process \"{place}\"   (không mở/lưu place thật)")
    cfg = Path(A.cfg)
    print("LỆNH TIẾP:")
    print(f"  python -I -X utf8 tools/v32/kiem_cfg.py --cfg {cfg} --phim \"{ra}\"")
    print(f"  python -I -X utf8 tools/v32/may_chu_v32.py --phim \"{ra}\" --cfg {cfg}")
    print(f"  python -I -X utf8 tools/v32/vong_nhanh_v32.py --phim \"{ra}\" --cfg {cfg} --loai may --shot <id>")


if __name__ == "__main__":
    main()
