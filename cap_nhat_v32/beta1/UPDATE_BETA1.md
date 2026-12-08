## UPDATE BETA 1 (29/11/2026, thử nghiệm): đi đủ từng bước, bỏ lỗi nhẹ, sửa lỗi nặng, quay final một lần

Trạng thái: **BETA**. Mới chạy phim Gà vô sĩ (bản 1, 2), hai bản đều bỏ bước nên **chưa tính là chạy thử đạt**. **Đọc B1.16, B1.15, B1.14 trước: ba mục này đè mọi mục khác của Beta 1, mục sau đè mục trước. Không làm theo trí nhớ.** Mục này chỉ đè lên luật cũ ở những chỗ nói rõ; chỗ khác luật V3.2 giữ nguyên. Gỡ: `python -I -X utf8 tools/v32/beta1.py go`.

### B1.1 Lỗi nhẹ được bỏ qua và ghi sổ

- **Nhẹ** = chỉ thấy khi soi từng khung, không đổi nghĩa câu thoại, không che mắt hay miệng người đang nói. Ví dụ: vệt hở ống quần 1–2 khung, bụi cây tròn, biển hiệu lặp ở nền, viền hình cắt khoảng 2%.
- **Không bao giờ là nhẹ:** **mảng map chồng nhau, nhấp nháy (NẶNG)**, cú mở 0–1,5 giây, cú chốt và khung cuối, mặt người đang nói bị che, vật xuyên người, sai lời/sai vật/sai hướng, lộ sớm vật bất ngờ, chữ đè chữ, sai giọng hay lời đọc, mục đỏ của máy đo.
- **Cộng dồn:** hơn 2 lỗi nhẹ trong một shot, hoặc cùng một lỗi ở từ 3 shot, thì tính là **vừa** và phải sửa.
- **Sổ:** `<tập>/loi_nhe.md`, mỗi dòng: mã, giây, shot, mô tả, ảnh, tầng gây lỗi, bước thấy, trạng thái. Người soát độc lập xếp mức; người làm không được tự hạ mức. Cuối tập đưa cả sổ cho người dùng.
- Lỗi **nặng, vừa** vẫn phải hết mới qua bước. Câu "Cấm ghi nợ" của Cổng kiểm vẫn áp cho mọi mục đỏ của máy đo và mọi lỗi nặng, vừa. **Cổng máy và ngưỡng không đổi.**

### B1.2 Giờ mục tiêu: ĐÃ BỎ

Không còn giờ ước, giờ trần, mốc báo trễ cho bất kỳ bước nào (B1.14 ý 1).

### B1.3 Giữ nguyên nội dung

B1, B2, B5, B6, KM không cắt mục nào. Số lượt soát theo B1.14 ý 2. Người dùng duyệt kịch bản và KM, sau đó khoá.

### B1.4 Cách làm mới

1. **B6:** soát 3 ảnh mỗi shot (đầu, giữa, cuối) và ảnh ở từ khoá với shot khó, trước khi quay nháp.
2. **KM:** theo bảng B1.14 ý 4. Sửa gộp theo nguyên nhân. Mỗi lỗi báo hết phải có ảnh trước/sau.
3. **B7:** chỉ vào khi lỗi nặng và vừa của KM đã hết trên hình; quay thử giây rủi ro rồi mới quay đủ nháp. Lỗi trả về đúng tầng (diễn/máy → KM, bối cảnh → B3, sáng → B4).
4. **B4:** không mở lại diễn và máy.
5. **B8:** đo xuyên vật chạy sớm ở B2 và B5; B8 chỉ đo lại phần đổi và một lượt cả phim.
6. **Chạy ngầm:** chỉ giọng đọc sau B1. Không làm sớm bước nào (B1.14 ý 3).
7. **Vòng kiểm:** B1, B5, B6, KM theo B1.14 ý 2. B0, B3, B4, B7, B8 một vòng máy, đỏ thì sửa gộp và đo lại, còn đỏ thì báo người dùng. Kiểm giấy tờ trước khi chốt cổng.

### B1.5 Đồ nghề còn thiếu (chưa làm)

Máy soát ảnh (tay che mặt, đổi mặt, đứng đơ); khung code B7; bộ sáng B4; kho đồ B3 cỡ chuẩn; máy thay shot lẻ vào video. *(07/12: máy thay shot lẻ nay là `tools/v32/quay/quay_final.py --shot`; máy kiểm B0, B2, B3, B4, B8 là `tools/v32/kiem/kiem_bX.py --phim`.)*

### B1.6 Lỗ hổng cổng đã biết (chưa sửa)

Máy chấm riêng chỉ có ở B1, B5, B6, B7; các bước khác đọc file do người làm bước đó viết. Cổng chỉ băm vài file nên sửa diễn, sáng, map không làm bước xanh thành đỏ. Với Beta 1, đổi các thứ này phải tự đo lại bước liên quan.

### B1.7 Lịch theo giờ: ĐÃ BỎ

Thứ tự duy nhất ở B1.14 ý 3. Không chạy sớm B3, B4, B7.

### B1.8 Tối ưu từng bước

**Làm ra**
1. **B0:** kho có bảng băm; chỉ quét lại thư mục đổi.
2. **B1:** giữ 33 loại lỗi đã gặp làm danh sách tự soát trước khi gọi người soát. **Chốt cỡ và toạ độ mọi vật có người chạm** ngay ở B1.
3. **B2 và B5:** B5 làm dáng, mặt trên nền trống với vật mẫu đúng cỡ đã chốt. B2 xong thì ghép và đo xuyên vật một lượt. Cỡ vật đổi sau đó thì B5 phải đo lại dáng chạm vật ấy.
4. **B6:** đặt máy theo cỡ cảnh và thang ống kính của Bước 6 cho từng shot (cấm một ống kính cho cả phim), khung 9:16, rồi soát ảnh B1.4.
5. **KM:** theo bảng B1.14 ý 4.
6. **B3 và B7:** đồ có tên và cỡ khớp khối xám, dựng và lắp sau KM; B7 chỉ thay dữ liệu. Không viết lại máy chủ hay script chụp.
7. **B4:** bộ sáng mẫu chỉ là điểm xuất phát, vẫn làm đủ mục Bước 4 (cả xoá phông); đo da và biên người.
8. **B9:** chỉ ghép giọng đọc; quay từng khung, bỏ chờ thừa. Cách quay nhanh phải cho khung trùng cách cũ ở 24 khung thử mới được dùng.

**Kiểm và sửa**
1. **Bắt sớm:** lỗi nhìn một ảnh đã thấy phải bắt ở B6. Xuyên vật bắt ở B2, B5. Giữ B8 làm lưới cuối.
2. **Đo đúng phần đổi:** sửa gì thì đo lại thứ đó và các bước phụ thuộc, không chạy lại cả chuỗi. Không chắc thứ gì bị ảnh hưởng thì đo cả bước.
3. **Một lỗi, một chỗ ghi:** sổ lỗi chung của tập, dán nhãn tầng gây lỗi.
4. **Sửa gộp:** soát hết rồi mới sửa; gom theo nguyên nhân (tay, máy, mặt, vật).
5. **Không chụp trùng:** ảnh của đúng bản này, dữ liệu không đổi thì dùng lại. Cấm dùng ảnh bước khác làm bằng chứng.
6. **Người soát khác người làm**; lỗi báo hết phải có ảnh trước/sau.
7. **Khoá sau KM:** diễn và máy chỉ mở lại khi có lỗi nặng hoặc vừa; mở thì chỉ đúng shot đó.

