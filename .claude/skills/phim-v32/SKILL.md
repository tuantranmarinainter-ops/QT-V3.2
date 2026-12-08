---
name: phim-v32
description: Chạy một tập phim theo quy trình V3.2 (Beta 1, khoá quay final) trong Roblox Studio - điều phối từng bước B0 đến B9 qua khoa_quay (đọc luật, nộp khoá, mẫu đối chiếu, bốc mã, soát độc lập, vào bước sau), lấy đầu vào kịch bản từ tập V4.2 nếu có, quay final, và làn sửa nhanh sau final. Dùng khi người dùng nói "chạy tập theo V3.2", "/phim-v32 <tập>", "làm tiếp V3.2", "sửa nhanh sau final V3.2".
---

# Chạy một tập theo V3.2 (skill điều phối)

Phiên bản: 1.0 (07/12/2026) · cài/kiểm: `python -I -X utf8 -B tools/skills_phim/cai_skill.py --kiem phim-v32`

Skill này chỉ điều phối. **Không làm theo trí nhớ, không chép luật vào đây**: mọi luật của một bước lấy từ `<tập>/logs/doc/<B>.md` do `khoa_quay doc` sinh ra, đọc hết rồi mới làm. Tiếng Việt toàn bộ. Đo giờ mọi việc: `python tools/buoc_timer.py <tập> start|end "<tên việc>"`.

Ký hiệu: `K` = `python -I -X utf8 tools/v32/khoa_quay.py <tập>`. Lệnh của K: `mo`, `xem`, `doc <B> [khoá]`, `mau <B>`, `boc <B>`, `vao <B>`, `quay`, `giao` (docstring `tools/v32/khoa_quay.py`).
`C` = `python -I -X utf8 tools/kiem_kich_ban/cong.py <tập>`. Lệnh của C: `vao <B>`, `chot <B>`, `xem` (docstring `tools/kiem_kich_ban/cong.py`; `chot` chạy máy chấm của bước, xanh mới ghi `logs/cong.json`).
Tập V3.2 không dùng `--khau` của `buoc_timer` (mã khâu V4.2): cảnh báo thiếu `--khau` bỏ qua được.

## 1. Nhận tập
- `<tập>` = thư mục có `tap.json` khai `"quy_trinh": "v32"`. Có `"nguon_v42": "<tập V4.2>"` nếu lấy kịch bản từ V4.2.
- `tap.json` thiếu `"quy_trinh": "v32"` thì DỪNG, báo người dùng (tập V4.2 chạy bằng `/phim-tu-dong`, không bị hai quy trình cùng chạy).
- Chưa có thư mục thì tạo thư mục mới cạnh tập V4.2 kèm `tap.json` mới. Mẫu: `{"ten": "<tên tập>", "quy_trinh": "v32", "nguon_v42": "<tập V4.2>"}` (bỏ `nguon_v42` nếu không có). Tên thư mục tập phải duy nhất trong máy: `kiem_b1.py` ghi `logs/kiem_kich_ban/<tên>_b1.*` trong kho, trùng tên thì ghi đè nhau. Cấm ghi bất cứ gì vào thư mục `nguon_v42`: nó chỉ để đọc.
- Thư mục có dấu `.ban_chep` là bản chép thử (làn sửa nhanh), không phải tập thật.
- Chưa `mo` thì chạy `K mo [<thư mục bản V3.2 cũ cùng bối cảnh nếu có>]` ngay (ghi giờ bắt đầu, băm bản cũ để cấm chép lại) trước khi chạy tool đầu vào ở mục 2. `K mo` và `v42_sang_v32.py` đều từ chối thư mục có `tap.json` thiếu `"quy_trinh": "v32"`.

## 2. Đầu vào kịch bản (từ V4.2)
- Chưa có `<tập>/b1/khoa_dau_vao.json` mà `tap.json` có `nguon_v42`: chạy SAU `K mo`:
  `python -I -X utf8 tools/v32/v42_sang_v32.py --tu <tập V4.2> --ra <tập> --chi-kich-ban`
  (V3.2 độc lập: chỉ lấy kịch bản, không lấy hồ sơ, cảm xúc, cảnh, phân vai, kho động tác). Thêm `--ghi-de` chỉ khi người dùng bảo làm lại.
