-- ap_dung.luau — phiên sua-b-e (26/11). Chạy lại nhiều lần vẫn ra cùng kết quả.
-- Nhóm B: thay mục camera của 6 shot trong ReplicatedStorage.BTV32_Cam.
-- Nhóm E: đổi mã mặt của Gà (G) trong 2 dòng của ReplicatedStorage.BTV32_ShotList.
-- CAM/MAT chỉ chứa các shot ĐÃ ĐƯỢC NGƯỜI DÙNG DUYỆT. Toạ độ hệ làng (như BTV32_Cam).
local RS = game:GetService("ReplicatedStorage")
local TEN = "sua-b-e"
local CAM = { -- duyệt 26/11 (nhóm B + đợt TG1: 11.2 chỉnh lại, 53.1, 18.2)
	["37.1"] = {["f"]=28, ["kieu"]="đặc tả · sửa B 26/11", ["p"]={-16,4.8,-11.5}, ["p2"]={-16,4.6,-11}, ["t"]={-16,0.1,-5}, ["t2"]={-16,0.1,-5}},
	["8.2"] = {["f"]=50, ["kieu"]="đặc tả · sửa B 26/11", ["p"]={40,10,98}, ["p2"]={40,10,98}, ["t"]={30,6.8,84}, ["t2"]={30,6.8,84}},
	["50.1"] = {["an"]={}, ["f"]=45, ["kieu"]="giải 15/0 · sửa B 26/11", ["p"]={17,8,16}, ["p2"]={17,8,16}, ["t"]={5,6.2,2}, ["t2"]={5,6.2,2}},
	["29.1"] = {["an"]={"PT_HL_TuongN"}, ["f"]=36, ["kieu"]="giải -15/0 · sửa B 26/11", ["p"]={-40.917,7.374,-630.228}, ["t"]={-38.428,8.6,-648.032}},
	["60.1"] = {["an"]={}, ["f"]=45, ["kieu"]="giải -15/0 · sửa B 26/11", ["p"]={-1.4,9.3,-27.6}, ["p2"]={-1,9.1,-29.1}, ["t"]={3.5,7.4,-46}, ["t2"]={3.5,7.4,-46}},
	["11.2"] = {["f"]=46, ["kieu"]="đặc tả · sửa B+TG 26/11", ["p"]={-16.8,12.7,28.6}, ["p2"]={-17.8,12.7,28.4}, ["t"]={-33.8,12.9,24.7}, ["t2"]={-33.8,12.9,24.7}},
	["53.1"] = {["an"]={}, ["f"]=50, ["kieu"]="giải 0/0 · sửa TG 26/11", ["p"]={-6,5,-12}, ["p2"]={-5.6,5.1,-11.4}, ["t"]={4.6,7,5}, ["t2"]={4.6,7,5}},
	["18.2"] = {["an"]={}, ["f"]=45, ["kieu"]="giải 0/0 · sửa TG 26/11", ["p"]={-106.2,15.4,145.5}, ["p2"]={-106.2,15.4,145.0}, ["t"]={-107,16.6,131}, ["t2"]={-107,16.6,131}},
	["29.2"] = {["an"]={}, ["f"]=62, ["kieu"]="giải 0/0 · sửa TG 26/11", ["p"]={-34.5,8.8,-646.5}, ["p2"]={-34.9,8.8,-646.6}, ["t"]={-44.3,8.3,-649}, ["t2"]={-44.3,8.3,-649}},
	["74.1"] = {["an"]={}, ["f"]=55, ["kieu"]="cận đôi · sửa TG 26/11", ["p"]={-101,17.6,-107.8}, ["p2"]={-100.8,17.5,-107.2}, ["t"]={-99.3,16.6,-98.1}, ["t2"]={-99.3,16.6,-98.1}},
	["19.2"] = {["an"]={}, ["f"]=48, ["kieu"]="toàn rộng · sửa TG 26/11", ["p"]={3,10.5,-52}, ["p2"]={3,10.3,-51}, ["t"]={0,6,-8}, ["t2"]={0,6,-8}},
}
local MAT = {
	["13.1"] = "47", ["20.1"] = "72", -- duyệt 26/11
}
-- Đợt TG1 (duyệt 26/11): đổi mốc hiện bảng (dc k) + 18.2 dùng máy riêng. {shot, chuỗi cũ, chuỗi mới} — chỉ thay khi còn chuỗi cũ.
local SL_SUA = {
	{"18.2", '{0.7,"bang_dongcua"', '{0.1,"bang_dongcua"'},
	{"18.2", '["may"]="=18.1"', '["may"]="M"'},
	{"52.1", '{0.2,"dongho_ben","DatChu","16:01"}', '{0,"dongho_ben","DatChu","16:01"}'},
	{"60.1", '{0.5,"bang_tiso"', '{0.15,"bang_tiso"'},
	-- Đợt TG2 (duyệt 26/11): điểm cắt 64.x và 29.x, 29.2/19.2 dùng máy riêng, 19.2 hiện lại bố/Gà/dân làng.
	{"64.1", '["t1"]=151.72', '["t1"]=150.85'},
	{"64.2", '["t0"]=151.72', '["t0"]=150.85'},
	{"64.2", '["t1"]=153.12', '["t1"]=151.85'},
	{"64.3", '["t0"]=153.12', '["t0"]=151.85'},
	{"29.1", '["t1"]=72.45', '["t1"]=71.95'},
	{"29.2", '["t0"]=72.45', '["t0"]=71.95'},
	{"29.2", '["may"]={"V",{-43.6,7.7,-647.2},3.4,{1,0.1,0.35}}', '["may"]="M"'},
	{"19.2", '["may"]={"V",{0.5,3.6,-31},5.2,{0.7,0.45,0.9}}', '["may"]="M"'},
	{"19.2", '["bo"]={"B","G","D1","D2","D3","D4","D5","D6","D7","D8"}', '["bo"]={}'},
}
local bao = {}
-- Workspace/sua-b-e: xoá mốc tạm, dựng lại (xoá rồi tạo) khung cửa kho + đèn cho S29.2 (đợt TG2). Toạ độ hệ làng.
local cu = workspace:FindFirstChild(TEN) if cu then cu:Destroy() end
do
	local W = CFrame.Angles(0, math.rad(45), 0)
	local f = Instance.new("Folder") f.Name = TEN
	local g = Instance.new("Model") g.Name = "KhungCuaKho"
	local nau = Color3.fromRGB(70, 42, 22)
	local function o(ten, sz, cf, mau, vl)
		local p = Instance.new("Part") p.Name = ten p.Anchored = true p.CanCollide = false p.CanQuery = false
		p.Size = sz p.CFrame = W * cf p.Color = mau or nau p.Material = vl or Enum.Material.Wood p.Parent = g return p
	end
	o("CotTrai", Vector3.new(.5, 8.6, .5), CFrame.new(-43.85, 8.3, -652.25))
	o("CotPhai", Vector3.new(.5, 8.6, .5), CFrame.new(-43.85, 8.3, -645.75))
	o("DaTren", Vector3.new(.5, .5, 7), CFrame.new(-43.85, 12.35, -649))
	o("Nguong", Vector3.new(.6, .25, 7), CFrame.new(-43.85, 4.1, -649))
	for i, y in {5.5, 10.5} do o("BanLe" .. i, Vector3.new(.2, .25, 1.2), CFrame.new(-43.9, y, -651.3), Color3.fromRGB(40, 40, 40), Enum.Material.Metal) end
	o("NepCheo", Vector3.new(.15, .3, 6.9), CFrame.new(-43.95, 8, -649) * CFrame.Angles(math.rad(-48), 0, 0), Color3.fromRGB(95, 60, 32))
	o("TayNam", Vector3.new(.3, .5, .3), CFrame.new(-43.85, 8, -646.6), Color3.fromRGB(200, 160, 60), Enum.Material.Metal)
	g.Parent = f
	local d = Instance.new("Part") d.Name = "DenKho" d.Anchored = true d.CanCollide = false d.CanQuery = false d.CastShadow = false
	d.Transparency = 1 d.Size = Vector3.new(.2, .2, .2) d.CFrame = W * CFrame.new(-38, 12, -648)
	local l = Instance.new("PointLight") l.Brightness = 2.2 l.Range = 18 l.Color = Color3.fromRGB(255, 225, 180) l.Shadows = false l.Parent = d
	d.Parent = f
	f.Parent = workspace
	table.insert(bao, "Workspace/" .. TEN .. ": KhungCuaKho + DenKho")
