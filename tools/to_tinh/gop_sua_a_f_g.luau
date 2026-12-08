-- ap_dung.luau — phiên sua-a-f-g (26/11). Chạy lại nhiều lần vẫn ra cùng kết quả.
-- Nhóm A (ánh sáng), F (diễn xuất, cần), G (logic vị trí). Chỉ phần ĐÃ DUYỆT mới được thêm vào đây.
-- Vật mới: Workspace/sua-a-f-g. Vật dùng chung: sửa theo đường dẫn, không thấy thì báo (xem manifest.json "cham").
local TEN = "sua-a-f-g"
local log = {}
local function bao(s) table.insert(log, s) end
local function tim(duong) -- "workspace.A.B" -> Instance hoặc nil
	local x = game for p in duong:gmatch("[^%.]+") do if p == "game" then continue end x = x and x:FindFirstChild(p) if p == "workspace" then x = workspace end end return x
end
local cu = workspace:FindFirstChild(TEN) if cu then cu:Destroy() end
local G = Instance.new("Folder") G.Name = TEN G.Parent = workspace

-- ===== A. ánh sáng (DUYỆT 26/11) =====
local V = Vector3.new
-- A1: khói tối BongToi của vỏ cá quỷ tạo mảng đen phủ trời/đồi → nhỏ, nhạt, tím sẫm
local bt = tim("workspace.BTV32_VoDaoCu.Vo_QuySo_Dau") bt = bt and bt:FindFirstChild("BongToi", true)
if bt then
	bt.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 8), NumberSequenceKeypoint.new(1, 22) })
	bt.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(.2, .72), NumberSequenceKeypoint.new(1, 1) })
	bt.Color = ColorSequence.new(Color3.fromRGB(46, 34, 78)) bt.LightInfluence = .6
	bao("A1 BongToi")
else bao("A1 KHÔNG THẤY Vo_QuySo_Dau.BongToi") end
local sky = game.Lighting:FindFirstChildOfClass("Sky")
if sky then sky.SunAngularSize = 6 bao("A1 mặt trời 6°") else bao("A1 KHÔNG THẤY Sky") end
-- A2: đèn phụ không đổ bóng cho cảnh trong nhà tối
local DP = Instance.new("Folder") DP.Name = "DenPhu" DP.Parent = G
for _, x in {
	{ "QuanBun_8.1", V(85.4, 11.4, 43.3), V(77.6, 8.8, 33.9), 18, 1.1 },
	{ "CatToc_9.1", V(32.3, 8.2, 94.8), V(33.5, 7.6, 81.6), 16, 1.1 },
	{ "CatToc_9.2", V(45.9, 8.5, 84.3), V(36.1, 7.9, 76.0), 14, .9 },
	{ "Kho_OKhoa", V(-479.8, 8.6, -431.0), V(-488.5, 7.7, -426.8), 10, 1.4 },
} do
	local p = Instance.new("Part") p.Name = x[1] p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false
	p.Transparency = 1 p.Size = V(.2, .2, .2) p.CFrame = CFrame.new(x[3]:Lerp(x[2], .45) + V(0, 2.5, 0))
	local l = Instance.new("PointLight") l.Range = x[4] l.Brightness = x[5] l.Color = Color3.fromRGB(255, 232, 200) l.Shadows = false l.Parent = p
	p.Parent = DP
end
bao("A2 4 đèn phụ")
-- A3: bến gỗ khối xám bóng loáng phản nắng (S19.2) → WoodPlanks
local bg = tim("workspace.BTV32_KhoiXam.BenGo")
if bg then local n = 0 for _, p in bg:GetDescendants() do if p:IsA("BasePart") and p.Material == Enum.Material.SmoothPlastic then p.Material = Enum.Material.WoodPlanks n += 1 end end bao("A3 BenGo " .. n)
else bao("A3 KHÔNG THẤY BenGo") end
-- A4: MeshPart đổi độ chi tiết theo khoảng cách (pop-in) → Precise
local n4 = 0 for _, d in workspace:GetDescendants() do if d:IsA("MeshPart") and d.RenderFidelity ~= Enum.RenderFidelity.Precise then d.RenderFidelity = Enum.RenderFidelity.Precise n4 += 1 end end
bao("A4 Precise " .. n4)

