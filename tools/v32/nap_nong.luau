-- nap_nong.luau (V3.2 làn sửa nhanh): nạp lại CHỈ module có nguồn khác đĩa, kèm module phụ thuộc; khoá an toàn bằng băm fnv1a32.
-- Gọi: N("nap_nong.luau")(cfg [, {ep = true}]) với cfg = JSON /cfg của tools/v32/may_chu_v32.py.
-- So băm NGUỒN ĐANG CÓ TRONG STUDIO (không tin thuộc tính ghi trước) với băm tệp trên đĩa; sau khi nạp so lại, lệch thì báo LOI.
-- Trả { doi = {module đổi}, nap = {module nạp lại}, lam_moi = {...}, giay = s, loi = nil|chuỗi }
return function(cfg, tuy)
	tuy = tuy or {}
	local H, RS = game:GetService("HttpService"), game:GetService("ReplicatedStorage")
	local GOC = "http://127.0.0.1:" .. tostring(cfg.cong or 8897) .. "/"
	local t0 = os.clock()
	local function fnv(s)
		s = s:gsub("\r\n", "\n")
		local h = 2166136261
		local n = #s
		for i = 1, n, 4096 do
			local b = { string.byte(s, i, math.min(i + 4095, n)) }
			for _, x in b do
				h = bit32.bxor(h, x)
				h = (bit32.lshift(h, 24) + h * 403) % 4294967296
			end
		end
		return h
	end
	local function tim(m) return RS:FindFirstChild(m.cha) and RS[m.cha]:FindFirstChild(m.ten) end
	local bam = H:JSONDecode(H:GetAsync(GOC .. "bam", true))
	local doi, can = {}, {}
	for _, m in cfg.module do
		local x = tim(m)
		if not x then return { loi = "thiếu module " .. m.cha .. "/" .. m.ten } end
		if tuy.ep or fnv(x.Source) ~= bam[m.ten] then table.insert(doi, m.ten) can[m.ten] = "doi" end
	end
	-- lan phụ thuộc ngược: A phụ thuộc B, B nạp lại thì A cũng nạp lại (A giữ require cũ của B)
	local lap = true
	while lap do
		lap = false
		for a, ds in cfg.phu_thuoc or {} do
			if not can[a] then
				for _, b in ds do if can[b] then can[a] = "phu" lap = true break end end
			end
		end
	end
	local nap = {}
	for _, m in cfg.module do
		local ly = can[m.ten]
		if ly then
			local x = tim(m)
			local n = x:Clone()
			if ly == "doi" then n.Source = H:GetAsync(GOC .. "tep/" .. m.ten, true) end
			local p = x.Parent
			x:Destroy()
			n.Parent = p
			table.insert(nap, m.ten)
		end
	end
	local lm = {}
	if #nap > 0 then
		for _, duong in cfg.lam_moi or {} do
			local a, b = duong:match("^(.-)/(.+)$")
			local x = RS:FindFirstChild(a) and RS[a]:FindFirstChild(b)
			if x then local n = x:Clone() local p = x.Parent x:Destroy() n.Parent = p table.insert(lm, duong) end
		end
	end
	-- kiểm lại sau nạp: nguồn trong Studio phải trùng băm đĩa
	local loi
	for _, m in cfg.module do
		if fnv(tim(m).Source) ~= bam[m.ten] then loi = (loi or "băm lệch sau nạp:") .. " " .. m.ten end
	end
	_G.V32_BAM = bam
	return { doi = doi, nap = nap, lam_moi = lm, giay = math.round((os.clock() - t0) * 1000) / 1000, loi = loi }
end
