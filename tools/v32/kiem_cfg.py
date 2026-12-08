# -*- coding: utf-8 -*-
"""KIỂM CẤU HÌNH LÀN SỬA NHANH V3.2 (hội đồng 07/12 N5) — chỉ đọc, không ghi tệp.

  python -I -X utf8 tools/v32/kiem_cfg.py --cfg tools/v32/tap/<tập>.json --phim <bản chép tập> [--place <place>.rbxl|.rbxlx]

Kiểm:
  1. khoá bắt buộc (module, shot_data, dien, may, dien_vien, sinh) và khoá lạ (gõ sai tên);
  2. tệp tồn tại trong --phim: module[].tep, shot_data, dope_sheet, hoi_tu.dau_vao/theo_doi, va_goc, script trong lệnh sinh,
     tool {GOC}/… trong dự án, chep_them, đường dẫn trong mục sinh_dien/chon_may/sinh_b6;
  3. phu_thuoc: tên có trong module, không vòng;
  4. module + thư mục cha có trong place (nếu đọc được: .rbxlx, hoặc .rbxl nén LZ4; --place hoặc khoá cfg place);
  5. cảnh báo thiếu lam_moi_anh, chuỗi anim thiếu bước sinh_b6 (dope sheet cũ), thiếu va_goc khi có bộ vá, phim không có dấu .ban_chep;
  6. in hướng dẫn PHÉP THỬ 2 THỨ TỰ (S32) để biết module nào nhớ trạng thái (phải vào lam_moi_anh).
Thoát 1 nếu có LỖI.
"""
import argparse, json, struct, sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
BAT_BUOC = ("module", "shot_data", "dien", "may", "dien_vien", "sinh")
BIET = set(BAT_BUOC) | {"ten", "cua_so", "cong", "fps", "xoay", "phu_thuoc", "lam_moi", "lam_moi_anh", "vfx", "an", "dope_sheet", "hoi_tu",
                        "va_goc", "chep_them", "sinh_dien", "chon_may", "sinh_b6", "place"}


def lz4_khoi(src: bytes, n: int) -> bytes:
    """giải nén một khối LZ4 (định dạng block) — đủ cho chunk .rbxl."""
    out = bytearray(); i = 0
    while i < len(src):
        tk = src[i]; i += 1; L = tk >> 4
        if L == 15:
            while True:
                b = src[i]; i += 1; L += b
                if b != 255: break
        out += src[i:i + L]; i += L
        if i >= len(src): break
        off = src[i] | (src[i + 1] << 8); i += 2; M = tk & 15
        if M == 15:
            while True:
                b = src[i]; i += 1; M += b
                if b != 255: break
        M += 4; s = len(out) - off
        for k in range(M): out.append(out[s + k])
    return bytes(out[:n])


