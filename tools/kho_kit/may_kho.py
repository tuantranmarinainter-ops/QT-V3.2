# -*- coding: utf-8 -*-
"""MÁY KHO CHUNG (gộp 8 bản chuyen_tep.py). Studio (HttpService) và Python trao dữ liệu qua cổng cố định, chỉ nghe 127.0.0.1.

  python -I -X utf8 tools/kho_kit/may_kho.py --cong 8786 [--goc <thư mục kho>] [--toi-da-mb 64]

  GET  /get/<tên>   đọc tệp trong kho (tên có thể có thư mục con a/b.txt)
  POST /put/<tên>   ghi thân yêu cầu vào kho (ghi nguyên tử: tệp tạm cùng thư mục rồi os.replace)
  GET  /tep/<tên>   đọc tệp .luau/.json/.txt nằm cạnh may_kho.py (nap_kit.luau, rai_do.luau...)
  GET  /ping        trả "ok"
Mặc định gốc = <dự án>/kho_kit/du_lieu. Chặn: tên rỗng, "..", đường tuyệt đối, ổ đĩa (C:), dấu \\, byte NUL, symlink trên đường đi,
đường sau khi resolve thoát khỏi gốc. Quá --toi-da-mb thì 413. Lỗi trả mã 400/403/404/413, không lộ đường dẫn thật.
"""
import argparse, os, sys, tempfile, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass

AQUI = Path(__file__).resolve().parent
TEP_OK = {".luau", ".json", ".txt"}


class Cam(Exception):
    def __init__(self, ma, msg): self.ma, self.msg = ma, msg


def duong_an_toan(goc, ten, cho_phep_chua_co=True):
    """Trả Path an toàn trong gốc hoặc ném Cam."""
    if not ten or "\x00" in ten or "\\" in ten or ":" in ten or ten.startswith("/") or ten.startswith("~"):
        raise Cam(400, "tên không hợp lệ")
    phan = ten.split("/")
    if any(p in ("", ".", "..") for p in phan): raise Cam(400, "tên không hợp lệ")
    if any(p.endswith((" ", ".")) for p in phan): raise Cam(400, "tên không hợp lệ")  # Windows bỏ dấu cách/chấm cuối
    g = Path(goc).resolve(); cur = g
    for p in phan:
        cur = cur / p
        if os.path.islink(cur): raise Cam(403, "cấm symlink")
    kq = (g / ten).resolve()
    try: kq.relative_to(g)
    except ValueError: raise Cam(403, "ngoài gốc")
    return kq


def tao_may(goc, cong=8786, toi_da=64 * 1024 * 1024):
    goc = Path(goc); goc.mkdir(parents=True, exist_ok=True)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def tra(self, data, ma=200):
            if isinstance(data, str): data = data.encode("utf-8")
            self.send_response(ma); self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)

        def tach(self):
            p = self.path.split("?", 1)[0]
            return urllib.parse.unquote(p).lstrip("/").split("/", 1) if p.count("/") else [p, ""]

        def do_GET(self):
            try:
                lenh, ten = (self.tach() + [""])[:2]
                if lenh == "ping": return self.tra("ok")
                if lenh == "get":
                    f = duong_an_toan(goc, ten)
                    if not f.is_file(): return self.tra("khong co", 404)
                    if f.stat().st_size > toi_da: return self.tra("qua lon", 413)
                    return self.tra(f.read_bytes())
                if lenh == "tep":
                    f = duong_an_toan(AQUI, ten)
                    if f.suffix not in TEP_OK or not f.is_file(): return self.tra("khong co", 404)
                    return self.tra(f.read_bytes())
                self.tra("?", 404)
            except Cam as e: self.tra(e.msg, e.ma)
            except Exception: self.tra("loi", 500)

        def do_POST(self):
            try:
                lenh, ten = (self.tach() + [""])[:2]
                if lenh != "put": return self.tra("?", 404)
                try: n = int(self.headers.get("Content-Length", "-1"))
                except ValueError: n = -1
                if n < 0: return self.tra("thieu Content-Length", 400)
                if n > toi_da: return self.tra("qua lon", 413)
                f = duong_an_toan(goc, ten)
                body = self.rfile.read(n)
                f.parent.mkdir(parents=True, exist_ok=True)
                # chặn symlink ở thư mục cha vừa tạo
                duong_an_toan(goc, ten)
                fd, tmp = tempfile.mkstemp(prefix=".tmp_", dir=str(f.parent))
                try:
                    with os.fdopen(fd, "wb") as o: o.write(body); o.flush(); os.fsync(o.fileno())
                    os.replace(tmp, f)
                except Exception:
                    try: os.unlink(tmp)
                    except OSError: pass
                    raise
                self.tra(str(len(body)))
            except Cam as e: self.tra(e.msg, e.ma)
            except Exception: self.tra("loi", 500)

    return ThreadingHTTPServer(("127.0.0.1", cong), H)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Máy kho chung")
    ap.add_argument("--cong", type=int, default=8786)
    ap.add_argument("--goc", default=str(AQUI.parents[1] / "kho_kit" / "du_lieu"))
    ap.add_argument("--toi-da-mb", type=float, default=64)
    a = ap.parse_args(argv)
    sv = tao_may(a.goc, a.cong, int(a.toi_da_mb * 1024 * 1024))
    print("SẴN 127.0.0.1:%d gốc=%s" % (a.cong, Path(a.goc).resolve()), flush=True)
    try: sv.serve_forever()
    except KeyboardInterrupt: pass


if __name__ == "__main__":
    main()
