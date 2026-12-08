--[[ do_b0.luau: số đo Bước 0 trong Studio Edit -> chuỗi JSON. CHƯA THỬ STUDIO.
Lưu vào <tập>/b0/do/do_b0.json (kiem_b0.py đọc). Vật chuyển từ bản cũ: chạy một lần TRƯỚC khi chuyển với
_G.DO_B0.chi_vat = true, lưu thành <tập>/b0/do/vat_truoc.json; sau khi chuyển chạy đủ, kiem_b0 so hai bản.
Cấu hình _G.DO_B0 = {
  vat = {"workspace.XE.SIEU_XE", "ServerStorage.MAU"}   -- đường tên vật chuyển (đọc từ chot_truoc_dung.md / tap.json của tập)
  r6 = Model R6 mẫu (dựng thử: đếm khối, đổi mặt, chạy 1 động tác, xoá)
  doi_mat = function(model) return true/false end        -- hàm đổi mặt của bộ mặt TFE trong place
  dong_tac = ModuleScript kho động tác (đếm khoá)        ; chay_dong_tac = function(model) return true/false end
  dem_ma = function(tuoi) return so_ma_dat end           -- số mã TFE dặt được (TFE.dat trả true) cho nhóm tuổi
  tuoi = {"tre-em","nguoi-tre","trung-nien","cao-tuoi"}, ma_clip = function() return so_clip end
}
]]
return function()
	local H = game:GetService("HttpService")
	local C = _G.DO_B0 or {}
	local out = {luc = os.time(), place = game.Name}
	local function tim(duong)
		local o = game
		for p in string.gmatch(duong, "[^%.]+") do
			if o == game then
				local ok, s = pcall(function() return game:GetService(p) end)
				o = ok and s or game:FindFirstChild(p)
			else
				o = o and o:FindFirstChild(p)
			end
			if not o then return nil end
		end
		return o
	end
	local function v3(v) return {math.floor(v.X * 1000 + .5) / 1000, math.floor(v.Y * 1000 + .5) / 1000, math.floor(v.Z * 1000 + .5) / 1000} end
	local function bam(o)
		local t = {}
		for _, d in o:GetDescendants() do
			table.insert(t, d.ClassName .. ":" .. d.Name .. ":" .. (d:IsA("MeshPart") and d.MeshId or ""))
		end
		table.sort(t)
		local h = 0
		for _, s in t do for i = 1, #s do h = (h * 31 + s:byte(i)) % 2147483647 end end
		return h
	end
	out.vat = {}
	for _, d in C.vat or {} do
		local o = tim(d)
		if o then
			local ok, pv = pcall(function() return o:GetPivot().Position end)
			out.vat[d] = {n = #o:GetDescendants(), pivot = ok and v3(pv) or nil, bam = bam(o)}
		else
			out.vat[d] = {n = -1}
		end
	end
	if C.chi_vat then return H:JSONEncode(out) end
	-- khối đỏ 4x4x4 tại (0,5,0): kiểm kết nối rồi xoá
	local p = Instance.new("Part")
	p.Size = Vector3.new(4, 4, 4) p.Position = Vector3.new(0, 5, 0) p.Color = Color3.new(1, 0, 0) p.Anchored = true p.Name = "B0_KET_NOI" p.Parent = workspace
	out.ket_noi = {tao = p.Parent == workspace}
	p:Destroy()
	out.ket_noi.da_xoa = workspace:FindFirstChild("B0_KET_NOI") == nil
	out.workspace = {}
	for _, c in workspace:GetChildren() do table.insert(out.workspace, c.Name) end
	-- R6 dựng thử
	if C.r6 then
		local m = C.r6:Clone()
		m.Parent = workspace
		local khoi = 0
		for _, n in {"Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg"} do if m:FindFirstChild(n) then khoi += 1 end end
		out.r6 = {khoi = khoi}
		out.r6.doi_mat = C.doi_mat and select(2, pcall(C.doi_mat, m)) == true or false
		out.r6.dong_tac = C.chay_dong_tac and select(2, pcall(C.chay_dong_tac, m)) == true or false
		m:Destroy()
		out.r6.da_xoa = m.Parent == nil
	end
	if C.dong_tac then
		local ok, K = pcall(require, C.dong_tac:Clone())
		local n = 0
		if ok and type(K) == "table" then for _ in (K.DS or K.ds or K) do n += 1 end end
		out.dong_tac = n
	end
	if C.dem_ma then
		out.tfe = {theo_tuoi = {}}
		for _, t in C.tuoi or {"tre-em", "nguoi-tre", "trung-nien", "cao-tuoi"} do
			local ok, n = pcall(C.dem_ma, t)
			out.tfe.theo_tuoi[t] = ok and n or -1
		end
		if C.ma_clip then out.tfe.ma_clip = select(2, pcall(C.ma_clip)) end
	end
	return H:JSONEncode(out)
end
