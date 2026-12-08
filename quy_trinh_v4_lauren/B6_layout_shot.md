<!-- V4 Lauren · Bước 6: layout 6L, SHOT KHÓ · nguồn V3.2 dòng 929–1299 -->
> Đọc kèm `00_LOI.md` (bảng H thắng mọi chỗ khác). Đọc file này khi: Bước 6 và mọi lần sửa shot.

## BƯỚC 6 - STORYBOARD VÀ BẢNG DIỄN XUẤT THEO SHOT
- **VÀO:** đọc `b1/sub.json` (mốc chữ đỏ, độ dài cụm, loại nhịp), `b1/phan_canh.json` (hình, hành động, mặt từ 1D và 1E), `b5/thu_vai_specs.lua` (thông số diễn đã chuẩn từng câu), map thô và khối xám phần cứng đã chốt.
- **RA:** ghi `b6/layout.json` (chỗ đứng và máy khoá cùng lúc), `b6/cat_shot.json`, `b6/ShotList.luau`, `b6/VoDaoCu.luau`, `b6/MayDien.luau`, `b6/dope_sheet.json` (6B), `b6/am_thanh.json` (bảng cue đã đổi sang shot thật) và ảnh duyệt `b6/anh_khung/`.
- **Giao kèm:** video nháp `b6/nhap.mp4` (animatic có tiếng) và `b6/con_tam.json` (`[{"vat":"PT_..."}]`: vật còn khối xám, `[]` nếu hết). K10 chỉ tha luật khối xám của đúng các vật này; K11 thay xong ghi `"xong": true`, còn dòng chưa xong thì cổng K11 đỏ.
- **ĐẠT:** đạt khi mọi dòng "Bảng tự chấm Bước 6" ĐẠT và ảnh ID mọi shot qua ngưỡng theo cỡ cảnh (H3); 0 shot thiếu cỡ cảnh.
- **Người đọc lạnh (cổng máy, trước khi gửi duyệt):** ảnh mẫu cận từng món có chữ để ở `b1/anh_dao_cu/<mã>_<số trạng thái>.png`; một agent Haiku CHỈ xem ảnh trong `b1/doc_lanh/mau/de/` (không kịch bản, không thẻ, không `khoa.json`), trả lời ai / làm gì / còn bao nhiêu vào `b1/doc_lanh/mau/tra_loi.json`. Trả lời sai thì sửa chữ trên món, không sửa đáp án. Không thêm lần duyệt.
- **DỪNG:** gửi tôi (1) bảng cảnh / giây / lời / cỡ cảnh / trong khung có gì, rồi (2) video khối xám, (3) thẻ đạo cụ kèm ảnh mẫu (1F, thẻ "Đạo cụ" của Hồ sơ tập; cấu hình tập ghi `the_dao_cu`); chờ tôi duyệt diễn và góc máy, nói OK thì máy và chỗ đứng là cố định. Một shot dò góc 2 lượt liền không khá lên thì ghi vượt trục hoặc đổi chỗ đứng; tổng số lượt mỗi shot và lúc hết lượt: **H5**. Duyệt xong, đổi `shot` tạm của VFX, SFX sang mã shot thật ngay trong K9 (Pha C), không quay về K2.
- **BÀN GIAO:** K10 (kiểm máy) nhận layout, cat_shot, ShotList, VoDaoCu; K11 (3T) nhận layout đã khoá để sinh hành lang máy; K12 (Bước 7) nhận ShotList và dope sheet.
- **Tool khâu này (K9):**
  - **Người đọc lạnh** · `python -I -X utf8 tools/the_dao_cu/doc_lanh.py xuat --phim <thư mục chạy> --luc mau` (chấm: đổi `xuat` thành `cham`) · có ảnh mẫu cận, trước khi gửi duyệt · ra ảnh tên số cho agent đọc, rồi LỖI món không hiểu; `tools/the_dao_cu/cong_mau.py` chặn K9
  - **Kiểm trạm chụp (bản thử, chờ chốt)** · `python -I -X utf8 tools/to_tinh/kiem_tram.py --phim <thư mục chạy> --key <cửa sổ>` · đầu phiên có Studio, key hẹp để khớp đúng 1 cửa sổ · ra tram_chup.json
  - **Chụp theo lịch không HTTP (bản thử, chờ chốt)** · `python -I -X utf8 tools/to_tinh/chup_lich.py <ra> --lich <lich.json> --key <cửa sổ> [--xoay 90]` · loạt chụp khi HTTP bị chặn · ra ảnh + lich_ket_qua.json
  - **Kiểm ảnh hỏng** · `python -I tools/to_tinh/so_anh.py hong <thư mục ảnh>` · ngay sau mỗi loạt chụp · ra danh sách ảnh trùng, một màu, sai 9:16
  - **Lưới có nhãn (bản thử)** · `python -I tools/to_tinh/luoi_nhan.py <ảnh...> --nhan <nhan.json> --ra <luoi.jpg>` · lưới duyệt · ra lưới ~800 px + json
  - **Máy kho chung** · `python -I -X utf8 tools/kho_kit/may_kho.py --cong 8786` · thay `chuyen_tep.py` chép theo tập; cần HTTP bật · phục vụ `kho_kit/du_lieu`
  - **Cổng đọc mặt** · `python -I -X utf8 tools/kiem_may/doc_mat.py <A.png> <B.png> <that.png> --co can|trung|toan` · K9, mỗi shot có mặt chính; ảnh B ẩn tay, tóc mái, đạo cụ; ngưỡng tối chưa hiệu chỉnh · ra lỗi che / nhỏ / tối / nhạt nét
  - **Sinh storyboard, dope sheet, ShotList 6A** · `python tools/gen_6ab_v32.py` (MẪU: lời và diễn của tập cũ viết sẵn; chép sang thư mục chạy rồi thay nội dung, không chạy thẳng) · 6A, 6B · ra storyboard, dope_sheet.json, shotlist_6A_v32.lua, kiem_6A_v32.lua
  - **Nạp bộ hàm kiểm 6A, 6B** · `python tools/nap_6ab.py` · trước khi kiểm 6A, 6B · ra bộ cài hàm kiểm
  - **Danh sách mốc ảnh ID** · `python tools/id_mau_shot.py` · trước khi chụp ảnh ID cả loạt (mặc định 2 mốc mỗi shot) · ra danh sách mốc cho `_G.IDL_CHAY`
  - **Ảnh ID cả loạt** · `tools/id_loat.lua` (Client) cùng `python tools/id_loat.py <thư mục> --sec N --crop 11,215,2054,1336 --tags tags.json` · 6L, sau mỗi lần dời máy hay người · ra ảnh ID từng mốc và bảng mặt, thẻ lộ
  - **Đo máy từng shot (Client)** · `tools/do_may_shot.lua` · 6L đến 7 · ra cỡ đầu, góc mặt, vật chiếm khung
  - **Khớp khung dọc** · `tools/khop_khung.lua` (Client, cần `CongCuID.Nap`) · 6L, khi camera xoay như Show · ra máy đã khớp mặt, thẻ vào đúng vị trí
  - **Bóc cue âm thanh** · `python tools/boc_am_thanh.py [--in] [--ghi-de]` · 6B · ra bảng cue am_thanh đề xuất
  - **Chụp khung dọc dự phòng** · `python tools/chup_doc.py <ra.jpg> [--crop 11,215,2054,1336] [--cao 900]` · khi bộ chụp theo CN không chạy, hoặc đo độ sáng · ra ảnh dọc và độ sáng trung bình
  - **Plugin Sửa shot và Ghi chú shot** · `python -I tools/plugin_ghi_chu/cai.py [--dung|--go]` · khi cần chỉnh tay camera trong Studio (cài một lần, mở lại place) · ra plugin trong Studio (thử, chưa chạy đủ một tập)
  - **Chụp, lưới A/B từng shot** · `tools/to_tinh/noi_chung.luau`, `tools/to_tinh/chup_nhanh.py`, `tools/to_tinh/so_anh.py` · mỗi lần sửa shot · ra lưới A/B ~800 px

