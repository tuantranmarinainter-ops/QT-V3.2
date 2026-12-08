--[[ do_b3.luau: số đo Bước 3 (thế giới) trong Studio Edit -> chuỗi JSON. CHƯA THỬ STUDIO.
Lưu kết quả vào <tập>/b3/do/do_b3.json (kiem_b3.py đọc; khuôn khoá giống b3/do_sau.json của tập Rửa xe 29.11).
Cấu hình _G.DO_B3 = {
  goc = {workspace.PHIM_B3, ...}   -- thư mục thế giới của tập (đọc từ place, không đoán)
  bo = {"RX_DIEN_VIEN", "MARKER"}  -- tên tổ tiên bỏ qua (diễn viên, người đứng thế, marker máy)
  tam = Vector3, r = 150           -- tâm quảng trường/phố chính và bán kính đếm loại, món
  r_o = 120                        -- bán kính chia ô 20x20 (ô trống)
  may = {Vector3 x5}               -- 5 vị trí máy chính (chân trời), lấy từ b6/layout.json
  nha = {Model...}                 -- nhà cốt truyện
  khoi_ten = {"KX_...", ...}       -- tên khối xám B2 (b2/khoi_xam.json) để đo lệch hộp bao
  duong = {Part...}                -- mặt đường (Cobblestone/Pavement phủ >= 80%)
  goc_ban_do = Vector3 (0,0,0)     -- gốc toạ độ cục bộ của khoi_xam.json (vd -3000,0,0)
}
]]
return function()
	local H = game:GetService("HttpService")
	local C = _G.DO_B3 or {}
	local goc, tam, R = C.goc or {workspace}, C.tam or Vector3.zero, C.r or 150
	local G0 = C.goc_ban_do or Vector3.zero
	local boTen = {}
	for _, t in C.bo or {} do boTen[t] = true end
	local function bo(d)
		local p = d
		while p and p ~= game do if boTen[p.Name] then return true end p = p.Parent end
		return false
	end
	local CHUNG = {Model = 1, Window = 1, Floor = 1, Wood = 1, Concrete = 1, Brick = 1, Part = 1}
	local out = {vat_lieu = {}, xam_theo = {}}
	local tong, xam, tex, loai, mon = 0, 0, 0, {}, 0
	local function laMon(d)
		if not (d:IsA("Model") or d:IsA("BasePart")) then return false end
		local p = d.Parent
		while p and p ~= workspace do if p:IsA("Model") then return false end p = p.Parent end
		return true
	end
	local monDs = {}
	for _, g in goc do
		for _, d in g:GetDescendants() do
			if not bo(d) then
				if d:IsA("BasePart") and d.Transparency < .95 then
					tong += 1
					out.vat_lieu[d.Material.Name] = (out.vat_lieu[d.Material.Name] or 0) + 1
					local c = d.Color
					local r, gg, b = c.R * 255, c.G * 255, c.B * 255
					local _, s = c:ToHSV()
					local coTex = d:FindFirstChildWhichIsA("SurfaceAppearance") or d:FindFirstChildWhichIsA("Decal") or (d:IsA("MeshPart") and d.TextureID ~= "")
					if not coTex and ((math.abs(r - 163) <= 14 and math.abs(gg - 162) <= 14 and math.abs(b - 165) <= 14) or ((d.Material == Enum.Material.Plastic or d.Material == Enum.Material.SmoothPlastic) and s < .12)) then
						xam += 1
						local k = d.Parent and d.Parent:GetFullName() or "?"
						out.xam_theo[k] = (out.xam_theo[k] or 0) + 1
					end
				elseif d:IsA("Decal") or d:IsA("Texture") or d:IsA("SurfaceAppearance") then
					tex += 1
				end
				if laMon(d) then
					local ok, pv = pcall(function() return d:GetPivot().Position end)
					if ok then
						table.insert(monDs, {d, pv})
						if (pv - tam).Magnitude <= R then
							mon += 1
							if not CHUNG[d.Name] then loai[d.Name] = true end
						end
					end
				end
			end
		end
	end
	local nl = 0
	for _ in loai do nl += 1 end
	out.tong_part, out.xam_part, out.texture = tong, xam, tex
	out.b3 = {part = tong, loai = nl, mon = mon, nha = {}}
	out.nha_mai = {}
	for _, m in C.nha or {} do
		local n, cf, sz = 0, m:GetBoundingBox()
		local tren = 0
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				n += 1
				if p.Position.Y - p.Size.Y / 2 >= cf.Position.Y + sz.Y * .3 then tren += 1 end
			end
		end
		out.b3.nha[m.Name] = n
		out.nha_mai[m.Name] = tren >= 2 -- mái không phải 1 part phẳng: ít nhất 2 part ở phần trên
	end
	-- ô trống: ô 20x20 trong bán kính r_o
	local ro, o = C.r_o or 120, {}
	for _, x in monDs do
		local p = x[2]
		if (Vector3.new(p.X, tam.Y, p.Z) - tam).Magnitude <= ro then
			local k = math.floor((p.X - tam.X) / 20) .. "," .. math.floor((p.Z - tam.Z) / 20)
			o[k] = (o[k] or 0) + 1
		end
	end
	local so, thieu, vuot, ds = 0, 0, 0, {}
	for i = -math.ceil(ro / 20), math.ceil(ro / 20) - 1 do
		for j = -math.ceil(ro / 20), math.ceil(ro / 20) - 1 do
			local cx, cz = (i + .5) * 20, (j + .5) * 20
			if cx * cx + cz * cz <= ro * ro then
				so += 1
				local n = o[i .. "," .. j] or 0
				if n < 3 then thieu += 1 if #ds < 30 then table.insert(ds, {tam.X + cx, tam.Z + cz, n}) end end
				if n > 8 then vuot += 1 end
			end
		end
	end
	out.o_trong = {so_o = so, o_thieu_mon = thieu, o_vuot_tran = vuot, ty_le = so > 0 and thieu / so or 0, ds = ds}
	-- terrain: raycast từ trên xuống, lưới 60 stud, bán kính 360
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = {workspace.Terrain}
	local vl, doi = {}, {E = 0, W = 0, S = 0, N = 0}
	for x = -360, 360, 60 do
		for z = -360, 360, 60 do
			local r = workspace:Raycast(tam + Vector3.new(x, 800, z), Vector3.new(0, -1600, 0), rp)
			if r then
				vl[r.Material.Name] = (vl[r.Material.Name] or 0) + 1
				local h = r.Position.Y - tam.Y
				local k = math.abs(x) >= math.abs(z) and (x > 0 and "E" or "W") or (z > 0 and "S" or "N")
				doi[k] = math.max(doi[k], h)
			end
		end
	end
	vl.Air = nil vl.Water = nil
	out.terrain = {vat_lieu = vl, doi = doi}
	-- chân trời: 5 máy x 36 hướng, 400 stud ngang tầm mắt
	local rq = RaycastParams.new()
	rq.FilterType = Enum.RaycastFilterType.Exclude
	local ex = {}
	for _, g in workspace:GetChildren() do if boTen[g.Name] then table.insert(ex, g) end end
	rq.FilterDescendantsInstances = ex
	local ct, cham = 0, 0
	for _, p in C.may or {} do
		for a = 0, 35 do
			ct += 1
			local d = Vector3.new(math.cos(a * math.pi / 18), 0, math.sin(a * math.pi / 18)) * 400
			if workspace:Raycast(p, d, rq) then cham += 1 end
		end
	end
	out.chan_troi = {tong = ct, cham = cham}
	-- chữ: TextLabel có ký tự ngoài ASCII mà font không có tiếng Việt
	local VN = {Montserrat = 1, Roboto = 1, Gotham = 1, BuilderSans = 1, SourceSans = 1, Arial = 1}
	local chu = {nhan = 0, loi = {}}
	for _, g in goc do
		for _, d in g:GetDescendants() do
			if d:IsA("TextLabel") or d:IsA("TextButton") then
				chu.nhan += 1
				if d.Text:find("[\128-\255]") then
					local f = tostring(d.FontFace and d.FontFace.Family or d.Font.Name)
					local ok = false
					for k in VN do if f:find(k) then ok = true end end
					if not ok then table.insert(chu.loi, d:GetFullName()) end
				end
			end
		end
	end
	out.chu = chu
	-- khối xám B2 giữ nguyên chỗ (toạ độ cục bộ theo goc_ban_do)
	out.khoi = {}
	for _, t in C.khoi_ten or {} do
		local d = workspace:FindFirstChild(t, true)
		if d then
			local cf, sz
			if d:IsA("BasePart") then cf, sz = d.CFrame, d.Size else cf, sz = d:GetBoundingBox() end
			local c = cf.Position - G0
			out.khoi[t] = {c.X - sz.X / 2, c.X + sz.X / 2, c.Y - sz.Y / 2, c.Y + sz.Y / 2, c.Z - sz.Z / 2, c.Z + sz.Z / 2}
		end
	end
	-- mặt đường phủ Cobblestone/Pavement
	local dt, dp = 0, 0
	for _, p in C.duong or {} do
		local a = p.Size.X * p.Size.Z
		dt += a
		if p.Material == Enum.Material.Cobblestone or p.Material == Enum.Material.Pavement then dp += a end
	end
	if dt > 0 then out.duong_phu = dp / dt end
	return H:JSONEncode(out)
end