- Các ô tool để trống (ghi ở `viet_tay`, gồm chỗ đứng, nhìn, ý diễn, mặt, dáng, nhóm tuổi) do phiên này viết tay ở B1 theo luật vừa đọc ở `K doc B1`, không chỉ nhắc người dùng. Dàn vai (tên vai) tool lấy từ `truyen.json`, còn dáng và nhóm tuổi để trống; nơi và giờ từng câu cũng nằm trong `viet_tay`.
- Không có `nguon_v42`: kịch bản do người dùng đưa; thiếu thì DỪNG hỏi.

## 3. Đọc trạng thái
`K xem` in bảng từng bước. Bước kế = bước đầu tiên chưa đủ mã, chưa soát hoặc cổng đỏ. Chưa `mo` thì `K mo`. Đã `giao` thì báo xong.

## 4. Vòng một bước (giống nhau cho mọi bước)
Đúng chuỗi B1.16 ý 2 của `cap_nhat_v32/beta1/UPDATE_BETA1.md` (đọc mục đó, không chép), không đổi thứ tự, không bỏ lệnh:
1. `K vao <B>` in ĐƯỢC (B0 chỉ cần đã `mo`); `C vao <B>`; `buoc_timer start "<B>"`.
2. `K doc <B>`, đọc hết `<tập>/logs/doc/<B>.md`, rồi nộp khoá: `K doc <B> <khoá 1> <khoá 2> ...`. Chưa nộp thì chưa làm. Mỗi bước nạp lại toàn văn Beta 1 (khoảng 100 nghìn chữ ở B0): báo trước chi phí này, không bỏ qua.
3. `K mau <B>` sinh `<B>/doi_chieu.md` (mọi dòng THIẾU; luôn điền đủ 5 cột, kể cả cột giờ). Viết `<B>/ke_hoach.md`: mã nào làm bằng gì, ra file nào, đo bằng gì. Mã luật chung (L, KT, TT, CS, NV, LT) thêm tay vào `doi_chieu.md` của một bước bất kỳ từ B0 tới B8, mỗi mã đúng một chỗ.
4. Làm theo luật vừa đọc, gọi tool chung của bước (bảng dưới), chạy máy kiểm của bước, điền từng mã (trạng thái, bằng chứng là file có thật, số đo).
5. `K boc <B>`; giao agent soát độc lập (Sonnet, chỉ đọc, không mang lịch sử, khác người làm) ghi `soat.json`. Ảnh chấm bằng agent `cham-ab`, không đưa ảnh vào phiên chính.
6. `C chot <B>` phải xanh (không xanh: sửa rồi chốt lại). Chỉ chạy `C chot` khi việc của bước (kể cả đo Studio) đã làm xong: mỗi lần chốt đỏ tốn 1 trong 3 vòng; tự thử trước bằng máy kiểm của bước (`python -I -X utf8 tools/v32/kiem/kiem_<b>.py --phim <tập>`, B1: `python -I -X utf8 tools/kiem_kich_ban/kiem_b1.py --phim <tập>`). Rồi `buoc_timer end "<B>"`, `python tools/timing_report.py`, báo 1 dòng bảng 3 cột (Input | Process | Output) kèm giờ + token của bước.
7. Sau đó mới `K vao <bước sau>`. B8 không có bước sau: chạy `K quay` (mục 5).
- Đỏ: sửa tại tầng gây lỗi, tối đa 3 vòng (`C chot` thoát 3 = hết vòng); hết 3 vòng thì DỪNG báo, không thử tiếp.
- Cấu hình `tools/v32/tap/<tập>.json` cần từ B6 (`--cfg` của `sinh_dien`, `chon_may`, `sinh_b6`, `may_chu_v32`): tạo từ `tools/v32/tap/_mau.json`, kiểm bằng `tools/v32/kiem_cfg.py` trước B6.
- Studio: chỉ mở place của tập (`tien_to_place.txt` trong tập). Lưu place khi xong mốc theo `CLAUDE.md` (chép file tự khôi phục vào `logs/khoi_phuc/` rồi `save_place`).

