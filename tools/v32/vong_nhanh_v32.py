# -*- coding: utf-8 -*-
"""LÀN SỬA NHANH V3.2 (B1.17): sửa nguồn → sinh lại → nạp nóng chỉ module đổi → chụp shot bẩn ± 1 + T1 → lưới ảnh.

Bước 1 (máy, Python):
  python -I -X utf8 tools/v32/vong_nhanh_v32.py --phim <tập> --cfg tools/v32/tap/<tập>.json --loai <loại> [--shot 58,60] [--t 73.4-75.2] [--vong ten]
    loại: may | anim | dong_tac | mat | toc_di | cho_dung | tach_shot
      may                 chạy chuỗi sinh 'may'; shot bẩn = --shot + shot có dữ liệu máy đổi
      anim/dong_tac/mat   chuỗi 'anim'; cần --shot hoặc --t (khoảng giờ bị sửa)
      toc_di/cho_dung     chuỗi 'toc_di' rồi VÒNG HỘI TỤ: chon_may ↔ sinh_b6 tới khi shot_data đứng yên (tối đa cfg.hoi_tu.toi_da lượt)
      tach_shot           chuỗi 'tach_shot'; shot bẩn = shot mới/đổi/mất (mất thì lấy 2 shot kề) ± 1
  In ra MỘT lệnh Luau để Claude gọi execute_luau (Edit) trên bản chép place: nạp nóng + chụp + T1 + lưới.
Bước 2 (sau khi Luau chạy xong):
  python -I -X utf8 tools/v32/vong_nhanh_v32.py --bao <vong> [--ra logs/v32_dope_nhanh/vong]
    in giờ máy (Python + Luau + lưới), shot bẩn, lưới ảnh, kiểm T1 (đúng shot theo giờ, máy nhảy trong shot); thoát 1 nếu quá 60 s hoặc T1 lỗi.
Cần máy chủ chạy sẵn: python -I -X utf8 tools/v32/may_chu_v32.py --phim <tập> --cfg <cfg>
Luật: chỉ chạy trên BẢN CHÉP tập + bản chép place; không thay doi_chieu/cong chot/B8 chính thức (chạy một lần sau khi hết sửa, B1.17).
--ghi_tap <tập thật>: ghi vòng vào <tập>/logs/lan_nhanh.json; khoa_quay chặn final tới khi chốt lại cổng B6, B7, B8 sau vòng cuối (B8.903).
Lệnh sinh trong cfg được dùng {GOC} (gốc dự án), {CFG} (đường cfg), {PHIM} (bản chép); cwd = bản chép.
BÁO ĐỎ + thoát 1 (hội đồng 07/12 N5, sổ lỗi S33) — kiểm sau chuỗi sinh + hội tụ, trước khi ra lệnh Luau:
  - S33 bộ vá dùng bản gốc đóng băng: cfg `va_goc` = [[gốc, nguồn], …]; nguồn vừa được sinh lại trong vòng này mà băm khác gốc
    → bộ vá vẫn vá trên gốc cũ, sửa KHÔNG tới Studio. Lệch nhưng nguồn không sinh lại trong vòng → chỉ ⚠️.
  - dope_sheet cũ: loại anim/dong_tac/mat/toc_di/cho_dung, hoặc module diễn đổi băm, mà cfg `dope_sheet` không được sinh lại trong vòng.
  --bo_qua_do "<lý do>": vẫn ra lệnh Luau (ghi lý do vào ke_hoach.json) — chỉ để thử, không dùng khi sửa thật.
"""
import argparse, hashlib, json, re, subprocess, sys, time, urllib.request
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
RA_MAC_DINH = GOC / "logs/v32_dope_nhanh/vong"
NHOM = {"may": "may", "anim": "anim", "dong_tac": "anim", "mat": "anim", "toc_di": "toc_di", "cho_dung": "toc_di", "tach_shot": "tach_shot"}
TRAN_GIAY = 60.0
SHOT_RE = re.compile(r'\{\["id"\]="([^"]+)",\["cau"\]=([\d.]+),\["t0"\]=([\d.]+),\["t1"\]=([\d.]+)')


