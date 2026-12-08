# Tô tinh nhanh (chụp nhanh · chỉ chụp shot bị ảnh hưởng · máy kiểm trước)

Mở máy chụp (chạy nền): `python -I tools/to_tinh/chup_nhanh.py <thư mục ra> --key D3-D5 --phut 20`
(`--crop` mặc định hợp cửa sổ D3–D5; cửa sổ khác phải đo lại). Nạp trong Studio (Edit):
`_G.NAP=function(f) local m=Instance.new("ModuleScript") m.Archivable=false m.Source=game:GetService("HttpService"):GetAsync("http://127.0.0.1:8795/tep/"..f,true) return require(m) end`
`_G.TTA=_G.NAP("noi_phan_cuoi.luau")() _G.TT=_G.NAP("to_tinh.luau")(_G.TTA)`
(Đ3–Đ5 cần nạp `_G.NN` trước bằng `v3_1_test/phan_cuoi/buoc3_chay.luau`. Đ2: `noi_d2.luau`, CHƯA chạy thử.)

| Lệnh (chạy trong `task.spawn` nếu > 20 s) | Việc |
|---|---|
| `T.nhoLai()` | nhớ cảnh TRƯỚC khi sửa |
| `T.kiem()` | lơ lửng, chìm, xám thô còn lộ, khối ẩn không có món thay, che mặt/chắn máy (chỉ trả lỗi) |
| `T.kiemChan()` | (nằm trong `kiem`) từ 3 chân cùng món dừng hở sàn 0,12–1,5 stud, kèm shot có thể thấy; 0,1 s |
| `T.canChup()` | so với lần nhớ: món nào đổi, shot nào phải chụp (tính cả bóng, đèn), rồi nhớ lại |
| `T.chup(r.shot)` / `T.chup(T.daiDien())` / `T.chup()` | chụp shot bị ảnh hưởng / 1 ảnh mỗi nhóm góc / đủ. Quá 45 s thì trả `con`: gọi tiếp `T.chup(con)`; mặt chưa tải thì vào `loi`, không chụp |
| `so_anh.py so|luoi|la` | so ảnh bằng số, dựng lưới trước–sau |

Vòng làm: `nhoLai` → sửa → `kiem` (có lỗi thì sửa tiếp, KHÔNG chụp) → `canChup` → `chup` chỉ shot đó → cuối cùng `chup()` đủ 1 lần.
Giới hạn: đổi ánh sáng toàn cảnh, bầu trời, hoặc chữ trên đạo cụ động thì chụp đủ. "Chìm" có thể báo chi tiết nhỏ áp sát (viền quầy). Không để 2 phiên cùng dùng một cửa sổ Studio: ảnh sẽ lẫn shot.

**Bước chưa có ShotList** (2, 3, 4, 5, góc ứng viên): `_G.TT=_G.NAP("to_tinh.luau")(_G.NAP("noi_chung.luau")({goc={workspace.X}, dienVien={}, cho=2, may={{ten="a1",p=Vector3.new(0,5,10),t=Vector3.new(0,4,0),fov=30,sang="A",noi="Pho"}}}))` rồi `_G.TT.chup()`. Đo độ sáng: `cho=5`. Đã thử 3 góc ở D3–D5: 5,4 s.
**Trong Play:** đặt máy rồi `curl -s http://127.0.0.1:8795/chup/<tên>`; camera xoay thì mở `chup_nhanh.py --xoay 90`. Đường `curl` và `--xoay` đã thử ở Edit (0,34 s); Play chưa thử.
**Plugin Bàn dựng shot đang mở:** tool tự nhường (`gop_ab.luau`, `ab_studio.luau`). Lệnh tự viết: `_G.BanDungShot.nhuong(60)` trước, `tra()` sau. In "LỖI KHUNG" thì bỏ ảnh, nhường rồi chụp lại.
