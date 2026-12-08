"""Gộp phiếu G1–G3 (logs/hoi_dong_gio_v32) thành tools/v32/hoi_dong_gio.json cho sơ đồ khối V3.2.
Chạy: python -I -X utf8 tools/v32/hoi_dong_gio.py"""
import json
from pathlib import Path
G = Path(__file__).resolve().parents[2]
L = G / 'logs/hoi_dong_gio_v32'
V = [json.loads((L / f'G{i}_v2.json').read_text(encoding='utf8')) for i in (1, 2, 3)]
g2 = json.loads((L / 'G2.json').read_text(encoding='utf8'))['buoc']
VS = {  # nguyên nhân chốt sau chấm chéo, (chữ, bằng chứng)
 'B0': ('Một lệnh đọc kho động tác treo đủ 300 giây, bằng một phần ba bước.', 'nhật ký 08:27:02'),
 'B1': ('Khoảng 81% là Claude viết chữ. Người soát tìm 33 lỗi, sửa mất khoảng 17 phút. Nén ngữ cảnh 7,2 phút.', 'soát 09:09–09:15, sửa 09:16–09:33'),
 'B2': ('Phiên tắt giữa chừng 27,5 phút không ai biết, agent chưa ghi file nào nên làm lại. Việc thật chỉ khoảng 22 phút. Thêm khoảng 4 phút do phiên khác tắt máy chụp.', 'nhật ký 09:37:02–10:04:33 và 10:17'),
 'B6': ('Chụp 4–5 bộ 44–50 ảnh, mỗi ảnh chờ mặt đủ 2 giây vì điều kiện chờ không bao giờ đạt (50/50 ảnh báo chưa tải). Dựng góc máy vài vòng là bình thường.', 'b6/chung.luau dòng 43–53; 11:34'),
 'KM': ('Quay đủ 744 khung lặp lại 6 lượt, khoảng 47 phút (cả tập 7 lượt, 56 phút). Lỗi hông sụp, 21 va chạm, mặt sai đọc được bằng số nhưng chỉ đo sau khi quay. Gồm 30,7 phút sửa gom: báo hết 13/14 lỗi, soát lại chỉ 4/14.', 'km/kiem_km.py dòng 57–58; 11:52, 12:11, 13:03, 13:26, 13:45, 14:44'),
 'B3': ('Chủ yếu là viết mã dựng phố. Rớt mạng khi dán script 28 KB, mất 3,9 phút. Lỗi lối đi và lòng đường không đo ở đây nên dồn sang B8.', '14:10:08–14:14:00'),
 'B4': ('Dò độ sáng bằng cách chụp lại bộ 44 ảnh 6–7 lượt, chờ 19,3 phút. Chụp đủ xong vẫn còn sửa sáng.', 'b4/cap_b4.luau; 15:25–15:50'),
 'B5': ('Một lệnh treo 305 giây, chụp lưới diễn viên nhiều vòng, vá mặt thêm 5,8 phút. Không đo hông sụp nên lỗi sang KM.', '10:24:21; vá 11:07–11:13'),
 'B7': ('Quay thử theo nhịp cứng khoảng 1 giây mỗi khung, trong khi chụp thật 0,36–0,6 giây.', '15:08–15:18'),
 'SUA8': ('Gần như toàn bộ là sửa lại lỗi vòng trước đã báo hết. Thêm 3 bộ 44 ảnh, một lượt 744 khung và một lượt Play 360 khung.', '15:53–16:54'),
 'B8': ('Thông thủy, lòng đường, ô trống sinh ở B2 và B3 nhưng chỉ đo ở đây, mất khoảng 26 phút. Cột đèn ghim cứng ở B2 trái luật lòng đường ở B8. Sổ cổng vẫn ghi B3 xanh khi đo lại đỏ.', 'b2/do_b2.py dòng 61, b8/kiem_b8.py dòng 58, cong.py dòng 18'),
 'B9': ('Đang chạy dở lúc chốt số. Quay Play cứng 1,5 giây mỗi khung, 135/744 khung vẫn trễ, phải chụp lại.', 'b9/quay9.log')}
KHOA = {k: [k] for k in VS}
KHOA['KM'] = ['KM', 'KM-gom']
KHOA['SUA8'] = ['Sửa trước B8']
buoc = {}
for k, (c, b) in VS.items():
    p, n, t = [round(sum(g2[x][f] for x in KHOA[k]), 1) for f in ('phut', 'nghi', 'tool')]
    buoc[k] = dict(phut=p, nghi=n, tool=t, khac=round(max(0, p - n - t), 1), vi_sao=c, bang_chung=b)
    assert all(abs(p - v['buoc'][k]['phut']) < .2 for v in V), k