def doc_shot(f):
    """{id: (t0, t1, văn bản mục)} theo thứ tự trong RX_MayData/ShotList."""
    s = Path(f).read_text(encoding="utf-8"); ms = list(SHOT_RE.finditer(s)); ra = {}
    for i, m in enumerate(ms):
        het = ms[i + 1].start() if i + 1 < len(ms) else len(s)
        ra[m.group(1)] = (float(m.group(3)), float(m.group(4)), s[m.start():het].rstrip(",\n }"))
    return ra


def bam(f):
    p = Path(f)
    return hashlib.sha1(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() if p.exists() else ""


def chay(lenh, phim, nhan, gio):
    t = time.perf_counter()
    r = subprocess.run(lenh, cwd=phim, capture_output=True, text=True, encoding="utf-8", errors="replace")
    py = next((Path(x).name for x in lenh if str(x).endswith(".py")), lenh[-1])
    co = [x for x in lenh if str(x) in ("--chi", "--shot")]
    gio.append((nhan + " " + py + (" " + " ".join(lenh[lenh.index(co[0]):lenh.index(co[0]) + 2]) if co else ""), round(time.perf_counter() - t, 3)))
    if r.returncode:
        sys.exit(f"LỖI sinh: {' '.join(lenh)}\n{(r.stdout + r.stderr)[-1500:]}")


def ke(ids, thu_tu):
    ra = set()
    for i in ids:
        if i in thu_tu:
            k = thu_tu.index(i); ra.update(thu_tu[max(0, k - 1):k + 2])
    return ra


def khung(t0, t1, fps, n):
    a, b = int(t0 * fps) + 1, int(t1 * fps - 1e-6) - 1
    if b < a: a = b = int((t0 + t1) / 2 * fps)
    if n == 1: return [(a + b) // 2]
    return sorted({a + (b - a) * i // (n - 1) for i in range(n)})


def mo_rong(l, phim, cfg):
    """thay {GOC} {CFG} {PHIM} trong một lệnh sinh."""
    return [a.replace("{GOC}", str(GOC)).replace("{CFG}", str(cfg)).replace("{PHIM}", str(phim)) if isinstance(a, str) else a for a in l]


def mtime(f):
    try: return Path(f).stat().st_mtime_ns
    except OSError: return 0


def lam(A):
    T0 = time.perf_counter()
    phim = Path(A.phim).resolve(); C = json.loads(Path(A.cfg).read_text(encoding="utf-8"))
    # hội đồng 07/12 (N5): chặn theo DẤU bản chép, không theo tên thư mục (tên cũ để lọt mọi tập thật khác)
    if not (phim / ".ban_chep").exists() or (phim / "logs/ban_moi.json").exists():
        sys.exit("CHẶN: --phim không phải bản chép (thiếu tệp .ban_chep, hoặc có logs/ban_moi.json của tập thật)."
                 " Làn nhanh chỉ chạy trên bản chép tập trong scratchpad, có tệp .ban_chep ở gốc.")
    fps = C.get("fps", 24); sd = phim / C["shot_data"]; nhom = NHOM[A.loai]; cfgp = Path(A.cfg).resolve()
    truoc = doc_shot(sd); bam0 = {m["ten"]: bam(phim / m["tep"]) for m in C["module"]}
    # mốc trước vòng cho kiểm ĐỎ: mtime nguồn của bộ vá (S33) + dope_sheet
    VA = [(v["goc"], v["nguon"]) if isinstance(v, dict) else (v[0], v[1]) for v in C.get("va_goc", [])]
    mt0 = {f: mtime(phim / f) for _, f in VA}
    dope_f = C.get("dope_sheet"); mt_dope0 = mtime(phim / dope_f) if dope_f else 0
    goc_truoc = set(x for x in (A.shot.split(",") if A.shot else []) if x)
    if A.t:
        a_, b_ = (float(x) for x in A.t.split("-")); goc_truoc |= {i for i, v in truoc.items() if v[0] < b_ and v[1] > a_}
    gio = []
    for l in C["sinh"].get(nhom, []): chay(mo_rong(l, phim, cfgp), phim, "sinh", gio)
    luot = 0
    if nhom == "toc_di" and C.get("hoi_tu"):
        H = C["hoi_tu"]
        lenh_may = mo_rong(H["chon_may"], phim, cfgp)
        if H.get("chon_may_theo_shot") and goc_truoc:  # chỉ tính lại shot bị đụng (chon_may --shot), mục tiêu < 60 s
            lenh_may = lenh_may + ["--shot", ",".join(sorted(goc_truoc))]
        for luot in range(1, H.get("toi_da", 2) + 1):
            h0 = bam(phim / H["theo_doi"])
            chay(lenh_may, phim, f"hội tụ {luot}: chon_may", gio)
            h1 = bam(phim / H["theo_doi"])
            dv0 = [bam(phim / f) for f in H.get("dau_vao", [])]
            for l in H["sinh_b6"]: chay(mo_rong(l, phim, cfgp), phim, f"hội tụ {luot}: sinh_b6", gio)
            if h1 == h0: break
            # sinh_b6 không đổi tệp nào chon_may đọc (cfg.hoi_tu.dau_vao) → lượt sau ra y hệt, khỏi chạy (chon_may tốn ~40 s/lượt)
            if H.get("dau_vao") and dv0 == [bam(phim / f) for f in H["dau_vao"]]: break
    sau = doc_shot(sd); thu_tu = list(sau)
    doi_mod = [k for k, v in bam0.items() if bam(phim / next(m["tep"] for m in C["module"] if m["ten"] == k)) != v]
    # ---- kiểm ĐỎ (S33 + dope_sheet cũ) ----
    do, vang = [], []
    for g, f in VA:
        if bam(phim / g) and bam(phim / f) and bam(phim / g) != bam(phim / f):
            if mtime(phim / f) != mt0[f]:
                do.append(f"S33: {f} vừa sinh lại nhưng bộ vá vá trên bản gốc đóng băng {g} (băm lệch) → sửa không tới Studio. "
                          f"Bỏ bản gốc đóng băng: bộ vá phải đọc thẳng {f}, hoặc chép lại gốc trước khi vá.")
            else: vang.append(f"{g} ≠ {f} (nguồn không sinh lại trong vòng này)")
    if dope_f:
        mod_dien = C.get("dien", "").split("/")[0]
        dien_doi = [m["ten"] for m in C["module"] if m.get("cha") == mod_dien and m["ten"] in doi_mod]
        if (nhom in ("anim", "toc_di") or dien_doi) and mtime(phim / dope_f) == mt_dope0:
            do.append(f"DOPE: {dope_f} không được sinh lại trong vòng {A.loai} (module diễn đổi: {dien_doi or '—'}) → Studio theo diễn mới"
                      f" nhưng dope sheet cũ (B7.901). Thêm bước sinh_b6 (--chi dope) vào chuỗi '{nhom}' của cfg.")
    for x in vang: print("⚠️ va_goc lệch:", x)
    for x in do: print("🔴 ĐỎ", x)
    if do and not A.bo_qua_do: sys.exit(1)
    goc = set(x for x in (A.shot.split(",") if A.shot else []) if x)
    doi = {i for i in sau if i in truoc and sau[i] != truoc[i]} | {i for i in sau if i not in truoc}
    mat = [i for i in truoc if i not in sau]
    for i in mat:  # shot bị bỏ/gộp: lấy 2 shot kề theo giờ
        t0 = truoc[i][0]; doi |= {j for j in sau if abs(sau[j][1] - t0) < 1e-3 or abs(sau[j][0] - truoc[i][1]) < 1e-3}
    if A.t:
        a, b = (float(x) for x in A.t.split("-")); goc |= {i for i, v in sau.items() if v[0] < b and v[1] > a}
    if nhom == "anim" and not goc and not doi:
        sys.exit("anim/dong_tac/mat cần --shot hoặc --t (khoảng giờ đã sửa) để biết shot bẩn")
    goc = {i for i in goc if i in sau}; loi = goc | doi
    if not loi: sys.exit("Không có shot bẩn: nguồn không đổi và không chỉ định --shot/--t")
    ben = ke(loi, thu_tu) - loi
    ds, t1 = [], []
    for i in thu_tu:
        t0_, t1_, _ = sau[i]
        if i in loi:
            ds += [(f"s{i}_{n:04d}", n / fps) for n in khung(t0_, t1_, fps, A.anh)]
            t1 += [n / fps for n in range(int(t0_ * fps) + 1, int(t1_ * fps - 1e-6) + 1)]
        elif i in ben:
            # shot kề: 1 ảnh sát mép cắt với shot bẩn
            k = thu_tu.index(i); sau_loi = k + 1 < len(thu_tu) and thu_tu[k + 1] in loi
            n = int(t1_ * fps - 1e-6) - 1 if sau_loi else int(t0_ * fps) + 1
            ds.append((f"k{i}_{n:04d}", n / fps))
    vong = A.vong or f"{A.loai}_{time.strftime('%H%M%S')}"
    ra = Path(A.ra).resolve() / vong; ra.mkdir(parents=True, exist_ok=True)
    gio_py = round(time.perf_counter() - T0, 3)
    kh = {"vong": vong, "loai": A.loai, "phim": str(phim), "shot_loi": [i for i in thu_tu if i in loi], "shot_ke": [i for i in thu_tu if i in ben],
          "shot_mat": mat, "module_doi": doi_mod, "hoi_tu_luot": luot, "ds": ds, "t1": t1, "gio_sinh": gio, "gio_py": gio_py,
          "shot_thoi_gian": {i: sau[i][:2] for i in thu_tu}, "do": do, "bo_qua_do": A.bo_qua_do}
    (ra / "ke_hoach.json").write_text(json.dumps(kh, ensure_ascii=False, indent=1), encoding="utf-8")
    if A.ghi_tap:  # B1.17: ghi vòng vào tập thật để khoá quay đòi chốt lại cổng B6, B7, B8 sau vòng cuối (mã B8.903)
        f = Path(A.ghi_tap).resolve() / "logs/lan_nhanh.json"; f.parent.mkdir(parents=True, exist_ok=True)
        d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"vong": []}
        d["vong"].append({"vong": vong, "luc_s": time.time(), "loai": A.loai, "shot": kh["shot_loi"]})
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    cong = C.get("cong", 8897)
    try: urllib.request.urlopen(f"http://127.0.0.1:{cong}/cfg", timeout=2).read()
    except Exception: print(f"⚠️ Máy chủ chưa chạy: python -I -X utf8 tools/v32/may_chu_v32.py --phim \"{phim}\" --cfg {A.cfg}")
    dsl = "{" + ",".join('{"%s",%r}' % (n, round(t, 6)) for n, t in ds) + "}"
    t1l = "{" + ",".join(repr(round(t, 6)) for t in t1) + "}"
    luau = (f'local H=game:GetService("HttpService") local G="http://127.0.0.1:{cong}/" '
            'local function N(f) return loadstring(H:GetAsync(G.."v32/"..f,true))() end '
            'local cfg=H:JSONDecode(H:GetAsync(G.."cfg",true)) local a=N("nap_nong.luau")(cfg) '
            'if a.loi then return "LOI nap: "..a.loi end '
            f'local b=N("chup_shot.luau")(cfg,"{vong}",{dsl},{{t1={t1l}}}) '
            f'H:PostAsync(G.."ghi/{vong}/nap.json",H:JSONEncode(a)) return H:JSONEncode({{nap=a.nap,giay_nap=a.giay,chup=b.gio,loi=b.loi}})')
    (ra / "lenh.luau").write_text(luau, encoding="utf-8")
    print(f"VÒNG {vong} · loại {A.loai} · Python {gio_py} s ({', '.join(f'{n} {s}s' for n, s in gio)})")
    print(f"shot bẩn: {kh['shot_loi']} · kề: {kh['shot_ke']} · mất: {mat} · module đổi: {doi_mod} · hội tụ: {luot} lượt · {len(ds)} ảnh, T1 {len(t1)} khung")
    print(f"LỆNH LUAU (execute_luau, Edit, bản chép place): {ra / 'lenh.luau'}")
    print(f"Sau đó: python -I -X utf8 tools/v32/vong_nhanh_v32.py --bao {vong}")


def bao(A):
    ra = Path(A.ra).resolve() / A.bao
    kh = json.loads((ra / "ke_hoach.json").read_text(encoding="utf-8"))
    gl = json.loads((ra / "gio_luau.json").read_text(encoding="utf-8"))
    nap = json.loads((ra / "nap.json").read_text(encoding="utf-8")) if (ra / "nap.json").exists() else {}
    mc = json.loads((ra / "bao_may_chu.json").read_text(encoding="utf-8")) if (ra / "bao_may_chu.json").exists() else {}
    g = gl["gio"]; luau = g.get("tong", 0) + nap.get("giay", 0); tong = round(kh["gio_py"] + luau + mc.get("luoi_s", 0), 2)
    loi_t1 = []
    t1f = ra / "t1.json"
    if t1f.exists():
        T = json.loads(t1f.read_text(encoding="utf-8")); st = kh["shot_thoi_gian"]
        for r in T:
            dung = [i for i, (a, b) in st.items() if a <= r["t"] < b]
            if dung and str(r.get("shot")) != dung[0]: loi_t1.append(f"t={r['t']:.3f} shot {r.get('shot')} ≠ {dung[0]}")
        for x, y in zip(T, T[1:]):
            if x.get("shot") == y.get("shot"):
                d = sum((a - b) ** 2 for a, b in zip(x["cam"], y["cam"])) ** .5
                if d > 2.0: loi_t1.append(f"máy nhảy {d:.2f} stud trong shot {x['shot']} t={y['t']:.3f}")
    print(f"VÒNG {kh['vong']} · {kh['loai']} · shot bẩn {kh['shot_loi']} kề {kh['shot_ke']} · nạp lại {nap.get('nap')}")
    print(f"GIỜ MÁY {tong} s = Python {kh['gio_py']} + nạp {nap.get('giay', 0)} + Luau {g.get('tong')} "
          f"(tua {g.get('tua')}, nướng {g.get('nuong')}, đặt {g.get('dat')}, chờ mặt {g.get('cho_mat')}, chụp {g.get('chup')}, T1 {g.get('t1')}) + lưới {mc.get('luoi_s')}")
    print("LƯỚI:", *mc.get("luoi", []), sep="\n  ")
    print("T1:", "ĐẠT" if not loi_t1 else "; ".join(loi_t1[:8]))
    if gl.get("loi"): print("LỖI LUAU:", gl["loi"][:500])
    (ra / "bao.json").write_text(json.dumps({"tong_s": tong, "luau_s": luau, "py_s": kh["gio_py"], "t1_loi": loi_t1, "anh": mc.get("anh")}, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.exit(1 if tong > TRAN_GIAY or loi_t1 or gl.get("loi") else 0)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--phim"); ap.add_argument("--cfg"); ap.add_argument("--loai", choices=list(NHOM))
    ap.add_argument("--shot", default=""); ap.add_argument("--t", default=""); ap.add_argument("--vong", default="")
    ap.add_argument("--anh", type=int, default=3); ap.add_argument("--ra", default=str(RA_MAC_DINH)); ap.add_argument("--bao", default=""); ap.add_argument("--ghi_tap", default="", help="tập thật: ghi vòng vào <tập>/logs/lan_nhanh.json (B1.17)")
    ap.add_argument("--bo_qua_do", default="", help="lý do vẫn ra lệnh Luau khi có báo ĐỎ (chỉ để thử)")
    A = ap.parse_args()
    if A.bao: return bao(A)
    if not (A.phim and A.cfg and A.loai): ap.error("cần --phim --cfg --loai (hoặc --bao <vòng>)")
    lam(A)


if __name__ == "__main__":
    main()
