-- ap_dung.luau — phiên bao-b0-vfx (VFX Bước 0, BẢO TEST V3.2). SINH TỰ ĐỘNG bởi bao_test_v32/b0/vfx/sinh_ap_dung.py — không sửa tay.
-- Chạy bằng execute_luau trên BẢN RIÊNG (không chạy trên master trừ phiên gộp). Idempotent: xoá BAO_B0_VFX cũ rồi dựng lại.
-- Tạo: workspace.BAO_B0_VFX (Host + Script ChayVFX), ReplicatedStorage.BAO_B0_VFX (ModuleScript VFX + StringValue Data).
-- Vật dùng chung: CHỈ ĐỌC, trừ vá shot 37.1 ở cuối file (BTV32_MayDien DC["37.1"] + BTV32_Cam["37.1"]). Không sửa Show/Lighting.
-- Xem ở Edit: MayDien.xem(id, ts) rồi require(RS.BAO_B0_VFX.VFX:Clone()).xemShot(id, ts)
local RS = game:GetService("ReplicatedStorage")
local TEN = "BAO_B0_VFX"
for _, c in { workspace, RS } do local o = c:FindFirstChild(TEN) if o then o:Destroy() end end
local G = Instance.new("Folder") G.Name = TEN G.Parent = workspace
local R = Instance.new("Folder") R.Name = TEN R.Parent = RS
local m = Instance.new("ModuleScript") m.Name = "VFX"
m.Source = [==[-- BAO_B0_VFX/VFX (ModuleScript) — lớp VFX Bước 0, chạy theo giờ phim. Nguồn: bao_test_v32/b0/vfx/vfx_runtime.luau
-- Dữ liệu: StringValue "Data" con (JSON sinh từ dope_sheet_vfx.json + neo_vfx.py). KHÔNG sửa vật dùng chung: chỉ ĐỌC vị trí
-- diễn viên (BTV32_DienVien), đạo cụ (BTV32_DaoCu6, BTV32_KhoiXam), camera; mọi thứ tạo ra nằm trong workspace.BAO_B0_VFX.
--   VFX.dung()          tạo host phát (idempotent)
--   VFX.xem(giay)       xem tĩnh ở Edit (sau MayDien.xem): nổ lại các khoá trong 0,5 s trước giay
--   VFX.capNhat(giay)   chạy liên tục (Play): nổ khi giờ phim vượt qua khoá
local HS = game:GetService("HttpService")
local V, CF = Vector3.new, CFrame.new
local W = CFrame.Angles(0, math.rad(45), 0)
local function vw(t) return W * V(t[1], t[2], t[3]) end
local M = { D = HS:JSONDecode(script:WaitForChild("Data").Value), bao = {}, goc = {} }
local XA = CF(0, -900, 0)
local function C3(t) return Color3.fromRGB(t[1], t[2], t[3]) end
local function NS(a, b) return NumberSequence.new(a, b) end
local function NR(a, b) return NumberRange.new(a, b or a) end
local TEX = { -- thay bằng asset ảnh riêng khi A/B (ghi id vào manifest)
	giot = "rbxasset://textures/particles/sparkles_main.dds",
	khoi = "rbxasset://textures/particles/smoke_main.dds",
}
local NUOC = { 225, 242, 255 }

-- mẫu hạt: hàm(e, co, mauNuoc)
local PRE = {}
PRE.M1 = function(e, c, n) e.Texture = TEX.khoi e.EmissionDirection = Enum.NormalId.Top e.SpreadAngle = Vector2.new(20, 20)
	e.Speed = NR(18 * c ^ .5, 30 * c ^ .5) e.Acceleration = V(0, -90, 0) e.Drag = 1 e.Lifetime = NR(.4, .8)
	e.Size = NS(.7 * c, .15 * c) e.Transparency = NS(0, 1) e.Color = ColorSequence.new(C3(n)) e.LightEmission = .3 end
PRE.M11 = function(e, c, n) PRE.M1(e, c, n) e.SpreadAngle = Vector2.new(70, 20) e.Speed = NR(6 * c ^ .5, 14 * c ^ .5) end
PRE.M2 = function(e, c, n) e.Texture = TEX.khoi e.Speed = NR(0, 2) e.Acceleration = V(0, -60, 0) e.Lifetime = NR(.6, 1.2)
	e.Size = NS(.5 * c ^ .5, .25 * c ^ .5) e.Transparency = NS(0, .7) e.LightEmission = .3 e.Color = ColorSequence.new(C3(n)) e.ZOffset = .5 end
PRE.M4 = function(e, c, n) e.Texture = TEX.khoi e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	e.EmissionDirection = Enum.NormalId.Top e.Speed = NR(.3, 1) e.Lifetime = NR(1.5, 3) e.Size = NS(1 * c, 3 * c)
	e.Transparency = NS(.2, 1) e.Color = ColorSequence.new(Color3.fromRGB(245, 250, 255)) e.Rotation = NR(0, 360) end
PRE.M5 = function(e, c) e.Texture = TEX.giot e.EmissionDirection = Enum.NormalId.Top e.Speed = NR(2, 6) e.Lifetime = NR(.6, 1.4)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, .2 * c), NumberSequenceKeypoint.new(.94, .8 * c), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NS(.2, .4) e.Color = ColorSequence.new(Color3.fromRGB(200, 235, 240)) e.LightEmission = .3 e.SpreadAngle = Vector2.new(25, 25) end
PRE.M6 = function(e, c, n) e.Texture = TEX.khoi e.EmissionDirection = Enum.NormalId.Bottom e.Speed = NR(4, 8) e.Acceleration = V(0, -80, 0)
	e.Lifetime = NR(.5, 1) e.Size = NS(.6 * c ^ .5, .2 * c ^ .5) e.Transparency = NS(.15, 1) e.Color = ColorSequence.new(C3(n)) e.SpreadAngle = Vector2.new(30, 30) end
PRE.M8 = function(e, c) e.Texture = TEX.khoi e.EmissionDirection = Enum.NormalId.Top e.SpreadAngle = Vector2.new(60, 60)
	e.Speed = NR(2, 5) e.Drag = 3 e.Lifetime = NR(.8, 1.5) e.Size = NS(1.3 * c, 4.5 * c) e.Transparency = NS(.15, 1)
	e.Color = ColorSequence.new(Color3.fromRGB(170, 150, 120)) e.Rotation = NR(0, 360) e.RotSpeed = NR(-30, 30) end
PRE.M9 = function(e, c) e.Texture = TEX.khoi e.Speed = NR(.8, 1.2) e.Lifetime = NR(2, 2.5) e.Size = NS(.4 * c, 2 * c)
	e.Color = ColorSequence.new(Color3.fromRGB(255, 230, 170), Color3.fromRGB(200, 170, 230)) e.Transparency = NS(.5, 1)
	e.LightEmission = .4 e.Acceleration = V(0, .6, 0) e.RotSpeed = NR(-40, 40) end
PRE.M12 = function(e, c) e.Texture = TEX.khoi e.Speed = NR(10, 20) e.Acceleration = V(0, -90, 0) e.RotSpeed = NR(-300, 300)
	e.Lifetime = NR(.8, 1.2) e.Size = NS(.5 * c, .3 * c) e.Color = ColorSequence.new(Color3.fromRGB(150, 105, 60)) e.SpreadAngle = Vector2.new(80, 80) end
PRE.M13 = function(e, c) e.Texture = TEX.khoi e.Speed = NR(0, .3) e.Acceleration = V(0, -3, 0) e.Lifetime = NR(.8, 1) e.LockedToPart = true
	e.Size = NS(.18, .12) e.Transparency = NS(.15, 1) e.Color = ColorSequence.new(Color3.fromRGB(230, 245, 255)) e.SpreadAngle = Vector2.new(180, 180) end
PRE.M15 = function(e, c) e.Texture = TEX.giot e.Speed = NR(4, 8) e.Lifetime = NR(.3, .5) e.Size = NS(.3 * c, .08) e.LightEmission = 1 e.SpreadAngle = Vector2.new(90, 90)
	e.Color = ColorSequence.new(Color3.fromRGB(245, 240, 225)) e.Transparency = NS(0, 1) end
local HAT = {} for k in PRE do HAT[k] = true end
-- 26/11: ghi đè thông số hạt theo đặc tả (cỡ thật, không phóng theo khoảng cách)
local function DAT(e, d)
	if d.Size then e.Size = NS(d.Size[1], d.Size[2]) end
	if d.Speed then e.Speed = NR(d.Speed[1], d.Speed[2]) end
	if d.Acc then e.Acceleration = V(0, d.Acc, 0) end
	if d.Life then e.Lifetime = NR(d.Life[1], d.Life[2]) end
	if d.Spread then e.SpreadAngle = Vector2.new(d.Spread, d.Spread) end
	if d.Trans then e.Transparency = NS(d.Trans[1], d.Trans[2]) end
	if d.Drag then e.Drag = d.Drag end
	if d.Mau then e.Color = ColorSequence.new(C3(d.Mau), C3(d.Mau2 or d.Mau)) end
	if d.Light then e.LightEmission = d.Light end
end
local function cacE(F, tr, nh, m) -- mọi emitter của mẫu m: chính + vòng khói (VH*)
	local t = {} local e = nh:FindFirstChild(m) if e then table.insert(t, e) end
	for _, a in nh:GetChildren() do if a:IsA("Attachment") and a.Name:sub(1, 2) == "VH" then local x = a:FindFirstChild(m) if x then table.insert(t, x) end end end
	return t
end

local F -- workspace.BAO_B0_VFX.Host
local function pr(ten, cha, size)
	local p = cha:FindFirstChild(ten) if p then return p end
	p = Instance.new("Part") p.Name = ten p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false
	p.CastShadow = false p.Transparency = 1 p.Size = size or V(.2, .2, .2) p.CFrame = XA p.Parent = cha return p
end
local function tim(ten)
	for _, n in { "BTV32_DaoCu6", "BTV32_KhoiXam" } do local f = workspace:FindFirstChild(n) local p = f and (f:FindFirstChild(ten) or f:FindFirstChild(ten, true)) if p and p:IsA("BasePart") then return p end end -- ưu tiên con trực tiếp (26/11: tránh "Luoc" trong model LuocDung)
end
local function phan(ma, ten) local f = workspace:FindFirstChild("BTV32_DienVien") local m = f and f:FindFirstChild(ma) local p = m and m:FindFirstChild(ten, true) return p and p:IsA("BasePart") and p or nil end
local function bao(s) if not M.bao[s] then M.bao[s] = true warn("BAO_B0_VFX: " .. s) end end
local function off(p, o) return (p.CFrame * CF(o and o[1] or 0, o and o[2] or 0, o and o[3] or 0)).Position end

local function vitri(tr, neo, k)
	local t = neo[1]
	if t == "vw" then return vw({ neo[2], neo[3], neo[4] })
	elseif t == "vung" then return vw({ neo[2], neo[3], neo[4] })
	elseif t == "cam" then return (workspace.CurrentCamera.CFrame * CF(neo[2], neo[3], neo[4])).Position
	elseif t == "rig" then local p = phan(neo[2], neo[3]) if p then return off(p, neo[4]) end
	elseif t == "got" then local a, b = phan(neo[2], "Left Leg"), phan(neo[2], "Right Leg")
		if a and b then return (off(a, { 0, -a.Size.Y / 2, 0 }) + off(b, { 0, -b.Size.Y / 2, 0 })) / 2 end
	elseif t == "ngon" then local f = workspace:FindFirstChild("BTV32_DienVien") local m = f and f:FindFirstChild(neo[2]) local c = m and m:FindFirstChild("CanCau", true)
		if c and c:IsA("BasePart") then return (c.CFrame * CF(c.Size.X / 2, 0, 0)).Position end
	elseif t == "vat" then local p = tim(neo[2]) if p then return off(p, neo[3]) end
	elseif t == "duong" then local kk = math.clamp(k, 0, 1) return vw(neo[2]):Lerp(vw(neo[3]), kk) + V(0, neo[4] * 4 * kk * (1 - kk), 0)
	end
	if tr.du then return vw(tr.du) end
	bao(tr.id .. ": không thấy neo " .. HS:JSONEncode(neo)) return nil
end

-- vòng gợn: 16 đoạn mỗi vòng, 4 vòng/track (tất định theo giờ)
local SEG, VMAX = 16, 4
local function vong(host, i, tam, r, a, day, seg)
	seg = seg or SEG
	for j = 1, seg do
		local p = pr("V" .. i .. "_" .. j, host, V(1, .05, .14))
		if not tam then p.CFrame = XA else
			local g = (j - .5) / seg * math.pi * 2 local d = 2 * math.pi * r / seg
			p.Size = V(d * 1.05, .05, day or math.max(.08, .14 * r ^ .4)) p.Color = Color3.fromRGB(235, 248, 255) p.Material = Enum.Material.SmoothPlastic
			p.Transparency = a p.CFrame = CF(tam + V(math.cos(g) * r, .05, math.sin(g) * r)) * CFrame.Angles(0, -g + math.pi / 2, 0)
		end
	end
end
local function vet(host, i, a, b)
	local p = pr("Vet" .. i, host, V(.25, .05, 1))
	if not a or (b - a).Magnitude < .05 then p.CFrame = XA return end
	p.Transparency = .15 p.Color = Color3.fromRGB(80, 66, 52) p.Material = Enum.Material.SmoothPlastic
	p.Size = V(.28, .05, (b - a).Magnitude) p.CFrame = CFrame.lookAt((a + b) / 2, b)
end

function M.dung()
	local G = workspace:FindFirstChild("BAO_B0_VFX") or Instance.new("Folder") G.Name = "BAO_B0_VFX" G.Parent = workspace
	local h0 = G:FindFirstChild("Host") if h0 then h0:Destroy() end
	F = Instance.new("Folder") F.Name = "Host" F.Parent = G
	local n = 0
	for _, tr in M.D.tracks do
		local host = pr(tr.track, F)
		for _, m in tr.mau do
			local nh = (tr.rieng and tr.rieng[m]) and pr(tr.track .. "_" .. m, F) or host
			if HAT[m] then
				local e = Instance.new("ParticleEmitter") e.Name = m e.Enabled = false e.Rate = (tr.r and tr.r[m]) or 0
				PRE[m](e, tr.co or 1, tr.mau_nuoc or NUOC) if tr.dat and tr.dat[m] then DAT(e, tr.dat[m]) end e.Parent = nh n += 1
				if tr.vong_hat and tr.vong_hat[m] then local rr, c = tr.vong_hat[m][1], tr.vong_hat[m][2]
					for i = 1, c do local a = Instance.new("Attachment") a.Name = "VH" .. i local g = i / c * math.pi * 2 a.Position = V(math.cos(g) * rr, math.sin(g) * rr, 0) a.Parent = nh e:Clone().Parent = a n += 1 end
					e.Rate = 0 end
				if tr.diem and tr.diem[m] then for i = 1, #tr.diem[m] do e:Clone().Parent = pr(tr.track .. "_" .. m .. "_" .. i, F) n += 1 end end
				if m == "M13" or m == "M4" and tr.neo[1] == "vung" then nh.Size = V(1, .1, 1) end
			elseif m == "M10" then
				local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment") a0.Name = "A0" a1.Name = "A1" a1.Position = V(0, .25, 0) a0.Parent = nh a1.Parent = nh
				local t = Instance.new("Trail") t.Attachment0 = a0 t.Attachment1 = a1 t.Lifetime = .6 t.FaceCamera = true t.LightEmission = 1
				t.Color = ColorSequence.new(Color3.fromRGB(255, 245, 200)) t.WidthScale = NS(1, 0) t.Transparency = NS(.1, 1) t.Enabled = false t.Parent = nh
				if tr.neo[1] == "duong" then -- vệt tĩnh cho ảnh Edit: Beam đoạn cung vừa bay qua
					local b0, b1 = pr(tr.track .. "_B0", F), pr(tr.track .. "_B1", F)
					local x0, x1 = Instance.new("Attachment", b0), Instance.new("Attachment", b1)
					local bm = Instance.new("Beam") bm.Name = "VetBay" bm.Attachment0 = x0 bm.Attachment1 = x1 bm.Width0 = .1 bm.Width1 = .9 bm.FaceCamera = true
					bm.LightEmission = 1 bm.Color = ColorSequence.new(Color3.fromRGB(255, 245, 200)) bm.Transparency = NS(1, .1) bm.Enabled = false bm.Parent = b0
				end
			end
		end
		if tr.diem then for m, ds in tr.diem do if not HAT[m] then for i = 1, #ds do pr(tr.track .. "_" .. m .. "_" .. i, F) end end end end
		if tr.loe or tr.den_sang then local l = Instance.new("PointLight") l.Name = "Den" l.Color = Color3.fromRGB(255, 210, 140) l.Range = 12 l.Brightness = 0 l.Parent = host end
		if table.find(tr.mau, "M14") then local d = pr(tr.track .. "_Sam", F) d.Shape = Enum.PartType.Cylinder d.Color = Color3.fromRGB(10, 20, 30) d.Material = Enum.Material.SmoothPlastic end
	end
	return n
end

local truoc -- giờ lần cập nhật trước (Play)
local function chay(giay, tinh)
	if not F then local G = workspace:FindFirstChild("BAO_B0_VFX") F = G and G:FindFirstChild("Host") if not F then M.dung() end end
	for _, tr in M.D.tracks do
		local host = F:FindFirstChild(tr.track) if not host then continue end
		local dai = tr.den - tr.tu
		local k = (giay - tr.tu) / dai
		local trong = giay >= tr.tu and giay <= tr.den
		local gan = giay >= tr.tu - .1 and giay <= tr.den + 2
		if not gan then
			if host:GetAttribute("Bat") then
				for _, h in F:GetChildren() do
					if h.Name == tr.track or h.Name:sub(1, #tr.track + 1) == tr.track .. "_" then
						if h.Name:sub(-4) == "_Sam" then h.CFrame = XA end
						for _, x in h:GetDescendants() do
							if x:IsA("ParticleEmitter") or x:IsA("Trail") or x:IsA("Beam") then x.Enabled = false
							elseif x:IsA("BasePart") then x.CFrame = XA end
						end
					end
				end
				host:SetAttribute("Bat", false) tr.vetA = nil
			end
			continue
		end
		if not host:GetAttribute("Bat") or tinh then local hp = vitri(tr, tr.neo, 0) if hp then local k2 = math.clamp((hp - workspace.CurrentCamera.CFrame.Position).Magnitude / 14, 1, 4) for _, h in F:GetChildren() do if h.Name == tr.track or h.Name:sub(1, #tr.track + 1) == tr.track .. "_" then for _, x in h:GetChildren() do if x:IsA("ParticleEmitter") and not (tr.dat and tr.dat[x.Name] and tr.dat[x.Name].Size) then M.goc[x] = M.goc[x] or x.Size local ks = {} for _, q in M.goc[x].Keypoints do table.insert(ks, NumberSequenceKeypoint.new(q.Time, q.Value * k2, q.Envelope * k2)) end x.Size = NumberSequence.new(ks) end end end end end end -- 26/11: phóng cỡ hạt theo khoảng cách máy (k = d/14, 1..4)
		host:SetAttribute("Bat", true)
		local kn = k
		if tr.k_tu then kn = (k - tr.k_tu) / ((tr.k_den or 1) - tr.k_tu) end
		local pos = vitri(tr, tr.neo, kn)
		if pos then host.CFrame = tr.vong_hat and CFrame.lookAt(pos, workspace.CurrentCamera.CFrame.Position) or CF(pos) if tr.neo[1] == "vung" then host.Size = V(tr.neo[5], .1, tr.neo[6]) host.CFrame = CF(pos) * W end end
		-- các khoá nổ (không tính khoá ở cuối track)
		local no = {}
		for _, t in tr.khoa do
			if t < tr.den - .05 then
				if tinh then if giay - t >= 0 and giay - t < .5 then table.insert(no, t) end
				elseif truoc and t > truoc and t <= giay then table.insert(no, t) end
			end
		end
		local DS_ = {}
		for _, m in tr.mau do
			if tr.diem and tr.diem[m] then for i, q in tr.diem[m] do local h2 = F:FindFirstChild(tr.track .. "_" .. m .. "_" .. i) if h2 then local p2 = vw(q) h2.CFrame = CF(p2) table.insert(DS_, { m, h2, p2 }) end end
			else table.insert(DS_, { m, nil, nil }) end
		end
		for _, it in DS_ do
			local m = it[1]
			local nh = host
			local rg = tr.rieng and tr.rieng[m]
			local pm = pos
			if it[2] then nh = it[2] pm = it[3] rg = nil end
			if rg then nh = F:FindFirstChild(tr.track .. "_" .. m) pm = vitri(tr, rg, kn) if nh and pm then nh.CFrame = CF(pm) if rg[1] == "vung" then nh.Size = V(rg[5], .1, rg[6]) nh.CFrame = CF(pm) * W end end end
			if HAT[m] and nh then
				for _, e in cacE(F, tr, nh, m) do
					e.Enabled = trong and e.Rate > 0 or false
					if tinh then e:Clear() end
					local nn = tr.n and tr.n[m]
					if nn and pm then for _ in no do e:Emit(nn) end end
					if tinh and e.Enabled then e:Emit(math.ceil(e.Rate * .6)) end -- ảnh tĩnh: bù hạt đang chảy
				end
			elseif m == "M3" and pm then
				local R = tr.R or 2 local i = 0
				for _, t in tr.khoa do if t < tr.den - .05 then
					for j = 0, 2 do local tu = giay - t - .25 * j local life = 1.2 + R * .05
						if tu >= 0 and tu < life and i < VMAX then i += 1 local s = tu / life vong(nh, i, V(pm.X, pm.Y, pm.Z), (R * (1 - .25 * j)) * (1 - (1 - s) ^ 2) + .2, (tr.vong_a or .3) + (1 - (tr.vong_a or .3)) * s, tr.day, tr.seg) end
					end
				end end
				for x = i + 1, VMAX do vong(nh, x, nil, nil, nil, nil, tr.seg) end
			elseif m == "M7" then
				local a, b
				if tr.vet then a = vw(tr.vet[1]) b = a:Lerp(vw(tr.vet[2]), tr.vet_giu and 1 or math.clamp(k, 0, 1))
				elseif pos then if not tr.vetA or tinh and k <= .02 then tr.vetA = pos end a, b = tr.vetA, pos end
				if a and giay <= tr.den + 1.5 then
					local d = (b - a) local ng = (d.Magnitude > .05 and d.Unit:Cross(V(0, 1, 0)) or V(1, 0, 0)) * .4
					vet(host, 1, a + ng, b + ng) vet(host, 2, a - ng, b - ng)
				else vet(host, 1) vet(host, 2) end
			elseif m == "M10" and nh then
				local t = nh:FindFirstChildOfClass("Trail") if t then t.Enabled = trong end
				local b0, b1 = F:FindFirstChild(tr.track .. "_B0"), F:FindFirstChild(tr.track .. "_B1")
				if b0 and b1 and tr.neo[1] == "duong" then
					local q0, q1 = vitri(tr, tr.neo, kn - .15), vitri(tr, tr.neo, kn)
					b0.CFrame = CF(q0) b1.CFrame = CF(q1) b0.VetBay.Enabled = trong and kn > 0
				end
			elseif m == "M14" and pos then
				local d = F:FindFirstChild(tr.track .. "_Sam")
				if d then local r = (tr.R or 6) * (.15 + .85 * math.clamp(k, 0, 1)) d.Size = V(.1, r * 2, r * 1.5) d.Transparency = trong and .55 or 1
					d.CFrame = CF(pos - V(0, .3, 0)) * W * CFrame.Angles(0, 0, math.rad(90)) end
			end
		end
		local l = host:FindFirstChild("Den")
		if l then
			if tr.den_sang then l.Brightness = trong and 1.5 or 0 l.Range = 6
			else local t1 = tr.khoa[1] or tr.tu local s = giay - t1 l.Brightness = (s >= 0 and s < .1) and 4 * (1 - s / .1) or 0 end
		end
	end
	truoc = giay
end
function M.capNhat(giay) chay(giay, false) end
function M.xem(giay) truoc = nil chay(giay, true) end
function M.xemShot(shotId, ts) local t0 = M.D.shot_t0[shotId] if t0 then M.xem(t0 + ts) else bao("không có shot " .. tostring(shotId)) end end
return M
]==]
local d = Instance.new("StringValue") d.Name = "Data"
d.Value = [==[{"fps":30,"tracks":[{"track":"VFX_N01","id":"N01","shot":"1.1","tu":0.0,"den":0.8,"khoa":[0.0,0.35,0.8],"mau":["M1","M13","M2"],"neo":["cam",0,-0.35,-2.2],"n":{"M1":60,"M13":6},"r":{"M2":10},"co":0.6,"dat":{"M1":{"Size":[0.06,0.02],"Speed":[3,6],"Acc":-25,"Life":[0.5,0.9],"Spread":50},"M13":{"Size":[0.07,0.05]},"M2":{"Size":[0.04,0.02]}}},{"track":"VFX_N02","id":"N02","shot":"1.2","tu":1.08,"den":2.52,"khoa":[1.08,1.38,1.58,1.78,1.98,2.18,2.38],"mau":["M4","M3","M1"],"neo":["vung",9.6,0.2,-43.7,26,8],"n":{"M1":15},"r":{"M4":40},"R":2.5,"co":1.2},{"track":"VFX_N03","id":"N03","shot":"1.3","tu":2.72,"den":3.53,"khoa":[2.72,3.02,3.37],"mau":["M6","M2","M1","M3"],"neo":["vat","CaNhay",[0,0,0]],"du":[8,0.2,-62],"rieng":{"M1":["vw",8,0.2,-62],"M3":["vw",8,0.2,-62]},"n":{"M1":80},"r":{"M6":120,"M2":30},"R":5,"co":2},{"track":"VFX_N15","id":"N15","shot":"2.2","tu":5.73,"den":7.4,"khoa":[5.73,6.53,7.4],"mau":["M6","M3","M4"],"neo":["vw",69,0.2,-22],"r":{"M6":150,"M4":30},"R":12,"co":3},{"track":"VFX_B01","id":"B01","shot":"6.2","tu":15.36,"den":15.86,"khoa":[15.36,15.51],"mau":["M15","M2"],"neo":["vw",9.3,10.8,-41.0],"n":{"M15":10,"M2":6}},{"track":"VFX_N04","id":"N04","shot":"7.2","tu":17.95,"den":18.55,"khoa":[17.95],"mau":["M2","M1"],"neo":["rig","D4","Right Arm",[0,-1.5,0]],"n":{"M1":20},"r":{"M2":6}},{"track":"VFX_N05","id":"N05","shot":"8.2","tu":20.54,"den":21.94,"khoa":[20.84,21.44],"mau":["M2","M4","M1"],"neo":["vat","SoiBun",[2.7,0,0]],"du":[-10,1,-14],"n":{"M1":12},"r":{"M2":8,"M4":15}},{"track":"VFX_B02","id":"B02","shot":"9.1","tu":23.31,"den":25.86,"khoa":[23.31,24.51],"mau":["M5","M2"],"neo":["rig","OC","Right Arm",[0,-1.2,0]],"n":{"M5":15},"r":{"M5":6,"M2":4}},{"track":"VFX_N06","id":"N06","shot":"10.2","tu":28.76,"den":30.06,"khoa":[28.76],"mau":["M1","M2","M8"],"neo":["vat","Ca_CanhXe",[0,-2,0]],"n":{"M1":40,"M8":8}},{"track":"VFX_N07","id":"N07","shot":"12.1","tu":33.31,"den":33.91,"khoa":[33.31],"mau":["M1","M2"],"neo":["vw",15.1,5.4,3.3],"n":{"M1":25,"M2":6},"co":0.6},{"track":"VFX_N08","id":"N08","shot":"16.3","tu":44.3,"den":45.11,"khoa":[44.3,44.43,44.55],"mau":["M6","M1","M2","M3"],"neo":["vw",-3,7.4,-643.4],"n":{"M1":40},"r":{"M6":200,"M2":10},"R":2},{"track":"VFX_K01","id":"K01","shot":"19.1","tu":49.19,"den":49.79,"khoa":[49.19],"mau":["M8"],"neo":["got","G"],"n":{"M8":10},"co":0.8},{"track":"VFX_K02","id":"K02","shot":"19.3","tu":51.12,"den":52.16,"khoa":[51.12,52.16],"mau":["M7","M8"],"neo":["got","G"],"r":{"M8":15}},{"track":"VFX_B03","id":"B03","shot":"22.1","tu":55.58,"den":56.65,"khoa":[55.58,56.65],"mau":["M8","M3"],"neo":["vung",-6.6,0.6,-6.7,24,14],"r":{"M8":8},"rieng":{"M3":["vw",-6.6,0.1,-6.7]},"R":1,"co":1.5},{"track":"VFX_N09","id":"N09","shot":"23.1","tu":57.45,"den":58.89,"khoa":[57.45],"mau":["M1","M2","M3"],"neo":["vw",-1.2,0.1,-8.1],"n":{"M1":30},"r":{"M2":10},"rieng":{"M2":["vat","Dep",[0,0,0]]},"R":1.5},{"track":"VFX_N10","id":"N10","shot":"24.1","tu":59.69,"den":60.58,"khoa":[59.69],"mau":["M1","M2","M3"],"neo":["vw",-1.2,0.1,-8.1],"n":{"M1":40},"r":{"M2":25},"R":1.8},{"track":"VFX_N11","id":"N11","shot":"25.1","tu":61.28,"den":62.13,"khoa":[61.28],"mau":["M1","M2","M3"],"neo":["vw",-1.2,0.1,-8.1],"n":{"M1":25},"r":{"M2":12},"rieng":{"M2":["vat","Bap",[0,0,0]]},"R":1.5},{"track":"VFX_B04","id":"B04","shot":"31.1","tu":78.61,"den":79.81,"khoa":[78.61,78.86],"mau":["M2","M3"],"neo":["vw",-103.0,24.65,94.4],"rieng":{"M2":["vw",-103.0,24.7,94.4]},"n":{"M2":3},"R":0.8,"co":0.5,"day":0.04,"seg":32,"vong_a":0.05,"dat":{"M2":{"Size":[0.12,0.06],"Speed":[2.5,3.5],"Spread":8,"Acc":-40,"Life":[0.25,0.35],"Trans":[0,0.3]}}},{"track":"VFX_B05","id":"B05","shot":"35.1","tu":87.26,"den":89.18,"khoa":[87.26,88.16],"mau":["M9"],"neo":["vw",-62.9,8.2,-659.5],"r":{"M9":8},"den_sang":true},{"track":"VFX_B06","id":"B06","shot":"35.2","tu":89.18,"den":90.34,"khoa":[89.18],"mau":["M9"],"neo":["rig","G","Head",[0,0,0]],"r":{"M9":4},"co":0.7,"vong_hat":{"M9":[1.5,12]},"dat":{"M9":{"Size":[0.6,1.4],"Trans":[0.25,1],"Speed":[0.2,0.4],"Life":[1.8,2.2],"Mau":[255,215,140],"Mau2":[190,150,230],"Light":0.1}}},{"track":"VFX_K03","id":"K03","shot":"36.1","tu":90.34,"den":91.38,"khoa":[90.34],"mau":["M8","M10"],"neo":["got","G"],"r":{"M8":10},"rieng":{"M10":["rig","G","Torso",[0,0,-0.8]]}},{"track":"VFX_Q02","id":"Q02","shot":"37.1","tu":91.58,"den":92.36,"khoa":[91.58],"mau":["M1","M3"],"neo":["vw",-16,-1.95,-3.0],"n":{"M1":40},"R":1.5,"co":0.6,"day":0.06,"vong_a":0.35,"seg":32,"dat":{"M1":{"Size":[0.14,0.06],"Speed":[11.5,15],"Spread":4,"Acc":-90,"Drag":0,"Life":[0.3,0.5],"Trans":[0,0.6],"Light":0.6,"Mau":[255,240,200],"Mau2":[255,215,140]}}},{"track":"VFX_Q03","id":"Q03","shot":"37.2","tu":92.56,"den":93.64,"khoa":[92.56,93.64],"mau":["M5","M4","M14"],"neo":["vw",-9.8,0.1,6.4],"r":{"M5":80,"M4":30},"R":8,"co":1.5},{"track":"VFX_Q04","id":"Q04","shot":"38.1","tu":93.64,"den":94.88,"khoa":[93.64,94.88],"mau":["M14","M4"],"neo":["vat","QuySo_Bong",[0,0.6,0]],"r":{"M4":40},"R":10,"co":3},{"track":"VFX_Q05","id":"Q05","shot":"38.2","tu":94.88,"den":96.02,"khoa":[95.08],"mau":["M6","M11","M3"],"neo":["vw",-5.0,3.0,33.7],"r":{"M6":150,"M11":120},"R":8,"co":3},{"track":"VFX_Q06","id":"Q06","shot":"39.2","tu":97.32,"den":98.58,"khoa":[97.32,97.82],"mau":["M6","M11","M1"],"neo":["vat","QuySo_Dau",[0,6,0]],"n":{"M1":100},"r":{"M6":200,"M11":150},"co":4},{"track":"VFX_Q07","id":"Q07","shot":"40.1","tu":98.88,"den":99.78,"khoa":[98.88,99.08,99.48],"mau":["M12","M6","M11","M8"],"neo":["vat","QuySo_Dau",[0,4,0]],"du":[0,4,-28],"n":{"M12":60,"M8":20},"r":{"M6":250,"M11":150},"co":3},{"track":"VFX_B07","id":"B07","shot":"41.1","tu":100.08,"den":100.58,"khoa":[100.08],"mau":["M15","M2"],"neo":["vw",-11.3,8.7,-2.4],"n":{"M15":12,"M2":8}},{"track":"VFX_B08","id":"B08","shot":"42.1","tu":101.5,"den":102.0,"khoa":[101.5],"mau":["M12"],"neo":["rig","OC","Right Arm",[0,-1,0]],"n":{"M12":15},"co":0.4},{"track":"VFX_K04","id":"K04","shot":"43.1","tu":102.8,"den":104.58,"khoa":[102.8,103.8],"mau":["M7","M1","M3"],"neo":["got","TT"],"rieng":{"M1":["vw",12,0.5,-3],"M3":["vw",12,0.2,-3]},"n":{"M1":80},"R":4,"co":1.5},{"track":"VFX_K05","id":"K05","shot":"45.1","tu":105.66,"den":106.98,"khoa":[105.66],"mau":["M8"],"neo":["vung",0,4.3,-4.3,30,14],"r":{"M8":40}},{"track":"VFX_K06","id":"K06","shot":"46.1","tu":106.98,"den":108.34,"khoa":[106.98],"mau":["M8"],"neo":["got","G"],"r":{"M8":10}},{"track":"VFX_K07","id":"K07","shot":"47.1","tu":108.54,"den":109.14,"khoa":[108.54],"mau":["M8"],"neo":["rig","B","Head",[0,2.5,0]],"n":{"M8":15}},{"track":"VFX_K08","id":"K08","shot":"47.2","tu":109.26,"den":110.64,"khoa":[109.26],"mau":["M8"],"neo":["got","B"],"r":{"M8":8}},{"track":"VFX_B09","id":"B09","shot":"48.1","tu":110.84,"den":111.64,"khoa":[110.84],"mau":["M12","M8"],"neo":["vw",-137.4,12.1,147.0],"n":{"M12":20,"M8":8},"co":0.5},{"track":"VFX_K09","id":"K09","shot":"50.1","tu":114.47,"den":116.1,"khoa":[114.47,115.07,116.1],"mau":["M7","M8","M2"],"neo":["got","G"],"vet":[[5.6,4.07,10.2],[5.6,4.07,5.2]],"r":{"M8":25},"rieng":{"M2":["vat","DayCau",[0,0,0]]},"n":{"M2":10}},{"track":"VFX_Q08","id":"Q08","shot":"50.1","tu":114.47,"den":116.1,"khoa":[114.47,115.07],"mau":["M1","M4"],"neo":["vw",0.1,0.2,32.1],"n":{"M1":30},"r":{"M4":20},"co":2},{"track":"VFX_K10","id":"K10","shot":"50.2","tu":116.1,"den":117.55,"khoa":[116.4],"mau":["M7","M8"],"neo":["got","G"],"vet":[[5.6,4.07,10.2],[5.6,4.07,5.2]],"vet_giu":true,"n":{"M8":6}},{"track":"VFX_B10","id":"B10","shot":"55.1","tu":124.7,"den":126.21,"khoa":[124.7,125.0,125.3,125.6],"mau":["M15"],"neo":["vw",6.0,8.6,-0.6],"n":{"M15":3},"co":0.6},{"track":"VFX_B11","id":"B11","shot":"56.1","tu":126.31,"den":126.82,"khoa":[126.31],"mau":["M15","M2"],"neo":["vw",5.7,8.4,3.4],"n":{"M15":12,"M2":20}},{"track":"VFX_Q09","id":"Q09","shot":"57.1","tu":126.82,"den":128.26,"khoa":[126.82,128.26],"mau":["M10"],"neo":["duong",[-92,20,-80],[-31,13,-80],26],"k_tu":0.2,"k_den":0.9},{"track":"VFX_Q10","id":"Q10","shot":"57.2","tu":128.26,"den":129.06,"khoa":[128.36],"mau":["M1","M3"],"neo":["vw",-31,13,-80],"n":{"M1":40},"R":4,"co":2,"loe":true},{"track":"VFX_N12","id":"N12","shot":"59.1","tu":133.46,"den":134.86,"khoa":[133.46],"mau":["M2","M3"],"neo":["rig","TT","Torso",[0,-0.5,0]],"r":{"M2":15},"R":1.5},{"track":"VFX_Q11","id":"Q11","shot":"62.1","tu":144.96,"den":145.66,"khoa":[144.96,145.31,145.66],"mau":["M11","M1","M2"],"neo":["vw",-89,12,-80],"rieng":{"M2":["rig","B","Torso",[0,0,0]]},"r":{"M11":200,"M1":0,"M2":12},"n":{"M1":60},"co":1.5},{"track":"VFX_Q12","id":"Q12","shot":"63.2","tu":148.16,"den":150.2,"khoa":[148.16],"mau":["M5","M4"],"neo":["vw",18.8,0.1,31.4],"r":{"M5":60,"M4":20},"co":1.5},{"track":"VFX_Q13","id":"Q13","shot":"64.4","tu":154.7,"den":156.2,"khoa":[154.7,156.2],"mau":["M4","M3"],"neo":["duong",[-60,0.2,-120],[20,0.2,-120],0],"r":{"M4":30},"R":3,"co":2},{"track":"VFX_B12","id":"B12","shot":"65.1","tu":157.0,"den":158.06,"khoa":[157.0],"mau":["M8"],"neo":["rig","G","Right Arm",[0,-1.5,0]],"n":{"M8":5},"co":0.5},{"track":"VFX_K11","id":"K11","shot":"66.1","tu":158.06,"den":159.1,"khoa":[158.06],"mau":["M8"],"neo":["got","G"],"r":{"M8":10}},{"track":"VFX_Q14","id":"Q14","shot":"69.1","tu":163.05,"den":164.86,"khoa":[163.05,163.65,164.86],"mau":["M5","M3","M4"],"neo":["vat","QuySo_Dau",[0,2,-24]],"du":[-31,0.2,-60],"n":{"M5":3},"r":{"M4":20},"R":6,"co":3},{"track":"VFX_N13","id":"N13","shot":"72.1","tu":171.9,"den":174.24,"khoa":[171.9,172.9],"mau":["M1","M4","M3","M6"],"neo":["vat","CaNhay1",[0,0,0]],"du":[-2,-1.95,-18],"rieng":{"M4":["vung",-2,-1.95,-18,30,5]},"diem":{"M1":[[-11,-1.95,-18],[-7,-1.95,-18],[-3,-1.95,-18],[1,-1.95,-18],[5,-1.95,-18],[9,-1.95,-18]],"M3":[[-11,-1.95,-18],[-7,-1.95,-18],[-3,-1.95,-18],[1,-1.95,-18],[5,-1.95,-18],[9,-1.95,-18]]},"n":{"M1":60},"r":{"M4":0,"M6":200},"R":5,"co":2,"day":0.8,"vong_a":0.1,"mau_nuoc":[255,200,150],"dat":{"M1":{"Size":[1.8,0.7],"Speed":[10,34],"Acc":-20,"Life":[1.2,1.5],"Mau":[255,240,225],"Light":0.5,"Trans":[0,0.8],"Spread":6},"M6":{"Size":[1.5,0.5],"Mau":[255,235,215],"Trans":[0.2,1],"Light":0.4,"Spread":40}}},{"track":"VFX_N14","id":"N14","shot":"74.1","tu":178.06,"den":178.72,"khoa":[178.06],"mau":["M1","M3"],"neo":["vw",-92.3,0.2,-101.6],"n":{"M1":8},"R":2,"co":0.6,"mau_nuoc":[255,205,160]}],"shot_t0":{"1.1":0.0,"1.2":1.08,"1.3":2.52,"2.1":3.53,"2.2":5.63,"3.1":7.4,"4.1":9.44,"4.2":10.9,"5.1":12.01,"6.1":13.71,"6.2":15.26,"7.1":16.35,"7.2":17.55,"8.1":18.66,"8.2":20.54,"8.3":21.94,"9.1":23.31,"9.2":25.86,"10.1":26.48,"10.2":28.16,"11.1":30.06,"11.2":30.76,"12.1":32.11,"13.1":35.03,"14.1":36.75,"14.2":37.7,"15.1":39.03,"15.2":40.58,"16.1":41.7,"16.2":42.98,"16.3":44.1,"17.1":45.11,"17.2":45.88,"18.1":46.65,"18.2":47.62,"19.1":48.79,"19.2":49.96,"19.3":51.12,"20.1":52.16,"21.1":53.06,"21.2":54.24,"22.1":55.58,"23.1":56.65,"24.1":58.89,"25.1":60.58,"26.1":62.13,"27.1":64.25,"27.2":65.59,"27.3":66.49,"28.1":67.88,"28.2":69.37,"29.1":70.93,"29.2":72.45,"30.1":73.67,"30.2":75.14,"30.3":76.94,"31.1":78.31,"32.1":79.81,"32.2":82.16,"33.1":83.89,"34.1":85.46,"34.2":86.36,"35.1":87.26,"35.2":89.18,"36.1":90.34,"37.1":91.38,"37.2":92.36,"38.1":93.64,"38.2":94.88,"39.1":96.02,"39.2":97.32,"40.1":98.58,"41.1":99.78,"42.1":101.1,"43.1":102.8,"44.1":104.58,"45.1":105.66,"46.1":106.98,"47.1":108.34,"47.2":109.26,"48.1":110.64,"49.1":112.68,"49.2":113.575,"50.1":114.47,"50.2":116.1,"51.1":117.55,"51.2":119.27,"52.1":121.16,"53.1":121.82,"54.1":123.22,"55.1":124.5,"56.1":126.21,"57.1":126.82,"57.2":128.26,"57.3":130.12,"58.1":131.64,"58.2":132.24,"59.1":133.46,"59.2":134.86,"59.3":136.36,"60.1":137.42,"61.1":140.88,"61.2":142.62,"61.3":143.86,"62.1":144.96,"62.2":145.66,"63.1":146.36,"63.2":148.16,"64.1":150.2,"64.2":151.72,"64.3":153.12,"64.4":154.7,"65.1":156.2,"66.1":158.06,"67.1":159.1,"67.2":159.82,"68.1":161.2,"68.2":162.02,"69.1":163.05,"69.2":164.86,"70.1":166.39,"71.1":169.06,"72.1":171.6,"73.1":174.24,"73.2":175.96,"74.1":177.66}}]==]
d.Parent = m m.Parent = R
local s = Instance.new("Script") s.Name = "ChayVFX" s.RunContext = Enum.RunContext.Client
s.Source = [==[-- BAO_B0_VFX/ChayVFX (Script, RunContext Client): chạy VFX theo giờ phim của Show (workspace PhimT0).
local VFX = require(game:GetService("ReplicatedStorage"):WaitForChild("BAO_B0_VFX"):WaitForChild("VFX"))
game:GetService("RunService").RenderStepped:Connect(function()
	local T0 = workspace:GetAttribute("PhimT0")
	if T0 then VFX.capNhat(workspace:GetServerTimeNow() - T0) end
end)
]==]
s.Parent = G
local thieu = {}
for _, n in { "BTV32_DienVien", "BTV32_KhoiXam" } do if not workspace:FindFirstChild(n) then table.insert(thieu, n) end end
local VFX = require(m:Clone())
local so = VFX.dung()
print(("BAO_B0_VFX: %d track, %d emitter; thiếu vật dùng chung: %s"):format(#VFX.D.tracks, so, #thieu > 0 and table.concat(thieu, ", ") or "không"))

-- Vá shot 37.1 (chốt 26/11, người dùng chọn góc A; dữ liệu b0/vfx/ab_thu/37_moi/ung_vien_37_1.json).
-- Mồi cũ rơi xuống đá (khối Nuoc y 0 trong suốt); nước Terrain thật ở y -1.95. File b6/ do bao-b6 tự cập nhật.
local function va(mod, dau, cuoi, moi)
	if not mod then return "thiếu module" end
	local src = mod.Source local a = src:find(dau, 1, true) if not a then return "không thấy " .. dau end
	if type(cuoi) == "string" then cuoi = {cuoi} end
	local b for _, c in cuoi do b = src:find(c, a, true) if b then cuoi = c break end end
	if not b then return "không thấy cuối" end
	mod.Source = src:sub(1, a - 1) .. moi .. src:sub(b + #cuoi) return "ok"
end
local MD = RS:FindFirstChild("BTV32_MayDien") local CAM = RS:FindFirstChild("BTV32_Cam")
local k1 = va(MD, 'DC["37.1"] = function(t, d, k)', {"-- /BAO_B0_VFX 37.1\n", "\n"},
	'DC["37.1"] = function(t, d, k) -- BAO_B0_VFX 37.1: mồi rơi thẳng xuống nước thật sát kè, chạm lúc 0,2 s rồi chìm/ẩn; Vong ở mặt nước\n'
	.. '\tif k < .2 then local kk = k / .2 local m = o("Moi", V(.7, .7, .7), rgb(255, 200, 80), CF(vw(-16, .6 - 2.55 * kk * kk, -3)), Enum.PartType.Ball) m.Transparency = 0\n'
	.. '\telse local r = 1 + 4.17 * (k - .2) local p = o("Vong", V(.06, r * 2, r * 2), rgb(225, 240, 250), CF(vw(-16, -1.93, -3)) * CFrame.Angles(0, 0, math.rad(90)), Enum.PartType.Cylinder) p.Transparency = 1 -- đĩa Vong ẩn: gợn do VFX Q02 (M3) lo\n'
	.. '\t\tlocal m = o("Moi", V(.7, .7, .7), rgb(255, 200, 80), CF(vw(-16, math.max(-1.95 - 3.5 * (k - .2), -2.3), -3)), Enum.PartType.Ball) m.Transparency = k > .3 and 1 or 0 end end -- /BAO_B0_VFX 37.1\n')
local k2 = va(CAM, '["37.1"]={', "}},",
	'["37.1"]={["t2"]={-16,-1.45,-3.0},\n["p"]={-10.4,-1.05,-3.7},\n["t"]={-16,-1.45,-3.0},\n["f"]=52,["kieu"]="đặc tả",["p2"]={-10.8,-1.10,-3.65}},')
print("BAO_B0_VFX vá 37.1: MayDien " .. k1 .. ", Cam " .. k2)

return "BAO_B0_VFX xong"