| Bước | Tool chung (đường dẫn từ gốc kho) |
|---|---|
| B0 | `tools/v32/kiem/kiem_b0.py`, `tools/v32/kiem/do_b0.luau` |
| B1 | `tools/v32/v42_sang_v32.py`, `tools/kiem_kich_ban/cong.py` (lệnh `chot B1`, gọi `tools/kiem_kich_ban/kiem_b1.py`) |
| B2 | `tools/v32/kiem/kiem_b2.py` |
| B5 | `tools/kiem_kich_ban/kiem_b5.py` (cổng cứng 5F) |
| B6 | `tools/v32/sinh_dien.py`, `tools/v32/chon_may.py`, `tools/v32/sinh_b6.py` (chỉ cho đoạn nối tiếp và làn nhanh). Tập mới: chưa có tool chung, làm theo luật đọc ở doc B6, dùng `execute_luau`; `b6/layout.json`, `b6/shotlist.json` viết tay |
| KM | `tools/v32/chup_shot.luau`, `tools/v32/may_chu_v32.py`, `tools/v32/luoi_v32.py`. Quay nháp `km/video_nhap.mp4`: chưa có tool chung, làm theo luật đọc ở doc KM, dùng `execute_luau` (ảnh tĩnh theo luật CN, `tools/to_tinh`) |
| B3 | `tools/v32/kiem/kiem_b3.py`, `tools/v32/kiem/do_b3.luau`, `tools/v32/kiem/do_chong.luau` |
| B7 | khuôn B7 trong prompt `Roblox_Story_Director_Prompt_V3_2_Ro.md` (đọc qua `K doc B7`) |
| B4 | `tools/v32/kiem/kiem_b4.py`, `tools/v32/kiem/do_anh_sang.luau` |
| B8 | `tools/v32/kiem/kiem_b8.py`, `tools/v32/kiem/tua_nguoc.luau` |
| B9 | `tools/v32/quay/quay_final.py`, `tools/v32/quay/ghep_b9.py` |

Thứ tự bước = `khoa_quay.BUOC` (B0, B1, B2, B5, B6, KM, B3, B7, B4, B8), B9 là sau khi quay.

## 5. Quay final
1. `K quay` thoát 0 mới được quay (khoá chặn mọi thứ khác). Cần Studio mở đúng place của tập.
2. `python -I -X utf8 tools/v32/quay/quay_final.py --phim <tập> [--fps 15] [--key <cửa sổ Studio>] [--crop x0,y0,x1,y1]`.
3. B9 đi đủ vòng mục 4: `K vao B9`, `C vao B9`, `K doc B9` + nộp khoá, `K mau B9` + `ke_hoach.md`, ghép: `python -I -X utf8 tools/v32/quay/ghep_b9.py --tap <tập>`, `K boc B9` + `soat.json`, `C chot B9` xanh. Giọng của tập chép sang là `b0/dau_vao/ca_bai.mp3`.
4. Chỉ sau đó `K giao` (chặn khi cổng B9 chưa xanh).

## 6. Làn sửa nhanh (người dùng báo lỗi sau final)
Theo mục B1.17 của `cap_nhat_v32/beta1/UPDATE_BETA1.md` (đọc mục đó, không chép). Công cụ, mỗi lệnh xem docstring:
- Cấu hình tập: tạo `tools/v32/tap/<tập>.json` từ `tools/v32/tap/_mau.json`, kiểm bằng `tools/v32/kiem_cfg.py`.
- Chép bản tập (dấu `.ban_chep`): `tools/v32/chep_tap.py`. Chỉ chạy làn nhanh trên bản chép, không vá bản gốc đóng băng.
- Mỗi vòng: `python -I -X utf8 tools/v32/vong_nhanh_v32.py --phim <bản chép> --cfg tools/v32/tap/<tập>.json --loai <loại> [--shot 58,60] [--t a-b]`, chạy lệnh Luau nó in qua `execute_luau`, rồi `python -I -X utf8 tools/v32/vong_nhanh_v32.py --bao <vòng>`; cần máy chủ `tools/v32/may_chu_v32.py` chạy sẵn.
- Hết sửa: áp vào tập thật, ghi vòng bằng `--ghi_tap`, rồi chốt lại chuỗi KM, B3, B7, B4, B8, B9 theo B1.17 ý 6; quay lại shot lẻ: `python -I -X utf8 tools/v32/quay/quay_final.py --phim <tập> --shot 7,12`. Quay lại chỉ được khi `logs/da_quay_final.json` có `"mo_lai": "<nguyên câu người dùng>"`, thiếu thì khoá chặn.
- Khoá quay chặn final tới khi chốt lại cổng B6, B7, B8 sau vòng cuối.

## 7. Khi nào hỏi người dùng
Chỉ hỏi ở: thiếu khoá quy trình hoặc đầu vào kịch bản; chỗ luật ghi NGƯỜI DÙNG chốt; lỗi chết hoặc hết 3 vòng; trước quay final cần Studio mở đúng place. Việc khác tự làm tiếp, không dừng xin ok từng bước.