### B1.9 Rủi ro và đánh giá theo 4 tiếng: ĐÃ BỎ

Rủi ro và cách chặn nay nằm ở B1.14 ý 8.

### B1.10 Lỗi nặng mới và tạm bỏ âm thanh (29/11)

- **Mảng map chồng nhau làm nhấp nháy quanh nhà: LỖI NẶNG**, áp đủ mục LUẬT GHI THÊM 29/11, ý 1 của bản chính. Đồ B3 đo chồng trước khi lắp; lắp xong **đo lại cả map**, vì ghép mới sinh chồng; B8 xem đoạn máy chạy quanh nhà.
- **Đánh giá Beta 1** thêm điều kiện: 0 chỗ nhấp nháy ở mọi shot.
- **Tạm bỏ bước âm thanh** như ý 2 của bản chính: chỉ giữ giọng đọc, tới khi người dùng yêu cầu âm thanh VFX. Việc ngầm về tiếng chỉ còn giọng đọc.

### B1.11 Cách gọn (người dùng duyệt 29/11/2026, 22:02; thử ngay từ câu 11–20 phim Rửa xe)

Đè lên B1.4 ý 1–2, B1.7 và B1.8 ở chỗ khác nhau. Mức đạt không đổi: 0 lỗi nặng, 0 lỗi vừa; lỗi còn lại phải khai rõ, không ghi là đạt.

1. **Soát sớm, quay một lần.** Chụp 3 ảnh/shot (đầu, giữa, cuối), người soát khác người làm xem. Sạch hết mới quay; mỗi đoạn chỉ quay đủ **1 lần**. Trước khi quay đủ, chụp thử 3 khung bằng đúng máy quay thật để loại menu, lệch khổ, map chồng.
2. **Sửa đúng shot lỗi.** Số vòng theo B1.14 ý 2. Nợ ghi ở `ton_dong.md` và báo người dùng ngay trong tin. Chỉ quay và soát lại shot đã đổi, kèm khung ở hai mép cắt. Còn nợ nặng hoặc vừa thì bản xuất ghi là **bản ghi nợ**.
3. **Mỗi đoạn một agent làm, một agent soát.** Lỗi nhỏ phiên chính tự sửa, không mở thêm agent. Cổng máy không đổi; không nới ngưỡng.
4. **Viết B1 đoạn sau trong lúc đoạn trước dùng Studio.** Chỉ viết chữ và dữ liệu, không đụng Studio, không đụng file đoạn trước. Đầu vào: trạng thái cuối của đoạn trước (người, đồ, nhịp).

**Đánh giá:** theo B1.14 ý 10. Phải quay đủ lần hai thì ghi nguyên nhân vào `logs/ly_do_tre.md` của tập.

### B1.12 Kế hoạch kĩ, kiểm ảnh một lần, quay một lần (người dùng duyệt 30/11/2026, 09:31)

Đúc từ phim Rửa xe (4 đoạn, bản final 2). **Chưa chạy thử tập nào.** Đè lên B1.1–B1.4, B1.7–B1.9 và B1.11 ở đúng chỗ nêu trong bảng "Đè luật cũ"; chỗ khác giữ nguyên. Muốn bỏ riêng mục này: xoá từ tiêu đề này tới trước dòng hết Update Beta 1.

**Nguyên tắc:** kế hoạch kĩ → dựng một lượt → kiểm ảnh một lượt → sửa tới hết lỗi nặng → quay cả phim một lần. Lỗi nhẹ ghi nợ, không sửa. Lý do: người, tay, máy, đèn kéo nhau; câu 11–20 sau 2 vòng nặng 8 → 0 nhưng nhẹ 4 → 12; câu 21–33 sau một vòng nặng 4 → 5. Bảy góp ý final dò gốc trước rồi sửa một lượt, hết khoảng 25 phút.

**Luật**

| Mã | Luật | Giới hạn, cách đo |
|---|---|---|
| L1 | Mỗi bước có kế hoạch trước khi làm, theo bảng "Kế hoạch từng bước" | Chưa có "đủ khi" thì chưa làm |
| L2 | Phiếu shot 8 ô cho mọi shot ở B1: ai nói và ai nghe, đứng đâu; mặt ai phải thấy; vật phải đọc được; tay làm gì, có che mặt không; máy ở đâu, cỡ cảnh; cắt ở từ nào; bộ đèn; sửa shot này đụng shot nào | 0 ô trống. Người dùng duyệt **một lần** phiếu shot và mặt bằng, trước khi dựng |
| L3 | B5 và B6 tính cùng nhau trên dữ liệu trước khi dựng | Người cách ≥ 3 stud (trừ ôm, dìu); máy ở phía mặt người nói; tay hoặc thân che ≤ 35% khung; vật chốt truyện ≥ 25% khung, được phóng to ≤ 1,5 lần; giữ một phía trục nhìn |
| L4 | Dùng 6–8 khung mẫu: cận người nói, cận phản ứng, hai người, qua vai, toàn, cận vật, dẫn xe, kết. Khung mẫu chỉ là bố cục, **ống kính vẫn theo cỡ cảnh từng shot**. Chia shot dễ/vừa/khó, làm shot khó trước, shot khó ghi sẵn khung dự phòng | Ảnh kiểm: **mọi shot 3 ảnh** (đầu, giữa, cuối), shot khó thêm ảnh ở từ khoá. Shot dưới 0,7 s chỉ để nhấn; mỗi cảnh ≥ 1 shot toàn |
| L5 | Một lượt kiểm ảnh, người soát khác người làm; gom hết lỗi, mỗi lỗi ghi gốc, cách sửa, "sửa A đụng B", rồi sửa **một vòng**; riêng lỗi nặng sửa tới hết | Chỉ chụp lại shot bị đụng và shot kề. Còn nặng sau vòng đó: **đổi sang khung dự phòng**. Đổi rồi vẫn nặng thì dừng, báo người dùng trước khi quay |
| L6 | Cổng tất định trước khi quay: tua ngược từ cuối phim, và chạy lại Play lần hai | So 20 mốc rải cả phim, gồm cửa, đạo cụ, ánh sáng, phản chiếu. Lệch thì chưa quay |
| L7 | Bắt khung trễ ngay trong lượt quay: khung trùng khung trước hoặc chưa đứng yên thì chụp lại liền, cùng phiên Play | **Cấm chụp bù ở phiên Play khác** (khác ánh sáng). Cảnh đứng yên được trùng |
| L8 | Quay cả phim **một lần**. Trước đó xem một nháp quay nhanh (OBS, theo giờ thật) | Sau quay chỉ chụp lại khi: khung hỏng hoặc đen, mất mặt, thiếu vật chính, sai tiếng. Còn lại ghi nợ |
| L9 | Sáng theo bộ mẫu (sáng, trưa, chiều, đêm, trong nhà), thử ở B2–B3 trước khi đặt máy. Lỗi vật liệu về B3, lỗi khung về B6, không chữa bằng đèn | ≤ 20% số shot chỉnh riêng; 1 vòng chỉnh, 1 vòng sửa. Nháy ở chỗ cắt đo trên **video nháp** |
| L10 | Miệng và chữ lấy mốc tiếng thật (năng lượng âm trong mp3) | Lệch ≤ 0,1 s |
| L11 | Dấu ấn nhân vật (băng rôn, mũ, tóc) kiểm ở thử vai | Không che mày, mắt, miệng ở 3 hướng |
| L12 | Chữ chèn lúc ghép video; đồ quen thuộc ưu tiên lấy kho Roblox | Sửa chữ không phải quay lại |

