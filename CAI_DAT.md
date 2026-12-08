# Gói skill phim V3.2: cài sang máy khác

Gói này giữ nguyên đường dẫn của kho gốc. Mọi lệnh trong skill (`tools/v32/...`, `tools/kiem_kich_ban/...`) chạy được khi đứng ở **gốc gói**.

## 1. Máy cần có
- Windows 10/11. Bộ chụp ảnh (`tools/to_tinh`, `tools/chup_studio.py`) dùng API cửa sổ của Windows.
- Python 3.12, rồi chạy `pip install -r requirements.txt` (pillow, numpy, zstandard, pytest). Riêng `tools/to_tinh/so_anh.py` cần thêm `opencv-python`.
- `ffmpeg` có trong PATH, dùng cho quay final, ghép B9 và kiểm B4.
- Roblox Studio có plugin MCP (Roblox Studio MCP) đang kết nối với Claude Code.
- Claude Code (bản CLI hoặc desktop).

## 2. Cài
1. Clone gói về. Có thể dùng làm kho dự án mới, hoặc chép các thư mục vào gốc kho dự án sẵn có trên máy đó, giữ nguyên cây thư mục.
2. Skill nằm sẵn ở `.claude/skills/phim-v32/SKILL.md`, agent chấm ảnh ở `.claude/agents/cham-ab.md`. Mở Claude Code ở gốc gói là có lệnh `/phim-v32`.
3. Kiểm nhanh:
   ```
   python -I -X utf8 tools/v32/khoa_quay.py --help
   python -I -X utf8 tools/kiem_kich_ban/cong.py --help
   ```

## 3. Chạy một tập
- Tạo thư mục tập có `tap.json`, ví dụ `{"ten": "<tên tập>", "quy_trinh": "v32"}`. Thêm `"nguon_v42": "<tập V4.2>"` nếu lấy kịch bản từ một tập V4.2 (tập đó cũng phải chép sang máy này).
- Gọi `/phim-v32 <thư mục tập>`. Skill điều phối B0 → B9 qua `khoa_quay`. Luật của từng bước được sinh ra từ `Roblox_Story_Director_Prompt_V3_2_Ro.md` và `cap_nhat_v32/beta1/`.
- Làn sửa nhanh: tạo `tools/v32/tap/<tập>.json` từ `tools/v32/tap/_mau.json`, rồi kiểm bằng `tools/v32/kiem_cfg.py`.

## 4. Trong gói có gì
| Thư mục / file | Dùng cho |
|---|---|
| `.claude/skills/phim-v32/` | skill điều phối |
| `tools/v32/` | khoá quay, đầu vào từ V4.2, máy kiểm từng bước, quay final, làn sửa nhanh |
| `tools/kiem_kich_ban/` | cổng chốt (`cong.py`), kiểm B1, B5, B6 |
| `tools/kho_kit/`, `tools/mat_dong/` | bảng mã mặt cấm, RenderOK, bộ mặt |
| `tools/to_tinh/`, `tools/chup_studio.py` | chụp ảnh tĩnh, quay từ Studio |
| `tools/buoc_timer.py`, `tools/timing_report.py` | đo giờ và token |
| `Roblox_Story_Director_Prompt_V3_2_Ro.md`, `cap_nhat_v32/beta1/` | luật V3.2 + Beta 1 (652 mã) |
| `quy_trinh_v4_lauren/B6_layout_shot.md` | luật shot khó, sửa shot nhanh |
| `logs/v32_so_do/` | sơ đồ khối (mở `artifact/index.html`) + bảng đối chiếu nguồn |

## 5. Không có trong gói
- Ảnh, video, place `.rbxl` và dữ liệu các tập cũ (Rửa xe...). `kiem_b1.py` sẽ tạo `logs/kiem_kich_ban/` khi chạy.
- Ảnh gốc của Beta (`cap_nhat_v32/beta1/goc`, 69 MB).
- `tools/skills_phim/cai_skill.py` (lệnh cài/kiểm skill của máy gốc): không cần, vì skill đã nằm sẵn trong `.claude/`.
- Pipeline V4.2. Nếu cần đầu vào từ V4.2 thì chép thư mục tập V4.2 sang.

Đóng gói lại từ máy gốc: `python -I -X utf8 tools/v32/dong_goi_v32.py --ra <thư mục gói> --kiem`
