# -*- coding: utf-8 -*-
"""CHỤP THEO LỊCH KHÔNG CẦN HTTP (nâng từ b5/chup_lich.py). Studio đổi máy theo giờ tuyệt đối, Python PrintWindow đúng giờ đó.

  python -I -X utf8 tools/to_tinh/chup_lich.py <thư mục ra> --lich <lich.json> --key <cửa sổ> [--xoay 90] [--cat x0,y0,x1,y1]

SCHEMA lich.json (epoch = giây Unix UTC, số thực, cùng đồng hồ máy; Studio và Python chạy cùng một PC nên khớp):
  {
    "shots": [ {"id": "s01", "epoch": 1764400010.0},          # epoch = lúc CHỤP shot id
               {"id": "s02", "epoch": 1764400012.5, "cat": [250,190,2240,1335], "xoay": 90} ],   # cat/xoay riêng (tuỳ chọn)
    "xoay": 90,                    # tuỳ chọn, mặc định cho mọi shot (tham số --xoay đè lên)
    "cat": [250,190,2240,1335],    # tuỳ chọn (tham số --cat đè lên); không có = nguyên cửa sổ
    "dat_may_truoc": 0.6           # tuỳ chọn, giây: máy phải ĐẶT XONG trước epoch này bấy nhiêu giây (chỉ để Luau đọc)
  }
  Epoch phải tăng dần, id không trùng, id chỉ gồm chữ/số/_/-. Ảnh ra: <ra>/<id>.jpg
  Ra thêm <ra>/lich_ket_qua.json: {"shots":[{id, epoch_ke_hoach, epoch_chup, lech_s, file, md5, std, mean, ok}], "tong", "loi"}.
  lech_s = epoch_chup - epoch_ke_hoach (dương = chụp trễ). Lịch có shot đầu đã quá hạn thì TỪ CHỐI (mã thoát 2).
  Mã thoát: 0 ổn · 2 lịch sai hoặc đã quá hạn · 3 không đúng 1 cửa sổ · 4 có shot chụp lỗi (PrintWindow hỏng / ảnh gần một màu / lệch giờ).

ĐOẠN LUAU MẪU (Studio, chạy bằng execute_luau hoặc Script; đồng hồ tuyệt đối, không dùng task.wait cố định):
  local lich = game:GetService("HttpService"):JSONDecode(LICH_JSON)   -- cùng nội dung lich.json
  local function bayGio() return DateTime.now().UnixTimestampMillis / 1000 end
  for _, s in ipairs(lich.shots) do
      local dat = s.epoch - (lich.dat_may_truoc or 0.6)
      while bayGio() < dat do task.wait() end
      DatMay(s.id)                                          -- đặt camera/diễn viên của shot s.id, XONG trước s.epoch
      while bayGio() < s.epoch + 0.3 do task.wait() end     -- giữ yên qua lúc chụp (0.3 s sau epoch)
  end
  Lấy epoch bắt đầu: python -c "import time;print(time.time()+20)", rồi dựng lich.json cách nhau >= 1.5 s mỗi shot.
"""
import argparse, hashlib, json, re, sys, time
from pathlib import Path

try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass

TRE_TOI_DA = 3.0  # lệch quá mức này (giây) thì đánh dấu ok=False


def doc_lich(duong, bay_gio):
    L = json.loads(Path(duong).read_text(encoding="utf-8"))
    sh = L.get("shots")
    if not isinstance(sh, list) or not sh: raise ValueError("lich.json thiếu 'shots'")
    thay, truoc = set(), None
    for s in sh:
        if not isinstance(s, dict) or "id" not in s or "epoch" not in s: raise ValueError(f"shot thiếu id/epoch: {s}")
        if not re.fullmatch(r"[A-Za-z0-9_\-]+", str(s["id"])): raise ValueError(f"id không hợp lệ: {s['id']}")
        if s["id"] in thay: raise ValueError(f"id trùng: {s['id']}")
        thay.add(s["id"]); e = float(s["epoch"])
        if truoc is not None and e <= truoc: raise ValueError(f"epoch không tăng ở {s['id']}")
        truoc = e
    if float(sh[0]["epoch"]) < bay_gio:
        raise ValueError(f"LỊCH QUÁ HẠN: shot đầu {sh[0]['id']} đã qua {bay_gio - float(sh[0]['epoch']):.1f} s")
    return L