**Kế hoạch từng bước**

Bảng này là phần **thêm**. "Đủ khi" ở đây không thay danh sách mục của bước (B1.14 ý 5).

| Bước | Chốt gì trước khi làm | Cỡ | Đủ khi |
|---|---|---|---|
| B1 | phiếu shot 8 ô | kĩ nhất | không ô trống |
| B2 | mặt bằng, chỗ đứng, đường đi, vật | vừa | người ≥ 3 stud, đường đi không cắt vật |
| B5 | mỗi người: thế đứng, tay, nhìn ai, mã mặt theo giây | kĩ | tính trước không xuyên vật, tay không che mặt |
| B6 | mỗi shot một khung mẫu; shot khó có khung dự phòng | kĩ | mặt và vật chốt nằm trong khung khi tính |
| B3 | vật phải thấy, vật liệu, món lấy từ kho | vừa | không mảng chồng, sàn không bóng |
| B4 | một bộ sáng mẫu, shot dự kiến chỉnh riêng | ngắn | ≤ 20% số shot |
| B7 | thứ tự hiện, ẩn vật theo giây | ngắn | tua ngược ra cùng trạng thái |
| Kiểm ảnh | danh sách cần nhìn mỗi shot | ngắn | có trước khi chụp |
| Sửa | gốc, cách sửa, đụng shot nào, khung dự phòng | kĩ | gom hết rồi mới sửa |
| Quay | nhịp, số khung | ngắn | thử 5 khung đạt |

Kế hoạch viết **một lần ở đầu** cho mọi bước. Người dùng duyệt một lần (phiếu shot và mặt bằng), lướt lưới ảnh một lần trước khi quay.

**Mức lỗi**
- **Nặng, phải hết:** không thấy mặt người đang nói; không thấy vật chốt truyện; xuyên vật rõ; mặt trơn; nháy sáng hoặc map chồng; và mọi mục "không bao giờ là nhẹ" ở B1.1.
- **Vừa:** tay che một phần, bố cục lệch, chữ khó đọc. Sửa nếu chỉ đụng một chỗ, còn lại ghi nợ.
- **Nhẹ:** khung trễ một nhịp, dây xuyên tay thoáng, nền lặp, số lệch ngưỡng ít mà mắt không thấy. Ghi nợ ở `loi_nhe.md`, không sửa.

**Đè luật cũ**

| Luật cũ | Thành |
|---|---|
| B1.1: lỗi vừa phải hết | vừa được ghi nợ theo mục trên |
| B1.1: cộng dồn (hơn 2 nhẹ một shot) thành vừa | chỉ đếm để báo, không bắt sửa |
| B1.3: 3 lượt soát | 1 lượt ảnh trước khi quay, người soát khác người làm |
| B1.4: KM quay nháp 2 lượt | nháp xem nhanh một lượt |
| B1.11: mỗi đoạn quay một lần, sửa 2 vòng | cả phim quay một lần, sửa 1 vòng |
| Độ dài kịch bản (đầu bản và Bước 1: 2:30–2:50, 735–835 từ) | trong Beta 1 **trên 2:00, tối đa 2:50 (170 s)**, khoảng 835 từ ở 4,9 từ/giây, như bản gốc; được ngắn hơn. Đo theo tiếng thật, gồm cả shot kết không lời. Bản THỬ 30 giây giữ nguyên (người dùng chốt 30/11/2026) |
| B1.11: đánh giá | mục "Đánh giá" dưới đây |

**Giữ nguyên:** danh sách "không bao giờ là nhẹ"; B1.10 map chồng là nặng; ngưỡng và bộ chấm cổng; tạm bỏ âm thanh, chỉ giọng; người dùng duyệt phiếu shot và lướt lưới ảnh; viết B1 đoạn sau song song (B1.11 ý 4). Cổng có nợ ghi **"đỏ, có nợ"**, không ghi xanh, không nới ngưỡng.

**Đánh giá:** đạt khi 0 lỗi nặng, 0 nhấp nháy, **tối đa 10 lỗi vừa cả phim** và người dùng xem thấy ổn.

**Bằng chứng:** Rửa xe hết 1.138 phút; 18 khung chụp bù ở Play khác đều hỏng (cửa xe mở, rồi lệch ánh sáng).

**Đồ nghề làm sau (chưa có):** bắt khung trễ khi quay; lưới ảnh 3 tấm mỗi shot; đo trước xuyên vật và che mặt; thử tua ngược; bộ sáng mẫu. Chưa có thì làm tay và khai rõ. *(07/12: nay đã có bắt khung trễ L7 ở `tools/v32/quay/quay_final.py`, thử tua ngược ở `tools/v32/kiem/tua_nguoc.*`, đo xuyên vật ở `tools/v32/kiem/do_chong.*`.)*


### B1.13 Giảm kiểm, giảm quay; quy trình không được lược (người dùng chốt 30/11/2026, 12:20)

**Đè mọi mục Beta 1 ở trên nếu mâu thuẫn.** Lý do: phim Gà vô sĩ bản 1 bị chấm animation 2/10, map xấu, vì người làm hiểu "giảm kiểm" thành "giảm làm" và không báo.

1. **Chỉ được giảm:** số lượt kiểm, số lần quay, số vòng sửa, việc sửa lỗi nhẹ. Cách giảm lấy ở B1.11, B1.12.
2. **Không được lược:** mọi bước B0–B9 và mọi mục con của V3.2 (âm thanh tạm bỏ theo B1.10, chỉ giọng). Riêng KM theo bảng B1.14 ý 4. Bước nào không hợp với tập thì hỏi người dùng, không tự bỏ.
3. **Tập trung lỗi nặng:** lỗi nặng phải hết; lỗi vừa và nhẹ theo B1.12. Thêm vào **lỗi nặng**: vai đứng đơ hoặc một tư thế, một mặt suốt câu ≥ 1 s; đi bộ tại chỗ; map trống, sơ sài hoặc dưới luật mật độ B3; nền các cảnh giống nhau vì máy chỉ nhìn ngang mắt.
4. **Giảm kiểm không phải là không kiểm.** Giữ: máy đo của từng bước; một lượt soát ảnh do người khác người làm (L5); tua ngược (L6); xem nháp một lượt (L8); quay thử 5 khung. Máy đo đỏ thì chưa quay.
5. **"Tự duyệt", "chạy hết", "nhanh" chỉ bỏ giờ chờ người dùng bấm duyệt.** Không bỏ việc, không bỏ máy đo, không bỏ người soát.
6. **Thứ phải có trước khi quay đủ.** Ghi `<tập>/so_buoc.md`, mỗi dòng: bước, file, kết quả máy đo hoặc ảnh, giờ làm. Thiếu dòng nào thì **cấm quay đủ**. Bảng dưới chỉ là **tóm tắt**; danh sách đủ là `BUOC_BAT_BUOC.md` (B1.14 ý 5):

