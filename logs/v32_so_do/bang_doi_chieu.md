# Bảng đối chiếu sơ đồ khối V3.2 (08/12/2026)

Nguồn: P = `Roblox_Story_Director_Prompt_V3_2_Ro.md` · U = `cap_nhat_v32/beta1/UPDATE_BETA1.md` · K = `tools/v32/khoa_quay.py` · C = `tools/kiem_kich_ban/cong.py` · S = `.claude/skills/phim-v32/SKILL.md` · J = `cap_nhat_v32/beta1/BUOC_BAT_BUOC.json`.
Thứ bậc khi lệch: U (B1.14–B1.17) thắng P (P L5, L1676); code K/C là cái máy thật chặn.

## 1. Thứ tự bước (một chuỗi, không song song)
B0 → B1 → B2 → B5 → B6 → KM → B3 → B7 → B4 → B8 → [quay final] → B9 → giao.
Nguồn: K:22 (`BUOC`, B9 sau quay), C:10 (`TT`), P L134, L480, L1867, S mục 4.

## 2. Từng bước

| Bước | Việc | Đầu vào | Đầu ra cổng bắt (C:11-23) | Máy cổng (C:25-30) | Số mã (J + Beta) | Nguồn luật |
|---|---|---|---|---|---|---|
| B0 | Kiểm kết nối, chọn luật, kho năng lực diễn | `K mo`, ý tưởng/độ dài | b0/nang_luc_dien.md, b0/kho_dong_tac.json | đọc kiem_b0.json | 27 (24+3) | P L502–531 |
| B1 | Kịch bản: 1A luật · 1B vai+cảm xúc · 1C lời · 1C+ duyệt thoại · 1D phân cảnh · 1E diễn theo câu · 1F bóc tách · 1G tự chấm · 1H VFX · 1I kiểm kê | 3 lối: (1) đầu ra skill kịch bản → `v42_sang_v32.py --chi-kich-ban` (ô viet_tay); (2) tập V4.2 qua dải 2–3 → `v42_sang_v32.py` không cờ (+ hồ sơ, cảm xúc, kho động tác, canh, phan_vai_day); (3) kịch bản người dùng đưa → b0/dau_vao + b1/khoa_dau_vao.json | b1/phan_canh.json, bang_duyet_thoai.json, the.json, kiem_ke.json, chot_truoc_dung.md | kiem_b1.py + kiem_dien.py --buoc b1 | 106 (100+6) | P L533–678; S mục 2 |
| B2 | Khối xám: mặt bằng, người xám, điểm máy | B1 | b2/khoi_xam.json | đọc kiem_b2.json | 16 (14+2) | P L680–696 |
| B5 | Diễn viên R6 + 5F thử vai (cửa của B5) | 1E, 1F, khối xám | b5/thu_vai.md (+ ảnh b5/**/thu_vai*) | kiem_b5.py (cổng cứng 5F) | 57 (52+5) | P L851–975; U B1.15 ý 4 |
| B6 | 6L layout (chỗ đứng + máy) → 6A storyboard/ShotList → 6B dope sheet; shot khó | specs 5F, khối xám | b6/dope_sheet.json, layout.json, shotlist.json | kiem_kich_ban.py + kiem_dien.py --buoc b6 + đọc kiem_b6.json | 82 (77+5) | P L980–1286 |
| KM | Kiểm máy trên video nháp | B6, quay nháp | km/video_nhap.mp4 | đọc kiem_km.json (C:37-49, 75) | 11 (8+3) | P L1288–1345; U B1.14 ý 4 |
| B3 | Thế giới: phong cách, địa hình, nhà, đồ lấp | layout, kho asset | b3/ket_qua_b3.md | đọc kiem_b3.json | 69 (67+2) | P L698–820 |
| B7 | Script phim: module DopeSheet, ShotList, máy, cue | dope, layout | b7/do_chay.json | kiem_dien.py --buoc b7 + đọc kiem_b7.json | 18 (15+3) | P L1347–1376 |
| B4 | Ánh sáng: preset, Exposure | camera đã chốt | b4/ket_qua_b4.md | đọc kiem_b4.json | 19 (17+2) | P L822–849 |
| B8 | Kiểm + Play, bảng Rô, xuất script/shots/captions | B7 | b8/ket_qua_b8.md | đọc kiem_b8.json | 19 (16+3) | P L1377–1406 |
| Quay | `K quay` thoát 0 → quay_final.py; final cấp 1 lần | B8 xanh | logs/da_quay_final.json | K:391-406 | — | U B1.14 ý 11; S mục 5 |
| B9 | Hậu kỳ: ghép giọng (b0/dau_vao/ca_bai.mp3), phụ đề | phim quay | b9/phim_final_b9.mp4 | đọc kiem_b9.json | 10 (7+3) | P L1408–1423; S mục 5 |
| Giao | `K giao`: cổng B9 xanh + làn nhanh đã chốt lại | B9 | — | K:365-388 | — | U B1.15 ý 1 |