> **Vào bước:** chỉ khi cổng cứng 5F báo 0 LOI (`python -I -X utf8 tools/kiem_kich_ban/kiem_b5.py --phim <thư mục chạy>`). Còn LOI thì quay lại 5F, không dựng layout trên động tác chưa ai thấy.

> Theo **THỨ TỰ DỰNG**: bước này làm **trên map thô** (Bước 3 đã xong, kèm khối xám phần cứng của Bước 2), SAU Bước 3, 4, 5 và TRƯỚC Bước 3T. Kết thúc bằng điểm DỪNG **video khối xám**; sau khi tôi duyệt, máy và chỗ đứng cố định, xuất `layout.json` cho tool hành lang máy.

Bước này ra 3 thứ, theo thứ tự: **6L layout** (chỗ đứng và máy khoá cùng lúc, trên map thô), **6A storyboard** (danh sách cảnh quay, đọc từ layout) và **6B bảng diễn xuất theo shot** (dope sheet). Nguồn là 1D và 1E: hình, hành động, mặt lấy từ đó, không tự bịa.

**Đầu vào thời gian:** `b1/sub.json` (Bước 1S). Mốc chữ đỏ, độ dài cụm và loại nhịp lấy từ file này, không ước tính lại.

### 6L. Layout: khoá chỗ đứng và máy cùng lúc (làm TRƯỚC 6A, học từ previs/layout của hoạt hình lớn)
Lý do (test 22/11): chỗ đứng chốt ở 5F, máy đặt ở 6A, nên lỗi che mặt chỉ lộ ra lúc chụp. Bước 6 mất ~95 phút cho vòng "dò máy → thấy che → dời người → dò lại". Layout bỏ vòng đó.
- **[MỚI 29/11] Duyệt bố cục bằng KHUNG VẼ trước khi mở Studio chụp.** Chạy `python -I -X utf8 tools/ban_ve/ve_luoi.py <ban_ve.json> <cảnh> <ra>`: lưới khung 9:16 của mọi shot, người R6 đúng cỡ và đúng tư thế thật (không người hộp), kèm trục đo nhỏ và kết quả máy kiểm; tập đã có gói `.sync.3js` thì khai `sync` trong `ban_ve.json`. Người dùng duyệt chỗ đứng, góc, cỡ cảnh trên lưới này; shot chưa ưng thì thêm `--uv <shot>` ra 3 ứng viên A/B/C. Khung vẽ KHÔNG thay ảnh R6 thật: ánh sáng, chất liệu, tóc áo, chữ vẫn duyệt bằng ảnh chụp Studio một lượt, chỉ chụp khi người dùng nói "ok chụp". Shot máy kiểm báo đỏ thì sửa hết trước khi gửi duyệt.
- **Một file nguồn `layout.json`**, danh sách `[…]` hoặc `{"shots":[…]}`, mỗi shot một mục đúng khuôn dưới (lấy từ tập 28/11, máy đọc được). `shot`, `cau` là số; máy dùng `p`, `t` (điểm ngắm), không ghi `nhin`, `@mat`; `mark` ghi mã vai của `b1/the.json`. Specs thử vai, ShotList, dope sheet và bảng kiểm đều sinh từ file này (script, không chép tay):
  ```
  { "shot": 3, "cau": 1, "t0_ms": 2880, "t1_ms": 4280, "noi": "SAN", "co": "dac_ta", "lens": "dac_ta", "fov": 20,
    "may": {"p": [10.91, 3.2, 5.93], "t": [6.42, 4.4, 10.91], "do_cao": "y=3.2"},
    "mark": {"TOI": {"p": [12.99, 3.22, 0.33], "huong": [-0.555, 0, 0.832]}},
    "cheat": {"TOI": [0.5, 0, 0]}, "an": [],
    "phai_thay": ["mat:TOI"], "trong_khung": ["TOI"] }
  ```