| Bước | Phải có |
|---|---|
| B0 | `b0` cổng kết nối, quét kho động tác, mặt, rig, asset; danh sách món dùng lại |
| B1 | 1A, 1B, 1C, 1D, 1G đủ; `b1/kiem_ke.json`; `chot_truoc_dung.md`; 1E nhịp theo chữ (tay và thân, đầu, mặt, đường đi), nối câu, 1F/1I đạo cụ, 1H VFX; `kiem_dien.py --buoc b1` 0 LOI; phiếu shot 8 ô là phần **thêm**, không thay 1E |
| B2 | khối xám và mặt bằng, ảnh, đo chỗ đứng và đường đi |
| B3 | phong cách 3a, địa hình 3b, danh sách asset kho kèm id, mật độ 3d, đo mảng chồng, ảnh từng nơi |
| B4 | bộ sáng mẫu, shot chỉnh riêng, đo da và biên người, **xoá phông**, ngưỡng đúng Bước 4 không nới |
| B5 | thử vai từng cặp câu và vai, dùng động tác kho trước, tự viết chỉ khi kho không có; `kiem_b5.py` 0 LOI |
| B6 | khung mẫu và **ống kính theo cỡ cảnh** từng shot, cờ `kho`, số shot mỗi góc, có góc thấp, góc cao, qua vai; `dope_sheet.json`; ảnh đầu, giữa, cuối |
| KM | nháp xem một lượt, danh sách lỗi của người soát, ảnh trước và sau của lỗi nặng |
| B7, B8 | phim đọc thẳng dope sheet; script nằm trong place; tua ngược khớp; đo xuyên vật phần đổi |
| B9 | `b9/phim_final_b9.mp4` đúng khổ, giọng, phụ đề; kiểm file xuất |

7. **Không tính giờ.** Vẫn đo giờ để biết. Bước xong nhanh bất thường thì rà lại từng mục của bước đó và nói rõ vì sao nhanh.
8. **Phim mẫu người dùng đưa:** chỉ học nhịp, cỡ cảnh, góc máy. Nhịp cắt nhanh không được làm mất nhịp diễn trong câu. Diễn và map làm theo quy trình.
9. **Báo cáo mỗi bước** ghi 1 dòng "đã làm đủ / còn thiếu gì". Cấm ghi "xong", "đủ shot" khi `so_buoc.md` còn thiếu.
10. Máy tự chặn quay khi thiếu dòng trong `so_buoc.md`: **chưa có**, nay làm tay.

### B1.14 Đi đủ từng bước, không bỏ rơi mục nào (người dùng chốt 30/11/2026)

**Đè mọi mục Beta 1 và mọi câu V3.2 nói về giờ, số lượt kiểm, số lần quay.** Lý do: Gà vô sĩ bản 2 được báo "B0–B8 đủ" nhưng rà lại khoảng 58 mục chỉ đủ 15, dở 24, bỏ 14. Người làm tự viết bằng chứng, gói mỗi bước thành một dòng, không chạy cổng.

1. **Không giới hạn thời gian.** Bỏ mọi giờ ước, giờ trần, mốc báo trễ. Không được lấy lý do thời gian, token hay "cho nhanh" để lược, gộp, làm sớm hoặc làm mẫu vài shot rồi suy ra cả phim. Vẫn bấm giờ để ghi số liệu. Giới hạn **độ dài phim** (trên 2:00, tối đa 2:50) không phải giờ làm, giữ nguyên.

2. **Chỉ được tối ưu đúng ba thứ:**
   - **Lỗi nhẹ: bỏ qua**, ghi `loi_nhe.md`. Lỗi vừa theo B1.12 (sửa nếu chỉ đụng một chỗ, còn lại ghi `ton_dong.md`, tối đa 10 cả phim).
   - **Lỗi nặng: sửa tới hết** trước khi quay final. Một lượt soát ảnh cả phim, sửa gộp, rồi chỉ soát lại shot còn nặng và shot kề cho tới khi 0 nặng. Cùng một lỗi sửa 3 cách chưa hết thì dùng khung dự phòng; vẫn nặng thì dừng, báo người dùng.
   - **Quay final đúng một lần**, sau khi 0 nặng và mọi máy đo xanh. Trước đó một nháp xem nhanh. Chỉ chụp lại khung theo L8.
   Ngoài ba thứ này, mọi thứ làm như V3.2 gốc.

3. **Thứ tự duy nhất:** B0 → B1 → B2 → B5 → B6 → KM → B3 → B7 → B4 → B8 → B9. Mỗi bước: `python -I -X utf8 tools/kiem_kich_ban/cong.py <phim> vao <bước>`, đọc lại **đúng mục V3.2 của bước đó**, làm, đo, `... cong.py <phim> chot <bước>`. Không `chot` được thì không vào bước sau. Cấm làm sớm, gộp bước, đổi thứ tự. Sửa bước trước thì các bước sau phải đo lại và chốt lại.

4. **KM: phần kiểm bằng quay-rồi-sửa được rút, phần làm ra thì không.**

| Mục của KM | Beta 1 |
|---|---|
| Quay nháp từng đoạn, nhiều vòng | **RÚT**: một nháp nhanh cả phim |
| Băm 10 khung mỗi shot từ video, 14 tiêu chí soi từ video (T4) | **RÚT**: mắt người soát khác người làm xem 3 ảnh mỗi shot (shot khó thêm từ khoá), và xem nháp một lượt |
| Vòng tự động 3 vòng, ngưỡng 10/13 | **RÚT**: theo ý 2 |
| T1 dữ liệu khung (vị trí, khung bao trên màn, FOV, giờ, khoá mặt, khối xám lộ, vật rò, chân trời, 180°, mặt bị che, headroom) | **GIỮ**, chạy mọi shot; đọc dữ liệu, không cần quay |
| T2, T3 cho shot có cờ `kho` | **GIỮ** (ảnh ID, độ sâu) |
| Cờ `kho`, mốc khoá, từ khoá trong dope sheet | **GIỮ** |
| Sửa lỗi nặng, ảnh trước và sau | **GIỮ** |

