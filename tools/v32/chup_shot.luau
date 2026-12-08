-- chup_shot.luau (V3.2 làn sửa nhanh): đặt cảnh theo giây t (Dien.dat + May.may + Vfx.dat), chụp qua may_chu_v32 (/chup), ghi T1.
-- Đóng gói từ sua7/chup.luau. Khác bản cũ: (1) tên module, thư mục ẩn đọc từ cfg; (2) chờ mặt tải thông minh: dừng khi số ảnh
-- chưa tải không giảm nữa (bản cũ chờ hết 2 s mỗi ảnh vì ~90 ImageLabel ngoài khung không bao giờ IsLoaded trong Edit);
-- (3) T1 dữ liệu khung (máy, FOV, shot, thân vai, mã mặt) ghi /ghi/<vòng>/t1.json; (4) giờ từng phần ghi gio_luau.json.
-- (5) 07/12 (N5): máy chủ chưa có vùng cắt (/co_crop trả null) thì tự phủ khung tím (CoreGui/ScreenGui kín viewport),
--     gọi /crop để máy chủ dò màu, rồi gỡ khung. CHƯA THỬ STUDIO (viết theo cách đo tay ở do_gio.md Việc 0: CoreGui + dò màu ~2 s).
-- Gọi: N("chup_shot.luau")(cfg, vong, ds, {t1 = {t…} | nil, ve = true}) ; ds = {{ten, t}, …}. Chạy đồng bộ (có yield).
return function(cfg, vong, ds, tuy)
	tuy = tuy or {}
	local H, RS = game:GetService("HttpService"), game:GetService("ReplicatedStorage")
	local GOC = "http://127.0.0.1:" .. tostring(cfg.cong or 8897) .. "/"
	local function mod(duong) local a, b = duong:match("^(.-)/(.+)$") return require(RS[a][b]) end
	local gio = { dat = 0, cho_mat = 0, chup = 0, t1 = 0, nuong = 0 }
	local c0 = os.clock()
	local Dien, May, Vfx = mod(cfg.dien), mod(cfg.may), cfg.vfx and mod(cfg.vfx)
	local DV = workspace[cfg.dien_vien]
	local cam = workspace.CurrentCamera
	local luu = { cam.CFrame, cam.FieldOfView, cam.CameraType }
	local ST = game:GetService("ServerStorage")
	local moc = {}
	for _, duong in cfg.an or {} do
		local x = workspace
		for p in duong:gmatch("[^/]+") do x = x and x:FindFirstChild(p) end
		if x then table.insert(moc, { x, x.Parent }) x.Parent = ST end
	end
	local XOAY = CFrame.Angles(0, 0, math.rad(90))
	local KQ, loi = {}, nil
	local function tuCrop()
		-- máy chủ dò pixel (r>230, g<30, b>230) ≥ 10 000 điểm → vùng cắt = hộp bao khung tím = viewport 3D
		local co = H:JSONDecode(H:GetAsync(GOC .. "co_crop", true))
		if co.hop then return end
		local b = os.clock()
		local sg = Instance.new("ScreenGui")
		sg.Name, sg.IgnoreGuiInset, sg.DisplayOrder, sg.ZIndexBehavior = "V32_KHUNG_TIM", true, 2147483647, Enum.ZIndexBehavior.Global
		local f = Instance.new("Frame")
		f.Size, f.Position, f.BorderSizePixel = UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), 0
		f.BackgroundColor3, f.BackgroundTransparency, f.ZIndex = Color3.fromRGB(255, 0, 255), 0, 10
		f.Parent = sg
		local okg = pcall(function() sg.Parent = game:GetService("CoreGui") end)
		if not okg then sg.Parent = game:GetService("StarterGui") end -- dự phòng: StarterGui cũng hiện ở viewport Edit
		for _ = 1, 3 do game:GetService("RunService").RenderStepped:Wait() end
		task.wait(.2)
		local okc, r = pcall(function() return H:GetAsync(GOC .. "crop", true) end)
		sg:Destroy()
		gio.crop = os.clock() - b
		if not okc then error("tự dò vùng cắt thất bại (/crop): " .. tostring(r)) end
	end
	local ok, e = xpcall(function()
		tuCrop()
		local nen = math.huge -- số ảnh mặt "không bao giờ tải" đã biết
		-- KHOÁ MỐC (mặc định bật). Lỗi có sẵn của tập: (1) vài đạo cụ/đèn chỉ được đặt trong cửa sổ giờ của nó (Rửa xe: CUA_PHU,
		-- CHIA, TIEN, DEN_XE…); (2) module đạo cụ nhớ "bỏ qua nếu như lần trước" → cảnh tại t phụ thuộc lần đặt trước.
		-- Mốc = trạng thái MỌI BasePart/Light/Decal/GuiObject (ngoài diễn viên) lúc place vừa mở (_G.V32_GOC, chụp ở lần gọi đầu
		-- — PHẢI gọi ngay sau khi mở place, hoặc gọi trước tuy.chi_goc). Trước mỗi ảnh: trả hết về mốc + clone lại cfg.lam_moi_anh.
		-- Đã thử 07/12 trên Rửa xe: 13 ảnh lệch tool cũ trên place sạch ≤ 0,53% (nhiễu ngẫu nhiên, chụp lại về 0,0%), đổi thứ tự/làm bẩn cảnh vẫn vậy.
		-- tuy.tua = true: thay vì mốc, đặt tuần tự mọi khung từ 0 (chỉ để dò lỗi).
		table.sort(ds, function(x, y) return x[2] < y[2] end)
		local buoc, truoc = 1 / (cfg.fps or 24), nil
		gio.tua, gio.moc = 0, 0
		local function traMoc()
			for x, v in _G.V32_MOC do
				if x.Parent then for k, val in v do if x[k] ~= val then x[k] = val end end end
			end
			-- module có bộ nhớ "bỏ qua nếu như lần trước" (Rửa xe: RX_DaoCu3/4 cuaCu, dxCu, raoCu, trang) → trả cảnh về mốc
			-- mà không xoá nhớ thì module không đặt lại cửa xe/đạo cụ. cfg.lam_moi_anh: clone lại các module đó (require mới, rẻ).
			for _, duong in cfg.lam_moi_anh or {} do
				local a2, b2 = duong:match("^(.-)/(.+)$")
				local x = RS:FindFirstChild(a2) and RS[a2]:FindFirstChild(b2)
				if x then local n = x:Clone() local p = x.Parent x:Destroy() n.Parent = p end
			end
		end
		if tuy.moc ~= false and not tuy.tua then
			local b0 = os.clock()
			if not _G.V32_GOC or tuy.chi_goc then
				local goc = {}
				for _, x in workspace:GetDescendants() do
					if not x:IsDescendantOf(DV) then
						if x:IsA("BasePart") then goc[x] = { CFrame = x.CFrame, Transparency = x.Transparency }
						elseif x:IsA("Light") then goc[x] = { Enabled = x.Enabled, Brightness = x.Brightness, Range = x.Range, Color = x.Color }
						elseif x:IsA("Decal") or x:IsA("Texture") then goc[x] = { Transparency = x.Transparency }
						elseif x:IsA("GuiObject") then goc[x] = { Visible = x.Visible } end
					end
				end
				_G.V32_GOC = goc
				local n = 0 for _ in goc do n += 1 end
				gio.moc_vat = n
			end
			_G.V32_MOC = _G.V32_GOC
			gio.moc_dung = os.clock() - b0
		end
		if tuy.chi_goc then return end
		if _G.V32_MOC and tuy.moc ~= false and not tuy.tua then traMoc() end
		local a = os.clock() Dien.dat(ds[1] and ds[1][2] or 0, DV) gio.nuong = os.clock() - a -- lần đầu sau nạp RX_Dien = nướng
		if Vfx then Vfx.dung() end
		for i, d in ds do
			local t = d[2]
			local b = os.clock()
			if _G.V32_MOC and tuy.moc ~= false and not tuy.tua then
				local bm = os.clock() traMoc() gio.moc += os.clock() - bm
			end
			if tuy.tua then
				local x, dem = (truoc and truoc <= t) and truoc or 0, 0
				while x < t - 1e-6 do
					Dien.dat(x, DV)
					local cf, _, s = May.may(x)
					May.datVat(x, cf, s)
					x += buoc
					dem += 1
					if dem % 400 == 0 then task.wait() end
				end
				truoc = t
				gio.tua += os.clock() - b
				b = os.clock()
			end
			for _ = 1, 2 do
				Dien.dat(t, DV)
				local cf, fov, s = May.may(t)
				May.datVat(t, cf, s)
				if Vfx then Vfx.dat(t) end
				cam.CameraType = Enum.CameraType.Scriptable
				cam.FieldOfViewMode = Enum.FieldOfViewMode.Vertical
				cam.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(fov / 2)) * 9 / 16))
				cam.CFrame = cf * XOAY
				task.wait(.12)
			end
			gio.dat += os.clock() - b
			b = os.clock()
			local truoc, dung = -1, 0
			for _ = 1, 40 do
				local chua = 0
				for _, x in DV:GetDescendants() do
					if x:IsA("ImageLabel") and x.Visible and x.Image ~= "" and x.ImageTransparency < .99 and not x.IsLoaded then chua += 1 end
				end
				if chua == 0 or chua <= nen then break end
				dung = (chua == truoc) and dung + 1 or 0
				truoc = chua
				if dung >= 3 then nen = chua break end
				task.wait(.05)
			end
			if tuy.cho then task.wait(tuy.cho) end
			for _ = 1, 3 do game:GetService("RunService").RenderStepped:Wait() end
			gio.cho_mat += os.clock() - b
			b = os.clock()
			KQ[d[1]] = H:JSONDecode(H:GetAsync(GOC .. "chup/" .. vong .. "/" .. d[1], true))
			gio.chup += os.clock() - b
			_G.V32_CHUP = "đang chạy " .. i .. "/" .. #ds
		end
		-- T1: dữ liệu khung (không chụp)
		if tuy.t1 then
			local b = os.clock()
			local G = May.GOC or Vector3.zero
			local out = {}
			for _, t in tuy.t1 do
				Dien.dat(t, DV)
				local cf, fov, s = May.may(t)
				local r = { t = t, shot = s and s.id, cam = { cf.X, cf.Y, cf.Z }, nhin = { cf.LookVector.X, cf.LookVector.Y, cf.LookVector.Z }, fov = fov, vai = {} }
				for _, m in DV:GetChildren() do
					local T = m:FindFirstChild("Torso")
					if T then
						local v = { T.Position.X - G.X, T.Position.Y - G.Y, T.Position.Z - G.Z }
						local okm, mm = pcall(function() return Dien.maMat and tostring(Dien.maMat(m.Name, t).ma) end)
						r.vai[m.Name] = { pos = v, mat = okm and mm or nil }
					end
				end
				table.insert(out, r)
			end
			H:PostAsync(GOC .. "ghi/" .. vong .. "/t1.json", H:JSONEncode(out))
			gio.t1 = os.clock() - b
		end
	end, debug.traceback)
	if not ok then loi = tostring(e) end
	local f = workspace:FindFirstChild("PHIM_VFX") if f then f:Destroy() end
	for _, x in moc do x[1].Parent = x[2] end
	cam.CFrame, cam.FieldOfView, cam.CameraType = luu[1], luu[2], Enum.CameraType.Fixed
	for k, v in gio do gio[k] = math.round(v * 1000) / 1000 end
	gio.tong = math.round((os.clock() - c0) * 1000) / 1000
	gio.anh = #ds
	H:PostAsync(GOC .. "ghi/" .. vong .. "/gio_luau.json", H:JSONEncode({ gio = gio, loi = loi }))
	local bao = (tuy.ve ~= false and not loi) and H:JSONDecode(H:GetAsync(GOC .. "xong_vong/" .. vong, true)) or nil
	_G.V32_CHUP = loi and ("LOI " .. loi) or "XONG"
	return { gio = gio, loi = loi, luoi = bao and bao.luoi, chua_yen = bao and bao.chua_yen }
end