- **Lens kit cố định, không chỉnh tay từng shot:**
  - FOV: cận 30 · trung 45 · rộng 65 (đặc tả thẻ, vật: 20);
  - độ cao: mắt bé · mắt người lớn · thấp (ngang ngực bé, để đọc thẻ).
  - Chỉ ra ngoài kit khi ghi lý do trong `layout.json`.
- **Mẫu shot (coverage) có sẵn:** master/toàn · OTS (qua vai) · single cận hoặc trung · phản ứng · insert (cận vật, thẻ, sổ, đồng hồ). Mỗi câu chọn từ các mẫu này. Số và chữ phải đọc được thì **luôn có một insert riêng**, không bắt đọc trong shot trung.
- **Luật dàn dựng cứng** (kiểm bằng script khi đặt mark):
  - **Ống trống:** không người hay vật nào trong ống bán kính 1,5 stud quanh đoạn máy → mặt chủ thể (trừ người tiền cảnh OTS có chủ ý, phải cách đường nhìn ≥ 0,7 stud và chỉ chiếm mép khung).
  - **Tam giác lệch tầng:** 2–3 người trong khung xếp lệch sâu và lệch ngang, không bao giờ thẳng hàng trước–sau với máy.
  - **Tối đa 2 mặt rõ trong shot trung và cận.** Người thứ 3 trở đi là nền: mờ, xa, hoặc quay 3/4. Shot toàn đám đông được có ≥ 3 mặt.
  - **Trục 180°** ghi cho từng cảnh trước khi đặt máy; mọi máy của cảnh ở cùng một phía.
  - Mặt hai người trong shot qua vai cách nhau ≥ 2 stud.
  - **LUẬT XẾP NGƯỜI + MÁY (duyệt 23/11, từ 123 shot có người của 2 video mẫu; chi tiết ở `logs/phan_tich_mau/xep_nguoi_mau.md`):**
    1. **Mặc định 1 người mỗi shot.** Mẫu có 62% shot chỉ 1 người. Thoại 2 người thì cắt single, OTS hoặc phản ứng. Chỉ đặt 2 người trở lên khi vị trí của họ là thông tin.
    2. **Xếp để cắt single nối tiếp:**
       - **Đối diện** (đối thoại, đối đầu): single A rồi single B, cùng một bên trục 180°, A nhìn sang phải khung thì B nhìn sang trái. Máy chéo khoảng 30° so với đường nối hai người để thấy mặt 3/4.
         - **Quay cảm xúc khi hai người đang nói chuyện (người dùng chốt 25/11/2026):** đặt máy ở **phía người đối diện** (qua vai, hoặc cạnh mặt người đó nhìn sang) để thấy rõ mặt người cần cảm xúc. Không quay từ góc thứ ba: ở đó người này quay mặt vào người kia nên mất mặt.
         - Vẫn giữ cùng một bên trục 180°. Người đối diện chỉ chiếm mép khung (≤ 1/3) hoặc nằm ngoài khung.
         - Máy không dời được thì cho nhân vật quay thân và đầu ra phía máy tới khi thấy mặt 3/4 (gian lận hướng nhìn), mắt vẫn về phía người kia.
         - Kiểm: góc giữa hướng mặt và hướng tới máy ≤ 45° ở đầu, giữa, cuối shot; thấy đủ hai mắt và miệng (ca lỗi: S36 chỉ thấy gáy bé).
       - **Nối đuôi** (xếp hàng, đi theo, đuổi): single người trước rồi người sau. Hoặc máy tele dọc hàng: lệch ngang ≥ 2 đầu, người sau chênh cao.
       - **Chéo chữ V** (cùng nhìn một thứ, phe phái): mỗi single tự có mặt 3/4. Shot toàn đặt đạo cụ hoặc máy ở đỉnh chữ V.
    3. **Hai người đứng xa nhau** (cỡ trung không vừa cả hai): quay **một shot lia nối A → B**, không cắt.
       - Giữ A khoảng 0,5–1 s, lia 0,4–0,8 s có ease, dừng trên B.
       - Mốc là **chữ đỏ của sub** (`logs/phan_tich_mau/luat_sub_chu_do.md`):
         - danh từ: máy tới B trước, chữ hiện sau 0,5–1,5 s;
         - động từ: chữ đi trước động tác 0–300 ms.
       - Từ khoá mạnh thì **cắt cứng sang cỡ gần hơn** đúng chữ đỏ (không lia whip, xem 6A).
       - Đường lia giữ ống trống 1,5 stud suốt quãng lia. Ảnh ID kiểm 3 mốc: đầu, giữa, cuối.
    4. **2 người trong khung: xếp ngang** là an toàn nhất (mẫu chỉ 1/14 shot bị che).
       - Tâm 2 mặt cách nhau trên khung ≥ 2 bề rộng đầu. Tối thiểu 1,2 đầu, và chỉ khi người sau thấp hơn hoặc ngồi.
       - Hai đầu chênh cao.
       - Ưu tiên cỡ toàn hoặc trung, máy ngang tầm mắt.
    5. **Chéo sâu là kiểu rủi ro nhất** (mẫu 3/7 shot bị che). Chỉ dùng khi lệch ngang ≥ 2,5 đầu và người sau chênh cao (ngồi hoặc đứng trên bậc). Người sau KHÔNG được nằm trên trục máy–mặt (lỗi S9). Không đạt thì đổi sang xếp ngang hoặc single.
    6. **OTS:** người trước bị cắt ở mép khung, chiếm ≤ 1/3 bề ngang. Mặt người kia nằm ở 1/3 còn lại.
    7. **3 người:**
       - Xếp một hàng hoặc tam giác thấp, 3 đầu ở 3 độ cao khác nhau, lệch ngang 1,1–1,8 đầu, chủ thể ở giữa.
       - Máy hơi thấp, nhìn chính diện.
       - Người ngã hoặc ngồi đặt ở tầng trước, thấp.
       - Mẫu chỉ có 6 shot, nên đây là luật tham khảo.
    8. **Đám đông có lớp** (mẫu 0/15 shot bị che):
       - Chủ thể to ở tiền cảnh, ở giữa hoặc lệch 1/3. Đám đông nhỏ hơn phía sau, rải sang hai bên.
       - **Không ai đứng ngay sau đầu chủ thể.**
       - Người phụ thì mờ/nhỏ hoặc cắt mép.
       - Máy trên cao dùng khi cần thấy cả nhóm.
    9. **Vật lớn:** không đặt người phía sau biển, băng rôn hay cửa cao hơn đầu ở hướng máy.
    - **Kiểm ở 5F** (trước khi đặt máy): chiếu tâm mặt bằng `WorldToViewportPoint` và đo khoảng cách ngang theo bề rộng đầu trên khung. Dưới 1,2 đầu, hoặc người sau nằm trên trục máy–mặt, thì báo lỗi ngay, khỏi chờ ảnh ID.
