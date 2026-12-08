-- BỘ NỐI Đ2 (câu 12–22, S24–S46, phim-30s) cho to_tinh.luau. Chạy ở EDIT, "Đồng bộ 3JS" phải đang BẬT (bảng "Dòng thời gian 3JS").
-- Nguồn: v3_1_test/shotlist_30s_tiep.lua (start/end từng shot, preset), 3JS SYN Roblox Studio/track/phim-30s.json (camera theo khung, đã gồm sửa tay S25/S36/S41/S44),
--   plugin DongBo3JS_loi.txt (API _G.DongBo3JS.datT / .db.cam / .dangBat), v3_1_test/thay_khoi_xam_{hien,trong_nha,tiem}.luau (khối xám ẩn bằng attribute TrGoc, đồ thật *_That),
--   v3_1_test/nang_nha/nang_nha.luau (thư mục NangNha), nhật ký phiên Đ2 25/11/2026 (execute_luau: datT(t,false) + chờ rồi chụp).
-- Cách bật shot ở Edit: _G.DongBo3JS.datT(giây, false) → plugin đặt tư thế diễn viên R6 + đạo cụ + camera theo khung đó. KHÔNG bật/tắt khối xám/đồ thật (đó là trạng thái place có sẵn).
-- Máy lấy từ db.cam[khung+1] = {px,py,pz, lx,ly,lz, fov DỌC của khung 9:16 (độ)}; trả về góc NGANG khung 9:16 = 2·atan(tan(fovDọc/2)·9/16) (khớp ShotList: S24 25,14° → 14,3°).
-- Lấy máy ở KHUNG GIỮA của shot (shot "day" dịch máy ít; shot S26/S29 có đoạn dịch dài thì đây chỉ là đại diện).
return function()
	local HS = game:GetService("HttpService")
	local RS = game:GetService("RunService")
	local B = workspace.V31_B3_B
	local PT = B.PhimTruong
	local CAU_NOI = "http://127.0.0.1:8790" -- cầu nối SYNC (cùng cổng plugin tải lõi trong nhật ký)
	local FPS, DAU = 30, 30.1 -- giây phim = start ShotList − 30.1
	-- start (giây ShotList) từng shot, + giây kết thúc shot cuối (shotlist_30s_tiep.lua)
	local START = {[24] = 30.1, [25] = 31.6, [26] = 33.0, [27] = 34.6, [28] = 35.6, [29] = 37.1, [30] = 38.9, [31] = 40.0, [32] = 41.3, [33] = 42.5, [34] = 43.9, [35] = 45.2,
		[36] = 46.6, [37] = 47.9, [38] = 49.1, [39] = 50.1, [40] = 51.5, [41] = 52.7, [42] = 54.4, [43] = 55.6, [44] = 57.2, [45] = 58.5, [46] = 59.6}
	local KET = 60.9
	local SANG = {[27] = "Dem", [45] = "Dem", [46] = "Dem", [39] = "B", [40] = "B"} -- preset ShotList; còn lại "A"
	local A = {thuocTinhAn = "TrGoc"}
	A.ds = {}
	for n = 24, 46 do table.insert(A.ds, n) end

	local function khung(n, cuoi)
		local f = math.floor((START[n] - DAU) * FPS + .5)
		return f
	end
	local function khungGiua(n)
		local f0 = khung(n)
		local f1 = (START[n + 1] and khung(n + 1) or math.floor((KET - DAU) * FPS + .5) + 1) - 1
		return math.floor((f0 + f1) / 2)
	end

	-- bảng camera: ưu tiên bảng đang chạy trong plugin; không có thì đọc track từ cầu nối
	local camNgoai
	local function camBang()
		local D = _G.DongBo3JS
		if D and D.db and D.db.cam and #D.db.cam > 0 then return D.db.cam end
		if not camNgoai then camNgoai = HS:JSONDecode(HS:GetAsync(CAU_NOI .. "/track/phim-30s.json", true)).cam end
		return camNgoai
	end
	local V = Vector3.new
	function A.may(n)
		local k = camBang()[khungGiua(n) + 1]
		local ngang = math.deg(2 * math.atan(math.tan(math.rad(k[7] / 2)) * 9 / 16))
		return V(k[1], k[2], k[3]), V(k[4], k[5], k[6]), ngang
	end
	function A.bat(n)
		local D = _G.DongBo3JS
		assert(D and D.dangBat(), "Dong bo 3JS chua bat")
		D.datT(khungGiua(n) / FPS + 1e-4, false)
		for _ = 1, 3 do RS.Heartbeat:Wait() end
		task.wait(.15)
	end
	function A.sang(n) return SANG[n] or "A" end
	-- BC1 phố chợ x≈85 · BC2 tiệm x≈-690 · BC3 trong nhà x≈-600 · BC4 hiên nhà ông x≈-500
	function A.boiCanh(n)
		local m = A.may(n)
		return m.X > -400 and "Pho" or m.X < -650 and "Tiem" or m.X < -550 and "Nha" or "Hien"
	end
	-- gốc đồ tĩnh = mọi con của PhimTruong (HienNhaOng, TrongNhaOng, TiemCamGiac, *_That, NangNha…) trừ PhanCuoi (Đ3–Đ5)
	A.goc = {}
	for _, x in PT:GetChildren() do if x.Name ~= "PhanCuoi" then table.insert(A.goc, x) end end

	-- diễn viên: Model DV…/KhachMua… có ThanMesh (cách plugin tìm) + bản R6 plugin dựng trong workspace.DongBo3JS_R6
	local function laDV(x)
		local a = x
		while a and a ~= workspace do
			if a.Name == "DongBo3JS_R6" then return true end
			if a:IsA("Model") and (a.Name:find("^DV%d") or a.Name:find("^KhachMua")) then return true end
			a = a.Parent
		end
		return false
	end
	A.bo = laDV
	local dvCache
	function A.dienVien()
		if not dvCache then
			dvCache = {}
			for _, d in B:GetDescendants() do
				if d:IsA("Model") and (d.Name:find("^DV%d") or d.Name:find("^KhachMua")) and d:FindFirstChild("ThanMesh") then table.insert(dvCache, d) end
			end
		end
		local r = table.clone(dvCache)
		for _, n in {"DongBo3JS_R6", "DongBo3JS_DaoCu"} do local f = workspace:FindFirstChild(n) if f then table.insert(r, f) end end
		return r
	end
	-- chữ trên thẻ ngực (R6 do plugin dựng) và đạo cụ: chỉ vẽ lại khi có bảng chữ trong tầm 40 stud trước máy
	function A.nap(n)
		local c = workspace.CurrentCamera.CFrame
		local gs = {}
		for _, nm in {"DongBo3JS_R6", "DongBo3JS_DaoCu"} do
			local f = workspace:FindFirstChild(nm)
			if f then
				for _, g in f:GetDescendants() do
					if g:IsA("SurfaceGui") and g.Parent and g.Parent:IsA("BasePart") then
						local r = c:PointToObjectSpace(g.Parent.Position)
						if r.Z < 0 and r.Z > -40 and math.abs(r.X) < -r.Z * .8 + 2 then gs[g] = g.CanvasSize g.CanvasSize += Vector2.new(20, 20) end
					end
				end
			end
		end
		if next(gs) then task.wait(.15) for g, s in gs do g.CanvasSize = s end task.wait(.2) end
	end
	return A
end