Luật chung (mã L 77, KT 90, TT 18, CS 15, NV 6, LT 12 = 218): ghi ở doi_chieu.md của một bước bất kỳ B0–B8, mỗi mã một chỗ (S mục 4 ý 3; J).

## 3. Vòng một bước (giống mọi bước) — U B1.16 ý 2; S mục 4; K, C
1. `K vao <B>` ĐƯỢC (bước trước xanh, file chưa đổi) · `C vao <B>` · timer start
2. `K doc <B>` → đọc logs/doc/<B>.md → nộp khoá (chưa nộp chưa làm) — K:94-108
3. `K mau <B>` → doi_chieu.md (toàn THIẾU, 5 cột) + ke_hoach.md
4. Làm + tool chung bước + máy kiểm bước, điền mã (bằng chứng là file thật)
5. `K boc <B>` (B1, B5, B6, B3 soát mọi mã; bước khác bốc 10) → agent Sonnet soát độc lập → soat.json — K:132-137, 327-338
6. `C chot <B>` xanh → logs/cong.json — C:63-89. Đỏ: sửa tầng gây lỗi, tối đa 3 vòng, vòng đỏ thứ 4 = DỪNG (C:89)
7. timer end + timing_report → bước sau

## 4. Nhánh
- Từ B3 trở đi không sửa b1/b2/b5/b6: ghi ton_dong.md, sửa gom đầu B7 rồi chốt lại B6 và KM (P L486).
- Sửa bước trước → các bước sau mất xanh, chốt lại (C:80-82; P L483).
- Shot khó: quá 2 vòng layout (P L1066) → thang 4 bậc (P L1069–1116).
- Lỗi trả về đúng tầng: diễn/máy → KM, bối cảnh → B3, sáng → B4 (P L1698).
- Làn sửa nhanh sau final (U B1.17, L359–373): chep_tap.py (.ban_chep) → vòng: sửa nguồn → vong_nhanh_v32.py --loai … → execute_luau → --bao (trần 60 s) → hết sửa: áp vào tập thật, --ghi_tap → chốt lại chuỗi B6 → KM → B3 → B7 → B4 → B8 (+ B8 cả phim; chốt lại B6 làm các cổng sau mất xanh, C:80-82) → quay lại shot lẻ chỉ khi da_quay_final.json có "mo_lai" (K:400) → B9 → giao.
- Chỗ hỏi người dùng (U B1.15 ý 6): lỗi nặng 3 cách chưa hết; cổng đỏ quá 3 vòng; muốn miễn mục; muốn quay final lần hai; thiếu quyền/công cụ. Mọi DỪNG cũ trong P (1C+, 1G, B2, B3, B6, B8) đã bị B1.15 đè.

## 5. Chỗ nguồn lệch / thiếu (ghi trên trang, thẻ riêng)
1. B6a/B6b, "KM+B3", "B4+B8+B9": KHÔNG có trong P/U/K/C/S — chỉ là cách tập Rửa xe chia phiên con (notes HANDOFF_V32_rua_xe.md:58-79, timing.jsonl).
2. Cổng chỉ chạy máy cho B1, B5, B6, B7 (C:25-30); B0, B2, KM, B3, B4, B8, B9 cổng chỉ đọc (B6, B7 đọc thêm) kiem_<b>.json do phiên tự chạy kiem_b*.py (U B1.16 nhắc kiem_b3/b8 như cổng chính, L346, L352).
3. C:5 docstring "hết 3 vòng thoát 3" vs code thoát 3 ở vòng đỏ thứ 4 (C:89).
4. P còn Bước S SYNC (L393–415) nhưng P L7 ghi SYNC bỏ hẳn → sơ đồ không vẽ Bước S.
5. P L31 "đúng thứ tự số 0→9, chờ go" vs thứ tự cổng + B1.15 không chờ duyệt.
6. Mốc ảnh ID 2/3/7 mốc (P L1049, L1162, L1193); ngưỡng mặt ≥80% vs ≥90/95% (P L1279, L1082–1083).
7. Timebox sửa shot 2 vòng (P L1066) vs 3 vòng (P L488, L1386).
8. Cờ `kho` ở layout.json (B6_layout_shot.md) vs dope_sheet.json (U B1.14 ý 7–8).
9. v42_sang_v32.py nói không sinh chot_truoc_dung.md (người dùng chốt) nhưng cổng B1 bắt file này, B1.15 nói không chờ duyệt.
10. Mã KT, CS, LT, NV không định nghĩa trong P (chỉ có trong J).
11. mo_lai: máy chỉ kiểm có giá trị, không kiểm là nguyên câu người dùng (K:400).