- **Cheat theo từng shot (được phép, như phim thật):** mỗi shot được dời người hay đạo cụ riêng cho đẹp khung, tối đa 1,0 stud, không đổi bên trái/phải so với trục, không dời vật mà shot liền trước vừa thấy rõ. Ghi vào trường `cheat`.
- **Wild walls:** vật nằm sát máy (kệ, đèn treo, mép tường) được ẩn riêng trong shot đó bằng `LocalTransparencyModifier = 1` ở client. Ghi vào trường `an`.
- **Làm layout trên khối xám:** diễn viên thật nhưng chưa cần mặt và đạo cụ hoàn chỉnh. Mỗi shot đóng băng ở 7 thời điểm (0–100%) để dựng tư thế (số mốc đo ảnh ID theo **H7**) với đúng động tác ở 5F.
- **Kiểm ảnh ID (kiểm chính, thay KT2):** mỗi shot chụp 2 ảnh cùng góc, ánh sáng phẳng:
  - (A) đủ người: mặt chủ thể xanh lá Neon, thẻ hay vật phải thấy màu vàng, người khác đỏ, thế giới đen;
  - (B) giống A nhưng ẩn người khác.
  - `tools/dem_id.py` đếm điểm ảnh: **mặt lộ = xanh(A)/xanh(B) ≥ 80%** (sàn; ngưỡng ĐẠT theo cỡ cảnh **H3**), **thẻ lộ ≥ 90%**, thẻ không chạm mép khung (khi thẻ/vật là trọng tâm shot; vật phụ ≥ 70%, được chạm mép), mặt chiếm ≥ 1,0% khung ở shot trung (nhắm 2–3%) và ≥ 4% ở shot cận (ngưỡng 23/11, đo từ 2 video mẫu).
  - Ảnh ID đo đúng tư thế đang diễn, nên không báo nhầm như tia trên tư thế gốc. KT2 (tia) chỉ còn là lọc nhanh trước khi chụp.
  - Công cụ: `tools/id_pass.lua` (tô màu, chụp, trả lại màu gốc) + `tools/dem_id.py`.
    - Cách chạy (Play, client): `_G.IDP_BAN(cau,T)` → `_G.IDP_CAM(p,t,fov)` → `_G.IDP_APPLY("A"|"B",tenMat,tenThe)` → `python -I tools/chup_studio.py X_A.png --crop ...` → làm tương tự cho B → `_G.IDP_RESTORE()`. Cuối cùng chạy `python -I tools/dem_id.py X_A.png X_B.png --tag X`.
  - **Bài học thử ảnh ID (22/11, 4 shot):** đo đúng 4/4 lỗi đã biết (S3 thẻ 58%; S9 mặt 34%; S16 mặt 100% nên lỗi là tư thế, không phải che; S21 thẻ 100%).
    - **Phải đo nhiều thời điểm:** S9 ở 0,8 s cho 100%, ở 1,4 s cho 34%. Đo một mốc là bỏ sót.
    - **Số mốc (quy định 22/11):** mặc định **2 mốc mỗi shot: đầu (0 %) và cuối (100 % lùi 0,05 s)**. Chỉ thêm mốc khi shot có động tác lớn giữa chừng (quay người, cúi, lật thẻ) hoặc máy chạy dài: **tối đa 3–4 mốc** (thêm 50 %, hoặc 33 % + 67 %). Không chụp 7 mốc.
    - Dải `PhuKien.Mat` là mặt phẳng lớn, mặc định vô hình. Nếu dùng dải này thì % đo theo vùng dải, không theo khuôn mặt. Tốt hơn là đặt **một quả cầu đánh dấu 0,6 stud ở tâm mặt** làm vùng xanh.
    - Neon bị bloom ở rìa, nên lấy ngưỡng màu chặt (xanh: G > 170, R và B < 110). Nếu A > B thì số của dòng đó vô nghĩa: chụp lại hoặc bỏ dòng đó.
    - Mặt 100% mà vẫn bị chê thì lỗi là tư thế hoặc biểu cảm: sửa động tác, mốc giây hoặc khoá mặt, không dời máy.