end
local function luau(v)
	if type(v) == "table" then
		local l = {}
		if #v > 0 then for _, x in v do table.insert(l, luau(x)) end return "{" .. table.concat(l, ",") .. "}" end
		for k, x in v do table.insert(l, '["' .. k .. '"]=' .. luau(x)) end
		table.sort(l) return "{" .. table.concat(l, ",\n") .. "}"
	elseif type(v) == "string" then return string.format("%q", v) end
	return tostring(v)
end
local m = RS:FindFirstChild("BTV32_Cam")
if not m then table.insert(bao, "THIEU ReplicatedStorage.BTV32_Cam") elseif next(CAM) then
	local src = m.Source
	for id, cam in CAM do
		local a = src:find('%["' .. id:gsub("%.", "%%.") .. '"%]={')
		if not a then table.insert(bao, "THIEU Cam " .. id) else
			local i = src:find("{", a, true) local j, sau = i, 0
			repeat local ch = src:sub(j, j) if ch == "{" then sau += 1 elseif ch == "}" then sau -= 1 end j += 1 until sau == 0
			src = src:sub(1, i - 1) .. luau(cam) .. src:sub(j)
			table.insert(bao, "Cam " .. id)
		end
	end
	if src ~= m.Source then m.Source = src end
end
local s = RS:FindFirstChild("BTV32_ShotList")
if not s then table.insert(bao, "THIEU ReplicatedStorage.BTV32_ShotList") elseif next(MAT) then
	local src = s.Source
	for id, ma in MAT do
		local a, b = src:find('{%["id"%]="' .. id:gsub("%.", "%%.") .. '",[^\n]*')
		if not a then table.insert(bao, "THIEU shot " .. id) else
			local dong = src:sub(a, b)
			local g0, g1 = dong:find('%["G"%]={.-}}')
			if not g0 then table.insert(bao, "THIEU G o shot " .. id) else
				local seg = dong:sub(g0, g1):gsub('%["mat"%]="%d+"', '["mat"]="' .. ma .. '"')
				src = src:sub(1, a - 1) .. dong:sub(1, g0 - 1) .. seg .. dong:sub(g1 + 1) .. src:sub(b + 1)
				table.insert(bao, "Mat G " .. id .. "=" .. ma)
			end
		end
	end
	if src ~= s.Source then s.Source = src end
