# Nhật ký thay đổi Beta 1 (B1.16 ý 5)

Ghi bù ngày 30/11 từ git log và bản sao trong `truoc_b114/`. Mỗi thay đổi sau này thêm một dòng ngay lúc làm.

| Giờ | File | Thêm hoặc sửa gì | Vì sao | Commit |
|---|---|---|---|---|
| 29/11 19:43 | `tools/v32/beta1.py` (mới, 65 dòng) | áp, gỡ, kiểm bản sao lưu Beta 1 | gỡ được khi cần | 71d948a |
| 30/11 14:35 | `cap_nhat_v32/beta1/UPDATE_BETA1.md` | thêm B1.14, 12 ý; bỏ B1.2, B1.7, B1.9 | bản 2 Gà vô sĩ bỏ bước | git bỏ qua |
| 30/11 14:35 | `tools/v32/sinh_buoc_bat_buoc.py` (mới, 76 dòng) | chép nguyên văn V3.2 thành mã, kiểm sót | không rơi mục | 0f84cc2 |
| 30/11 14:35 | `cap_nhat_v32/beta1/BUOC_BAT_BUOC.md`, `.json` (mới) | 615 mã V3.2 | danh sách đối chiếu | git bỏ qua |
| 30/11 14:35 | `cap_nhat_v32/beta1/truoc_b114/` (mới) | bản sao V3.2 và Beta trước khi sửa | trả lại được | git bỏ qua |
| 30/11 | `Roblox_Story_Director_Prompt_V3_2_Ro.md` | ghép phần Beta tới B1.14 | từ B1.15 người dùng dặn không đụng V3.2 | chưa commit |
| 30/11 14:41 | `tools/v32/khoa_quay.py` (mới, 281 dòng) | khoá quay: mo, mau, boc, xem, quay | máy chặn thiếu và khống | 61bae18 |
| 30/11 14:41 | `tools/v32/thu_khoa_quay.py` (mới, 117 dòng) | thử 26 lỗi gài | khoá phải được thử | 61bae18 |
| 30/11 14:41 | `tools/v32/the_so_buoc.py` (mới, 29 dòng) | thẻ Sổ bước | người dùng xem được | 61bae18 |
| 30/11 14:41 | `tools/v32/tao_artifact_quy_trinh_v32.py` | gắn thẻ Sổ bước | như trên | 61bae18 |
| 30/11 | `30.11 BAO TEST V3.2 GA VO SI/dung/quay.py` | gọi khoá ở dòng đầu, final hoặc nhap | bản 2 quay không qua cổng | git bỏ qua |
| 30/11 14:57 | `cap_nhat_v32/beta1/UPDATE_BETA1.md` | thêm B1.15, 8 ý; sửa 4 dòng trỏ tới | chế độ duyệt bước, tự chọn | git bỏ qua |
| 30/11 14:57 | `tools/v32/khoa_quay.py` | lệnh vao, giao; thử vai là cửa B5; soát hết B1, B5, B6, B3 | bắt sớm, không đợi lúc quay | fc807af |
| 30/11 14:57 | `tools/v32/thu_khoa_quay.py` | thêm 11 lỗi gài, thành 37 | như trên | fc807af |
| 30/11 14:57 | bộ nhớ `giam-kiem-khong-giam-lam.md` | thêm đoạn B1.15 | nhớ chế độ mới | ngoài repo |
| 30/11 15:01 | `cap_nhat_v32/beta1/UPDATE_BETA1.md` | thêm B1.16, 7 ý, 36 mã Beta, bảng 11 câu cũ bị đổi; sửa 2 dòng trỏ tới | luật Beta chưa có mã; làm theo trí nhớ | git bỏ qua |
| 30/11 15:01 | `cap_nhat_v32/beta1/NHAT_KY.md` (mới) | sổ này | trả lời được "đã thêm gì vào đâu" | git bỏ qua |
| 30/11 15:01 | `tools/v32/khoa_quay.py` | lệnh doc, khoá đọc, `ke_hoach.md`, 36 mã Beta, mã Beta luôn bị soát | bắt đọc luật trước khi làm | d1226ca |
| 30/11 15:01 | `tools/v32/thu_khoa_quay.py` | thêm 8 lỗi gài, thành 45 | như trên | d1226ca |
| 30/11 15:01 | bộ nhớ `giam-kiem-khong-giam-lam.md` | thêm đoạn B1.16 | nhớ phải đọc luật | ngoài repo |
| 07/12 19:45 | `cap_nhat_v32/beta1/UPDATE_BETA1.md` | thêm B1.17 làn sửa nhanh (7 ý) + mã B8.903 | áp GĐ1 dope nhanh V4.2 sang V3.2; sửa máy/diễn không phải chạy lại cả vòng mới thấy kết quả | git bỏ qua |
| 07/12 19:45 | `tools/v32/khoa_quay.py` | hàm `lan_nhanh`: chặn final khi vòng làn nhanh cuối sau lần chốt cổng B6, B7, B8 | làn nhanh không thay cổng chính thức | (commit này) |
| 07/12 19:45 | `tools/v32/thu_khoa_quay.py` | +1 lỗi gài (làn nhanh chưa qua cổng) + 1 ca không chặn nhầm, thành 46 | khoá phải được thử | (commit này) |
| 07/12 19:45 | `tools/v32/may_chu_v32.py`, `nap_nong.luau`, `chup_shot.luau`, `luoi_v32.py`, `vong_nhanh_v32.py`, `tap/rua_xe.json` (mới) | làn sửa nhanh: máy chủ một cổng, nạp nóng theo băm, chụp có khoá mốc, vòng 4 loại sửa | B1.17 | (commit này) |
| 07/12 20:30 | `tools/v32/khoa_quay.py`, `thu_khoa_quay.py` | `lan_nhanh` khi giao: chặn bản final/cổng B9 cũ hơn vòng nhanh cuối; +1 lỗi gài +1 ca không chặn nhầm, thành 47 | hội đồng Opus N6: giao được bản final cũ | (commit này) |
| 07/12 20:30 | `tools/v32/vong_nhanh_v32.py`, B1.17 ý 2 và 6 | chặn tập thật theo dấu `.ban_chep`; ghi chuỗi chốt lại KM→B8 và quay final lại sau góp ý | hội đồng Opus N5: tập thật khác lọt chặn | (commit này) |
