# -*- coding: utf-8 -*-
"""CHỤP NHANH TỪNG SHOT (tô tinh). Studio và máy chụp bắt tay qua HTTP: Studio đặt xong shot mới gọi, máy chụp
chờ HÌNH ĐỨNG YÊN rồi chụp, không chờ cố định 4 giây.

  python -I tools/to_tinh/chup_nhanh.py <thư mục ra> --key D3-D5 [--crop x0,y0,x1,y1] [--xoay 90] [--phut 10]

Đường dẫn:  /chup/<tên>  chụp 1 ảnh (trả JSON: ms, số lần so, lệch cuối)
            /tep/<tên>   đọc tệp .luau trong tools/to_tinh
            /ghi/<tên>   (POST) ghi JSON kết quả vào thư mục ra
            /hong/<tên>|<lý do>  Studio báo không chụp được (mặt chưa tải)
            /xong        in thống kê, ghi chup.json, dừng
"""
import argparse, ctypes, json, sys, time, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import numpy as np

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "tools"))
import chup_studio as CS
sys.stdout.reconfigure(encoding="utf-8")

__import__("sys").path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "tap_phim")); __import__('importlib.util').util.find_spec('giu_luot') and __import__('giu_luot').tu_argv("chup_nhanh")  # H5: có --phim tập mới thì phải có lượt đang mở
ap = argparse.ArgumentParser()
ap.add_argument("ra"); ap.add_argument("--key", required=True)
ap.add_argument("--crop", default="1158,232,1766,1312"); ap.add_argument("--cong", type=int, default=8795)
ap.add_argument("--can", type=int, default=0, help="số ảnh phải có; thiếu thì thoát mã 1 (T.chup chia lô 45 s, dễ quên lô sau)")
ap.add_argument("--nguong", type=float, default=0.35, help="lệch trung bình (0-255) giữa 2 khung để coi là đứng yên")
ap.add_argument("--toi_da", type=float, default=2.5, help="giây chờ tối đa 1 shot")
ap.add_argument("--xoay", type=int, default=0, help="xoay ảnh ngược chiều kim đồng hồ (90 khi camera xoay như Show)")
ap.add_argument("--chat_luong", type=int, default=88); ap.add_argument("--phut", type=float, default=10)
A = ap.parse_args()
RA = Path(A.ra).resolve(); RA.mkdir(parents=True, exist_ok=True)
HOP = tuple(int(v) for v in A.crop.split(","))
ctypes.windll.user32.SetProcessDPIAware()
CS_W = CS.find_window(A.key)
if len(CS_W) != 1: sys.exit(f"Cần đúng 1 cửa sổ khớp '{A.key}', thấy {len(CS_W)}: {[t for _, t in CS_W]}")
HWND = CS_W[0][0]


def khung():
    ok, im = CS.grab(HWND)
    if not ok: raise RuntimeError("PrintWindow thất bại")
    return im.crop(HOP)


def nho(im): return np.asarray(im.convert("L").reduce(4), dtype=np.int16)


KQ = {}; HONG = {}; T0 = time.time(); XONG = False


def chup(ten):
    t = time.time(); a = khung(); na = nho(a); lan = 0; lech = 999.0; yen = 0
    while time.time() - t < A.toi_da:
        time.sleep(0.1); b = khung(); nb = nho(b); lan += 1
        lech = float(np.abs(na - nb).mean()); a, na = b, nb
        yen = yen + 1 if lech < A.nguong else 0
        if yen >= 2: break
    if CS.co_khung_ban_dung(a): print(f"LỖI KHUNG {ten}: ảnh dính khung plugin Bàn dựng shot, gọi _G.BanDungShot.nhuong(60) rồi chụp lại")
    if A.xoay: a = a.rotate(A.xoay, expand=True)
    a.save(RA / f"{Path(ten).name}.jpg", quality=A.chat_luong)
    KQ[ten] = dict(ms=round((time.time() - t) * 1000), lan=lan, lech=round(lech, 3), yen=yen >= 2,
                   tb=round(float(na.mean()), 1), std=round(float(na.std()), 1))
    return KQ[ten]


class Ph(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def tra(self, s, ma=200):
        b = s if isinstance(s, bytes) else s.encode("utf-8")
        self.send_response(ma); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        global XONG
        p = urllib.parse.unquote(self.path).strip("/").split("/", 1)
        try:
            if p[0] == "chup": self.tra(json.dumps(chup(p[1])))
            elif p[0] == "tep":
                f = (Path(__file__).parent / p[1]).resolve()
                if f.parent != Path(__file__).resolve().parent or f.suffix != ".luau": return self.tra("cam", 403)
                self.tra(f.read_bytes())
            elif p[0] == "hong": k, _, v = p[1].partition("|"); HONG[k] = v; print("HỎNG", k, v, flush=True); self.tra("ok")
            elif p[0] == "xong": XONG = True; self.tra("ok")
            else: self.tra("?", 404)
        except Exception as e: self.tra(str(e), 500)

    def do_POST(self):
        p = urllib.parse.unquote(self.path).strip("/").split("/", 1)
        n = int(self.headers.get("Content-Length", 0)); b = self.rfile.read(n)
        ten = Path(p[1]).name if len(p) > 1 else ""
        if p[0] != "ghi" or not ten.endswith(".json"): return self.tra("?", 404)
        (RA / ten).write_bytes(b); self.tra("ok")


class MayChu(HTTPServer): allow_reuse_address = False  # Windows cho hai phiên nghe cùng cổng: ảnh lẫn nhau. Mỗi phiên một cổng (E2)


try: sv = MayChu(("127.0.0.1", A.cong), Ph)
except OSError: sys.exit(f"Cổng {A.cong} đang có phiên khác giữ: dùng --cong khác, không tắt máy chủ của phiên khác")
sv.timeout = 1
print("SẴN", A.cong, CS_W[0][1], flush=True)
while not XONG and time.time() - T0 < A.phut * 60: sv.handle_request()
ms = [v["ms"] for v in KQ.values()]
for k in KQ: HONG.pop(k, None)  # chụp lại được thì hết hỏng
(RA / "chup.json").write_text(json.dumps(KQ, ensure_ascii=False, indent=0), encoding="utf-8")
print("XONG", len(ms), "ảnh; ms mỗi ảnh tb", round(sum(ms) / max(1, len(ms))), "max", max(ms, default=0),
      "· chưa đứng yên:", [k for k, v in KQ.items() if not v["yen"]], "· mặt chưa tải:", HONG, "· ảnh gần một màu:", [k for k, v in KQ.items() if v["std"] < 5])
(RA / "hong.json").write_text(json.dumps(HONG, ensure_ascii=False, indent=0), encoding="utf-8")
sys.exit(1 if HONG or len(KQ) < A.can or any(not v["yen"] for v in KQ.values()) else 0)
