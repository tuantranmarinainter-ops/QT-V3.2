# -*- coding: utf-8 -*-
"""KIỂM TRẠM CHỤP (đầu mỗi phiên có Studio): chốt MỘT cách chụp cho cả tập.

  python -I -X utf8 tools/to_tinh/kiem_tram.py --phim <thư mục chạy> --key <cửa sổ> [--cong 8795] [--ra <thư mục thử>]

Đo: số cửa sổ khớp key, thu nhỏ (IsIconic), kích thước, PrintWindow 2 lần (ok, trung bình, std, md5, hai lần khác nhau không),
cửa sổ có vẽ (std>=5) hay ảnh đen (trung bình<3), cổng HTTP có ai đang nghe không (máy chụp nhanh bật cổng đó).
Chốt: to_tinh (PrintWindow tốt + cổng nghe) > chup_lich (PrintWindow tốt, không HTTP) > screen_capture (PrintWindow hỏng).
Ghi <phim>/tram_chup.json, hoặc <ra>/tram_chup.json nếu có --ra (thử nghiệm, không đụng thư mục tập). Ảnh không lưu ra đĩa.
Mã thoát 0 khi chốt to_tinh/chup_lich, 1 khi phải dùng screen_capture hoặc không thấy cửa sổ.
"""
import argparse, hashlib, json, socket, sys, time
from pathlib import Path

try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass


def cong_nghe(cong, tre=0.5):
    if not cong: return None
    s = socket.socket(); s.settimeout(tre)
    try: s.connect(("127.0.0.1", cong)); return True
    except OSError: return False
    finally: s.close()


def do_cua_so(hw, grab, thu_nho):
    from PIL import ImageStat
    kq = {"thu_nho": bool(thu_nho(hw)), "lan": []}
    for _ in range(2):
        t = time.time()
        try: ok, im = grab(hw)
        except Exception as e: ok, im = False, None; kq["loi"] = str(e)
        r = {"ok": bool(ok)}
        if im is not None:
            st = ImageStat.Stat(im.convert("L"))
            r.update(rong=im.width, cao=im.height, mean=round(st.mean[0], 1), std=round(st.stddev[0], 1),
                     md5=hashlib.md5(im.tobytes()).hexdigest(), ms=round((time.time() - t) * 1000))
            r["den"] = r["mean"] < 3 or r["std"] < 2
            r["co_ve"] = r["std"] >= 5 and not r["den"]
        kq["lan"].append(r)
        time.sleep(0.15)
    L = kq["lan"]
    if all("md5" in r for r in L): kq["hai_lan_khac_nhau"] = L[0]["md5"] != L[1]["md5"]
    return kq


def chot(n, kq, http):
    if n == 0: return "khong_thay_cua_so", "không có cửa sổ Roblox Studio khớp key"
    if n > 1: return "screen_capture", f"{n} cửa sổ trùng key, PrintWindow dễ chụp nhầm; thu hẹp key hoặc dùng screen_capture"
    if kq["thu_nho"]: return "screen_capture", "cửa sổ đang thu nhỏ, PrintWindow không vẽ được"
    L = kq["lan"]
    if not all(r.get("ok") for r in L): return "screen_capture", "PrintWindow trả thất bại"
    if any(r.get("den") for r in L): return "screen_capture", "PrintWindow ra ảnh đen/một màu"
    if not all(r.get("co_ve") for r in L): return "screen_capture", "cửa sổ chưa vẽ (std<5)"
    if http: return "to_tinh", "PrintWindow tốt 2/2 lần và cổng HTTP đang nghe"
    return "chup_lich", "PrintWindow tốt 2/2 lần; không có cổng HTTP nghe, chụp theo lịch epoch"


def chay(a, grab=None, tim=None, thu_nho=None):
    if grab is None or tim is None:
        import ctypes
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import chup_studio as CS
        ctypes.windll.user32.SetProcessDPIAware()
        grab, tim = CS.grab, CS.find_window
        thu_nho = lambda h: ctypes.windll.user32.IsIconic(h)
    ws = tim(a.key)
    out = {"key": a.key, "luc": time.strftime("%Y-%m-%d %H:%M:%S"), "so_cua_so": len(ws), "cua_so": [t for _, t in ws]}
    http = cong_nghe(a.cong); out["http"] = {"cong": a.cong, "nghe": http}
    if ws: out["do"] = do_cua_so(ws[0][0], grab, thu_nho)  # nhiều cửa sổ thì đo cái đầu để tham khảo
    cach, ly_do = chot(len(ws), out.get("do", {"thu_nho": False, "lan": []}), http)
    out["cach_chup"], out["ly_do"] = cach, ly_do
    d = Path(a.ra) if a.ra else Path(a.phim)
    d.mkdir(parents=True, exist_ok=True)
    (d / "tram_chup.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("CHỐT", cach, "·", ly_do, "·", d / "tram_chup.json")
    return 0 if cach in ("to_tinh", "chup_lich") else 1


def main(argv=None, **kw):
    ap = argparse.ArgumentParser(description="Kiểm trạm chụp")
    ap.add_argument("--phim", default=None); ap.add_argument("--key", required=True)
    ap.add_argument("--cong", type=int, default=8795); ap.add_argument("--ra", default=None)
    a = ap.parse_args(argv)
    if not a.phim and not a.ra: ap.error("cần --phim hoặc --ra")
    return chay(a, **kw)


if __name__ == "__main__":
    sys.exit(main())
