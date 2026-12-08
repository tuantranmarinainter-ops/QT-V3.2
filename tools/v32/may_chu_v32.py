# -*- coding: utf-8 -*-
"""MÁY CHỦ LÀN SỬA NHANH V3.2 (một cổng cho cả nạp nóng lẫn chụp). Đóng gói từ sua7/may_chu.py + tools/to_tinh/chup_nhanh.py.

  python -I -X utf8 tools/v32/may_chu_v32.py --phim <thư mục tập (bản chép)> --cfg tools/v32/tap/rua_xe.json [--phut 120]

Studio (Edit) gọi qua HttpService (plugin MCP gọi được localhost, không cần bật HttpEnabled):
  GET  /cfg                 cấu hình phần Studio cần (module, phụ thuộc, thư mục ẩn, fps…)
  GET  /bam                 {module: fnv1a32 nguồn trên đĩa} (đã đổi CRLF→LF) — khoá an toàn nạp nóng
  GET  /tep/<module>        nguồn module theo cấu hình
  GET  /v32/[kiem/]<tệp>.luau  tệp .luau trong tools/v32 và tools/v32/kiem (nap_nong, chup_shot, do_chong…)
  GET  /crop                dò khung 3D (Studio phủ khung tím trước) rồi nhớ vùng cắt
  GET  /co_crop             {"hop": [x0,y0,x1,y1] | null} — chup_shot.luau hỏi trước; null thì tự phủ khung tím + gọi /crop (07/12, N5)
  GET  /chup/<vòng>/<tên>   chụp 1 ảnh khi hình đứng yên → <ra>/<vòng>/<tên>.jpg, trả JSON ms
  POST /ghi/<vòng>/<tên>.json  ghi JSON (T1, giờ Luau) vào <ra>/<vòng>/
  GET  /xong_vong/<vòng>    dựng lưới ảnh + bao.json của vòng (gọi cuối chup_shot)
  GET  /thoat               dừng máy chủ
Ra: logs/v32_dope_nhanh/vong/ (đổi bằng --ra).
"""
import argparse, ctypes, json, sys, time, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import numpy as np

GOC = Path(__file__).resolve().parents[2]
V32 = Path(__file__).resolve().parent
sys.path.insert(0, str(GOC / "tools")); sys.path.insert(0, str(V32))
import chup_studio as CS
import luoi_v32
sys.stdout.reconfigure(encoding="utf-8")


def fnv(b: bytes) -> int:
    h = 2166136261
    for x in b.replace(b"\r\n", b"\n"):
        h = ((h ^ x) * 16777619) & 0xFFFFFFFF
    return h