end

local s2 = RS:FindFirstChild("BTV32_ShotList")
if s2 then
	local src = s2.Source
	for _, x in SL_SUA do
		local a, b = src:find('{%["id"%]="' .. x[1]:gsub("%.", "%%.") .. '",[^\n]*')
		if not a then table.insert(bao, "THIEU shot " .. x[1]) else
			local dong = src:sub(a, b)
			local i = dong:find(x[2], 1, true)
			if i then dong = dong:sub(1, i - 1) .. x[3] .. dong:sub(i + #x[2]) src = src:sub(1, a - 1) .. dong .. src:sub(b + 1) table.insert(bao, "SL " .. x[1] .. " doi")
			elseif dong:find(x[3], 1, true) then table.insert(bao, "SL " .. x[1] .. " da co")
			else table.insert(bao, "SL " .. x[1] .. " KHONG KHOP") end
		end
	end
	if src ~= s2.Source then s2.Source = src end
end

-- S37.1: mồi rơi trúng đá (Terrain) → dời điểm rơi ra nước z -0.6 → -5 trong DC["37.1"] của máy diễn (đồ dùng chung).
local md = RS:FindFirstChild("BTV32_MayDien")
if not md then table.insert(bao, "THIEU ReplicatedStorage.BTV32_MayDien") else
	local src = md.Source
	local a, b = src:find('DC%["37.1"%] = function[^\n]*')
	if not a then table.insert(bao, "THIEU DC 37.1") else
		local moi, n = src:sub(a, b):gsub(", %-%.6%)", ", -5)")
		if n > 0 then md.Source = src:sub(1, a - 1) .. moi .. src:sub(b + 1) end
		table.insert(bao, "MayDien 37.1 moi z-5 (" .. n .. " cho)")
	end
end
-- S51.1 (#95, đợt TG2): bóng bố câu đêm chồng mờ. Máy diễn gán DC["51.1"] = dây câu trong vòng lặp 50.1–54.1,
-- nên chèn NGAY SAU vòng lặp đó, bọc hàm cũ (vẫn vẽ dây câu) rồi vẽ bóng bằng o() (tự dọn theo shot).
if md then -- dọn bản chèn sai chỗ (lần đầu, chèn sau DC 11.1 nên bị ghi đè)
	local src = md.Source
	local a = src:find('\nDC["51.1"] = function(t, d, k) local tr', 1, true)
	if a then local e = src:find("\n", a + 1, true) or #src md.Source = src:sub(1, a - 1) .. src:sub(e) table.insert(bao, "MayDien bo ban chen cu 51.1") end
end
if md and not md.Source:find("BongBo_", 1, true) then
	local src = md.Source
	local a, b = src:find('do DC%[id%] = function%(t, d, k, q%) dayCa%(q%) end end')
	if a then
		local dong = '\ndo local cu51 = DC["51.1"] DC["51.1"] = function(t, d, k, q) if cu51 then cu51(t, d, k, q) end local tr = 1 - .65 * math.clamp(k * 2.5, 0, 1) * math.clamp((1 - k) * 5, 0, 1) local mau, s = rgb(25, 40, 95), 1.3 local goc = CF(vw(8.6, 3.6, 9)) * W * CFrame.Angles(0, math.rad(215), 0) local function b(ten, sz, x, y, z, rx, rz, h) local p = o("BongBo_" .. ten, sz * s, mau, goc * CF(x * s, y * s, z * s) * CFrame.Angles(rx or 0, 0, rz or 0), h) p.Transparency = tr p.CastShadow = false p.Material = Enum.Material.SmoothPlastic end b("Than", V(1.7, 2.3, .9), 0, 2.6, 0) b("Dau", V(1.4, 1.4, 1.4), 0, 4.5, 0, 0, 0, Enum.PartType.Ball) b("Mu", V(.2, 2.4, 2.4), 0, 5.15, 0, 0, math.rad(90), Enum.PartType.Cylinder) b("ChanT", V(.7, 1.5, .7), -.45, .75, 0) b("ChanP", V(.7, 1.5, .7), .45, .75, 0) b("Tay", V(.5, .5, 1.6), .6, 3.2, -.8) b("Can", V(.14, .14, 7), .7, 4.6, -4, math.rad(25)) b("Day", V(.05, 3.5, .05), .7, 4.4, -7.2) end end'
		md.Source = src:sub(1, b) .. dong .. src:sub(b + 1)
		table.insert(bao, "MayDien DC 51.1 bong bo: them")
	else table.insert(bao, "THIEU vong DC dayCa 50.1-54.1 (cho chen 51.1)") end
elseif md then table.insert(bao, "MayDien DC 51.1: da co") end
return TEN .. ": " .. table.concat(bao, " · ")