-- ===== F. diễn xuất (DUYỆT 26/11) =====
--<F>
do -- F móc MayDien + SuaMayDien (U17 giật, S68 ôm hông + gấu) (nguồn: cai_moc_day_du.luau)
	local ok, r = pcall(function()
-- cai_moc.luau (sua-a-f-g): cài module ReplicatedStorage/sua-a-f-g/SuaMayDien + 4 móc trong BTV32_MayDien. Chạy lại ra cùng kết quả:
-- gỡ mọi dòng có "-- [sua-a-f-g]" rồi chèn lại theo chỗ neo. Thiếu chỗ neo thì báo, không chèn bừa.
-- (nguồn SuaMayDien nằm trong chuỗi bên dưới, được tools ghép từ SuaMayDien.luau)
local RS = game:GetService("ReplicatedStorage")
local TEN = "sua-a-f-g"
local log = {}
local f = RS:FindFirstChild(TEN) or Instance.new("Folder") f.Name = TEN f.Parent = RS
local m = f:FindFirstChild("SuaMayDien") or Instance.new("ModuleScript") m.Name = "SuaMayDien" m.Source = [==[-- SuaMayDien (ModuleScript ở ReplicatedStorage/sua-a-f-g), phiên sua-a-f-g 26/11.
-- BTV32_MayDien gọi qua 3 móc (dòng có "-- [sua-a-f-g]"): chuanBi(M) lúc nạp, sauDV(M, s, ts, q) sau DV.xem, sauDC(M, s, ts, q, F) sau đạo cụ động.
local V = Vector3.new
local R = {}

-- F · U17 (S51.1, 1:58): Gà giữ dáng chờ (ghì cần) suốt câu nói, cuối shot giật mạnh (giatManh thêm vào bảng động tác MayDien).
function R.chuanBi(M)
	local s = M.SL and M.SL["51.1"]
	if s and s.nb and s.nb.G and not s.afg then
		s.nb.G = {
			{ mat = "26", noi = false, g = "ghi", tr = false, th = false, yen = false, t = 0, den = 1.147 },
			{ mat = "65", noi = false, g = "giatManh", tr = true, th = true, yen = false, t = 1.147, den = 1.72 },
		}
		s.afg = true
	end
end

-- F · U21 + L25 (S68.1, S68.2), người dùng chốt 26/11: Gà đứng sau lưng Bố, lệch về bên trái Bố (để máy thấy), ôm hông Bố, ngả ra sau kéo phụ.
-- Mỗi khung: đặt Gà theo thân Bố (sau D, lệch LECH, quay mặt về hông Bố, ngả LUI độ, chân giữ mặt đất); xoay tay Gà từ vai tới hông Bố.
local CAN_CHUNG = { ["68.1"] = true, ["68.2"] = true }
local XA = CFrame.new(0, -900, 0)
local Y = V(0, 1, 0)
R.D, R.LUI, R.TAY_X, R.TAY_Y, R.LECH, R.BEN, R.NHIN = .7, 20, .8, .25, 1.5, -1, .3 -- chốt thử 26/11: Gà lộ đầu+thân ở 68.1/68.2, không xuyên Bố
R.GAN_Z = .15
-- F · U17 (S51.1): tay Gà bị khoá vào cần nên đổi dáng tay không thấy → từ T_GIAT: cả người ngả ra sau quanh bàn chân + tay & cần nhấc lên quanh vai.
R.T_GIAT, R.NGA51, R.NHAC51, R.NHANH51, R.NHAY51 = 1.147, 8, 14, .18, .45 -- 26/11 lần 2: ngả ít, nhấc cần + bật người
local function giat51(ts)
	local k = ts - R.T_GIAT if k <= 0 then return end
	local g = workspace:FindFirstChild("BTV32_DienVien") g = g and g:FindFirstChild("G")
	local gt = g and g:FindFirstChild("Torso") if not (gt and g:FindFirstChild("Right Leg") and g:FindFirstChild("Left Leg")) then return end
	local x = math.clamp(k / R.NHANH51, 0, 1) x = 1 - (1 - x) ^ 3 -- giật nhanh, chậm dần
	local bat = k < R.NHANH51 * 2.2 and math.sin(math.clamp((k - R.NHANH51) / (R.NHANH51 * 1.2), 0, 1) * math.pi) * .18 or 0 -- nảy nhẹ
	local truc = gt.CFrame.RightVector
	local function quay(tam, goc) return CFrame.new(tam) * CFrame.fromAxisAngle(truc, goc) * CFrame.new(-tam) end
	local rl, ll = g["Right Leg"], g["Left Leg"]
	local chan = ((rl.CFrame * V(0, -rl.Size.Y / 2, 0)) + (ll.CFrame * V(0, -ll.Size.Y / 2, 0))) / 2
	local nhay = R.NHAY51 * math.sin(math.clamp(k / .3, 0, 1) * math.pi) -- bật người lên khi giật (máy nhìn chính diện, ngả sau khó thấy)
	g:PivotTo(CFrame.new(0, nhay, 0) * quay(chan, math.rad(R.NGA51) * (x + bat)) * g:GetPivot())
	local vai = gt.CFrame * V(0, gt.Size.Y / 2, 0)
	local Q = quay(vai, math.rad(R.NHAC51) * x)
	local pk = g:FindFirstChild("PhuKien")
	for _, p in { g:FindFirstChild("Right Arm"), g:FindFirstChild("Left Arm"), pk and pk:FindFirstChild("CanCau") } do if p then p.CFrame = Q * p.CFrame end end
	local h = pk and pk:FindFirstChild("CanHinh") if h and h:GetPivot().Y > -500 then h:PivotTo(Q * h:GetPivot()) end
end

function R.sauDV(M, s, ts, q)
	if s.id == "51.1" then giat51(ts) return end
	if not CAN_CHUNG[s.id] then return end
	local DVF = workspace:FindFirstChild("BTV32_DienVien") if not DVF then return end
	local g, b = DVF:FindFirstChild("G"), DVF:FindFirstChild("B")
	local bt, gt = b and b:FindFirstChild("Torso"), g and g:FindFirstChild("Torso")
	if not (bt and gt and g:FindFirstChild("Right Arm") and g:FindFirstChild("Left Arm") and g:FindFirstChild("Right Leg")) then return end
	local lk = bt.CFrame.LookVector lk = V(lk.X, 0, lk.Z).Unit
	local hb, rp = -lk, lk:Cross(Y)
	local hong = bt.CFrame * V(0, -bt.Size.Y / 2, 0)
	local rl = g["Right Leg"] local chan = (rl.CFrame * V(0, -rl.Size.Y / 2, 0)).Y
	local hP = gt.Position.Y - chan
	local th = math.rad(R.LUI)
	local ben = R.BEN -- Gà ở phía trái Bố (phía máy 68.1/68.2 thấy được)
	local tamH = V(hong.X, 0, hong.Z) + hb * R.D + rp * (ben * R.LECH)
	local nhin = (V(hong.X, 0, hong.Z) - tamH).Unit:Lerp(lk, R.NHIN).Unit -- quay mặt về phía hông Bố
	local tam = tamH + Y * (chan + hP * math.cos(th))
	local cf = CFrame.lookAt(tam, tam + nhin) * CFrame.Angles(th, 0, 0)
	g:PivotTo(cf * gt.CFrame:Inverse() * g:GetPivot())
	local h = g:FindFirstChild("PhuKien") and g.PhuKien:FindFirstChild("CanHinh")
	if h and h:GetAttribute("Xa") then h:PivotTo(XA) end
	-- tay gần: cạnh hông Bố phía Gà; tay xa: vòng ra sau lưng hông Bố
	local gan = (ben < 0) and "Left Arm" or "Right Arm"
	for _, n in { "Right Arm", "Left Arm" } do
		local a = g[n] local hs = a.Size.Y / 2 - a.Size.X / 2
		local S = a.CFrame * V(0, hs, 0)
		local T = (n == gan) and (hong + rp * (ben * (bt.Size.X / 2 + .05)) + lk * R.GAN_Z + Y * R.TAY_Y)
			or (hong + hb * (bt.Size.Z / 2 + .05) + rp * (ben * .35) + Y * R.TAY_Y)
		local up = S - T
		if up.Magnitude > .05 then
			up = up.Unit
			local rt = a.CFrame.RightVector rt -= up * rt:Dot(up)
			if rt.Magnitude < .05 then rt = up:Cross(lk) end
			a.CFrame = CFrame.fromMatrix(S - up * hs, rt.Unit, up)
		end
	end
end

-- F · S68 gấu bông (người dùng 26/11): gấu ngồi trên balo SAU LƯNG Gà. MayDien tính hướng gấu theo ngực Gà TRƯỚC khi sauDV dời/xoay Gà
-- → gấu lệch ra cạnh/trước Gà. Tính lại theo thân Gà hiện tại rồi dời các khối Bap* (vỏ Vo_Bap bám theo ở bước VO.chay sau đó).
-- G · U18 (S55.1 "Dây căng như sắp đứt", 2:05) + U19 (S58.1 "Đầu dây có một nút thắt lạ", 2:12), người dùng chọn 2 (26/11):
-- máy mới thấy mặt nước (CAM_G, ghi vào BTV32_Cam bằng ap_dung); dây chạy tới mặt nước, bóng cá (QuySo_Bong thu nhỏ) nằm ngay đầu dây,
-- chỉ quẫy nhẹ tại chỗ (hết bơi tùm lum). Toạ độ thế giới; mặt nước Terrain y = -2.
local NUOC = -2
local DOI = V(-121.6, 20, 8.5) -- chòi trên đồi, gốc dây vàng (57.1)
R.CA55, R.CA58, R.K58 = .22, .2, V(-9.3, NUOC + .12, 1.6)
local function datDay(p, a, b) -- đặt khối dây thẳng a→b, giữ tiết diện; trục dài là trục lớn nhất của khối
	local l = (b - a).Magnitude if l < .05 then return end
	local cf = CFrame.lookAt((a + b) / 2, b)
	if p.Size.X >= p.Size.Z then p.Size = V(l, p.Size.Y, p.Size.Z) p.CFrame = cf * CFrame.Angles(0, math.pi / 2, 0)
	else p.Size = V(p.Size.X, p.Size.Y, l) p.CFrame = cf end
end
local function hai(p) -- 2 đầu khối dây (trên, dưới)
	local x = p.Size.X >= p.Size.Z and p.CFrame.RightVector * p.Size.X / 2 or p.CFrame.LookVector * p.Size.Z / 2
	local a, b = p.Position + x, p.Position - x if a.Y < b.Y then a, b = b, a end return a, b
end
local function bongCa(K, huong, t, co)
	local p = workspace:FindFirstChild("BTV32_KhoiXam") p = p and p:FindFirstChild("DaoCuCau") p = p and p:FindFirstChild("QuySo_Bong") if not p then return end
	local z0 = p:GetAttribute("Z0") or p.Size
	p.Size = z0 * co
	local h = V(huong.X, 0, huong.Z) if h.Magnitude < .01 then h = V(1, 0, 0) end h = h.Unit
	local tam = V(K.X, NUOC - .08, K.Z) + h * (p.Size.Z * .15) -- miệng cá ở đầu dây, thân kéo ra xa bờ
	p.CFrame = CFrame.lookAt(tam, tam + h) * CFrame.Angles(0, math.sin(t * 5) * .1, 0)
	if p.Transparency > .4 then p.Transparency = .4 end
end
-- U18 thêm (người dùng 26/11): đặc tả dây túa ra DÀY hơn → 14 thớ 2 đoạn (cong), túa dần theo thời gian shot. Khối ở Workspace/sua-a-f-g/TuaDay, ẩn ở shot khác.
R.TUA_N, R.TUA_DAY = 14, .035
local function tuaDay(a, dir, mau, k, hien)
	local G = workspace:FindFirstChild("sua-a-f-g") if not G then return end
	local f = G:FindFirstChild("TuaDay")
	if not hien then if f then for _, p in f:GetChildren() do if p.Position.Y > -500 then p.CFrame = XA end end end return end
	if not f then f = Instance.new("Folder") f.Name = "TuaDay" f.Parent = G end
	local up = math.abs(dir.Y) > .95 and V(1, 0, 0) or Y
	local e1 = dir:Cross(up).Unit local e2 = e1:Cross(dir).Unit
	local function khoi(ten) local p = f:FindFirstChild(ten) if not p then p = Instance.new("Part") p.Name = ten p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false p.Material = Enum.Material.SmoothPlastic p.Shape = Enum.PartType.Cylinder p.Size = V(1, .05, .05) p.Parent = f end p.Color = mau return p end
	local mo = .35 + .65 * k -- túa dần ra
	for i = 1, R.TUA_N do
		local g = i * 2.39996 -- góc vàng: thớ tỏa đều quanh dây
		local r = e1 * math.cos(g) + e2 * math.sin(g)
		local goc = a + dir * (1.3 + (i % 7) * .16)
		local l = .55 + ((i * 37) % 10) / 20
		local d1 = (dir * .55 + r * mo).Unit
		local m1 = goc + d1 * l * .6
		local d2 = (d1 + r * .5 * mo - dir * .25).Unit
		local m2 = m1 + d2 * l * .45
		local w = R.TUA_DAY * (.7 + ((i * 13) % 5) / 10)
		local p1, p2 = khoi("T" .. i .. "a"), khoi("T" .. i .. "b")
		p1.Size = V(1, w, w) p2.Size = V(1, w * .8, w * .8)
		datDay(p1, goc, m1) datDay(p2, m1, m2)
	end
end
-- ĐỢT 1 dây (26/11, CM #81/#82 S41.1, #102 S56.1): dây đứt BẬT ĐÔI — nửa trên giật về ngọn cần (cuộn lại), nửa dưới văng rơi về phía nước,
-- quạt hạt trắng tại chỗ đứt. 56.1 thêm cần tre trong tay phải Gà, bật ngược ra sau lúc đứt. Khối ở Workspace/sua-a-f-g/DayDut, ẩn ở shot khác.
R.DUT41, R.DUT56 = .40, .10 -- giây trong shot (ShotList dc 41.1 "Dut" 0,4; dope VFX 56.1 đứt 126,31)
local function vw(x, y, z) return V((x + z) / math.sqrt(2), y, (z - x) / math.sqrt(2)) end
-- 56.1: hướng cần + điểm nước tính theo máy 56.1 (đo 26/11: ngọn cần góc phải trên, chỗ đứt (0,86;0,19), bật ngược 70° → ngọn qua vai Gà)
-- lần 2: dây nối NGỌN CẦN TRE ĐANG HIỆN (CanHinh, trục X, dài BB 6 / G 4,6), không phải CanCau ẩn; điểm cuối dây chọn để dây chạy dọc khung, không lao vào máy
R.W41, R.W56 = V(-6.251, 3.548, 5.047), V(3.053, 5.386, -3.330)
R.LCAN = { BB = 6, G = 4.6 }
R.NGANG41, R.NGANG56 = V(0.645, 0.114, -0.756), V(0.563, -0.144, -0.814) -- hướng sang TRÁI màn của mỗi máy
-- lần 4 (người dùng 26/11: cần Gà như ra sau lưng → raycast 6/9 đoạn cần bị thân che): cần nghiêng về phía máy 2,5 stud (che 0/9);
-- bật ngược = hất lên–trái trong mặt phẳng khung (quay quanh trục nhìn của máy 56.1), không ngả ra sau lưng nữa
R.D56, R.TRUC56, R.GOC56 = V(-0.693, 0.720, 0.029), V(0.820, -0.027, 0.572), -15
local dungDut = {}
local function kDut(ten, mau, r, hinh)
	local G = workspace:FindFirstChild("sua-a-f-g") if not G then return end
	local f = G:FindFirstChild("DayDut") if not f then f = Instance.new("Folder") f.Name = "DayDut" f.Parent = G end
	local p = f:FindFirstChild(ten)
	if not p then p = Instance.new("Part") p.Name = ten p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false p.Material = Enum.Material.SmoothPlastic p.Parent = f end
	p.Shape = hinh or Enum.PartType.Cylinder p.Color = mau p.Transparency = 0
	if p.Shape == Enum.PartType.Cylinder then p.Size = V(1, r, r) else p.Size = V(r, r, r) end
	dungDut[ten] = true return p
end
local function cong(ten, a, c, b, n, mau, r) -- đường cong bậc 2 a→b qua điểm điều khiển c, n đoạn
	local function B(t) return a * (1 - t) ^ 2 + c * 2 * t * (1 - t) + b * t * t end
	for i = 1, n do local p = kDut(ten .. i, mau, r) if p then datDay(p, B((i - 1) / n), B(i / n)) end end
end
local function nay(t, tau, w) return 1 - math.exp(-t / tau) * math.cos(t * w) end -- lò xo vượt rồi dừng
local function dutDoi(ten, A, W, f, tt, mau, r, ngang, dl) -- ngang: vectơ ngang trên màn (thế giới), nửa trên cuộn về phía ngang, nửa dưới văng ngược lại
	local Bp = A:Lerp(W, f)
	if tt < 0 then cong(ten .. "U", A, (A + W) / 2 + V(0, -.15, 0), W, 2, mau, r) return end
	local Lu = (Bp - A).Magnitude local Ll = math.min((W - Bp).Magnitude, 3)
	local s = nay(tt, .07, 20) -- lần 3: hai nửa tách NGANG trên màn (lần 2 tách dọc cùng đường → nhìn như dây liền)
	local E1 = A + (Bp - A) * (1 - .55 * s) + ngang * Lu * .55 * s + Y * Lu * .3 * s
	local C1 = A + (Bp - A) * .5 + ngang * Lu * .7 * s + Y * Lu * .45 * s
	cong(ten .. "U", A, C1, E1, 4, mau, r)
	local roi = math.min(tt / .25, 1)
	local E2 = Bp + (W - Bp) * .3 * roi - ngang * Ll * (dl or .45) * roi + Y * (-1.2 * roi - 4 * tt * tt)
	cong(ten .. "D", W, (W + E2) / 2 - ngang * Ll * (dl or .45) * .45 * roi + V(0, -.5 * roi, 0), E2, 4, mau, r)
	if tt < .5 then -- quạt hạt trắng tại chỗ đứt
		for i = 1, 16 do
			local g = i * 2.39996 local d = (V(math.cos(g), .6 + (i % 4) * .25, math.sin(g))).Unit
			local h = kDut(ten .. "H" .. i, Color3.fromRGB(235, 245, 255), .1 + (i % 3) * .03, Enum.PartType.Ball)
			if h then h.CFrame = CFrame.new(Bp + d * (3 + (i % 5) * .6) * tt + V(0, -5 * tt * tt, 0)) h.Transparency = math.clamp((tt - .15) / .35, 0, 1) end
		end
	end
end
local function an1(F, n) local p = F:FindFirstChild(n) if p and p.Position.Y > -500 then p.CFrame = XA end end
function R.dot1(M, s, ts, q, F)
	dungDut = {}
	local cp = workspace:FindFirstChild("BTV32_KhoiXam") cp = cp and cp:FindFirstChild("Ben") cp = cp and cp:FindFirstChild("CocPhan") -- cột xám che bà bún ở máy 41.1 mới → ẩn riêng shot này
	if cp then if cp:GetAttribute("TrGoc") == nil then cp:SetAttribute("TrGoc", cp.Transparency) end cp.Transparency = (s.id == "41.1" and not _G.AFG_TAT_DOT1) and 1 or cp:GetAttribute("TrGoc") end
	if _G.AFG_TAT_DOT1 then -- chỉ để chụp ảnh A (bản cũ)
	elseif s.id == "41.1" then
		local bb = workspace.BTV32_DienVien:FindFirstChild("BB") local c = bb and bb.PhuKien:FindFirstChild("CanHinh")
		if c and c:GetPivot().Y > -500 then
			local A = c:GetPivot() * V(R.LCAN.BB, 0, 0)
			an1(F, "SoiBun") an1(F, "SoiBun2")
			dutDoi("B41", A, R.W41, .2, ts - R.DUT41, Color3.fromRGB(245, 245, 240), .13, -R.NGANG41, -.25) -- nửa dưới rơi thẳng, hơi vào trong khung (bên trái là mép)
		end
	elseif s.id == "56.1" then
		local g = workspace.BTV32_DienVien:FindFirstChild("G")
		local h = g and g.PhuKien:FindFirstChild("CanHinh") local ra = g and g:FindFirstChild("Right Arm")
		if h and ra then
			local tay = ra.CFrame * V(0, -ra.Size.Y / 2, 0)
			local d0, tr = R.D56, R.TRUC56
			local tt = ts - R.DUT56
			local goc = tt > 0 and math.rad(R.GOC56) * nay(tt, .08, 18) or 0
			local d = CFrame.fromAxisAngle(tr, goc):VectorToWorldSpace(d0)
			local L = R.LCAN.G
			local cf = CFrame.lookAt(tay + d * L / 2, tay + d * L) * CFrame.Angles(0, math.pi / 2, 0) -- trục X dọc cần (như CanCau)
			if cf.XVector:Dot(d) < 0 then cf = cf * CFrame.Angles(0, math.pi, 0) end
			h:PivotTo(cf * CFrame.new(-L / 2, 0, 0))
			local A = tay + d * L
			an1(F, "DayCau")
			dutDoi("G56", A, R.W56, .3, tt, Color3.fromRGB(245, 245, 245), .1, R.NGANG56)
		end
	end
	local G = workspace:FindFirstChild("sua-a-f-g") local f = G and G:FindFirstChild("DayDut")
	if f then for _, p in f:GetChildren() do if not dungDut[p.Name] and p.Position.Y > -500 then p.CFrame = XA end end end
end
-- ĐỢT 2 nước + cá (26/11, CM #5 S2.1, #75 S37.2, #77 S38.2, #79 S39.1, #117 S63.1, #127 S69.1). Mặt nước Terrain y = -2 (NUOC).
-- Khối ở Workspace/sua-a-f-g/Dot2, ẩn ở shot khác. Toạ độ ghi kiểu làng (vw) như BTV32_Cam. _G.AFG_TAT_DOT2 = true: tắt (chụp ảnh A).
R.D2 = {
	ca21 = { { vw(0, NUOC, -93.5), V(1, 0, -.3), 46, .25, 1.5 }, { vw(32.6, NUOC, -62.2), V(-.4, 0, -1), 40, .5, 1.4 }, { vw(-51.1, NUOC, -115.6), V(.6, 0, -1), 40, .8, 1.25 } }, -- tâm, hướng (làng), dài (stud; máy 2.1 cách ~250), bắt đầu (s), kéo dài (s); đo bằng tia từ máy 2.1 tới nước
	bot37 = vw(-19, NUOC, -6), -- bọt lan 37.2 (cũ lơ lửng y 0,1 trên bờ)
	ca38 = { { vw(-27, NUOC, -44), V(0, 0, -1), 12, .2, 1.0 }, { vw(27, NUOC, -44), V(0, 0, 1), 12, .3, 1.0 } }, -- hai đầu bến gỗ (đầu bến x ±22, z -42)
	bong39 = vw(-15, NUOC + .08, -14), -- bóng cá cạnh thân bến (phía trái, tránh thuyền), đầu cá về phía bờ
	bot63 = V(-9.3, NUOC, 1.6), -- chỗ dây vua chạm nước (R.K58)
	chim69 = .55, -- 69.1: cá chìm hẳn thêm (stud theo k) + nước khép
}
local dung2 = {}
local function k2(ten, mau, hinh, sz)
	local G = workspace:FindFirstChild("sua-a-f-g") if not G then return end
	local f = G:FindFirstChild("Dot2") if not f then f = Instance.new("Folder") f.Name = "Dot2" f.Parent = G end
	local p = f:FindFirstChild(ten)
	if not p then p = Instance.new("Part") p.Name = ten p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false p.Material = Enum.Material.SmoothPlastic p.Parent = f end
	local elip = hinh == "Elip" -- Ball luôn bị ép thành cầu tròn → elip dùng SpecialMesh Sphere trên khối Block
	p.Shape = elip and Enum.PartType.Block or hinh or Enum.PartType.Block p.Color = mau p.Size = sz p.Transparency = 0 p.Material = Enum.Material.SmoothPlastic
	local me = p:FindFirstChildOfClass("SpecialMesh")
	if elip and not me then me = Instance.new("SpecialMesh") me.MeshType = Enum.MeshType.Sphere me.Parent = p elseif not elip and me then me:Destroy() end
	dung2[ten] = true return p
end
local TRANG, TOI, LUNG = Color3.fromRGB(235, 245, 250), Color3.fromRGB(18, 30, 42), Color3.fromRGB(38, 44, 62)
local function vong(ten, C, r, n, co, tr, t) -- vòng bọt trắng bán kính r quanh C (trên mặt nước)
	for i = 1, n do
		local g = i / n * math.pi * 2 + i * .37
		local rr = r * (.82 + .18 * math.sin(i * 2.1))
		local s = co * (.6 + .4 * math.abs(math.sin(t * 4 + i * 1.3)))
		local p = k2(ten .. i, TRANG, Enum.PartType.Ball, V(s, s * .55, s))
		if p then p.CFrame = CFrame.new(C + V(math.cos(g) * rr, .05, math.sin(g) * rr)) p.Transparency = tr end
	end
end
local function botLan(ten, C, r, t, toi) -- nước sẫm loang + bọt sủi (bọt câu 37)
	local d = k2(ten .. "Den", TOI, Enum.PartType.Cylinder, V(.04, r * 2.1, r * 2.1))
	if d then d.CFrame = CFrame.new(C + V(0, .02, 0)) * CFrame.Angles(0, 0, math.pi / 2) d.Transparency = 1 - .6 * toi end
	vong(ten .. "V", C, r, 22, .55, .05, t)
	for i = 1, 14 do -- bọt trong lòng, phập phồng
		local g = i * 2.39996 local rr = r * .75 * math.sqrt(i / 14)
		local s = .25 + .35 * math.abs(math.sin(t * 6 + i * 1.7))
		local p = k2(ten .. "B" .. i, TRANG, Enum.PartType.Ball, V(s, s * .8, s))
		if p then p.CFrame = CFrame.new(C + V(math.cos(g) * rr, .08 + .12 * math.sin(t * 7 + i), math.sin(g) * rr)) p.Transparency = .1 end
	end
end
local function lungCa(ten, C, huong, dai, u) -- lưng cá trồi lên rồi lặn (u 0→1), vòng sóng + bọt trắng quanh chỗ trồi
	if u <= 0 or u >= 1 then return end
	local h = math.sin(math.pi * u)
	local dir = V(huong.X, 0, huong.Z).Unit
	local P = C + dir * dai * .5 * (u - .5)
	local th = k2(ten .. "Than", LUNG, "Elip", V(dai * .3, dai * .2, dai))
	if th then th.CFrame = CFrame.lookAt(P + V(0, -dai * .14 + dai * .17 * h, 0), P + V(0, -dai * .14 + dai * .17 * h, 0) + dir) * CFrame.Angles(math.rad(-12) * (u - .5) * 2, 0, 0) end
	local vi = k2(ten .. "Vay", LUNG, Enum.PartType.Wedge, V(dai * .05, dai * .3 * h, dai * .3))
	if vi then vi.CFrame = CFrame.lookAt(P, P - dir) * CFrame.new(0, -dai * .14 + dai * .17 * h + dai * .13 + dai * .1 * h - dai * .1, -dai * .05) end
	vong(ten .. "S", C + dir * dai * .5 * (u - .5) + V(0, NUOC - C.Y, 0), dai * (.42 + .25 * u), 22, dai * .1, .1 + .6 * math.max(0, u - .6) / .4, u * 3)
end
function R.dot2(M, s, ts, q, F)
	dung2 = {}
	local id, D = s.id, s.t1 - s.t0
	local k = math.clamp(ts / D, 0, 1)
	local function em(x) x = math.clamp(x, 0, 1) return 1 - (1 - x) ^ 3 end
	if _G.AFG_TAT_DOT2 then
	elseif id == "2.1" then
		for i, c in R.D2.ca21 do lungCa("C21_" .. i, c[1], vw(c[2].X, 0, c[2].Z), c[3], (ts - c[4]) / c[5]) end
	elseif id == "37.2" then
		for i = 1, 12 do an1(F, "Bot" .. i) end
		botLan("B37", R.D2.bot37, 1 + 4 * em(k), ts, em(k * 1.3))
	elseif id == "38.2" then
		for i, c in R.D2.ca38 do lungCa("C38_" .. i, c[1], vw(c[2].X, 0, c[2].Z), c[3], (ts - c[4]) / c[5]) end
		botLan("B38a", R.D2.ca38[1][1], 2.5 + 2 * em(k), ts, .5) botLan("B38b", R.D2.ca38[2][1], 2.5 + 2 * em(k), ts, .5)
	elseif id == "39.1" then -- bóng cá riêng (khối QuySo_Bong dùng chung bị ẩn ở câu 39): thân dẹt + đuôi, lớn dần, 2 chấm mắt đỏ
		local co = .45 + .55 * em(k * 1.15)
		local L, Wd = 24 * co, 8 * co
		local dir = vw(0, 0, 1) local ngang = dir:Cross(Y).Unit
		local C = R.D2.bong39 + ngang * math.sin(ts * 2) * .3
		local mau = Color3.fromRGB(10, 14, 24)
		local th = k2("Bong39", mau, "Elip", V(Wd, .12, L))
		if th then th.CFrame = CFrame.lookAt(C, C + dir) th.Transparency = .2 end -- nổi sát mặt nước (sóng Terrain che khối thấp hơn mặt)
		local du = k2("BongDuoi39", mau, Enum.PartType.Block, V(Wd * .7, .15, L * .18))
		if du then du.CFrame = CFrame.lookAt(C - dir * L * .55, C - dir * L) * CFrame.Angles(0, math.sin(ts * 6) * .3, 0) du.Transparency = .45 end
		local dau = C + dir * L * .36
		local sang = em((ts - .25) / .35) -- mắt bật sáng trước chữ "Cá Mặt Quỷ" (ts .86)
		for i, sg in { -1, 1 } do
			local e = k2("Mat39_" .. i, Color3.fromRGB(255, 30, 30), Enum.PartType.Ball, V(1, 1, 1) * (.35 + .35 * co))
			if e then e.Material = Enum.Material.Neon e.CFrame = CFrame.new(dau + ngang * sg * Wd * .22 + V(0, .2, 0)) e.Transparency = 1 - sang * .95 end
		end
	elseif id == "63.1" then
		botLan("B63", R.D2.bot63, 1.2 + 2.3 * em(k), ts, em(k * 1.5))
	elseif id == "69.1" then
		local p = workspace.BTV32_KhoiXam.DaoCuCau:FindFirstChild("QuySo_Dau")
		if p then
			local them = R.D2.chim69 * 30 * em((k - .45) / .45) -- chữ "chìm" ~ k .46: đầu cá còn nửa trên nước, rồi chìm hẳn -- chìm hẳn xuống đáy, đỉnh đầu xuống dưới mặt nước
			p.CFrame = p.CFrame + V(0, -them, 0)
			local vo = workspace:FindFirstChild("BTV32_VoDaoCu", true) vo = vo and vo:FindFirstChild("Vo_QuySo_Dau")
			if vo and vo:GetPivot().Y > -500 then
				vo:PivotTo(vo:GetPivot() + V(0, -them, 0))
				local md = vo:FindFirstChild("MoiDen", true) if md then md.Transparency = math.clamp((k - .35) / .3, 0, 1) end -- đèn mồi tắt dần
			end
			local C = V(p.Position.X, NUOC, p.Position.Z)
			local kk = math.clamp((k - .35) / .6, 0, 1) -- nước khép: vòng bọt co lại
			if kk > 0 then vong("K69", C, 14 * (1 - .8 * em(kk)) + 1, 26, 1.1, .1 + .5 * kk, ts) end
		end
	end
	local G = workspace:FindFirstChild("sua-a-f-g") local f = G and G:FindFirstChild("Dot2")
	if f then for _, p in f:GetChildren() do if not dung2[p.Name] and p.Position.Y > -500 then p.CFrame = XA end end end
end
function R.sauDC_G(M, s, ts, q, F)
	R.dot1(M, s, ts, q, F)
	R.dot2(M, s, ts, q, F)
	if s.id ~= "55.1" then tuaDay(nil, nil, nil, 0, false) end
	if s.id == "55.1" then
		local d = F:FindFirstChild("Day") if not (d and d.Position.Y > -500) then return end
		local a, b = hai(d) local dir = (b - a).Unit if dir.Y > -.05 then return end
		local W = a + dir * ((a.Y - NUOC) / -dir.Y)
		datDay(d, a, W)
		bongCa(W, dir, ts, R.CA55)
		tuaDay(a, dir, d.Color, math.clamp(ts / 1.71, 0, 1), true)
		for i = 1, 4 do local t = F:FindFirstChild("Tho" .. i) if t and t.Position.Y > -500 then t.Size = V(t.Size.X * 1.4, .08, .08) end end
	elseif s.id == "58.1" then
		local d = F:FindFirstChild("DayVuaN") if not (d and d.Position.Y > -500) then return end
		local _, p = hai(d) local K = R.K58 local dl = K - p
		for _, x in F:GetChildren() do if x:IsA("BasePart") and x.Name:sub(1, 3) == "Nut" and x.Position.Y > -500 then x.CFrame = x.CFrame + dl end end
		datDay(d, K + (DOI - K).Unit * 9, K)
		bongCa(K, DOI - K, ts, R.CA58) -- thân cá kéo ra xa bờ, về phía đồi
	end
end

function R.sauDC(M, s, ts, q, F)
	if R.sauDC_G and F then R.sauDC_G(M, s, ts, q, F) end
	if not CAN_CHUNG[s.id] or not (q and q.G and q.G.nguc and F) then return end
	local g = workspace:FindFirstChild("BTV32_DienVien") g = g and g:FindFirstChild("G")
	local bl = g and g:FindFirstChild("PhuKien") and g.PhuKien:FindFirstChild("balo")
	local gt = g and g:FindFirstChild("Torso")
	if not (bl and gt) then return end
	local P = bl.Position
	local cu = CFrame.lookAt(P, P - q.G.nguc.LookVector) * CFrame.new(0, .95, -.5)
	local moi = CFrame.lookAt(P, P - gt.CFrame.LookVector, gt.CFrame.UpVector) * CFrame.new(0, .95, -.5)
	local dl = moi * cu:Inverse()
	for _, p in F:GetChildren() do
		if p:IsA("BasePart") and p.Name:sub(1, 3) == "Bap" and p.CFrame.Y > -500 then p.CFrame = dl * p.CFrame end
	end
end

return R
]==] m.Parent = f
local md = RS:FindFirstChild("BTV32_MayDien")
if not md then return "KHÔNG THẤY BTV32_MayDien" end
local src = md.Source
local dong = {} for l in (src .. "\n"):gmatch("(.-)\n") do if not l:find("-- [sua-a-f-g]", 1, true) then table.insert(dong, l) end end
src = table.concat(dong, "\n")
local MOC = "-- [sua-a-f-g]"
local function chen(neo, them, truoc)
	local i, j = src:find(neo, 1, true)
	if not i then table.insert(log, "THIẾU NEO: " .. neo:gsub("\n", "")) return end
	if src:find(neo, j + 1, true) then table.insert(log, "NEO TRÙNG: " .. neo:gsub("\n", "")) return end
	if truoc then src = src:sub(1, i - 1) .. them .. " " .. MOC .. "\n" .. src:sub(i) else src = src:sub(1, j) .. them .. " " .. MOC .. "\n" .. src:sub(j + 1) end
	table.insert(log, "ok " .. neo:gsub("[\n\t]", ""):sub(1, 24))
end
chen("M.vw = vw\n", "local SUA_AFG")
chen("\tgiat = { ", "\tgiatManh = { nodT = -.34, nod = -.34, spine = -.26, shL = .85, shR = .85, abL = .45, abR = .45, elL = .65, elR = .65, nay = 1.6 },", true)
chen("\tlocal q = DV.xem(s.cau, giay)\n", "\tif SUA_AFG and SUA_AFG.sauDV then SUA_AFG.sauDV(M, s, ts, q) end")
chen("\tif DC[id] then DC[id](ts, D, k, q) end\n", "\tif SUA_AFG and SUA_AFG.sauDC then SUA_AFG.sauDC(M, s, ts, q, F) end")
local k = src:match(".*()return M%s*$")
if k then src = src:sub(1, k - 1) .. 'do local f = game:GetService("ReplicatedStorage"):FindFirstChild("sua-a-f-g") local m = f and f:FindFirstChild("SuaMayDien") if m then local ok, r = pcall(require, m:Clone()) if ok then SUA_AFG = r if r.chuanBi then r.chuanBi(M) end else warn("SuaMayDien: " .. tostring(r)) end end end ' .. MOC .. "\n" .. src:sub(k) table.insert(log, "ok nạp")
else table.insert(log, "THIẾU NEO: return M") end
md.Source = src
return table.concat(log, " · ")

	end)
	bao("F: " .. tostring(r))
end

do -- F U2 cần tre (nguồn: sua_F1_can_tre.luau)
	local ok, r = pcall(function()
-- sua_F1_can_tre.luau (26/11, sua-a-f-g): U2 — Gà dùng cần tre suốt phim.
-- Thay PhuKien.CanHinh của vai G bằng mẫu "TreBun" (K1_TreBun, cần tre) trong RS.BTV32_CanMau, cùng cách can_vai.luau gắn.
-- Giữ bản cũ ở RS.BTV32_CanMau.G_CanCu để trả lại nếu người dùng không duyệt: chạy với _G.F1_TRA = true.
local RS = game:GetService("ReplicatedStorage")
local KHO = RS.BTV32_CanMau
local XA = CFrame.new(0, -900, 0)
local g = workspace.BTV32_DienVien.G
local pk = g.PhuKien local can = pk.CanCau
local cu = pk:FindFirstChild("CanHinh")
if _G.F1_TRA then
	local bk = KHO:FindFirstChild("G_CanCu") assert(bk, "không có bản cũ")
	if cu then cu:Destroy() end
	local h = bk:Clone() h.Name = "CanHinh" h:PivotTo(XA) h.Parent = pk
	return "đã trả cần cũ"
end
if cu and not KHO:FindFirstChild("G_CanCu") then local bk = cu:Clone() bk.Name = "G_CanCu" bk.Parent = KHO end
if cu then cu:Destroy() end
local mau = KHO.TreBun
local h = mau:Clone()
h:ScaleTo(h:GetScale() * can.Size.X * .92 / mau:GetAttribute("Dai0")) -- Gà nhỏ: cần ngắn hơn cần bà bún chút
h.Name = "CanHinh"
h:SetAttribute("DayMau", Color3.fromRGB(240, 240, 240)) h:SetAttribute("DayDay", .07) h:SetAttribute("Phao", true)
h:SetAttribute("Cam", nil) -- camTay tính lại điểm cán
h:PivotTo(XA) h:SetAttribute("Xa", true)
h.Parent = pk
return ("G → TreBun, %d part"):format(#h:GetDescendants())

	end)
	bao("F: " .. tostring(r))
end
--</F>

-- ===== G. logic (DUYỆT 26/11, cả U18/U19) =====
--<G>
do -- G L21 cỏ, L5 đèn hộp, L16 vũng nước (nguồn: sua_G_nhap.luau)
	local ok, r = pcall(function()
-- sua_G_nhap.luau (26/11, sua-a-f-g): nháp nhóm G phần bối cảnh. Chạy lại ra cùng kết quả.
-- L21 S17.2: cỏ Terrain (Grass) mọc xuyên sàn gỗ khối xám DayNha.LoiRaHo → đổi Grass→Ground trong ô voxel nằm dưới sàn.
-- L5  S16.3: mặt trước hộp PT_Tiem.PT_GheQuay (Bố ngồi) chìm trong bóng → đèn phụ không đổ bóng phía máy.
-- L16 S74.1: thuyền Mom.GheChoi nằm trên đá khô → khoét vũng nước Terrain quanh thuyền.
local V = Vector3.new
local log = {}
local T = workspace.Terrain
local G = workspace:FindFirstChild("sua-a-f-g") or Instance.new("Folder") G.Name = "sua-a-f-g" G.Parent = workspace
local DP = G:FindFirstChild("DenPhu") or Instance.new("Folder") DP.Name = "DenPhu" DP.Parent = G

-- L21
local s = workspace.BTV32_KhoiXam.DayNha:FindFirstChild("LoiRaHo")
if s then
	local half = V(s.Size.X / 2 + 1, 0, s.Size.Z / 2 + 1)
	local c = s.Position
	local r = math.max(s.Size.X, s.Size.Z)
	local reg = Region3.new(c - V(r, 4, r), c + V(r, 1, r)):ExpandToGrid(4)
	local mats, occ = T:ReadVoxels(reg, 4)
	local n = 0
	local x0 = reg.CFrame.Position - reg.Size / 2
	for x = 1, mats.Size.X do for y = 1, mats.Size.Y do for z = 1, mats.Size.Z do
		if mats[x][y][z] == Enum.Material.Grass then
			local p = x0 + V(x - .5, y - .5, z - .5) * 4
			local l = s.CFrame:PointToObjectSpace(p)
			if math.abs(l.X) <= half.X and math.abs(l.Z) <= half.Z then mats[x][y][z] = Enum.Material.Ground n += 1 end
		end
	end end end
	T:WriteVoxels(reg, 4, mats, occ)
	table.insert(log, "L21 Grass→Ground " .. n)
else table.insert(log, "L21 KHÔNG THẤY LoiRaHo") end

-- L5
local h = workspace.BTV32_KhoiXam:FindFirstChild("PT_Tiem") and workspace.BTV32_KhoiXam.PT_Tiem:FindFirstChild("PT_GheQuay")
if h then
	local cam = V(-464.4, 6.7, -440.3) -- máy S16.3
	local d = (cam - h.Position) d = V(d.X, 0, d.Z).Unit
	local p = DP:FindFirstChild("Tiem_GheQuay_16.3") or Instance.new("Part")
	p.Name = "Tiem_GheQuay_16.3" p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false
	p.Transparency = 1 p.Size = V(.2, .2, .2) p.CFrame = CFrame.new(h.Position + d * 2.6 + V(0, .4, 0))
	local l = p:FindFirstChildOfClass("PointLight") or Instance.new("PointLight")
	l.Range = 7 l.Brightness = 1.2 l.Color = Color3.fromRGB(255, 225, 185) l.Shadows = false l.Parent = p
	p.Parent = DP
	table.insert(log, "L5 đèn hộp")
else table.insert(log, "L5 KHÔNG THẤY PT_GheQuay") end

-- L16
local b = workspace.BTV32_KhoiXam:FindFirstChild("Mom") and workspace.BTV32_KhoiXam.Mom:FindFirstChild("GheChoi")
if b then
	local day = b.Position.Y - b.Size.Y / 2 -- đáy thuyền
	local mat = day + .7 -- mặt nước: ngập 0,7 stud thân thuyền
	local cf = CFrame.new(b.Position.X, 0, b.Position.Z) * (b.CFrame - b.Position)
	local sz = V(b.Size.X + 7, 0, b.Size.Z + 7)
	local SS = game:GetService("ServerStorage")
	if not SS:FindFirstChild("AFG_Terrain_GheChoi") then -- sao lưu đá quanh thuyền (lần đầu); trả lại: T:PasteRegion(bk, Vector3int16 từ bk:GetAttribute("Goc"), true)
		local lo = Vector3int16.new(math.floor((b.Position.X - 12) / 4), math.floor((b.Position.Y - 6) / 4), math.floor((b.Position.Z - 12) / 4))
		local hi = Vector3int16.new(math.floor((b.Position.X + 12) / 4), math.floor((b.Position.Y + 6) / 4), math.floor((b.Position.Z + 12) / 4))
		local bk = T:CopyRegion(Region3int16.new(lo, hi))
		bk.Name = "AFG_Terrain_GheChoi" bk:SetAttribute("Goc", Vector3.new(lo.X, lo.Y, lo.Z)) bk.Parent = SS
	end
	local bk = SS:FindFirstChild("AFG_Terrain_GheChoi") -- chạy lại: trả đá gốc trước rồi mới khoét (idempotent)
	local g0 = bk:GetAttribute("Goc") T:PasteRegion(bk, Vector3int16.new(g0.X, g0.Y, g0.Z), true)
	-- 26/11 lần 2: vũng chữ nhật trông như miếng dán → 3 trụ tròn dọc trục thuyền (giữa r 4,4, hai đầu r 3,6)
	local truc = b.CFrame.RightVector truc = V(truc.X, 0, truc.Z).Unit
	-- lưu ý: đổ Water vào ô còn Rock thì Rock vẫn thắng (ReadVoxels trả Rock) → khoét Air y 8..18 trước, rồi Water y 8..12 (mặt ~11,4)
	local function tru(fn) for _, t in { -2.6, 0, 2.6 } do fn(V(b.Position.X, 0, b.Position.Z) + truc * t, (t == 0) and 4.4 or 3.6) end end
	tru(function(c, r) T:FillCylinder(CFrame.new(c + V(0, 13, 0)), 10, r, Enum.Material.Air) end)
	tru(function(c, r) T:FillCylinder(CFrame.new(c + V(0, 10, 0)), 4, r, Enum.Material.Water) end)
	table.insert(log, ("L16 vũng nước mặt %.1f"):format(mat))
else table.insert(log, "L16 KHÔNG THẤY GheChoi") end
return table.concat(log, " · ")

	end)
	bao("G: " .. tostring(r))
end

do -- G U18/U19 máy 55.1, 58.1 (nguồn: sua_G2_cam.luau)
	local ok, r = pcall(function()
-- sua_G2_cam.luau (26/11, sua-a-f-g) DUYỆT 26/11 (người dùng chọn 2): U18/U19 máy mới — đặc tả cận lúc đầu, kéo chậm ra thấy mặt nước.
-- Ghi thật vào nguồn ReplicatedStorage.BTV32_Cam (cùng cách sua-b-e/ap_dung.luau); toạ độ hệ làng. Chạy lại ra cùng kết quả.
-- Logic dây + thớ túa + bóng cá: SuaMayDien.luau R.sauDC_G.
-- cũ: 55.1 p {13.994,9.399,-3.398} p2 {13.274,9.327,-3.146} t {6,8.6,-0.6} f 20 · 58.1 p {1.386,7.602,-4.62} p2 {1.765,7.548,-4.078} t {5.6,7,1.4} f 20
local CAM_G = {
	["55.1"] = { p = {2.93, 9.64, 1.47}, t = {5.96, 8.54, -0.7}, f = 30, p2 = {3.09, 23.6, 8.72}, t2 = {2.28, 2.41, -10.51}, f2 = 45, kieu = "đặc tả cận → kéo ra · sửa G 26/11" },
	["58.1"] = { p = {-6.01, -0.58, -3.75}, t = {-7.71, -1.73, -5.44}, f = 30, p2 = {-2.74, 6.6, -0.47}, t2 = {-7.71, -1.2, -5.44}, f2 = 35, kieu = "đặc tả cận → kéo ra · sửa G 26/11" },
}
local function luau(v)
	if type(v) == "table" then
		local l = {}
		if #v > 0 then for _, x in v do table.insert(l, luau(x)) end return "{" .. table.concat(l, ",") .. "}" end
		for k, x in v do table.insert(l, '["' .. k .. '"]=' .. luau(x)) end
		table.sort(l) return "{" .. table.concat(l, ",\n") .. "}"
	elseif type(v) == "string" then return string.format("%q", v) end
	return tostring(v)
end
local m = game:GetService("ReplicatedStorage"):FindFirstChild("BTV32_Cam")
if not m then return "THIEU ReplicatedStorage.BTV32_Cam" end
local src, bao = m.Source, {}
for id, cam in CAM_G do
	local a = src:find('%["' .. id:gsub("%.", "%%.") .. '"%]={')
	if not a then table.insert(bao, "THIEU Cam " .. id) else
		local i = src:find("{", a, true) local j, sau = i, 0
		repeat local ch = src:sub(j, j) if ch == "{" then sau += 1 elseif ch == "}" then sau -= 1 end j += 1 until sau == 0
		src = src:sub(1, i - 1) .. luau(cam) .. src:sub(j)
		table.insert(bao, "Cam " .. id)
	end
end
if src ~= m.Source then m.Source = src end
return table.concat(bao, " · ")

	end)
	bao("G: " .. tostring(r))
end
--</G>

-- ===== Đợt 1 dây (DUYỆT 26/11): CM #81/#82 S41.1, #102 S56.1, #101 S55.1 (đã đạt nhờ U18) =====
--<D1>
do -- Đợt 1 dây máy 41.1 (logic dây ở SuaMayDien R.dot1, nằm trong mục F) (nguồn: sua_D1_cam.luau)
	local ok, r = pcall(function()
-- sua_D1_cam.luau (26/11, sua-a-f-g) DUYỆT 26/11: đợt 1 dây CM #81/#82 S41.1 — máy chéo 3/4 thấy ngọn cần tre + sợi bún căng/đứt, vẫn thấy mặt bà + bảng KG.
-- Ghi thật vào nguồn ReplicatedStorage.BTV32_Cam (cùng cách sua_G2_cam.luau); toạ độ hệ làng. Chạy lại ra cùng kết quả.
-- Dây đứt bật đôi + ẩn cột CocPhan ở 41.1 + cần Gà 56.1: SuaMayDien.luau R.dot1.
-- cũ: 41.1 p {-13.616,8.351,-7.495} p2 {-13.297,8.325,-6.581} t {-10.075,8.063,2.66} f 30
local CAM_G = {
	["41.1"] = { an = {}, p = {-10.71, 9.78, -9.51}, t = {-9.79, 8.8, 0.63}, f = 42, p2 = {-10.6, 9.7, -8.6}, t2 = {-9.79, 8.8, 0.63}, f2 = 42, kieu = "chéo 3/4 thấy cần + sợi bún · sửa đợt 1 26/11" },
}
local function luau(v)
	if type(v) == "table" then
		local l = {}
		if #v > 0 then for _, x in v do table.insert(l, luau(x)) end return "{" .. table.concat(l, ",") .. "}" end
		for k, x in v do table.insert(l, '["' .. k .. '"]=' .. luau(x)) end
		table.sort(l) return "{" .. table.concat(l, ",\n") .. "}"
	elseif type(v) == "string" then return string.format("%q", v) end
	return tostring(v)
end
local m = game:GetService("ReplicatedStorage"):FindFirstChild("BTV32_Cam")
if not m then return "THIEU ReplicatedStorage.BTV32_Cam" end
local src, bao = m.Source, {}
for id, cam in CAM_G do
	local a = src:find('%["' .. id:gsub("%.", "%%.") .. '"%]={')
	if not a then table.insert(bao, "THIEU Cam " .. id) else
		local i = src:find("{", a, true) local j, sau = i, 0
		repeat local ch = src:sub(j, j) if ch == "{" then sau += 1 elseif ch == "}" then sau -= 1 end j += 1 until sau == 0
		src = src:sub(1, i - 1) .. luau(cam) .. src:sub(j)
		table.insert(bao, "Cam " .. id)
	end
end
if src ~= m.Source then m.Source = src end
return table.concat(bao, " · ")

	end)
	bao("D1: " .. tostring(r))
end
--</D1>
-- Đợt 2 nước + cá (DUYỆT 26/11, người dùng chọn 2): CM #5 S2.1, #75 S37.2, #77 S38.2, #79 S39.1, #117 S63.1, #127 S69.1.
--<D2>
do -- Đợt 2 nước + cá máy 37.2/38.2/39.1/63.1/69.1 (hiệu ứng ở SuaMayDien R.dot2, nằm trong mục F) (nguồn: sua_D2_cam.luau)
	local ok, r = pcall(function()
-- sua_D2_cam.luau (26/11, sua-a-f-g) DUYỆT 26/11 (người dùng chọn 2: duyệt cả 7): đợt 2 nước + cá — máy mới thấy mặt nước cho CM #75 S37.2, #77 S38.2, #79 S39.1, #117 S63.1, #127 S69.1.
-- Ghi thật vào nguồn ReplicatedStorage.BTV32_Cam (cùng cách sua_D1_cam.luau); toạ độ hệ làng. Chạy lại ra cùng kết quả.
-- Hiệu ứng (bọt, lưng cá, bóng mắt đỏ, cá chìm + nước khép): SuaMayDien.luau R.dot2. S2.1 giữ máy cũ.
-- cũ: 37.2 p {-23.644,7.322,-10.431} t {-16,6.689,2.804} f 45
--      38.2 p {-20.584,7.405,-9.563} p2 {-20.171,7.355,-8.418} t/t2 {-15.995,6.845,3.154} f 45
--      39.1 p {1.459,7.899,-30.327} t {0.035,7.304,-14.916} f 45
--      63.1 p {-61.098,8.551,-652.082} p2 {-61.179,8.51,-652.894} t/t2 {-62,8.1,-661.1} f 20 (đặc tả nhãn "Mồi nhà Vua")
--      69.1 p {-115.8,23.1,-56} p2 {-121.08,25.26,-51.2} t/t2 {-74,6,-94} f 59.26
local CAM_G = {
	["37.2"] = { an = {}, p = {-26, 4, -18}, t = {-16, 2, 2.9}, f = 45, kieu = "thấp sau mặt nước: Gà trên, bọt lan dưới · đợt 2 26/11" },
	["38.2"] = { an = {}, p = {-22, 55, -44}, t = {-1, -2, -44}, f = 60, kieu = "trên cao nhìn xuống đầu bến chữ T: lưng cá hai đầu bến · đợt 2 26/11" },
	["39.1"] = { an = {}, p = {-30, 3, -12}, t = {-7, 1.5, -14}, f = 45, kieu = "thấp cạnh bến: dân làng hét trên, bóng cá mắt đỏ dưới · đợt 2 26/11" },
	["63.1"] = { an = {}, p = {-2, 9, 1}, t = {-7.7, -2, -5.4}, f = 40, kieu = "nhìn xuống chỗ dây vua chạm nước: bọt sủi · đợt 2 26/11" },
	["69.1"] = { an = {}, p = {-8, 8, -50}, t = {-31, 0, -85}, f = 45, kieu = "từ đầu bến nhìn đầu cá quỷ chìm, nước khép · đợt 2 26/11" },
}
local function luau(v)
	if type(v) == "table" then
		local l = {}
		if #v > 0 then for _, x in v do table.insert(l, luau(x)) end return "{" .. table.concat(l, ",") .. "}" end
		for k, x in v do table.insert(l, '["' .. k .. '"]=' .. luau(x)) end
		table.sort(l) return "{" .. table.concat(l, ",\n") .. "}"
	elseif type(v) == "string" then return string.format("%q", v) end
	return tostring(v)
end
local m = game:GetService("ReplicatedStorage"):FindFirstChild("BTV32_Cam")
if not m then return "THIEU ReplicatedStorage.BTV32_Cam" end
local src, bao = m.Source, {}
for id, cam in CAM_G do
	local a = src:find('%["' .. id:gsub("%.", "%%.") .. '"%]={')
	if not a then table.insert(bao, "THIEU Cam " .. id) else
		local i = src:find("{", a, true) local j, sau = i, 0
		repeat local ch = src:sub(j, j) if ch == "{" then sau += 1 elseif ch == "}" then sau -= 1 end j += 1 until sau == 0
		src = src:sub(1, i - 1) .. luau(cam) .. src:sub(j)
		table.insert(bao, "Cam " .. id)
	end
end
if src ~= m.Source then m.Source = src end
return table.concat(bao, " · ")

	end)
	bao("D2: " .. tostring(r))
end
--</D2>

return table.concat(log, " · ")