def chay(a, grab=None, tim=None, ngu=time.sleep, dong_ho=time.time):
    """grab(hwnd)->(ok, PIL.Image); tim(key)->[(hwnd,tieu_de)]; ngu, dong_ho tiêm được để test."""
    from PIL import ImageStat
    try: L = doc_lich(a.lich, dong_ho())
    except Exception as e:
        print("LỖI LỊCH:", e, file=sys.stderr); return 2
    if grab is None or tim is None:
        import ctypes
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import chup_studio as CS
        ctypes.windll.user32.SetProcessDPIAware()
        grab, tim = CS.grab, CS.find_window
    ws = tim(a.key)
    if len(ws) != 1:
        print(f"Cần đúng 1 cửa sổ khớp '{a.key}', thấy {len(ws)}: {[t for _, t in ws]}", file=sys.stderr); return 3
    hw = ws[0][0]
    ra = Path(a.ra); ra.mkdir(parents=True, exist_ok=True)
    mac_dinh_cat = a.cat if a.cat else L.get("cat")
    mac_dinh_xoay = a.xoay if a.xoay is not None else L.get("xoay", 0)
    kq, loi = [], 0
    for s in L["shots"]:
        w = float(s["epoch"]) - dong_ho()
        if w > 0: ngu(w)
        t = dong_ho()
        try: ok, im = grab(hw)
        except Exception: ok, im = False, None
        row = dict(id=s["id"], epoch_ke_hoach=float(s["epoch"]), epoch_chup=round(t, 3), lech_s=round(t - float(s["epoch"]), 3))
        if not ok or im is None:
            row.update(ok=False, ly_do="PrintWindow thất bại"); loi += 1; kq.append(row); continue
        cat = s.get("cat", mac_dinh_cat)
        if cat: im = im.crop(tuple(int(v) for v in cat))
        xo = s.get("xoay", mac_dinh_xoay)
        if xo: im = im.rotate(xo, expand=True)
        f = ra / f"{s['id']}.jpg"; im.save(f, quality=88)
        st = ImageStat.Stat(im.convert("L"))
        row.update(file=f.name, md5=hashlib.md5(f.read_bytes()).hexdigest(), std=round(st.stddev[0], 1), mean=round(st.mean[0], 1))
        row["ok"] = row["std"] >= 5 and abs(row["lech_s"]) <= TRE_TOI_DA
        if row["std"] < 5: row["ly_do"] = "ảnh gần một màu"
        elif not row["ok"]: row["ly_do"] = "chụp lệch giờ quá %.1f s" % TRE_TOI_DA
        if not row["ok"]: loi += 1
        kq.append(row)
    (ra / "lich_ket_qua.json").write_text(json.dumps(dict(cua_so=ws[0][1], tong=len(kq), loi=loi, shots=kq), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"XONG {len(kq)} ảnh, lỗi {loi}, lệch giờ max {max(abs(r['lech_s']) for r in kq):.3f} s")
    for r in kq:
        if not r["ok"]: print("  LỖI", r["id"], r.get("ly_do"))
    return 4 if loi else 0


def main(argv=None, **kw):
    ap = argparse.ArgumentParser(description="Chụp cửa sổ Studio theo lịch epoch tuyệt đối")
    ap.add_argument("ra"); ap.add_argument("--lich", required=True); ap.add_argument("--key", required=True)
    ap.add_argument("--xoay", type=int, default=None); ap.add_argument("--cat", default=None, help="x0,y0,x1,y1")
    a = ap.parse_args(argv)
    if a.cat: a.cat = [int(v) for v in a.cat.split(",")]
    return chay(a, **kw)


if __name__ == "__main__":
    __import__("sys").path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "tap_phim")); __import__('importlib.util').util.find_spec('giu_luot') and __import__('giu_luot').tu_argv("chup_lich")  # H5: có --phim tập mới thì phải có lượt đang mở
    sys.exit(main())