5. **Danh sách mục bắt buộc** là `cap_nhat_v32/beta1/BUOC_BAT_BUOC.md`: máy chép **nguyên văn** mọi mục của V3.2 (cách làm việc, kế thừa, thứ tự dựng, cổng kiểm sớm, B0–B9, KM, luật ghi thêm), mỗi mục một mã, ví dụ `B6.012`.
   - Đầu tập: chạy `python -I -X utf8 tools/v32/sinh_buoc_bat_buoc.py kiem`, phải ĐẠT (sót 0). V3.2 đổi thì sinh lại.
   - Đầu mỗi bước: đọc hết mục có mã của bước đó. Cuối bước: `<phim>/<bước>/doi_chieu.md` có **đủ từng mã**, mỗi mã một dòng: `mã | ĐỦ, THIẾU hoặc KHÔNG ÁP DỤNG | file và số đo | giờ`. Mục có dòng con thì mỗi dòng con phải được trả lời.
   - **KHÔNG ÁP DỤNG** chỉ khi: nhãn MIỄN có sẵn; dòng RÚT ở ý 4; mục chỉ tả ví dụ phim khác hoặc giải thích; hoặc người dùng cho phép (ghi nguyên câu). Phải ghi lý do. Người làm không tự miễn mục "làm ra".
   - Còn một dòng THIẾU thì bước chưa xong. Thiếu mã cũng là THIẾU.
   - Mục nhóm L, KT, TT, CS, LT (luật chung) đối chiếu ở bước nó nói tới; B0 phân mỗi mã về một bước, cuối B8 không mã nào mồ côi.

6. **Bằng chứng phải thật.**
   - Số đo và ảnh do script chạy trên đúng bản này sinh ra, giờ file **sau** lần sửa cuối của thứ được đo.
   - Cấm: ghi ĐẠT hàng loạt bằng một vòng lặp; viết tay kết quả; chép ảnh hoặc file của bước khác, bản khác; nới ngưỡng; người làm tự hạ mức lỗi; máy đo đo sai thứ (ví dụ mảng chồng đo trùng tâm thay vì **hai mặt gần như cùng phẳng và đè diện tích lên nhau**).
   - Máy đo tự viết phải qua **thử đối chứng**: gài một lỗi thật, máy phải báo đỏ; bỏ lỗi đi, máy phải xanh. Chưa thử thì kết quả không tính.
   - "Làm lại", "đừng kế thừa" thì không dùng dữ liệu của bản cũ (phiếu, shot, dope sheet, mã diễn, toạ độ). Kho chung theo mục KẾ THỪA vẫn dùng.

7. **Dope sheet là nguồn chạy.**
   - Mỗi nhịp 1E có hàng trong `dope_sheet.json`, đủ kênh tay và thân, đầu, mặt, đường đi, máy; hiệu ứng ở `dope_sheet_vfx.json`. Số khoá theo mật độ của Bước 1E và 6; câu dài mà chỉ có khoá đầu và khoá cuối là THIẾU.
   - Phim **đọc thẳng** dope sheet, không qua file song song kiểu `dien.json`. Thử: đổi một khoá trong dope sheet, chạy lại, hình ở giây đó phải đổi; trả lại thì trở về như cũ. Không đổi là LỖI NẶNG.
   - Thử vai là ảnh riêng của từng cặp câu và vai, chụp ở B5 trước khi đặt máy. Ảnh soát B6 không tính.

8. **Sáu kẽ hở đã gặp, nay coi là lỗi nặng của bước:**

| Kẽ hở | Đo thế nào |
|---|---|
| Một ống kính, một độ cao cho cả phim | đếm FOV và độ cao máy theo shot; so với cỡ cảnh Bước 6. Một FOV chiếm hơn nửa số shot, hoặc thiếu góc thấp, cao, qua vai thì đỏ |
| Bỏ dope sheet | ý 7 |
| Thử vai khống | mỗi cặp câu và vai một ảnh riêng, băm ảnh không trùng nhau, không trùng ảnh B6 |
| Thiếu 1A, 1B, 1G, kiểm kê, chốt trước dựng | file có thật, `cong.py chot B1` xanh |
| B3 làm sớm, B4 không xoá phông, ngưỡng nới | giờ file sau KM; ngưỡng in cạnh số đo và đúng Bước 4 |
| Không chạy cổng, B7 ngoài place, B9 thiếu file | nhật ký `cong.py`; `chot B9` xanh |

9. **Chống quên.**
   - Sau khi ngữ cảnh bị tóm tắt, phiên mới hoặc agent mới nhận việc: **đọc lại B1.14, B1.15 và mục V3.2 của bước đang làm** trước lệnh đầu tiên. Không làm theo trí nhớ.
   - Giao agent phụ thì brief phải kèm các mã mục được giao; agent trả về từng mã.
   - Người soát độc lập của lượt ảnh đối chiếu luôn `doi_chieu.md`: chọn ngẫu nhiên ít nhất 10 dòng ĐỦ mỗi bước, mở bằng chứng. Một dòng khống thì cả bước về đỏ.
   - Sửa file sau khi chốt thì dòng liên quan trong `doi_chieu.md` và `so_buoc.md` hết hiệu lực, đo lại.

10. **Báo cáo và đánh giá.** Cuối mỗi bước báo: `Bước X: ĐỦ a/b, THIẾU c, KHÔNG ÁP DỤNG d, lỗi nặng e` và liệt kê mã thiếu. Cấm chữ "xong", "đủ" khi c > 0 hoặc e > 0. Tập đạt khi: mọi bước THIẾU 0, mọi cổng xanh, 0 lỗi nặng, 0 nhấp nháy, tối đa 10 lỗi vừa, quay final một lần, người dùng xem thấy ổn.

11. **Máy khoá quay** `tools/v32/khoa_quay.py` (người dùng duyệt 30/11, thử đối chứng `thu_khoa_quay.py`: 45/45 lỗi gài bị chặn). Mỗi tập **bắt buộc**:
   - `khoa_quay.py <phim> mo [thư mục bản cũ]` trước việc đầu tiên. Bản mới dùng thư mục mới.
   - Vào bước: `mau <bước>` ra `doi_chieu.md` đủ mã, dòng nào cũng THIẾU. Cuối bước: điền, `boc <bước>` ra 10 mã cho **agent soát khác người làm**; agent mở bằng chứng rồi ghi `<bước>/soat.json`. Sửa dòng nào sau đó thì bốc và soát lại.
   - Máy quay của tập gọi `khoa_quay.xin(phim, 'nhap')` hoặc `xin(phim, 'final')` ở dòng đầu. Quay bằng máy không gọi khoá, sửa khoá, hay tự ghi `soat.json` thay người soát là **gian lận**, phải báo người dùng.
   - Final chỉ cấp một lần; mở lại phải có nguyên câu người dùng.
   - Máy chỉ chặn được thiếu và khống. Việc làm tốt hay không vẫn do người soát và người dùng.

12. **Thẻ Sổ bước** trên trang Quy trình V3.2 test lấy số từ máy khoá. Chốt xong mỗi bước thì sinh lại trang và publish cùng link, trừ khi người dùng bảo không đụng V3.2.

### B1.15 Chế độ duyệt bước, máy tự chọn (người dùng chốt 30/11/2026)

Bổ sung B1.14, đè mọi chỗ của Beta 1 nói phải chờ người dùng duyệt (B1.3, B1.8, B1.12…). Có hiệu lực tới khi **người dùng nói đổi chế độ**.