def doc_cfg(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def cfg_studio(C):
    k = ("module", "phu_thuoc", "lam_moi", "lam_moi_anh", "dien", "may", "vfx", "dien_vien", "an", "fps", "cong")
    return {x: C[x] for x in k if x in C}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phim", required=True); ap.add_argument("--cfg", required=True)
    ap.add_argument("--ra", default=str(GOC / "logs/v32_dope_nhanh/vong"))
    ap.add_argument("--crop", default="", help="x0,y0,x1,y1; bỏ trống thì Studio gọi /crop để dò")
    ap.add_argument("--nguong", type=float, default=0.35); ap.add_argument("--toi_da", type=float, default=2.5)
    ap.add_argument("--chat_luong", type=int, default=88); ap.add_argument("--phut", type=float, default=120)
    A = ap.parse_args()
    PHIM = Path(A.phim).resolve(); C = doc_cfg(A.cfg); RA = Path(A.ra).resolve(); RA.mkdir(parents=True, exist_ok=True)
    MOD = {m["ten"]: PHIM / m["tep"] for m in C["module"]}
    ctypes.windll.user32.SetProcessDPIAware()
    W = CS.find_window(C.get("cua_so", "Roblox"))
    if len(W) != 1: sys.exit(f"Cần đúng 1 cửa sổ Studio khớp '{C.get('cua_so')}', thấy {len(W)}: {[t for _, t in W]}")
    HWND = W[0][0]
    S = {"hop": tuple(int(v) for v in A.crop.split(",")) if A.crop else None, "xong": False}
    KQ = {}

    def grab():
        ok, im = CS.grab(HWND)
        if not ok: raise RuntimeError("PrintWindow thất bại")
        return im

    def khung():
        if not S["hop"]: raise RuntimeError("chưa có vùng cắt: gọi /crop trước")
        return grab().crop(S["hop"])

    def nho(im): return np.asarray(im.convert("L").reduce(4), dtype=np.int16)

    def do_crop():
        a = np.asarray(grab().convert("RGB")).astype(int)
        m = (a[:, :, 0] > 230) & (a[:, :, 1] < 30) & (a[:, :, 2] > 230)
        if m.sum() < 10000: raise RuntimeError("không thấy khung tím")
        ys, xs = np.where(m); S["hop"] = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        return S["hop"]

    def chup(vong, ten):
        t = time.time(); a = khung(); na = nho(a); lan = 0; lech = 999.0; yen = 0
        while time.time() - t < A.toi_da:
            time.sleep(0.1); b = khung(); nb = nho(b); lan += 1
            lech = float(np.abs(na - nb).mean()); a, na = b, nb
            yen = yen + 1 if lech < A.nguong else 0
            if yen >= 2: break
        if C.get("xoay"): a = a.rotate(C["xoay"], expand=True)
        d = RA / vong; d.mkdir(parents=True, exist_ok=True)
        a.save(d / f"{Path(ten).name}.jpg", quality=A.chat_luong)
        r = dict(ms=round((time.time() - t) * 1000), lan=lan, lech=round(lech, 3), yen=yen >= 2, std=round(float(na.std()), 1))
        KQ.setdefault(vong, {})[ten] = r
        return r

    def xong_vong(vong):
        d = RA / vong; t = time.perf_counter()
        (d / "chup.json").write_text(json.dumps(KQ.get(vong, {}), ensure_ascii=False, indent=0), encoding="utf-8")
        luoi = luoi_v32.dung(d)
        bao = {"vong": vong, "anh": len(KQ.get(vong, {})), "luoi": [str(x) for x in luoi], "luoi_s": round(time.perf_counter() - t, 3),
               "chua_yen": [k for k, v in KQ.get(vong, {}).items() if not v["yen"]], "mot_mau": [k for k, v in KQ.get(vong, {}).items() if v["std"] < 5]}
        (d / "bao_may_chu.json").write_text(json.dumps(bao, ensure_ascii=False, indent=1), encoding="utf-8")
        return bao

    class Ph(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def tra(self, s, ma=200):
            b = s if isinstance(s, bytes) else (s if isinstance(s, str) else json.dumps(s, ensure_ascii=False)).encode("utf-8")
            self.send_response(ma); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            p = urllib.parse.unquote(self.path).strip("/").split("/")
            try:
                if p[0] == "cfg": self.tra(cfg_studio(C))
                elif p[0] == "bam": self.tra({k: fnv(f.read_bytes()) for k, f in MOD.items()})
                elif p[0] == "tep" and p[1] in MOD: self.tra(MOD[p[1]].read_bytes().replace(b"\r\n", b"\n"))
                elif p[0] == "v32":
                    f = (V32 / "/".join(p[1:])).resolve()
                    if f.parent not in (V32, V32 / "kiem") or f.suffix != ".luau": return self.tra("cam", 403)
                    self.tra(f.read_bytes())
                elif p[0] == "crop": self.tra({"hop": do_crop()})
                elif p[0] == "co_crop": self.tra({"hop": list(S["hop"]) if S["hop"] else None})
                elif p[0] == "chup": self.tra(chup(p[1], p[2]))
                elif p[0] == "xong_vong": self.tra(xong_vong(p[1]))
                elif p[0] == "thoat": S["xong"] = True; self.tra("ok")
                else: self.tra("?", 404)
            except Exception as e: self.tra(f"LOI {type(e).__name__}: {e}", 500)

        def do_POST(self):
            p = urllib.parse.unquote(self.path).strip("/").split("/")
            b = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if p[0] != "ghi" or len(p) != 3 or not p[2].endswith(".json"): return self.tra("?", 404)
            d = RA / Path(p[1]).name; d.mkdir(parents=True, exist_ok=True); (d / Path(p[2]).name).write_bytes(b); self.tra("ok")

    class MayChu(HTTPServer): allow_reuse_address = False  # Windows cho 2 tiến trình nghe chung cổng: ảnh lẫn nhau

    cong = C.get("cong", 8897)
    try: sv = MayChu(("127.0.0.1", cong), Ph)
    except OSError: sys.exit(f"Cổng {cong} đang bận: đã có máy chủ khác (không tắt máy chủ của phiên khác)")
    sv.timeout = 1; T0 = time.time()
    print("SẴN", cong, W[0][1], "phim=", PHIM, flush=True)
    while not S["xong"] and time.time() - T0 < A.phut * 60: sv.handle_request()
    print("DỪNG", flush=True)


if __name__ == "__main__":
    main()