def ten_trong_place(p: Path):
    """trả bytes để tìm tên (đã giải nén) hoặc None nếu không đọc được."""
    b = p.read_bytes()
    if not b.startswith(b"<roblox!"):
        return b if b"<roblox" in b[:300] else None  # .rbxlx (XML): tìm thẳng
    i = 32; ra = bytearray()
    while i + 16 <= len(b):
        ten = b[i:i + 4]; nen, goc, _ = struct.unpack("<III", b[i + 4:i + 16]); i += 16
        du = b[i:i + (nen or goc)]; i += nen or goc
        if nen:
            if du[:4] == b"\x28\xb5\x2f\xfd":
                try:
                    import zstandard
                    du = zstandard.ZstdDecompressor().decompress(du, max_output_size=goc)
                except Exception: return None
            else: du = lz4_khoi(du, goc)
        ra += du
        if ten == b"END\0": break
    return bytes(ra)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Kiểm cấu hình làn sửa nhanh V3.2 (chỉ đọc)")
    ap.add_argument("--cfg", required=True); ap.add_argument("--phim", required=True); ap.add_argument("--place", default="")
    A = ap.parse_args()
    cfgp = Path(A.cfg).resolve(); C = json.loads(cfgp.read_text(encoding="utf-8")); phim = Path(A.phim).resolve()
    loi, canh = [], []
    for k in BAT_BUOC:
        if k not in C: loi.append(f"thiếu khoá bắt buộc '{k}'")
    for k in C:
        if k not in BIET and not k.startswith("ghi_chu"): canh.append(f"khoá lạ '{k}' (gõ sai? xem tools/v32/tap/_mau.json)")
    if not (phim / ".ban_chep").exists(): canh.append("--phim không có dấu .ban_chep: vong_nhanh sẽ CHẶN (tạo bản chép bằng tools/v32/chep_tap.py)")

    # 2. tệp tồn tại
    def co(rel, nguon, la_dir=False):
        p = phim / rel
        if not (p.is_dir() if la_dir else p.is_file()): loi.append(f"không có tệp {rel} ({nguon})")
    mods = {m.get("ten"): m for m in C.get("module", [])}
    for m in C.get("module", []):
        for k in ("ten", "cha", "tep"):
            if k not in m: loi.append(f"module thiếu '{k}': {m}")
        if "tep" in m: co(m["tep"], f"module {m.get('ten')}")
    for k in ("shot_data", "dope_sheet"):
        if C.get(k): co(C[k], k)
    H = C.get("hoi_tu") or {}
    for f in H.get("dau_vao", []):  # đầu vào tuỳ chọn của chon_may (ví dụ bu_d3.json) được phép chưa có
        if not (phim / f).is_file(): canh.append(f"hoi_tu.dau_vao chưa có: {f} (tuỳ chọn; có thì mới theo dõi băm)")
    if H.get("theo_doi"): co(H["theo_doi"], "hoi_tu.theo_doi")
    for v in C.get("va_goc", []):
        g, f = (v["goc"], v["nguon"]) if isinstance(v, dict) else v[:2]
        co(g, "va_goc gốc"); co(f, "va_goc nguồn")
    lenh = [(k, l) for k, ds in (C.get("sinh") or {}).items() for l in ds]
    if H.get("chon_may"): lenh.append(("hoi_tu.chon_may", H["chon_may"]))
    lenh += [("hoi_tu.sinh_b6", l) for l in H.get("sinh_b6", [])]
    for nguon, l in lenh:
        for a in l:
            if not isinstance(a, str) or not a.endswith(".py"): continue
            if a.startswith("{GOC}"):
                if not (GOC / a[6:]).is_file(): loi.append(f"không có tool {a} ({nguon})")
            elif "{" not in a: co(a, f"lệnh sinh {nguon}")
    for s in C.get("chep_them", []):
        if not (phim / s).exists(): loi.append(f"chep_them không có: {s}")
    for muc, khoa in (("sinh_dien", ("goc", "va")), ("chon_may", ("ra", "kiem", "parts")), ("sinh_b6", ("shot_data",))):
        K = C.get(muc)
        if not isinstance(K, dict): continue
        for k in khoa:
            if K.get(k) and not (phim / K[k]).is_file():
                (canh if (muc, k) in (("chon_may", "parts"), ("chon_may", "kiem"), ("chon_may", "ra")) else loi).append(f"{muc}.{k} không có: {K[k]}")
        for k in ("thu_muc", "doan_truoc", "mo_phong", "du_lieu"):
            if K.get(k): co(K[k], f"{muc}.{k}", True)
    dung_tool = {Path(a).name for _, l in lenh for a in l if isinstance(a, str) and a.startswith("{GOC}")}
    for muc, tool in (("sinh_dien", "sinh_dien.py"), ("chon_may", "chon_may.py"), ("sinh_b6", "sinh_b6.py")):
        if tool in dung_tool and not isinstance(C.get(muc), dict): loi.append(f"lệnh gọi tools/v32/{tool} mà cfg thiếu mục '{muc}'")

    # 3. phụ thuộc: tên có thật, không vòng
    PT = C.get("phu_thuoc", {})
    for a, ds in PT.items():
        for b in [a] + list(ds):
            if b not in mods: loi.append(f"phu_thuoc: '{b}' không phải module trong cfg")
    mau = {}
    def dfs(x, duong):
        if mau.get(x) == 1: loi.append("phu_thuoc VÒNG: " + " → ".join(duong + [x])); return
        if mau.get(x) == 2: return
        mau[x] = 1
        for y in PT.get(x, []): dfs(y, duong + [x])
        mau[x] = 2
    for x in PT: dfs(x, [])

    # 4. place
    pl = A.place or C.get("place", "")
    if pl:
        p = Path(pl) if Path(pl).is_absolute() else (phim / pl if (phim / pl).exists() else Path(pl).resolve())
        du = ten_trong_place(p) if p.is_file() else None
        if du is None: canh.append(f"không đọc được place {p} (thiếu tệp, hoặc nén zstd mà chưa cài zstandard): bỏ qua kiểm module trong place")
        else:
            can = set(mods) | {m.get("cha") for m in mods.values() if m.get("cha")}
            for k in ("dien", "may", "vfx"):
                if C.get(k): can |= set(C[k].split("/"))
            if C.get("dien_vien"): can.add(C["dien_vien"])
            def thay(x):  # chuỗi Name trong .rbxl = độ dài uint32 + byte; trong .rbxlx = >Tên<
                e = x.encode("utf-8")
                return struct.pack("<I", len(e)) + e in du or b">" + e + b"<" in du
            thieu = sorted(x for x in can if x and not thay(x))
            if thieu: loi.append(f"không thấy trong place: {thieu}")
            else: print(f"place: đủ {len(can)} tên (module, thư mục cha, dien/may/vfx, diễn viên)")
    else: canh.append("không có --place: chưa kiểm module có trong place")

    # 5. cảnh báo theo sổ lỗi
    if not C.get("lam_moi_anh"):
        canh.append("thiếu lam_moi_anh: nếu module đạo cụ nhớ trạng thái (S32) ảnh tại t phụ thuộc lần đặt trước — chạy PHÉP THỬ 2 THỨ TỰ dưới đây")
    chuoi = C.get("sinh") or {}
    if chuoi.get("anim") is not None and not any("sinh_b6" in " ".join(map(str, l)) for l in chuoi["anim"]):
        canh.append("chuỗi 'anim' không có bước sinh_b6 → dope_sheet cũ hơn diễn (vong_nhanh sẽ báo ĐỎ)")
    if not C.get("dope_sheet"): canh.append("thiếu dope_sheet: vong_nhanh không kiểm được dope sheet cũ (B7.901)")
    co_va = any(Path(str(a)).name.startswith("va") and str(a).endswith(".py") for _, l in lenh for a in l)
    if co_va and not C.get("va_goc"): canh.append("có bộ vá (va*.py) mà thiếu va_goc: vong_nhanh không bắt được S33 (vá trên bản gốc đóng băng)")
    for v in C.get("va_goc", []):
        g, f = (v["goc"], v["nguon"]) if isinstance(v, dict) else v[:2]
        if (phim / g).is_file() and (phim / f).is_file() and (phim / g).read_bytes().replace(b"\r\n", b"\n") != (phim / f).read_bytes().replace(b"\r\n", b"\n"):
            canh.append(f"va_goc lệch sẵn: {g} ≠ {f} (S33: sửa nguồn sẽ không tới Studio)")

    for x in canh: print("⚠️", x)
    for x in loi: print("LỖI", x)
    print(f"KẾT QUẢ: {len(loi)} LỖI · {len(canh)} cảnh báo · {len(mods)} module · cfg {cfgp.name}")
    cong = C.get("cong", 8897); shot = "<id>"
    print(f"""
PHÉP THỬ 2 THỨ TỰ (S32 — tìm module nhớ trạng thái; làm một lần khi lập cfg tập mới):
  1. Mở bản chép place, chạy máy chủ:  python -I -X utf8 tools/v32/may_chu_v32.py --phim "{phim}" --cfg {A.cfg}
  2. Vòng A NGAY sau khi mở place:      python -I -X utf8 tools/v32/vong_nhanh_v32.py --phim "{phim}" --cfg {A.cfg} --loai may --shot {shot} --vong thu_A
     → execute_luau (Edit) tệp lenh.luau in ra.
  3. Làm bẩn cảnh: vòng shot XA (giờ khác hẳn, nhiều đạo cụ đổi):  … --loai may --shot <id xa> --vong thu_ban  → execute_luau.
  4. Vòng B chụp lại đúng shot ở bước 2:  … --loai may --shot {shot} --vong thu_B  → execute_luau.
  5. So ảnh cùng tên giữa logs/v32_dope_nhanh/vong/thu_A và thu_B (diff pixel): ≤ 0,5 % là đạt.
     Lệch > 0,5 % ở vật nào → module đạo cụ của vật đó nhớ trạng thái: thêm "<thư mục>/<module>" vào lam_moi_anh rồi thử lại.
  (Rửa xe: thiếu lam_moi_anh lệch 10–18 % ở cửa xe/khay; có RX_DaoCu3/4 trong lam_moi_anh → ≤ 0,33 %.)  Máy chủ cổng {cong}.""")
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