1. **Duyệt bước.** Bước được qua khi đi đúng và đủ: THIẾU 0, soát xong, cổng xanh. Trước khi vào mỗi bước chạy `khoa_quay.py <phim> vao <bước>`, phải in **ĐƯỢC**. Sau B9 chạy `khoa_quay.py <phim> giao`, phải in **ĐƯỢC** mới giao phim. Không chờ người dùng bấm duyệt, không dừng giữa tập để hỏi.

2. **Tự chọn.** Chỗ nào V3.2 bắt đưa ứng viên thì vẫn **làm đủ ứng viên**, rồi Claude chọn cái hợp lý nhất và ghi `<tập>/tu_chon.md`: bước, mã, các phương án, cái đã chọn, lý do theo câu chuyện hoặc số đo, ảnh. Không được làm một phương án rồi ghi là đã chọn. Lý do "nhanh hơn", "ít việc hơn", "ít token hơn" không hợp lệ.

3. **Không duyệt gì nhằm tăng tốc.** Hai ngoại lệ duy nhất:
   - khâu tự kiểm bằng **quay rồi sửa** (bảng B1.14 ý 4);
   - yêu cầu sửa **lỗi nhẹ** (bỏ qua, ghi `loi_nhe.md`).
   Phần làm ra, máy đo, người soát, cổng: không rút.

4. **Thử vai là cửa của B5.** Không có thử vai đủ thì không vào được B6. Máy kiểm:
   - đủ **mọi cặp câu và vai** có trong `b1/phan_canh.json` (1E); không đọc được 1E cũng là đỏ;
   - mỗi cặp một ảnh riêng ở `b5/**/thu_vai*`, không trùng nhau, không chép từ B6;
   - chụp **trước** khi đặt máy. B5 làm lại thì B6 làm lại.
   Thử vai còn phải đủ phần V3.2 Bước 5 mục 5F yêu cầu; người soát mở từng ảnh đối chiếu.

5. **Soát.** B1, B5, B6, B3 soát **mọi mã**, không bốc mẫu. Mọi dòng KHÔNG ÁP DỤNG ở bước nào cũng phải được soát. Các bước khác bốc 10 mã như B1.14. Người soát khác người làm. Tự duyệt không thay được người soát.

6. **Chỉ dừng hỏi người dùng khi:** lỗi nặng thử 3 cách chưa hết; cổng đỏ quá 3 vòng; muốn miễn một mục làm ra; muốn quay final lần hai; bị chặn quyền hoặc thiếu công cụ.

7. **Báo cuối mỗi bước** theo B1.14 ý 10, thêm số lựa chọn đã tự chọn. Cuối tập đưa người dùng `tu_chon.md`, `loi_nhe.md`, `ton_dong.md` cùng phim. Chữ "đạt" của cả tập vẫn chờ người dùng xem.

8. Thử đối chứng `thu_khoa_quay.py` sau B1.15: 37/37 lỗi gài bị chặn, phim đủ bước không bị chặn nhầm ở bước nào. Máy không chấm được diễn hay, map đẹp.

### B1.16 Không làm theo trí nhớ, luật Beta cũng có mã (người dùng chốt 30/11/2026)

Lý do: 615 mã chỉ phủ V3.2, luật riêng của Beta 1 không có mã nên vẫn có thể sót; và không có gì bắt người làm mở luật ra đọc trước khi làm.

1. **Thứ tự hiệu lực, trên đè dưới:** câu người dùng nói mới nhất → B1.16 → B1.15 → B1.14 → B1.13 → các mục Beta còn lại → V3.2. Đọc Beta từ `cap_nhat_v32/beta1/UPDATE_BETA1.md`; bản Beta chép trong V3.2 có thể cũ, không dùng. Câu "DỪNG chờ go" của V3.2 theo B1.15 ý 1 và ý 6.

2. **Một vòng cố định cho MỖI bước, không đổi thứ tự, không bỏ lệnh nào** (K = `python -I -X utf8 tools/v32/khoa_quay.py`, C = `python -I -X utf8 tools/kiem_kich_ban/cong.py`):
   1. `K <phim> vao <bước>` in ĐƯỢC (B0 chỉ cần đã `mo`); `C <phim> vao <bước>`; bấm giờ bắt đầu.
   2. `K <phim> doc <bước>` ghi `logs/doc/<bước>.md`: toàn văn Beta 1 và nguyên văn mọi mã của bước (B0 kèm luật chung). **Mở đọc từ đầu tới cuối.** Trong file rải các khoá đọc; nộp đủ, đúng thứ tự bằng `K <phim> doc <bước> <khoá 1> <khoá 2> …`. Chưa nộp thì chưa được làm.
   3. `K <phim> mau <bước>`: mọi mã THIẾU. Viết kế hoạch `<bước>/ke_hoach.md`: mã nào làm bằng gì, ra file nào, đo bằng gì.
   4. Làm. Đo. Điền từng mã.
   5. `K <phim> boc <bước>`, người soát khác người làm ghi `soat.json`.
   6. `C <phim> chot <bước>` xanh; hết giờ; báo theo B1.14 ý 10.

3. **Máy kiểm việc đọc.** Bằng chứng trong thư mục của bước phải sinh **sau** lần nộp khoá đọc đầu tiên. Luật đổi thì phải đọc và nộp lại. Không lấy khoá bằng cách dò file bằng lệnh tìm; làm vậy là gian lận. Giao agent làm thì chính agent đó đọc và báo khoá.

4. **Sau khi ngữ cảnh bị tóm tắt, đổi phiên hoặc nghỉ giữa bước:** chạy lại `doc` cho bước đang làm và đọc lại, kể cả khi đã nộp. Tóm tắt, bộ nhớ và `HANDOFF.md` chỉ để biết đang ở đâu, **không phải nguồn luật**. Không nhớ chắc một số, tên file, ngưỡng thì mở file, không đoán.

5. **Nhật ký thay đổi.** Thêm hay sửa luật, máy, dữ liệu dùng chung thì ghi 1 dòng vào `cap_nhat_v32/beta1/NHAT_KY.md`: giờ, file, thêm hay sửa gì, vì sao, commit. Không có dòng nghĩa là chưa làm. Người dùng hỏi "đã thêm gì vào file nào" thì trả từ sổ này, đối chiếu với `git log`.

6. **Câu Beta cũ bị bỏ hoặc đổi:**

| Chỗ | Nay |
|---|---|
| B1.1 "lỗi vừa phải hết mới qua bước" | theo B1.14 ý 2: tối đa 10 lỗi vừa cả phim; lỗi nặng phải hết |
| B1.4 ý 5, B1.8 và dòng B7, B8 của B1.13 "B8 chỉ đo lại phần đổi" | B8 đo **cả phim**, đủ mã B8. Máy đo không rút |
| B1.4 ý 7, B1.12 L5 "một vòng" | lỗi nặng sửa tới hết (B1.14 ý 2); cổng đỏ quá 3 vòng thì báo |
| B1.8 B0 "chỉ quét lại thư mục đổi" | B0 quét đủ theo mã B0 |
| B1.8 B2 và B5 "làm dáng trên nền trống" | chỉ là bước thử thêm; thử vai theo đúng mã B5 |
| B1.11 ý 1 mỗi đoạn quay một lần; ý 4 viết trước B1 đoạn sau | bỏ: cả phim một final; không làm sớm |
| B1.12 "người dùng duyệt phiếu shot, lướt lưới ảnh" | làm đủ phiếu và lưới, Claude tự chọn (B1.15) |
| B1.12 L9 "sáng thử ở B2–B3" | làm ở B4, không làm sớm |
| B1.12 "cổng có nợ ghi đỏ, có nợ" | cổng đỏ thì không qua |
| B1.13 ý 1 "giảm số lượt kiểm, số vòng sửa" | chỉ hai ngoại lệ của B1.15 ý 3 và quay final một lần |
| B1.13 ý 10 "máy chặn chưa có" | đã có: `khoa_quay.py` |