TEN = {
 'E1': ('Chờ mặt theo tín hiệu thật', 'B4 B5 B6 B8', 'Khuôn chụp chung: chỉ xét mặt đang hiện, không tải được thì báo đỏ. Thử 44 ảnh, so pixel cũ/mới.', 1),
 'E2': ('Lệnh Studio nặng: chia lô, hạn 60 giây', 'B0 B2 B3 B5 KM', 'Không đọc cả kho động tác trong một lệnh. Script dài nạp qua máy chủ tệp. Mỗi phiên một cổng chụp.', 1),
 'E3': ('Canh agent ngừng', 'mọi bước', 'Canh từ ngoài phiên: 5 phút không có log mới thì báo và nối lại. Sự cố một lần, không cộng vào tốc độ thường.', 3),
 'E4': ('Đo xanh mới được quay', 'B5 B6 KM', 'kiem_dien, do_va, hông sụp, mặt 24 k/s phải xanh trước lượt quay. Vẫn giữ soát ảnh sau quay.', 1),
 'E5': ('KM chỉ quay lại khung đổi', 'KM', 'Băm máy, diễn, mặt, sáng, VFX, bối cảnh; kiểm mẫu ít nhất 2 khung mỗi shot; bản cuối vẫn quay đủ 744 một lượt.', 2),
 'E6': ('Người khác nghiệm thu đúng giây bị chê', 'KM B8', 'Người sửa không được tự ghi hết. Soát độc lập xem ảnh đúng giây, trước khi quay đủ.', 1),
 'E7': ('Đưa kiểm bối cảnh của B8 về B2 và B3', 'B2 B3 B8', 'Đo thông thủy, lòng đường, ô trống sớm; chọn một luật cho cột đèn. B8 vẫn kiểm lại.', 2),
 'E8': ('Sổ cổng băm đủ đầu vào', 'mọi bước', 'Chặn xanh giả. Làm vì chất lượng, gần như không tiết kiệm giờ.', 1),
 'E9': ('B4 chỉnh sáng trên shot đỏ', 'B4', 'Tính bằng số, chụp chọn lọc; đổi tham số chung thì chụp đủ; lượt đủ cuối phải sau lần sửa cuối.', 2),
 'E10': ('Quay Play kiểu bắt tay', 'B7 B8 B9', 'Vẽ xong mới báo chụp, khung trễ tự chụp lại, vẫn tất định theo số khung.', 2),
 'E11': ('Viết sẵn mã B3, B7 khi KM quay', 'B3 B7', 'Chỉ ghi ra đĩa, không chạm Studio; chờ B2 và B6 xanh.', 3),
 'E12': ('Bộ tool chung và bảng lệnh gộp', 'mọi bước', 'Làm dần từ tool đã chạy được, không viết lại cả loạt trong một tập.', 3)}
dx = []
for k, (t, b, c, d) in TEN.items():
    P = [v['phieu'][k] for v in V]
    dx.append(dict(id=k, ten=t, buoc=b, cach=c, dot=d, phieu=[sum(p['chon'] == x for p in P) for x in ('THUAN', 'SUA', 'CHONG')],
                   phut=[sorted(p['phut_khong_chong'][i] for p in P)[1] for i in (0, 1)]))


def tong(ds):
    return [sum(d['phut'][i] for d in ds) for i in (0, 1)]


ra = dict(moc='08:24:36–18:20:50, 29/11/2026 (B9 chưa xong)', tong_phut=round(sum(x['phut'] for x in buoc.values()), 1), buoc=buoc, de_xuat=dx,
          tong=tong(dx), khong_e3=tong([d for d in dx if d['id'] != 'E3']), dot={str(n): tong([d for d in dx if d['dot'] == n]) for n in (1, 2, 3)})
(Path(__file__).parent / 'hoi_dong_gio.json').write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding='utf8')
for d in dx:
    print(d['id'], d['phieu'], d['phut'])
print({k: ra[k] for k in ('tong_phut', 'tong', 'khong_e3', 'dot')}, {k: (b['phut'], b['nghi'], b['tool'], b['khac']) for k, b in buoc.items()})
