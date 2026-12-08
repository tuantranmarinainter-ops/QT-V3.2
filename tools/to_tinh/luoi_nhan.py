# -*- coding: utf-8 -*-
"""LƯỚI CÓ NHÃN (gộp các luoi_*.py). Ghép ảnh thành lưới, mỗi ô có nhãn chữ tiếng Việt có dấu.

  python -I -X utf8 tools/to_tinh/luoi_nhan.py <ảnh hoặc thư mục...> --nhan <json id->chữ> --ra <lưới.jpg> [--cot 4] [--rong 800]

id = tên file bỏ đuôi. Thư mục thì lấy mọi .jpg/.jpeg/.png theo thứ tự tên. --nhan có thể bỏ (nhãn = id).
Chiều rộng cả lưới = --rong (mặc định 800). Ra: <lưới.jpg> và <lưới>.json kê ô: {rong, cao, cot, o:[{id,file,nhan,hang,cot,x,y,w,h}]}.
"""
import argparse, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
EXT = {".jpg", ".jpeg", ".png"}


def font(c):
    for f in ("C:/Windows/Fonts/arial.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try: return ImageFont.truetype(f, c)
        except Exception: pass
    return ImageFont.load_default()


def gom(dau_vao):
    ds = []
    for p in dau_vao:
        p = Path(p)
        if p.is_dir(): ds += sorted(f for f in p.iterdir() if f.suffix.lower() in EXT)
        elif p.is_file(): ds.append(p)
        else: raise FileNotFoundError(p)
    return ds


def ngat_dong(dr, chu, f, rong):
    dong, hien = [], ""
    for tu in chu.split():
        thu = (hien + " " + tu).strip()
        if dr.textlength(thu, font=f) <= rong or not hien: hien = thu
        else: dong.append(hien); hien = tu
    if hien: dong.append(hien)
    return dong or [""]


def luoi(ds, nhan, cot, rong):
    cot = max(1, min(cot, len(ds)))
    w = rong // cot
    h_anh = int(w * 16 / 9)
    f = font(max(11, w // 12))
    tam = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    dong_nhan = [ngat_dong(tam, nhan.get(p.stem, p.stem), f, w - 8) for p in ds]
    hang = (len(ds) + cot - 1) // cot
    dc = f.size + 3
    h_nhan = [max(len(dong_nhan[i]) for i in range(r * cot, min(len(ds), (r + 1) * cot))) * dc + 6 for r in range(hang)]
    cao = sum(h_anh + hn for hn in h_nhan)
    cv = Image.new("RGB", (w * cot, cao), (24, 24, 24)); dr = ImageDraw.Draw(cv)
    o, y = [], 0
    for r in range(hang):
        for c in range(cot):
            i = r * cot + c
            if i >= len(ds): break
            p, x = ds[i], c * w
            im = Image.open(p).convert("RGB"); s = min((w - 2) / im.width, (h_anh - 2) / im.height)
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            cv.paste(im, (x + (w - im.width) // 2, y + (h_anh - im.height) // 2))
            for k, d in enumerate(dong_nhan[i]):
                dr.text((x + 4, y + h_anh + 3 + k * dc), d, fill=(255, 235, 80), font=f)
            o.append(dict(id=p.stem, file=str(p), nhan=nhan.get(p.stem, p.stem), hang=r, cot=c, x=x, y=y, w=w, h=h_anh + h_nhan[r]))
        y += h_anh + h_nhan[r]
    return cv, o


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lưới ảnh có nhãn")
    ap.add_argument("dau_vao", nargs="+"); ap.add_argument("--nhan", default=None)
    ap.add_argument("--ra", required=True); ap.add_argument("--cot", type=int, default=4); ap.add_argument("--rong", type=int, default=800)
    a = ap.parse_args(argv)
    ds = gom(a.dau_vao)
    if not ds: print("Không có ảnh.", file=sys.stderr); return 1
    nhan = json.loads(Path(a.nhan).read_text(encoding="utf-8")) if a.nhan else {}
    cv, o = luoi(ds, nhan, a.cot, a.rong)
    ra = Path(a.ra); ra.parent.mkdir(parents=True, exist_ok=True); cv.save(ra, quality=88)
    ra.with_suffix(".json").write_text(json.dumps(dict(rong=cv.width, cao=cv.height, cot=min(a.cot, len(ds)), o=o), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Lưới {len(ds)} ảnh -> {ra} {cv.width}x{cv.height}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
