"""Thẻ Sổ bước của trang Quy trình V3.2: bảng ĐỦ/THIẾU từng bước do khoa_quay.py đo (không ghi tay).
Tập hiển thị: thư mục có logs/ban_moi.json mới nhất; chưa có thì TAP_CUOI."""
import html, pathlib, sys, time
G = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(G / 'tools/v32'))
TAP_CUOI = '30.11 BAO TEST V3.2 GA VO SI'
e = html.escape


def the():
    import khoa_quay as K
    ds = sorted(G.glob('*/logs/ban_moi.json'), key=lambda x: x.stat().st_mtime)
    P = ds[-1].parents[1] if ds else G / TAP_CUOI
    if not P.exists():
        return '<div class="pn"><h2>Sổ bước</h2><p class="lead">Chưa có tập nào.</p></div>'
    bang, chung = K.kiem(P); M, _ = K.danh_sach()
    loi = sum(len(b['thieu']) + len(b['loi']) for b in bang) + len(chung)
    r = ''
    for b in bang:
        ok = not b['thieu'] and not b['loi']; n = b['tong'] - len([k for k in b['thieu'] if k.split('.')[0] == b['buoc']])
        ct = ''.join(f'<li><b>{e(k)}</b> {e(M[k]["chu"].splitlines()[0][:150]) if k in M else ""}</li>' for k in b['thieu'][:200]) + ''.join(f'<li>{e(x)}</li>' for x in b['loi'][:60])
        r += (f'<tr><td><b>{b["buoc"]}</b></td><td><span class="tt {"dat" if ok else "loi"}">{"đủ" if ok else "thiếu"}</span></td>'
              f'<td class="so">{n}/{b["tong"]}</td><td class="so">{b["bo"]}</td><td class="so">{len(b["thieu"])}</td><td class="so">{len(b["loi"])}</td>'
              f'<td>{"<details><summary>Xem</summary><ul>" + ct + "</ul></details>" if ct else ""}</td></tr>')
    return ('<div class="pn"><div><h2>Sổ bước: ' + e(P.name) + '</h2><p class="lead">'
            + (f'Khoá quay đang ĐÓNG, còn {loi} chỗ thiếu.' if loi else 'Đủ mọi bước, được quay final.')
            + ' Số do máy khoá quay đo lúc ' + time.strftime('%H:%M %d/%m/%Y') + '. Mã lấy từ danh sách mục nguyên văn của V3.2 (B1.14). B9 làm sau khi quay nên không nằm trong khoá.</p></div>'
            '<div class="tbl"><table class="ls-t"><thead><tr><th>Bước</th><th>Trạng thái</th><th>Mã đã trả lời</th><th>Không áp dụng</th><th>Thiếu</th><th>Bằng chứng sai</th><th>Chi tiết</th></tr></thead><tbody>' + r + '</tbody></table></div>'
            '<section><h2>Lỗi chung của tập</h2>' + ('<ul>' + ''.join(f'<li>{e(x)}</li>' for x in chung) + '</ul>' if chung else '<p>Không có.</p>') + '</section></div>')