- **Đo ngưỡng ngay trên khối xám (chốt 23/11, sau khi ngưỡng chạy tốt ở đợt sửa nợ):** trước animatic, chạy 1 lượt `IDL_CHAY` cho **mọi shot** (2 mốc/shot) kèm `id_loat.py` chạy nền, rồi áp **NGƯỠNG CHỌN BẬC** cho từng shot. Dùng bảng **NGƯỠNG THEO CỠ CẢNH** (mục Shot khó bên dưới), nên mỗi shot phải ghi cỡ (đặc tả/cận/trung/toàn/rộng) trong shotlist.
  - Ở khối xám, "vật che" là khối xám đạo cụ/bối cảnh. Ngay lúc này mà vật che ≥ 20% thì dời khối hoặc đổi cỡ, vì làm vậy rẻ hơn nhiều so với lúc đã có asset thật.
  - Shot rơi vào Bậc 3 thì đo loạt ±20° ngay; Bậc 4 thì đổi sang cut around trong shotlist trước khi quay animatic.
  - Ghi bảng ngưỡng (shot, % người che, % vật che, bậc, việc đã làm) kèm lưới animatic để duyệt cùng lúc. Bước 3 thay asset thật xong thì đo lại 1 lượt, chỉ những shot có mặt < 90%.
- **Animatic khối xám (điểm DỪNG):** quay nhanh theo layout (mặt theo dope sheet như mục **Khối xám nhân vật** dưới, đạo cụ tối thiểu) **có tiếng**: giọng thật + phụ đề từ `b1/sub.json`, SFX tạm nếu có. Animatic không tiếng thì chưa đạt, ghép **lưới khung giữa của mọi shot** (~800px) kèm bảng ảnh ID. Tôi duyệt bố cục và nhịp ở đây, rồi mới làm mặt, đạo cụ, ánh sáng chi tiết. Animatic lộ lỗi truyện (lời không có hình, nhịp sai, thiếu câu): K9 là trạm thì nêu lỗi trong tin duyệt, **người dùng** trả về K2 (H14); không phải trạm thì sửa bằng hình ngay ở K9 (thêm shot, cắt qua chi tiết, không đổi lời) và ghi nợ `loi_truyen`. Máy không tự quay về K2.
  - **Khối xám nhân vật (bắt buộc, chốt 23/11):**
    - **Chiều cao:** cả khối cao bằng body thật của nhân vật đó (đo từ chân tới đỉnh đầu của diễn viên thật). Trẻ em, người lớn, người già đều đúng chiều cao riêng, để cỡ cảnh và che khuất trong animatic khớp với bản quay thật.
    - **Đầu:** dùng ĐẦU ROBLOX THẬT của nhân vật, KÈM PHỤ KIỆN ĐẦU (tóc, mũ, kính, khăn đầu), đúng vị trí và cỡ như thật. Lý do: phụ kiện làm đầu cao và to ra, có khi chính nó che mặt người sau, nên ảnh ID và lỗi che ở animatic phải khớp bản quay thật. Bỏ phụ kiện vai, lưng, eo.
    - **Mặt có biểu cảm theo dope sheet:** mỗi shot 1–2 mặt chính đúng thời điểm (vui, buồn, ngạc nhiên…). Chưa nhép miệng, chưa đổi mặt theo từng chữ. Tôi duyệt bố cục + biểu cảm trong cùng 1 lần ở animatic.
    - **Animation tay chân duyệt SAU** (6A/6B, Bước 7). Ghép thân vào có thể làm lệch thời điểm mặt vài khung, nên chỉ chỉnh thời điểm, không đổi mặt đã duyệt.
    - **Thân:** một khối đơn thuần màu xám, không quần áo, không tay chân chi tiết. Trên thân ghi TÊN nhân vật để phân biệt, ví dụ `BÉ MAI`, `ÔNG`, `BÀ TƯ`, `DV05`: dùng SurfaceGui/TextLabel mặt trước và mặt sau, chữ đậm tương phản, đọc được ở cỡ trung.
    - **Hướng và vị trí:** khối đứng đúng mark và hướng nhìn trong `layout.json`; mặt quay đúng hướng diễn. Nhờ vậy ảnh ID và hướng nhìn kiểm được ngay trên animatic.
    - Thẻ ngực (HH:MM) và đạo cụ mấu chốt vẫn đặt đúng chỗ, vì đó là thứ cần thấy trong khung.