7. **Mã của luật Beta.** Máy khoá tự đọc bảng này, cộng vào mã của bước: có trong `mau`, phải ĐỦ, phải có bằng chứng, người soát **luôn** soát. Thêm luật Beta mới thì thêm dòng ở đây.

| Mã | Phải có | Nguồn |
|---|---|---|
| B0.901 | bảng phân mọi mã luật chung về đúng một bước | B1.14 ý 5 |
| B0.902 | `sinh_buoc_bat_buoc.py kiem` ĐẠT, in kèm kết quả `thu_khoa_quay.py` | B1.14 ý 5, 11 |
| B0.903 | bản mới ở thư mục mới, dựng lại nhân vật, không dùng phiếu, shot, dope, mã diễn, toạ độ bản cũ | B1.14 ý 6 |
| B1.901 | phiếu shot 8 ô cho mọi shot, 0 ô trống, là phần thêm chứ không thay 1E | B1.12 L2 |
| B1.902 | cỡ và toạ độ mọi vật có người chạm đã chốt | B1.8 |
| B1.903 | 1A, 1B, 1C, 1D, 1G, 1F/1I, 1H, kiểm kê, chốt trước dựng: file có thật | B1.13 ý 6, B1.14 ý 8 |
| B1.904 | 1E nhịp theo chữ cho mọi vai, đủ tay và thân, đầu, mặt, đường đi, nối câu | B1.13 ý 6 |
| B1.905 | độ dài theo tiếng thật: trên 2:00, tối đa 2:50 | B1.12 |
| B1.906 | chỗ phải đưa ứng viên thì làm đủ, chọn và ghi `tu_chon.md` (mọi bước có ứng viên) | B1.15 ý 2 |
| B2.901 | mặt bằng, chỗ đứng, đường đi: người cách ≥ 3 stud (trừ ôm, dìu), đường không cắt vật | B1.12 L3 |
| B2.902 | đo xuyên vật lần đầu | B1.8 |
| B5.901 | thử vai đủ mọi cặp câu và vai, mỗi cặp ảnh riêng, trước khi đặt máy | B1.15 ý 4 |
| B5.902 | dùng động tác kho trước; chỗ tự viết ghi vì sao kho không có | B1.13 ý 6 |
| B5.903 | dấu ấn nhân vật không che mày, mắt, miệng ở 3 hướng | B1.12 L11 |
| B5.904 | không vai nào đứng đơ, một tư thế hoặc một mặt suốt câu ≥ 1 s | B1.13 ý 3 |
| B5.905 | đo xuyên vật và tay che mặt | B1.8 |
| B6.901 | ống kính và độ cao theo cỡ cảnh từng shot; có góc thấp, cao, qua vai; không một FOV quá nửa số shot | B1.14 ý 8 |
| B6.902 | 6–8 khung mẫu bố cục; shot khó có khung dự phòng; mỗi cảnh ≥ 1 shot toàn | B1.12 L4 |
| B6.903 | dope sheet đủ mọi nhịp 1E và đủ kênh; hiệu ứng ở `dope_sheet_vfx.json` | B1.14 ý 7 |
| B6.904 | máy ở phía mặt người nói; che ≤ 35% khung; vật chốt truyện ≥ 25% khung; giữ một phía trục nhìn | B1.12 L3 |
| B6.905 | 3 ảnh mỗi shot, shot khó thêm từ khoá; người soát khác người làm | B1.12 L4, L5 |
| KM.901 | một nháp nhanh cả phim, đã xem từ đầu tới cuối | B1.14 ý 4 |
| KM.902 | T1 mọi shot; T2, T3 cho shot có cờ `kho` | B1.14 ý 4 |
| KM.903 | mỗi lỗi nặng: gốc, cách sửa, đụng shot nào, ảnh trước và sau | B1.12 L5 |
| B3.901 | làm sau KM; map không trống, đủ mật độ, từng nơi nền khác nhau, ảnh từng nơi | B1.13 ý 3, 6 |
| B3.902 | đo mảng chồng bằng hai mặt gần cùng phẳng đè diện tích; đo trước khi lắp và đo lại cả map; máy: `tools/v32/kiem/do_chong.luau` + `do_chong.py`, kiểm bước `tools/v32/kiem/kiem_b3.py --phim <tập>` | B1.10, B1.14 ý 6 |
| B7.901 | phim đọc thẳng dope sheet, thử đổi một khoá | B1.14 ý 7 |
| B7.902 | script nằm trong place; tua ngược và Play lần hai khớp 20 mốc; máy: `tools/v32/kiem/tua_nguoc.luau` + `tua_nguoc.py` | B1.12 L6 |
| B7.903 | miệng và chữ lệch tiếng thật ≤ 0,1 s | B1.12 L10 |
| B4.901 | xoá phông có thật; ngưỡng in cạnh số đo, đúng Bước 4, không nới | B1.14 ý 8 |
| B4.902 | đo da, biên người; ≤ 20% số shot chỉnh riêng; nháy ở chỗ cắt đo trên nháp | B1.12 L9 |
| B8.901 | đo lại cả phim: xuyên vật, chồng mảng, nhấp nháy; 0 nặng, 0 nháy; máy: `tools/v32/kiem/do_chong.luau` + `do_chong.py`, kiểm bước `tools/v32/kiem/kiem_b8.py --phim <tập>` | B1.10, ý 6 |
| B8.902 | thử 5 khung bằng đúng máy quay thật | B1.12 |
| B8.903 | làn sửa nhanh: vòng cuối ở `logs/lan_nhanh.json` trước lần chốt cổng chính thức B6, B7, B8; khi giao: trước cả file final b9 và lần chốt B9 | B1.17 |
| B9.901 | quay final một lần qua khoá; bắt khung trễ cùng phiên Play, không chụp bù phiên khác; máy quay `tools/v32/quay/quay_final.py` (gọi `khoa_quay.xin`), ghép `tools/v32/quay/ghep_b9.py --tap <tập>`; "một lần" trừ `mo_lai` theo B1.17 ý 6 | B1.12 L7, L8 |
| B9.902 | chỉ giọng đọc và phụ đề; kiểm file xuất; không âm thanh khác | B1.10 |
| B9.903 | nộp `tu_chon.md`, `loi_nhe.md`, `ton_dong.md`; ghi "chờ người dùng xem" | B1.15 ý 7 |