- **Timebox:** mỗi shot 2 lượt sửa layout không giảm lỗi (H5) thì dừng sớm; shot đó là **shot khó**, xử lý theo thang dưới đây, không mài tiếp.
- **Shot khó: thang xử lý (chốt 23/11, sau thử S9). Sửa ngay trong Studio, KHÔNG đo hay sửa qua Codex.**
  - Thử 23/11 trên S9: "Codex + cầu mốc + dời người" cho số ảnh ID đẹp, nhưng ảnh thật vẫn GẦN (vật che mặt), tốn nhiều bước và dễ sai máy. Đổi đạo cụ, bối cảnh và góc máy thì nhanh và hiệu quả hơn.
  - **NGƯỠNG CHỌN BẬC (duyệt 23/11): đo 1 lượt ở góc cũ rồi nhảy thẳng tới bậc hợp, không thử lần lượt.** Đo 2 số cho mỗi mặt chính: % bị NGƯỜI che (ảnh ID) và % bị VẬT che (ảnh ẩn đạo cụ/bối cảnh so với ảnh thường).
    | Đo được | Làm |
    |---|---|
    | Mỗi mặt chính đạt ngưỡng theo cỡ (**H3**; trung ≥ 90%) | ĐẠT, không sửa |
    | Vật che ≥ 20%, người che < 20% | Bậc 2: sửa đạo cụ/bối cảnh |
    | Người che 10–30% | Bậc 1: cheat người ≤ 1 stud |
    | Người che > 30% | Bậc 3: đo loạt ±20° (`id_loat`); góc nào mọi mặt ≥ 80% thì lấy |
    | Không góc nào ≥ 80% | Bậc 4: cut around ngay |
    - Ví dụ S9: bé bị người che 54%, loạt góc đều < 80% → tách single luôn; bỏ được các lượt hạ quầy và xoay máy.
  - **NGƯỠNG THEO CỠ CẢNH (duyệt 23/11, thay bảng chung ở trên khi shot có ghi cỡ).** Số lấy từ 37 `xem.json` của Rô (804 khung có nhãn bố cục). Lưu ý: sổ tay không đo thẳng "% mặt bị che", nên ngưỡng che được suy ra từ tiền cảnh, chiều cao nhân vật và số người.
    | Cỡ | ĐẠT khi | Vật che → Bậc 2 | Người che → Bậc 1 (cheat) | → Bậc 3 (loạt ±20°) | → Bậc 4 (cut around) |
    |---|---|---|---|---|---|
    | Đặc tả | vật chính (thẻ, số) lộ ≥ 95%, không chạm mép; tiền cảnh ≤ 50% khung | vật che vật chính ≥ 5% | (không áp) | (không áp) | dời vật/máy 2 lần không được |
    | Cận | mặt lộ ≥ 95%, mặt ≥ 4% khung, đầu 18–30% chiều cao khung; tiền cảnh ≤ 50% khung | vật che mặt ≥ 5% | người che 5–15% | người che > 15% | không góc nào ≥ 90% |
    | Trung | mỗi mặt chính lộ ≥ 90%, mặt ≥ 1,0% khung (nhắm 2–3%), đầu 10–18%; ≤ 2 mặt rõ; tiền cảnh ≤ 40% | vật che ≥ 15% | người che 10–30% | > 30% | không góc nào ≥ 80% |
    | Toàn | thân nhân vật chính lộ ≥ 80%, mặt chính ≥ 70%, cao ≥ 25% khung, đầu ≤ 11%; người phụ không tính, được ≥ 3 mặt rõ (đám đông) | vật che thân chính ≥ 25% | người che thân 20–40% | > 40% | không góc nào ≥ 70% |
    | Rộng | thân nhân vật chính lộ ≥ 70%, cao ≥ 15% khung; không đo mặt | vật che thân ≥ 30% | (không áp) | thân lộ < 70% | đổi sang toàn |
    - **Vì sao khác nhau (số Rô):**
      - Tiền cảnh có ở ~2/3 khung mọi cỡ (đặc tả 74%, cận 66%, trung 68%, toàn 68%, rộng 49%), nên có vật trong khung là bình thường; chỉ lỗi khi vật đè lên mặt hoặc vật chính.
      - Cận gần như luôn 1 người (≥ 2 người chỉ 9%), tiền cảnh tới 50% khung vẫn được.
      - Trung có 2 người ở 35% số shot.
      - Toàn trung bình 3 người, chỉ 7% shot ghi được cảm xúc mặt: đọc dáng và hành động, không cần đọc mặt.
      - Nhân vật cao (mức giữa): cận 60%, trung 50%, toàn 40%, rộng 30% khung.
    - **Cách đo:**
      - Toàn và rộng: ảnh ID tô xanh **cả thân** nhân vật chính (không chỉ cầu mặt), đo % thân lộ = xanh(A)/xanh(B).
      - Đặc tả: tô vàng vật chính.
      - Trần tiền cảnh = % khung bị vật gần máy chiếm (ảnh thường so với ảnh ẩn tiền cảnh).
    - Ví dụ S22 (đặc tả thẻ, góc thẻ bị che): theo bảng này là Bậc 2, dời tay hoặc tay vịn, không xoay máy.
  - **Bổ sung từ 2 video mẫu cùng kênh (duyệt 23/11; 181 shot; số đo ở `logs/phan_tich_mau/nguong_kiem_mau.md`):**
    - **Cỡ mặt:** mẫu cho mặt chính diện ở shot trung chiếm 1,0–7% khung, trung vị 2,5%; shot cận 4–7%. Vì vậy ngưỡng đã nâng (trung ≥ 1,0%, cận ≥ 4%). Đặc tả mới có 4 shot mẫu, chưa rút ngưỡng.
    - **Gáy hoặc nghiêng có chủ ý** (`gocMat` > 60°): mẫu dùng ở 22% số shot có người. Không coi là lỗi khi ShotList ghi cờ `gay_co_y`. Tối đa khoảng 25% số shot. Không dùng cho câu thoại chính hoặc shot phản ứng. Shot không có cờ mà `gocMat` > 60° thì vẫn là lỗi.
    - **Mặt chính diện hầu như không bị che** (mẫu: 78/83 shot che ≤ 20%). Mặt bị che chủ yếu ở shot gáy, nên ngưỡng mặt lộ chỉ áp cho shot chính diện hoặc 3/4.
    - **Đạo cụ:** ngưỡng ≥ 90% và không chạm mép chỉ áp khi đạo cụ là trọng tâm shot (insert, beat đạo cụ quyết định, thẻ luật). Vật phụ trong shot trung được ≥ 70% và được chạm mép (mẫu: trung vị 80%, 1/3 chạm mép).
    - **Tiền cảnh che chủ thể:** chỉ 7% shot mẫu, đều có chủ ý (gáy người, lan can, màn hình). Ghi cờ `tien_canh_co_y` trong ShotList mới được miễn ống trống 1,5 stud.
  1. **Vòng 1–2 (thường):** luật dàn dựng + cheat dời người ≤ 1,0 stud + ảnh ID. Chỉ dời máy khi dời người không được.
  2. **Sửa bối cảnh và đạo cụ (set dressing, kiểu phim trường):** hạ, dời hoặc bỏ vật chắn trong khung, như quầy, bàn ghế, túi gạo, kệ, bảng; tường chắn thì dùng wild wall (`LocalTransparencyModifier`).
     - Chỉ sửa cho shot đó. Lưu giá trị cũ vào thuộc tính `Goc_*` để trả lại được. Kéo theo cả các thuộc tính vị trí (ví dụ `ViTriDau/ViTriCuoi`).
     - Sau đó kiểm các shot khác cùng bối cảnh không bị đổi.
     - Ví dụ S9: hạ quầy BC2 1 stud (cao 3,4 → 2,4; mặt quầy 4,3 → 3,3), gồm cả MatQuay, Can, CanDia, máy đếm giờ, bảng giá, `TuiGao_BC2`. Dời túi gạo khỏi má ông.
  3. **Đổi góc máy:**
     - Xoay đường ngắm ±10–30° quanh điểm giữa hai mặt, giữ khoảng cách. Đổi FOV (insert 18–25), đổi độ cao ±0,6.
     - Chụp 3–4 ứng viên trong một lượt CN thành ảnh lưới, đo ảnh ID từng góc.
     - Ví dụ S9: xoay +10/+20/+30° vẫn bị bà chủ chắn (mặt ông 46/0/0%). Hướng ngược lại bị tường LoGiac chắn.
  4. **Cut around (đổi mẫu shot):** tách thành single + phản ứng, hoặc insert cho thẻ/vật.
     - Ví dụ S9 (đạt): single ông −40°, FOV 40, p=V(-50.14,4.92,4023.32) t=V(-47.82,4.42,4020.56), ảnh ID 100%; single bé chính diện, ảnh ID 100%, không vật che.
     - Tách shot thì đổi số shot và mốc giờ trong ShotList, nên phải hỏi tôi duyệt.
  5. **Kiểm:** ảnh ID + xem ảnh thật crop mặt. Chụp nhiều lần `IDP_BAN` liên tiếp thì chờ ≥ 2,5 s giữa các lần: lệnh đạo cụ (Truot, Chop) của lần trước vẫn chạy và làm sai vị trí vật (bài học S9: tưởng túi gạo che má ông). Lý do: ảnh ID chỉ đo người che người; vật như hộp hay quầy che mặt thì % vẫn ra 100.
     - Xuất ảnh A/B theo bước 7 của quy trình sửa nhanh bên dưới. Đạt thì xong; không đạt ở bậc nào thì lên bậc kế, không mài tiếp.
  - Codex chỉ dùng để VẼ Ý ĐỒ khi cần đổi mẫu shot (phác single/insert cho tôi duyệt). Không đọc toạ độ hay đo trên ảnh Codex.
  - **QUY TRÌNH SỬA SHOT NHANH (bài học 23/11, S18/S21: v6 hỏng → v7 GẦN chỉ trong 2 lượt):**
    0. **[MỚI 29/11] Sửa camera bằng plugin Bàn dựng shot** (khi người dùng bảo sửa camera một shot và `_G.BanDungShot.may` có mặt): theo quy trình 6 bước ở mục 5 của `tools/plugin_ghi_chu/MAU_MAY.md`. Lệnh sửa chỉ ra nháp. `ghi(id)` chỉ gọi khi người dùng đồng ý đúng shot đó; không gọi `ghiVaoPhim`, `SUA.ghiTatCa`; `nhap = true` thì báo, không đè; `logs/khoa_studio.txt` không TRỐNG thì dừng. **Chưa thử trên phim thật** (29/11): lệnh lỗi thì dùng các bước dưới.
    1. **Chọn điểm xuất phát:** góc máy cũ ĐÃ SẠCH (bản tốt nhất từng có, không bị che). Không bắt đầu lại từ số đo trống.
    2. **Chỉ đổi 1–2 biến, giữ đường ngắm:** `_G.KK_TELE{cau,T,p0=góc cũ,ten,loai,fov,h,u,v}` lùi/tiến máy dọc đường ngắm cũ và đổi FOV (insert: 18–25) để vật đúng cỡ h, chỉnh t cho vật rơi đúng (u,v). Vật ở xa máy → tay, gối, thân người khác khó chen vào.
    3. **Còn vướng thì xoay đường ngắm ±20° quanh vật** (giữ khoảng cách), không dời máy tự do.
    4. **Chụp ứng viên trước, quay sau:** mỗi góc ứng viên `_G.IDP_CAM(p,t,fov)` + `curl -s http://127.0.0.1:8795/chup/<tên>` (CN, `chup_nhanh.py --xoay 90`; 2–4 ảnh). Không cần người diễn thì chụp ở Edit bằng `noi_chung.luau`. Gộp một lưới, một agent Haiku lọc cả lô (**H4**), chấm ĐẠT/GẦN/CHƯA, chọn ảnh tốt nhất. Tia (raycast) chỉ để tham khảo: skinned mesh tính theo tư thế gốc, hay báo nhầm.
    5. **Chỉ quay lại phần đuôi:** Server `Bat=true` → chờ ~12 s → `video_capture` tới `ShowXong`; ghép với lượt đầu cũ `python -I tools/ghep_2_luot.py <A cũ> <B mới> <ra.mp4> --cat <mốc shot đầu tiên đã sửa>`. Không quay lại cả phim.
    6. **Chấm 1 lần bằng Sonnet** (**H4**) (lưới trước/sau ~800 px). Kém hơn bản cũ thì trả về góc cũ ngay, không mài tiếp.
    7. **Luôn có ảnh so sánh A/B (bắt buộc, kể cả khi sửa không thành):**
       - A (trái) = bản cũ, B (phải) = bản mới; cùng góc máy, cùng giây; khoảng 800 px; có nhãn "A cũ" / "B mới" kèm tên shot.
       - Lưu `ab_<shot>_<lần>.jpg` cạnh kết quả, gửi người dùng bằng SendUserFile. Không đưa ảnh vào phiên chính.
       - Báo cáo mỗi lần sửa shot gồm: ảnh A/B + số % ảnh ID trước/sau + ĐẠT / GẦN / CHƯA.
    - **Tránh (đã hỏng ở v6):** dời máy tự do theo số khớp khung tới 1,5–2 stud sát người; tin số đo trên tư thế đứng yên mà không chụp ảnh thật; quay cả phim cho mỗi lần thử.
    - **Vì sao nhanh:** xuất phát từ góc đã sạch nên hầu như không còn lỗi che; ảnh tĩnh rẻ hơn video; quay đuôi chỉ ~1 phút; mỗi vòng chỉ tốn 1 agent nhỏ.
  - Ghi trong `layout.json` của shot: `"kho": {"bac": 2|3|4, "sua": "...", "anh_ab": "ab_<shot>_<lần>.jpg"}`.
- Sau layout, 6A chỉ điền phần còn lại (chuyển động máy, cỡ cảnh, mặt, preset sáng) và **không được dời máy hay mark** mà không sửa `layout.json` rồi chạy lại kiểm ảnh ID.
- [LÀM RÕ] **Khối xám nhân vật là mẫu riêng có đầu,** không trùm lên body có sẵn; ráp vào cảnh thì clone mẫu rồi gắn cảm xúc và phụ kiện; mặt trước đặt hẳn ra trước thân (chốt 23/11; lý do: thân che chữ tên)
- [LÀM RÕ] **Số ảnh ID dao động (có lúc ±20%, nhảy 44% rồi 93%) là nhiễu đo:** tắt hiệu ứng ánh sáng, đo lại; hai lần liền nhau lệch ≤ 5 điểm mới tin (chốt 26/11; lý do: nhiễu chụp, không phải vật che)
- [LÀM RÕ] **Ảnh ID đạt chưa đủ để duyệt animatic:** shot còn cờ từ tia hoặc hành lang máy phải xử lý trước (chốt 26/11; lý do: 17 shot còn cờ dù ảnh ID đạt)
- [LÀM RÕ] **Shot tự kiểm ĐẠT thì gửi luôn lưới A/B tổng, không hỏi trước** (chốt 23/11)
- **Kiểm camera thấy mặt nước** trước khi làm animation dưới nước hay VFX nước (27/11).