### B1.17 Làn sửa nhanh (chốt 07/12/2026, áp GĐ1 "dope nhanh" của V4.2)

Lý do: mỗi lần sửa máy hay diễn phải chạy lại cả vòng đối chiếu, cổng, B8 và mở lại place mới thấy kết quả. Đo trên Rửa xe (`logs/v32_dope_nhanh/do_gio.md`): mở place 25 s, chụp 3,4 s/ảnh, 1 shot 10 s. Mục này chỉ THÊM một làn để xem kết quả khi sửa; không đè B1.14–B1.16.

1. **Phạm vi.** Khi sửa lỗi ở B6, KM, B7 (máy, động tác, mặt, tốc đi hay chỗ đứng, tách shot) được dùng làn nhanh để xem kết quả. Làn nhanh **không thay** đối chiếu, cổng chốt hay B8 chính thức.
2. **Chỉ chạy trên bản chép** tập và bản chép place. Bản chép phải có tệp dấu `.ban_chep` ở gốc và không có `logs/ban_moi.json`; thiếu dấu thì tool chặn (07/12: trước đó chặn theo tên thư mục, để lọt mọi tập thật khác). Không lưu place thật.
3. **Một vòng:** sửa nguồn → `python -I -X utf8 tools/v32/vong_nhanh_v32.py --phim <bản chép> --cfg tools/v32/tap/<tập>.json --loai may|anim|dong_tac|mat|toc_di|cho_dung|tach_shot [--shot …] [--t a-b]` → chạy `lenh.luau` (execute_luau, Edit) → `--bao <vòng>`. Máy chủ `tools/v32/may_chu_v32.py` chạy sẵn. Lần chụp đầu tiên phải chạy **ngay sau khi mở place** (khoá mốc).
4. **Shot bẩn** = shot đổi, mới hoặc chỉ định, cộng 1 shot kề mỗi bên. Shot bẩn chụp 3 ảnh, shot kề 1 ảnh sát mép cắt, T1 mọi khung của shot bẩn. Nạp nóng chỉ module có băm đổi, kèm module phụ thuộc.
5. **Trần 60 s máy mỗi vòng.** Quá thì ghi lý do vào báo cáo.
6. **Hết sửa:** áp sửa vào tập thật, ghi vòng bằng `--ghi_tap <tập>` (ra `logs/lan_nhanh.json`), rồi chạy **một lần** đối chiếu, cổng chốt B6, B7, B8 và B8 cả phim. Khoá quay chặn final khi vòng cuối nằm sau lần chốt cổng B6, B7 hoặc B8 (mã B8.903). Chốt lại B6 làm các cổng sau mất xanh, nên phải chốt lại cả chuỗi KM → B3 → B7 → B4 → B8 (kèm `b7/thu_doi_khoa.json` nếu dope đổi). Sửa sau khi đã quay final: quay final lại qua khoá (`mo_lai` = nguyên câu góp ý của người dùng) rồi chốt lại B9; lệnh `giao` chặn khi file final hoặc lần chốt B9 cũ hơn vòng nhanh cuối.
7. **Lỗi có sẵn gặp ở Rửa xe** (ghi để tập sau tránh):
   - đạo cụ chỉ được đặt trong cửa sổ giờ của nó, và module đạo cụ nhớ trạng thái lần trước, nên cảnh tại t phụ thuộc lần đặt trước. Cách xử lý của làn nhanh: khoá mốc (trả mọi vật về trạng thái lúc mở place) và clone lại module đạo cụ trước mỗi ảnh (`lam_moi_anh` trong cấu hình tập);
   - `sua7/goc/RX_MayData.luau` đóng băng, khác `doan4/b6` ở 14 shot, nên đầu ra hội tụ `chon_may` không tới Studio;
   - `chon_may_d4.py` chạy lại không ra đúng `shot_data4.json` đã lưu (bản lưu có sửa tay), và tốn 40 s mỗi lượt.
8. **Làn nhanh cho tập mới (chốt 07/12/2026):** tạo `tools/v32/tap/<tập>.json` từ `tools/v32/tap/_mau.json`, kiểm bằng `python -I -X utf8 tools/v32/kiem_cfg.py`, chép bản tập và place bằng `python -I -X utf8 tools/v32/chep_tap.py` (ra dấu `.ban_chep`). **Cấm vá trên bản gốc đóng băng** (bài học S33: `va.py` vá thẳng bản gốc); băm lệch so với bản gốc thì báo đỏ, không chạy tiếp. Loại `anim` chạy thêm `sinh_b6.py` để `dope_sheet.json` sinh lại theo B7.901.

### B1.18 Nhãn MIỄN bổ sung (chốt 07/12/2026, hội đồng V3.2; nhãn chép từ `BUOC_BAT_BUOC.md`)

Chỉ thêm nhãn; không đổi mã, không đổi chữ luật. Tạm bỏ âm thanh theo B1.10; SYNC bỏ hẳn từ 29/11. Mã dưới đây ghi **KHÔNG ÁP DỤNG** ở `doi_chieu.md` với lý do trong cột, được tính là "nhãn MIỄN có sẵn" của B1.14 ý 5. Nhãn trong `BUOC_BAT_BUOC.md` do `tools/v32/sinh_buoc_bat_buoc.py` (hàm `nhan`) sinh; hàm đọc bảng này từ 07/12 (mã miễn một phần vẫn ghi LÀM kèm chú thích, khoá không cho bỏ cả mục).

| Mã | Nhãn | Lý do |
|---|---|---|
| B9.004 | MIỄN: tạm bỏ âm thanh | nhạc (B1.10) |
| B8.014 ý 4 (`sfx.json`) | MIỄN: tạm bỏ âm thanh | tiếng động theo giây (B1.10); ý 1, 2, 3 vẫn LÀM |
| L.011, L.035, KT.017, KT.019, KT.033, KT.034, KT.037, KT.066 | MIỄN: bỏ SYNC 29/11 | mục chỉ nói SYNC, Studio 3JS hay Đồng bộ |
| KT.071, KT.072, KT.073, KT.074, KT.077 | MIỄN: bỏ SYNC 29/11 | xuất `.sync.3js`, `SYNC_HopDong` |
| KT.079, KT.080, KT.081, KT.082, KT.083, KT.084, KT.085, KT.086, KT.087, KT.089 | MIỄN: bỏ SYNC 29/11 | đồng bộ SYNC ↔ Roblox, xưởng 3JS, thứ tự có "xuất 3JS" |
| KT.006, KT.018, KT.025, KT.026, KT.052, KT.053, KT.065, TT.010, B5.008 | MIỄN phần SYNC/3JS; phần còn lại LÀM | có nhắc SYNC/3JS nhưng còn việc phía Roblox (chụp Roblox, kiểm khung, phụ đề, ánh sáng B4, quần áo): làm phần Roblox, ghi rõ phần bỏ |
| KT.022, KT.051 | LÀM | chỉ trùng chữ "3js"/"rbx-phim", không phải việc SYNC |

Đã có nhãn MIỄN sẵn trong máy: TT.008, TT.009, B1.040, B1.061, B9.003.
