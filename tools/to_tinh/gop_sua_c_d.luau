-- ap_dung.luau — phiên sua-c-d, nhóm D (26/11). Chạy trên GỐC/master bất kỳ, chạy lại nhiều lần ra cùng kết quả.
-- Nhóm C đã nằm trong master (v93), không dựng lại ở đây.
-- Tạo mới: Workspace["sua-c-d"] { AnhBaCup, KhungTranhVua, OKhoa_Dong, OKhoa_Mo }.
-- + Workspace["sua-c-d"].Dot1 (đợt 1: biển KG/cá treo 5 nhà (KHÔNG nhà Gà), quán bún, cá vàng, BÚN DAI NHẤT LÀNG, cá trê, lược, 89→90 TUỔI, GIUN 5 XU, cờ hội) — chạm chung xem header dot1.
-- + Workspace["sua-c-d"].Dot2b (đợt 2b: bảng ĐÓNG CỬA S18.2, chìa KHO S34.1, hũ mồi nút thắt S35.1, bàn quán S32.1, lịch cũ S60.1, cán 20 vạch + vải S61.2, S71.1 giữ cũ) — chạm: Pho.BanQuan, Pho.GheGa32 ẩn.
-- Chạm vật dùng chung:
--   Workspace.BTV32_KhoiXam.PT_Kho.PT_OKhoa .Transparency = 1 (khối xám ổ khoá)
--   StarterGui.AnhGiaDinh_That.Anh_TranhVua .Enabled = false (ảnh cũ khối vuông) + thêm StarterGui.AnhGiaDinh_That["sua-c-d_AnhVua"] (ảnh 19 năm mới: shadow hoàng hôn + cá Codex rbxassetid://128516902603982 + cần sau lưng)
--   ReplicatedStorage.BTV32_MayDien: BANG.bien_nam "19 NĂM" → "20 NĂM"; thêm 1 dòng bật/tắt ổ khoá mở ở S34.2 (nửa sau shot)
-- Asset: 15132019926 (cúp vàng), 15714508687 (ổ khoá đóng/mở). Nạp bằng InsertService; nếu đã có ServerStorage["sua-c-d_mau"] thì dùng lại.
local RS, SS = game:GetService("ReplicatedStorage"), game:GetService("ServerStorage")
local V, CF, A, R = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local TEN = "sua-c-d"
local out, loi = {}, {}
local function tim(goc, duong) local x = goc for ten in duong:gmatch("[^%.]+") do x = x and x:FindFirstChild(ten) end if not x then table.insert(loi, "khong thay " .. duong) end return x end
local KX = workspace:FindFirstChild("BTV32_KhoiXam")
local bang = tim(workspace, "BTV32_KhoiXam.Ben.BangXepHang")
local okhoa = tim(workspace, "BTV32_KhoiXam.PT_Kho.PT_OKhoa")
local tv = tim(workspace, "BTV32_KhoiXam.Pho.TranhVua")
local gui = tim(game.StarterGui, "AnhGiaDinh_That.Anh_TranhVua")
local md = tim(RS, "BTV32_MayDien")
if #loi > 0 then return "DUNG: " .. table.concat(loi, "; ") end

local cu = workspace:FindFirstChild(TEN) if cu then cu:Destroy() end
local W = Instance.new("Folder") W.Name = TEN W.Parent = workspace

-- mẫu asset (nạp 1 lần, giữ trong ServerStorage["sua-c-d_mau"])
local kho = SS:FindFirstChild(TEN .. "_mau") or Instance.new("Folder") kho.Name = TEN .. "_mau" kho.Parent = SS
local function mau(ten, id)
	local x = kho:FindFirstChild(ten) if x then return x end
	-- bản riêng/place file không có quyền LoadAsset: chèn trước bằng công cụ MCP insert_asset (assetName = ten) → nằm ở Workspace, chuyển vào kho
	x = workspace:FindFirstChild(ten) if x then x.Parent = kho return x end
	local ok, m = pcall(function() return game:GetService("InsertService"):LoadAsset(id) end)
	if not ok then table.insert(loi, "khong nap asset " .. id .. " (hay chen bang insert_asset, assetName=" .. ten .. "): " .. tostring(m)) return nil end
	m.Name = ten m.Parent = kho return m
end
local mCup = mau("Cup_15132019926", 15132019926)
local mKhoa = mau("OKhoa_15714508687", 15714508687)
if not (mCup and mKhoa) then W:Destroy() return "DUNG: " .. table.concat(loi, "; ") end
local function sau(root, ten) for _, d in root:GetDescendants() do if d.Name == ten then return d end end end

local function p(par, ten, size, mau3, cf, vl, shape)
	local x = Instance.new("Part") x.Name = ten x.Size = size x.Color = mau3 x.CFrame = cf x.Material = vl or Enum.Material.SmoothPlastic
	if shape then x.Shape = shape end
	x.Anchored = true x.CanCollide = false x.CanQuery = false x.CanTouch = false x.TopSurface = 0 x.BottomSurface = 0 x.Parent = par
	return x
end
local function chu(part, s, mau3)
	local g = Instance.new("SurfaceGui") g.Face = Enum.NormalId.Front g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud g.PixelsPerStud = 70 g.LightInfluence = .3 g.Parent = part
	local t = Instance.new("TextLabel") t.Size = UDim2.fromScale(1, 1) t.BackgroundTransparency = 1 t.TextScaled = true t.TextColor3 = mau3 t.Text = s
	t.FontFace = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Bold) t.Parent = g
end
local function sach(m) for _, d in m:GetDescendants() do
	if d:IsA("BasePart") then d.Anchored = true d.CanCollide = false d.CanQuery = false d.CanTouch = false
	elseif d:IsA("LuaSourceContainer") or d:IsA("ParticleEmitter") or d:IsA("ClickDetector") then d:Destroy() end end end
local function model(ten) local m = Instance.new("Model") m.Name = ten m.Parent = W return m end

-------------------------------------------------- U7 S11.1 ảnh 3 cúp trên mặt bảng xếp hạng (chỗ trống bên phải khung)
do
	local m = model("AnhBaCup")
	local n = V(.7071, 0, -.7071) -- pháp tuyến mặt bảng hướng về máy S11.1 (đo bằng raycast 26/11)
	local P0 = V(-10.74, 13.1, 37.34) -- điểm trúng mặt bảng tại (0.8, 0.22) khung 9:16 của S11.1
	local f = CFrame.lookAt(P0 + n * .08, P0 + n * 2)
	local GO, VANG = rgb(95, 60, 35), rgb(215, 170, 70)
	p(m, "Nen", V(4.6, 3.4, .08), rgb(30, 45, 105), f, Enum.Material.Fabric)
	for _, s in { -1, 1 } do
		p(m, "KhungNgang" .. s, V(5, .3, .3), GO, f * CF(0, s * 1.85, -.12), Enum.Material.Wood)
		p(m, "KhungDoc" .. s, V(.3, 4, .3), GO, f * CF(s * 2.35, 0, -.12), Enum.Material.Wood)
		p(m, "VienNgang" .. s, V(4.6, .06, .05), VANG, f * CF(0, s * 1.68, -.06), Enum.Material.Metal)
		p(m, "VienDoc" .. s, V(.06, 3.4, .05), VANG, f * CF(s * 2.18, 0, -.06), Enum.Material.Metal)
	end
	p(m, "Ke", V(4.4, .12, .45), GO, f * CF(0, -1.25, -.25), Enum.Material.Wood)
	local goc = mCup:FindFirstChildWhichIsA("Model") or mCup
	for i = -1, 1 do
		local c = goc:Clone() c.Name = "Cup" .. (i + 2) sach(c)
		local _, sz = c:GetBoundingBox()
		c:ScaleTo(c:GetScale() * 2.0 / sz.Y)
		local cf2, sz2 = c:GetBoundingBox()
		c:PivotTo(f * CF(i * 1.4, -1.19 + sz2.Y / 2, -.3) * A(0, R(180), 0) * (cf2:Inverse() * c:GetPivot()))
		c.Parent = m
	end
	chu(p(m, "BienNam", V(2.2, .45, .06), rgb(240, 230, 200), f * CF(0, -2.35, -.1)), "3 NĂM LIỀN", rgb(110, 30, 30))
	table.insert(out, "anh 3 cup")
end

-------------------------------------------------- U13 ổ khoá asset thay khối PT_OKhoa (đóng; S34.2 nửa sau bật mở)
do
	local ax, az = okhoa.CFrame.XVector, okhoa.CFrame.ZVector -- X = pháp tuyến cửa, Z = ngang
	for ten, nguon in { OKhoa_Dong = "PadlockCloseModel", OKhoa_Mo = "PadlockOpenModel" } do
		local g = sau(mKhoa, nguon) if not g then table.insert(loi, "asset khoa thieu " .. nguon) continue end
		local c = g:Clone() c.Name = ten sach(c)
		local _, sz = c:GetBoundingBox()
		c:ScaleTo(c:GetScale() * 1.3 / math.max(sz.Y, sz.X))
		local cf2 = c:GetBoundingBox()
		c:PivotTo(CFrame.fromMatrix(okhoa.Position + ax * .1, az, V(0, 1, 0)) * (cf2:Inverse() * c:GetPivot()))
		c.Parent = W
		if ten == "OKhoa_Mo" then for _, d in c:GetDescendants() do if d:IsA("BasePart") then d.Transparency = 1 end end end
	end
	okhoa.Transparency = 1
	table.insert(out, "o khoa")
end

-------------------------------------------------- U14 S32.2 tranh Vua Câu Cá = khung trống chờ ảnh
do
	local m = model("KhungTranhVua")
	local f = tv.CFrame -- mặt trước = +Z (nhãn "VUA CÂU CÁ ?" ở z +0.3)
	local GO, VANG = rgb(110, 70, 40), rgb(215, 170, 70)
	p(m, "NenTrong", V(5.1, 3.5, .04), rgb(238, 228, 205), f * CF(0, -.4, .17))
	p(m, "VienTrong", V(5.3, 3.7, .02), VANG, f * CF(0, -.4, .155), Enum.Material.Metal)
	p(m, "KhungTren", V(6.2, .22, .14), GO, f * CF(0, 2.4, .22), Enum.Material.Wood)
	p(m, "KhungDuoi", V(6.2, .4, .14), GO, f * CF(0, -2.3, .22), Enum.Material.Wood)
	for _, s in { -1, 1 } do p(m, "KhungDoc" .. s, V(.4, 5, .14), GO, f * CF(s * 2.9, 0, .22), Enum.Material.Wood) end
	p(m, "Dinh", V(.18, .18, .18), rgb(90, 90, 95), f * CF(0, 1.55, .2), Enum.Material.Metal, Enum.PartType.Ball)
	gui.Enabled = false
	table.insert(out, "khung tranh")
	-- "ảnh 19 năm" (người dùng duyệt 26/11): kiểu shadow ngược sáng hoàng hôn (S1). Vua (diễn viên B thật, đồ Vua) = bóng đen giơ tay,
	-- cần câu đeo chéo sau lưng; cá = ảnh Codex image_gen (cá chép quái kiểu hồn ma, rbxassetid://128516902603982, gốc logs/ab/sua_cd/D/codex_ca/ca_ao.png).
	-- SurfaceGui có ViewportFrame trong Workspace không hiện ở Studio → đặt ở StarterGui.AnhGiaDinh_That["sua-c-d_AnhVua"], Adornee = NenTrong (như ảnh cũ).
	-- Lớp (ZIndex): 1 trời gradient · 2 quầng + mặt trời + vệt nước · 3 ViewportFrame bóng đen (không ánh sáng) · 4 ảnh cá · 5 viền trắng. Thử: anh_vua_shadow.luau.
	local cha = gui.Parent
	local cu2 = cha:FindFirstChild("sua-c-d_AnhVua") if cu2 then cu2:Destroy() end
	local g = Instance.new("SurfaceGui") g.Name = "sua-c-d_AnhVua" g.Adornee = m.NenTrong g.Face = Enum.NormalId.Back
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud g.PixelsPerStud = 160 g.LightInfluence = .35
	local function fr(z, sz, pos, mau3, tr) local f2 = Instance.new("Frame") f2.BorderSizePixel = 0 f2.ZIndex = z f2.Size = sz f2.Position = pos f2.BackgroundColor3 = mau3 f2.BackgroundTransparency = tr or 0 f2.Parent = g return f2 end
	local troi = fr(1, UDim2.fromScale(1, 1), UDim2.new(), Color3.new(1, 1, 1))
	local NUOC = rgb(120, 40, 30)
	local ug = Instance.new("UIGradient") ug.Rotation = 90
	ug.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(70, 20, 40)), ColorSequenceKeypoint.new(.26, rgb(200, 60, 40)), ColorSequenceKeypoint.new(.52, rgb(255, 150, 60)),
		ColorSequenceKeypoint.new(.78, rgb(255, 210, 120)), ColorSequenceKeypoint.new(.79, NUOC), ColorSequenceKeypoint.new(1, NUOC:Lerp(Color3.new(), .5)) })
	ug.Parent = troi
	local MT = rgb(255, 235, 170)
	for _, t in { { 1.9, .82 }, { 1.35, .6 }, { 1, 0 } } do
		local s = .62 * t[1]
		local f2 = fr(2, UDim2.fromScale(s * 560 / 816, s), UDim2.fromScale(.5, .3), MT, t[2]) f2.AnchorPoint = Vector2.new(.5, .5)
		local c = Instance.new("UICorner") c.CornerRadius = UDim.new(.5, 0) c.Parent = f2
	end
	fr(2, UDim2.fromScale(.16, .2), UDim2.fromScale(.42, .79), MT, .55)
	local vp = Instance.new("ViewportFrame") vp.ZIndex = 3 vp.Size = UDim2.fromScale(1, 1) vp.BackgroundTransparency = 1
	vp.Ambient = Color3.new() vp.LightColor = Color3.new() vp.Parent = g
	local wm = Instance.new("WorldModel") wm.Parent = vp
	local function q(size, cf, shape) local x = Instance.new("Part") x.Size = size x.Color = Color3.new() x.CFrame = cf x.Anchored = true if shape then x.Shape = shape end x.Parent = wm return x end
	q(V(30, .6, 6), CF(0, -.3, 0)) -- bến
	for _, x in { -6, 6 } do q(V(.8, 4, .8), CF(x, 1.4, 2.5)) end
	local B = workspace.BTV32_DienVien.B:Clone() sach(B)
	for _, d in B.PhuKien:GetChildren() do
		if d:GetAttribute("DoVua") then for _, x in (d:IsA("BasePart") and { d } or d:GetDescendants()) do if x:IsA("BasePart") then x.Transparency = 0 end end
		elseif d.Name ~= "Mat" then d:Destroy() end -- bỏ cần cũ, tóc, thẻ… (mũ trùm che đầu)
	end
	B.PrimaryPart = B.Torso B:PivotTo(CF(0, 3, 0)) -- mặt hướng -Z về máy ảnh
	local to = B.Torso
	for _, t in { { "Right Arm", 1 }, { "Left Arm", -1 } } do
		B[t[1]].CFrame = to.CFrame * CF(t[2], .5, 0) * A(R(178), 0, R(t[2] * 22)) * CF(t[2] * .5, -.5, 0) -- khớp vai R6, giơ thẳng lên
	end
	for _, d in B:GetDescendants() do if d:IsA("Decal") or d:IsA("Texture") then d:Destroy() end end
	B.Parent = wm
	-- cần câu đeo chéo sau lưng (+Z), nghiêng 42°
	local tam = to.CFrame * CF(-.2, 1.2, .75) * A(0, 0, R(42))
	local function tru(d, r, cf) q(V(d, r, r), cf * A(0, 0, R(90)), Enum.PartType.Cylinder) end
	tru(10, .34, tam) tru(3, .16, tam * CF(0, 6.4, 0) * A(0, 0, R(-6))) tru(.35, .7, tam * CF(.25, -3.4, 0) * A(0, 0, R(90)))
	q(V(.18, 2.6, 1.15), to.CFrame * A(0, 0, R(2))) -- dây đeo chéo ngực
	local cam = Instance.new("Camera") cam.FieldOfView = 42 cam.CFrame = CFrame.lookAt(V(0, 1.8, -24), V(0, 7, 0)) cam.Parent = vp vp.CurrentCamera = cam
	local im = Instance.new("ImageLabel") im.Name = "CaAnh" im.BackgroundTransparency = 1 im.ZIndex = 4
	im.Image = "rbxassetid://128516902603982" im.AnchorPoint = Vector2.new(.5, .5) im.Position = UDim2.fromScale(.5, .39)
	im.Size = UDim2.fromScale(.64, .64 * 816 / 1.473 / 560) im.Rotation = -4 im.Parent = g
	local TR = rgb(246, 240, 226)
	fr(5, UDim2.fromScale(1, .03), UDim2.new(), TR) fr(5, UDim2.fromScale(1, .03), UDim2.fromScale(0, .97), TR)
	fr(5, UDim2.fromScale(.035, 1), UDim2.new(), TR) fr(5, UDim2.fromScale(.035, 1), UDim2.fromScale(.965, 0), TR)
	g.Parent = cha
	table.insert(out, "anh vua shadow")
end

-------------------------------------------------- ĐỢT 1 (D còn lại): biển, quán, nhà — nguồn dot1.luau
-- dot1.luau — ĐỢT 1 đạo cụ/biển còn thiếu (26/11). Dán vào ap_dung.luau TRƯỚC khối "MayDien". Chạy lại nhiều lần ra cùng kết quả.
-- Dựng lại toàn bộ Workspace["sua-c-d"].Dot1 (Folder) từ đầu. Cần có sẵn: RS, SS, V, CF, A, R, rgb, TEN, out, loi, W, kho, mau, p, chu, sach.
-- Mục (shot @giây): 1 S7.1@0.6 cá to treo + biển KG trước các nhà | 2 S8.1@0.9 quán bún: nồi + biển "BÚN 10 XU" + tóc nữ cho BB
--   3 S8.1 cá vàng siêu bự | 4 S8.3@0.6 biển "BÚN DAI NHẤT LÀNG" đọc đủ | 5 S9.1@1.0 cá trê khổng lồ tì cằm lên ghế + đồ cạo râu
--   6 S9.2@0.3 lược to buộc dây trong tay D4 | 7 S10.1@0.8 biển "89→90 TUỔI" sau xe lăn | 8 S16.1@0.6 hũ giun + biển "GIUN 5 XU"
--   9 S18.1@0.5 dây cờ hội xanh/đỏ/vàng sau lưng diễn viên.
-- Asset Toolbox: Toc_14357174165 (tóc búi "Big bun hair", Handle MeshPart) — mọi vật còn lại dựng bằng Part (không script).
-- CHẠM VẬT DÙNG CHUNG (mỗi chỗ lưu giá trị gốc vào Attribute "dot1_<Thuộc tính>" trước khi đổi, đổi lại được):
--   a) Workspace.BTV32_DienVien.BB.PhuKien.non_la .Transparency = 1 (bỏ mũ, nhìn như cao bồi) + thêm part "Dot1_Toc" vào BB.PhuKien (GanXuong=head, GanOffset) = tóc nữ
--   b) Workspace.BTV32_DaoCu6.Bang.bien_bun: .Transparency = 1 và SurfaceGui.Enabled = false (biển đỏ cũ bị cắt chữ; thay bằng biển mới trong khung)
--   c) Workspace.BTV32_KhoiXam.Pho.QuanBun_Noi .Transparency = 1 (khối xám nồi; thay bằng nồi thật)
--   d) Workspace.BTV32_KhoiXam.PT_Tiem.PT_HuGiun .Transparency = 1 (khối xám hũ giun; thay bằng hũ thật) + Workspace.BTV32_DaoCu6.Bang.hu_giun (nhãn "GIUN" của khối xám): Transparency = 1, SurfaceGui.Enabled = false
--   e) Lược S9.2 nằm trong Dot1.LuocTay, hàn (WeldConstraint, Part0 = BTV32_DienVien.D4["Right Arm"]) vào tay phải D4 để đi theo tay; không sửa D4
do
	local DOT = "Dot1"
	local cu = W:FindFirstChild(DOT) if cu then cu:Destroy() end
	local D = Instance.new("Folder") D.Name = DOT D.Parent = W
	local GOK = Enum.Material.Wood
	local BALL = Enum.PartType.Ball
	local VANG = rgb(215, 170, 70)
	local GO = rgb(95, 60, 35)

	local function giu(x, thuoc, gt) -- đổi thuộc tính vật dùng chung, nhớ giá trị gốc
		local k = "dot1_" .. thuoc
		if x:GetAttribute(k) == nil then x:SetAttribute(k, x[thuoc]) end
		x[thuoc] = gt
	end
	local function mod(par, ten) local m = Instance.new("Model") m.Name = ten m.Parent = par return m end
	local function thanh(par, ten, a, b, d, mau3, vl)
		return p(par, ten, V(d, d, math.max((b - a).Magnitude, .01)), mau3, CFrame.lookAt((a + b) / 2, b), vl or Enum.Material.Fabric)
	end
	local function cam(pos, look, fov) return { cf = CFrame.lookAt(pos, pos + look), t = math.tan(math.rad(fov / 2)) } end
	local function tia(c, fx, fy) -- tia nhìn qua toạ độ khung 540x960
		local dx = (fx / 540 - .5) * 2 * c.t * 9 / 16
		local dy = -(fy / 960 - .5) * 2 * c.t
		return (c.cf.LookVector + c.cf.RightVector * dx + c.cf.UpVector * dy)
	end
	local function tai(c, fx, fy, d) return c.cf.Position + tia(c, fx, fy) * d end -- điểm ở độ sâu d (dọc trục nhìn)
	local function taiY(c, fx, fy, y) local dir = tia(c, fx, fy) return c.cf.Position + dir * ((y - c.cf.Position.Y) / dir.Y) end
	local C71 = cam(V(40.0955734, 16.1851864, 174.49823), V(-0.9214917, 0.0190372, -0.3879312), 60)
	local C81 = cam(V(85.26178741455078, 11.306011199951172, 43.098960876464844), V(-0.6250040531158447, -0.20794852077960968, -0.752414345741272), 45)
	local C83 = cam(V(83.85258483886719, 9.316732406616211, 41.95032501220703), V(-0.6239161491394043, -0.026766328141093254, -0.7810327410697937), 30)
	local C91 = cam(V(32.319114685058594, 8.159777641296387, 94.59988403320312), V(0.09196188300848007, -0.04139820113778114, -0.9949015974998474), 45)
	local C92 = cam(V(45.90254592895508, 8.463000297546387, 84.33804321289062), V(-0.7614411115646362, -0.04138699918985367, -0.6469115614891052), 45)
	local C101 = cam(V(-11.60220718383789, 6.505000114440918, 0.5289158821105957), V(0.1681913137435913, 0.08712398260831833, 0.981896698474884), 45)
	local C161 = cam(V(-448.4937744140625, 10.607999801635742, -443.8636474609375), V(-0.6250671744346619, -0.20792120695114136, -0.7523694634437561), 45)
	local C181 = cam(V(26.034255981445312, 16.77899932861328, 173.887451171875), V(-0.805907130241394, -0.04138807952404022, -0.5905934572219849), 45)
	local function matCam(c, pos) -- CFrame mặt Front (-Z) hướng về máy, giữ thẳng đứng
		local cp = c.cf.Position return CFrame.lookAt(pos, V(cp.X, pos.Y, cp.Z))
	end

	-- biển gỗ có viền + chữ Front. cf: Front hướng người xem.
	local function bien(par, ten, cf, w, h, s, nen, chuMau, vien)
		local m = mod(par, ten)
		local b = p(m, "Bang", V(w, h, .14), nen, cf, Enum.Material.SmoothPlastic) chu(b, s, chuMau or rgb(250, 240, 210))
		vien = vien or GO
		for _, sg in { -1, 1 } do
			p(m, "VienNgang" .. sg, V(w + .28, .14, .22), vien, cf * CF(0, sg * (h / 2 + .07), -.02), GOK)
			p(m, "VienDoc" .. sg, V(.14, h, .22), vien, cf * CF(sg * (w / 2 + .07), 0, -.02), GOK)
		end
		return m
	end

	-- cá: trục dọc thân = Z cục bộ, đầu về -Z, lưng +Y, bề dày X. o = {than, bung, vay, kieu = "vang"|"chep"|"tre", rau = chiều dài râu}
	local function ca(par, ten, cf, L, o)
		local m = mod(par, ten)
		local tre, vang = o.kieu == "tre", o.kieu == "vang"
		local H = L * (tre and .17 or (vang and .42 or .34))
		local Wd = L * (tre and .24 or .2)
		local function bp(n, size, off, col, shape, vl, tr)
			local x = p(m, n, size, col, cf * off, vl or Enum.Material.SmoothPlastic)
			if shape then local sm = Instance.new("SpecialMesh") sm.MeshType = Enum.MeshType.Sphere sm.Parent = x end -- Ball của Part không giãn méo → dùng mesh cầu
			if tr then x.Transparency = tr end
			return x
		end
		bp("Than", V(Wd, H, L * .62), CF(0, 0, .06 * L), o.than, BALL)
		bp("Bung", V(Wd * .84, H * .5, L * .5), CF(0, -H * .28, .04 * L), o.bung, BALL)
		bp("Dau", V(Wd * (tre and 1.2 or .96), H * (tre and .95 or .92), L * .3), CF(0, 0, -.3 * L), o.than, BALL)
		bp("Duoi", V(Wd * .4, H * .5, L * .34), CF(0, 0, .4 * L), o.than, BALL)
		if tre then
			bp("DuoiVay", V(Wd * .18, H * 1.5, L * .15), CF(0, 0, .56 * L), o.vay, BALL)
		else
			for _, s in { -1, 1 } do
				bp("DuoiVay" .. s, V(.04 * L, H * (vang and .62 or .7), L * (vang and .2 or .15)), CF(0, s * H * .3, .56 * L) * A(s * R(32), 0, 0), o.vay, nil, nil, vang and .15 or .05)
			end
		end
		bp("VayLung", V(.04 * L, H * .45, L * (tre and .4 or .28)), CF(0, H * (tre and .5 or .55), .08 * L) * A(R(18), 0, 0), o.vay, nil, nil, .1)
		for _, s in { -1, 1 } do
			bp("VayNguc" .. s, V(.16 * L, .025 * L, .1 * L), CF(s * (Wd * .5 + .06 * L), -H * .15, -.12 * L) * A(0, 0, -s * R(25)), o.vay, nil, nil, .1)
			local ex, ey, ez = s * Wd * (tre and .5 or .42), H * .14, -.36 * L
			bp("MatTrang" .. s, V(.06, .06, .06) * L * (tre and .8 or 1.2), CF(ex, ey, ez), rgb(250, 250, 245), BALL)
			bp("MatDen" .. s, V(.035, .035, .035) * L * (tre and .8 or 1.2), CF(ex + s * .02 * L, ey, ez - .008 * L), rgb(15, 15, 15), BALL)
		end
		bp("Mieng", V(Wd * (tre and 1.0 or .55), H * .07, L * .04), CF(0, -H * .13, -.445 * L), rgb(60, 25, 20), BALL)
		if tre and o.rau then -- râu cá trê: 4 sợi mỗi bên, hai đoạn cong xuống
			for _, s in { -1, 1 } do
				for i = 0, 2 do
					local a = cf * V(s * Wd * .52, -H * .1 + i * H * .03, -.44 * L)
					local d1 = (cf - cf.Position):VectorToWorldSpace(V(s * (.55 + .18 * i), .12 - .1 * i, -.8)).Unit
					local b = a + d1 * o.rau * .55
					local d2 = (cf - cf.Position):VectorToWorldSpace(V(s * (.5 + .2 * i), -.9, -.25)).Unit
					local e = b + d2 * o.rau * .5
					thanh(m, "Rau" .. s .. i .. "a", a, b, .09, rgb(30, 30, 28), Enum.Material.SmoothPlastic)
					thanh(m, "Rau" .. s .. i .. "b", b, e, .07, rgb(30, 30, 28), Enum.Material.SmoothPlastic)
				end
			end
		end
		return m
	end

	-------------------------------------------------- Tóc nữ cho BB (bà bán bún) — chạm vật dùng chung (a)
	do
		local dv = workspace:FindFirstChild("BTV32_DienVien")
		local bb = dv and dv:FindFirstChild("BB")
		local pk = bb and bb:FindFirstChild("PhuKien")
		if pk and bb:FindFirstChild("Head") then
			local cuT = pk:FindFirstChild("Dot1_Toc") if cuT then cuT:Destroy() end
			local nl = pk:FindFirstChild("non_la") if nl then giu(nl, "Transparency", 1) end
			local mt = mau("Toc_14357174165", 14357174165)
			local hs = mt and mt:FindFirstChild("Handle")
			if hs then
				local h = hs:Clone() h.Name = "Dot1_Toc"
				for _, d in h:GetChildren() do if d:IsA("Attachment") or d:IsA("StringValue") then d:Destroy() end end
				h.Size = V(2.2256, 1.8164, 1.4826)
				h.Anchored = true h.CanCollide = false h.CanQuery = false h.CanTouch = false h.Massless = true
				local rel = CFrame.new(-0.14918, 0.57443, 0.20502, -0.95630, 0, -0.29237, 0, 1, 0, 0.29237, 0, -0.95630) -- tóc so với Head
				local hd = bb.Head
				h.CFrame = hd.CFrame * rel
				h:SetAttribute("GanXuong", "head")
				h:SetAttribute("GanOffset", (hd:GetAttribute("GanOffset") or CFrame.new()) * rel)
				h.Parent = pk
			else table.insert(loi, "dot1: thieu mau toc") end
		else table.insert(loi, "dot1: khong thay BB.PhuKien") end
	end

	-------------------------------------------------- 4. S8.3 biển "BÚN DAI NHẤT LÀNG" trong khung (thay biển đỏ cũ bị cắt) + mục 2 (S8.1)
	do
		local bang = workspace:FindFirstChild("BTV32_DaoCu6") and workspace.BTV32_DaoCu6:FindFirstChild("Bang")
		local cuB = bang and bang:FindFirstChild("bien_bun")
		if cuB then
			giu(cuB, "Transparency", 1)
			for _, g in cuB:GetDescendants() do if g:IsA("SurfaceGui") then giu(g, "Enabled", false) end end
		end
		local m = mod(D, "BienBun")
		local c = tai(C81, 256, 226, 12.9)
		local cf = matCam(C81, c)
		bien(m, "Bang", cf, 2.6, 1.2, "BÚN DAI\nNHẤT LÀNG", rgb(185, 45, 35), rgb(255, 245, 205))
		for _, s in { -1, 1 } do
			thanh(m, "Day" .. s, (cf * CF(s * 1.15, .66, 0)).Position, (cf * CF(s * 1.15, 2.6, 0)).Position, .06, rgb(70, 50, 30))
		end
	end

	-------------------------------------------------- 2. S8.1 quán bún: nồi + biển giá
	do
		local noiX = workspace:FindFirstChild("BTV32_KhoiXam") and workspace.BTV32_KhoiXam.Pho:FindFirstChild("QuanBun_Noi")
		if noiX then giu(noiX, "Transparency", 1) end
		local m = mod(D, "QuanBun")
		local g = taiY(C81, 470, 760, 7.06) -- nồi đặt trên quầy (mặt quầy y = 7)
		local r = .95
		local rot = A(0, 0, R(90))
		p(m, "Noi", V(r * 1.2, 2 * r, 2 * r), rgb(165, 165, 175), CF(g + V(0, r * .6, 0)) * rot, Enum.Material.Metal, Enum.PartType.Cylinder)
		p(m, "NoiMieng", V(r * .14, 2.2 * r, 2.2 * r), rgb(205, 205, 215), CF(g + V(0, r * 1.2, 0)) * rot, Enum.Material.Metal, Enum.PartType.Cylinder)
		p(m, "NuocDung", V(r * .05, 1.9 * r, 1.9 * r), rgb(240, 215, 140), CF(g + V(0, r * 1.17, 0)) * rot, Enum.Material.SmoothPlastic, Enum.PartType.Cylinder)
		for _, s in { -1, 1 } do p(m, "Quai" .. s, V(.5, .18, .22), rgb(90, 90, 100), CF(g + V(0, r * 1.0, 0)) * A(0, R(-45), 0) * CF(s * (r * 1.15 + .2), 0, 0), Enum.Material.Metal) end
		for i = 1, 4 do -- hơi nước
			local a = i * 1.7
			p(m, "Hoi" .. i, V(.4, .4, .4) * (.7 + .1 * i), rgb(245, 245, 245), CF(g + V(math.cos(a) * .25, r * 1.4 + i * .38, math.sin(a) * .25)), Enum.Material.SmoothPlastic, BALL).Transparency = .6 + .08 * i
		end
		local cm = taiY(C81, 300, 850, 7.06) -- biển giá dựng trên quầy
		local cf = matCam(C81, cm + V(0, .55, 0)) * A(R(-12), 0, 0)
		bien(m, "BienGia", cf, 2.0, .8, "BÚN 10 XU", rgb(245, 235, 200), rgb(150, 30, 20))
		for _, s in { -1, 1 } do p(m, "ChanBien" .. s, V(.12, .75, .12), GO, CF(cm + V(0, .28, 0)) * (matCam(C81, cm) - matCam(C81, cm).Position) * CF(s * .9, 0, .25) * A(R(20), 0, 0), GOK) end
	end

	-------------------------------------------------- 3. S8.1 cá vàng siêu bự (bằng xe bò), treo đuôi ở vách phía sau bên phải
	do
		local m = mod(D, "CaVangBu")
		local c = tai(C81, 425, 320, 15.2)
		local camPos = C81.cf.Position
		local Z = V(0, 1, 0) -- đầu hướng xuống (-Z cục bộ = xuống)
		local X = (V(camPos.X - c.X, 0, camPos.Z - c.Z)).Unit
		X = (X - Z * X:Dot(Z)).Unit
		local cf = CFrame.fromMatrix(c, X, Z:Cross(X).Unit, Z)
		ca(m, "Ca", cf, 7.8, { than = rgb(255, 160, 30), bung = rgb(255, 205, 90), vay = rgb(255, 120, 20), kieu = "vang" })
		local tail = (cf * CF(0, 0, 7.8 * .62)).Position
		thanh(m, "DayTreo", tail, tail + V(0, 6, 0), .12, rgb(120, 90, 50))
	end


	-------------------------------------------------- 1. S7.1 nhà nào cũng treo cá to + biển KG (nhà 1..5 theo mốc khối xám DayNha + 1 con ở nhà Tiệm Mồi trong khung)
	do
		local m = mod(D, "NhaCa")
		local n, r = V(.7071, 0, .7071), V(.7071, 0, -.7071)
		local mauCa = {
			{ than = rgb(205, 140, 60), bung = rgb(240, 205, 130), vay = rgb(170, 100, 40) },
			{ than = rgb(150, 160, 175), bung = rgb(225, 228, 235), vay = rgb(110, 120, 140) },
			{ than = rgb(215, 95, 55), bung = rgb(245, 190, 140), vay = rgb(175, 60, 35) },
		}
		local function treoCa(i, ten, ca0, bienP, moc, kg, L)
			local c = ca0 + V(0, 0, 0)
			local cf = CFrame.fromMatrix(c, n, r, V(0, 1, 0)) -- đầu xuống (-Z cục bộ = xuống), lưng +r, bề dày theo pháp tuyến tường
			local g = mod(m, ten)
			ca(g, "Ca", cf, L, { than = mauCa[i % 3 + 1].than, bung = mauCa[i % 3 + 1].bung, vay = mauCa[i % 3 + 1].vay, kieu = "chep" })
			local duoi = (cf * CF(0, 0, L * .63)).Position
			p(g, "Dinh", V(.3, .3, .3), rgb(60, 60, 65), CF(moc), Enum.Material.Metal, Enum.PartType.Ball)
			thanh(g, "Day", moc, duoi, .1, rgb(150, 115, 65))
			local pf = CFrame.lookAt(bienP, bienP + n)
			bien(g, "BienKG", pf, 2.6, 1.3, kg .. "\nKG", rgb(240, 225, 185), rgb(120, 30, 20))
			thanh(g, "DayBien", moc + V(0, 0, 0), bienP - V(0, .65, 0), .06, rgb(70, 50, 30))
		end
		local nha = {
			{ V(72.1249, 17.6, 114.5513), V(70.8521, 23.7, 113.2785), V(71.5945, 22.3, 114.0210), "1.100" },
			{ V(56.5685, 17.6, 130.1076), V(55.2957, 23.7, 128.8348), V(56.0382, 22.3, 129.5773), "640" },
			{ V(44.5477, 17.6, 142.1284), V(43.2749, 23.7, 140.8557), V(44.0174, 22.3, 141.5981), "1.850" },
			{ V(29.6985, 17.6, 156.9777), V(28.4257, 23.7, 155.7049), V(29.1681, 22.3, 156.4474), "2.100" },
			{ V(7.7782, 17.6, 178.8980), V(6.5054, 23.7, 177.6252), V(7.2478, 22.3, 178.3677), "1.700" },
		}
		for i, h in ipairs(nha) do treoCa(i, "Nha" .. i, h[1], h[2], h[3], h[4], 7.4) end
		-- KHÔNG treo cá ở nhà Tiệm Mồi (nhà Gà, V(16.19, 0, 167.51)): kịch bản câu 14 "nhà tôi là nhà duy nhất không treo cá" (người dùng nhắc 26/11)
	end

	-------------------------------------------------- 5. S9.1 cá trê khổng lồ tì cằm lên ghế + đồ cạo râu
	do
		local m = mod(D, "CaTre")
		local dir = V(-1, .22, 0).Unit
		local L = 10
		local headC = V(35.4, 7.35, 84.85) -- đầu tì cằm lên mặt ghế CatToc_Ghe (tâm 36.77,5.2,84.85; mặt ghế y=6.4)
		local c = headC - dir * (.3 * L)
		local cf = CFrame.lookAt(c, c + dir)
		ca(m, "Ca", cf, L, { than = rgb(88, 100, 82), bung = rgb(205, 200, 170), vay = rgb(60, 70, 58), kieu = "tre", rau = 2.5 })
		-- đồ cạo râu trên khay gỗ ở tiền cảnh
		local k = mod(D, "DoCaoRau")
		local g = taiY(C91, 245, 892, 3.95)
		p(k, "Khay", V(3.2, .16, 2), rgb(120, 78, 42), CF(g + V(0, .08, 0)), GOK)
		local t0 = g + V(0, .16, 0)
		local rot = A(0, 0, R(90))
		p(k, "Chau", V(.5, 1.5, 1.5), rgb(230, 235, 240), CF(t0 + V(-.8, .25, 0)) * rot, Enum.Material.SmoothPlastic, Enum.PartType.Cylinder)
		for i = 1, 5 do
			local a = i * 1.26
			p(k, "Bot" .. i, V(.7, .55, .7), rgb(255, 255, 255), CF(t0 + V(-.8 + math.cos(a) * .4, .62 + (i % 2) * .22, math.sin(a) * .4)), Enum.Material.SmoothPlastic, BALL)
		end
		p(k, "BanChaiTay", V(.14, .14, 1.3), rgb(110, 70, 38), CF(t0 + V(.5, .1, .6)) * A(0, R(20), 0), GOK)
		p(k, "BanChaiLong", V(.34, .3, .4), rgb(245, 240, 225), CF(t0 + V(.5 + .12, .16, .6 - .6)) * A(0, R(20), 0), Enum.Material.Fabric, BALL)
		p(k, "DaoCanTay", V(.26, .2, 1.3), rgb(60, 40, 25), CF(t0 + V(1.0, .12, -.2)) * A(0, R(-15), 0), GOK)
		p(k, "DaoLuoi", V(.12, .1, 1.5), rgb(215, 220, 228), CF(t0 + V(1.0 + .08, .16, -.2 - 1.4)) * A(0, R(-15), 0), Enum.Material.Metal)
	end

	-------------------------------------------------- 9. S18.1 dây cờ hội xanh/đỏ/vàng sau lưng diễn viên (vách trong, mặt phẳng đo bằng raycast)
	do
		local m = mod(D, "CoHoi")
		local P0, n, r = V(11.045, 16.0, 162.903), V(.7071, 0, .7071), V(.7071, 0, -.7071)
		local mauC = { rgb(40, 110, 225), rgb(228, 52, 45), rgb(247, 207, 40) }
		local function diem(s, y) return P0 + r * s + n * .22 + V(0, y - 16, 0) end
		local function yDay(s) return 21.85 - 1.25 * (1 - (s / 3.9) ^ 2) end
		local N = 10
		local prev
		for i = 0, N do
			local s = -3.9 + 7.8 * i / N
			local pt = diem(s, yDay(s))
			if prev then thanh(m, "Day" .. i, prev, pt, .07, rgb(60, 45, 30)) end
			prev = pt
			if i < N then
				local s2 = s + 7.8 / N / 2
				local c = diem(s2, yDay(s2) - .05)
				local mc = mauC[i % 3 + 1]
				for st = 0, 4 do
					local w = .85 * (1 - st / 5)
					p(m, "Co" .. i .. "_" .. st, V(w, .2, .05), mc, CFrame.lookAt(c + V(0, -.1 - st * .2, 0), c + V(0, -.1 - st * .2, 0) + n), Enum.Material.Fabric)
				end
			end
		end
		for _, q in { { -3.35, mauC[2] }, { 3.35, mauC[1] } } do -- cờ đứng hai bên
			local b = diem(q[1], 12) local t = diem(q[1], 20.5)
			thanh(m, "Cot", b, t, .14, rgb(110, 70, 38), GOK)
			p(m, "Co", V(1.3, .85, .05), q[2], CFrame.lookAt((t + n * 0) - r * (q[1] > 0 and 0.75 or -.75) + V(0, -.45, .0), (t - r * (q[1] > 0 and .75 or -.75)) + V(0, -.5, 0) + n), Enum.Material.Fabric)
		end
	end


	-------------------------------------------------- 6. S9.2 lược to buộc dây trong tay phải D4 (hàn WeldConstraint vào Right Arm → đi theo tay) — chạm vật dùng chung (e)
	do
		local dv = workspace:FindFirstChild("BTV32_DienVien")
		local arm = dv and dv:FindFirstChild("D4") and dv.D4:FindFirstChild("Right Arm")
		if arm then
			local g = mod(D, "LuocTay")
			-- khung lược (nút dây ở bàn tay, Front hướng máy S9.2, treo thẳng xuống) so với Right Arm, đo ở S9.2@0.3
			local cb = arm.CFrame * CFrame.new(0, -0.80005, 0, 0.62436, 0.28110, 0.72881, -0.73075, 0.53987, 0.41780, -0.27602, -0.79343, 0.54248)
			local function q(ten, size, cfl, col, vl, shape)
				local x = p(g, ten, size, col, cb * cfl, vl or GOK, shape)
				x.Anchored = false x.Massless = true
				local w = Instance.new("WeldConstraint") w.Part0 = arm w.Part1 = x w.Parent = x
				return x
			end
			local Wd, Hs = 1.8, .4
			q("Song", V(Wd, Hs, .18), CF(0, -1.45, 0), rgb(205, 160, 85))
			for i = 0, 13 do q("Rang" .. i, V(.08, .95, .12), CF(-Wd / 2 + .12 + i * (Wd - .24) / 13, -2.15, 0), rgb(190, 145, 72)) end
			local function day(ten, a, b) local x = thanh(g, ten, cb * a, cb * b, .07, rgb(235, 225, 195)) x.Anchored = false x.Massless = true local w = Instance.new("WeldConstraint") w.Part0 = arm w.Part1 = x w.Parent = x end
			day("DayT", V(-Wd / 2 + .1, -1.25, 0), V(0, 0, 0))
			day("DayP", V(Wd / 2 - .1, -1.25, 0), V(0, 0, 0))
			day("DayLen", V(0, 0, 0), V(.9, 2.6, 0))
			local nut = q("Nut", V(.22, .22, .22), CF(0, 0, 0), rgb(235, 225, 195), Enum.Material.Fabric, BALL)
		else table.insert(loi, "dot1: khong thay D4.Right Arm") end
	end

	-------------------------------------------------- 7. S10.1 biển "89→90 TUỔI" sau xe lăn (cụ C9)
	do
		local m = mod(D, "Bien90")
		local c = tai(C101, 290, 150, 16.5)
		local cf = matCam(C101, c)
		local b = bien(m, "Bang", cf, 3.6, 1.3, "", rgb(35, 70, 105), rgb(255, 245, 205))
		local lb = b.Bang:FindFirstChildWhichIsA("TextLabel", true)
		lb.RichText = true
		lb.Text = '<s><font color="#a8b4c0">89</font></s> → <font color="#FFD23C">90</font> <font color="#FFFFFF">TUỔI</font>'
		for _, s in { -1, 1 } do
			local t = (cf * CF(s * 1.5, -.65, .1)).Position
			thanh(m, "Cot" .. s, t, V(t.X, 3.9, t.Z), .16, GO, GOK)
		end
	end

	-------------------------------------------------- 8. S16.1 hũ giun + biển "GIUN 5 XU" trên quầy Tiệm Mồi
	do
		local gx = workspace:FindFirstChild("BTV32_KhoiXam") and workspace.BTV32_KhoiXam:FindFirstChild("PT_Tiem") and workspace.BTV32_KhoiXam.PT_Tiem:FindFirstChild("PT_HuGiun")
		if gx then giu(gx, "Transparency", 1) end
		local nhan = workspace:FindFirstChild("BTV32_DaoCu6") and workspace.BTV32_DaoCu6:FindFirstChild("Bang") and workspace.BTV32_DaoCu6.Bang:FindFirstChild("hu_giun")
		if nhan then giu(nhan, "Transparency", 1) for _, g in nhan:GetDescendants() do if g:IsA("SurfaceGui") then giu(g, "Enabled", false) end end end
		local m = mod(D, "HuGiun")
		local g = taiY(C161, 440, 655, 7.2)
		local rot = A(0, 0, R(90))
		p(m, "Hu", V(1.8, 1.5, 1.5), rgb(190, 225, 215), CF(g + V(0, .9, 0)) * rot, Enum.Material.Glass, Enum.PartType.Cylinder).Transparency = .45
		p(m, "Dat", V(1.3, 1.42, 1.42), rgb(80, 52, 32), CF(g + V(0, .75, 0)) * rot, Enum.Material.Slate, Enum.PartType.Cylinder)
		p(m, "Nap", V(.2, 1.7, 1.7), rgb(190, 150, 90), CF(g + V(0, 1.9, 0)) * rot, GOK, Enum.PartType.Cylinder)
		for i = 1, 7 do
			local a = i * 2.4
			local x0, z0 = math.cos(a) * .45, math.sin(a) * .45
			p(m, "Giun" .. i, V(.14, .14, .9), rgb(225, 120, 130), CF(g + V(x0, 1.15 + (i % 3) * .15, z0)) * A(R(70 - i * 20), R(i * 50), 0), Enum.Material.SmoothPlastic)
		end
		local cm = taiY(C161, 215, 660, 7.2)
		local cf = matCam(C161, cm + V(0, .55, 0)) * A(R(-10), 0, 0)
		bien(m, "BienGiun", cf, 1.8, .8, "GIUN 5 XU", rgb(245, 235, 200), rgb(110, 40, 30))
		for _, s in { -1, 1 } do p(m, "Chan" .. s, V(.12, .75, .12), GO, CF(cm + V(0, .28, 0)) * (matCam(C161, cm) - matCam(C161, cm).Position) * CF(s * 1.0, 0, .25) * A(R(20), 0, 0), GOK) end
	end

	-- ITEMS_NEXT
	table.insert(out, "dot1 OK: " .. #D:GetDescendants() .. " vat trong Dot1")
end

-------------------------------------------------- ĐỢT 2b (D còn lại): đồ trong truyện — nguồn dot2b.luau
-- dot2b.luau — ĐỢT 2b đạo cụ còn thiếu (26/11). Dán vào ap_dung.luau TRƯỚC khối "MayDien". Chạy lại nhiều lần ra cùng kết quả.
-- Dựng lại toàn bộ Workspace["sua-c-d"].Dot2b (Folder) từ đầu. Cần có sẵn: RS, SS, V, CF, A, R, rgb, TEN, out, loi, W, kho, mau, p, chu, sach.
-- Mục (shot): 1 S18.2 bảng "ĐÓNG CỬA" treo ở cửa tiệm | 2 S34.1 chìa khoá to treo trên móc gỗ cạnh chỗ bố ngủ gật
--   3 S35.1 hũ mồi gốm có dây nút thắt + PointLight yếu, đặt tĩnh trước ngực Gà (tư thế Gà ở S35.1@1.0) | 4 S32.1 bàn quán gỗ + ghế gỗ của Gà + 4 dân làng đứng nghe sau D2 (thay khối xám BanQuan, GheGa32)
--   5 S60.1 bảng lịch cũ ố vàng "THÁNG 7 · 2005 · 15" trên cột sau thị trưởng | 6 S61.2 đoạn cán gỗ khắc 20 vạch nằm dưới đất + cuộn vải bọc rơi cạnh đó
--   7 S71.1 GIỮ NHƯ CŨ (người dùng chốt, không cột cá) | (S12.1: Tí Nị không có cặp trong PhuKien — không dựng, chỉ báo)
-- Asset: không dùng asset ngoài. Cá ở mục 7 = ReplicatedStorage.BTV32_VoMau.Ca (clone). Hũ mục 3 theo mẫu hu() của MayDien (gốm 120,70,40).
-- CHẠM VẬT DÙNG CHUNG (giá trị gốc lưu Attribute "dot2b_<Thuộc tính>"):
--   a) Workspace.BTV32_KhoiXam.Pho.BanQuan .Transparency = 1 (khối xám bàn quán; thay bằng bàn gỗ thật)
--   b) Workspace.BTV32_KhoiXam.Pho.GheGa32 .Transparency = 1 (khối xám ghế Gà; thay bằng ghế gỗ thật)
--   (hũ mục 3 và cán mục 6 là vật tĩnh trong Dot2b, không chạm diễn viên)
do
	local DOT = "Dot2b"
	local cu = W:FindFirstChild(DOT) if cu then cu:Destroy() end
	local D = Instance.new("Folder") D.Name = DOT D.Parent = W
	local GOK, VAI, KL = Enum.Material.Wood, Enum.Material.Fabric, Enum.Material.Metal
	local GO = rgb(95, 60, 35)
	local DV = workspace:FindFirstChild("BTV32_DienVien")
	local KX = workspace:FindFirstChild("BTV32_KhoiXam")

	local function giu(x, thuoc, gt) local k = "dot2b_" .. thuoc if x:GetAttribute(k) == nil then x:SetAttribute(k, x[thuoc]) end x[thuoc] = gt end
	local function mod(par, ten) local m = Instance.new("Model") m.Name = ten m.Parent = par return m end
	local function thanh(par, ten, a, b, d, mau3, vl)
		return p(par, ten, V(d, d, math.max((b - a).Magnitude, .01)), mau3, CFrame.lookAt((a + b) / 2, b), vl or VAI)
	end
	local function cam(pos, look, fov) return { cf = CFrame.lookAt(pos, pos + look), t = math.tan(math.rad(fov / 2)) } end
	local function tia(c, fx, fy)
		local dx = (fx / 540 - .5) * 2 * c.t * 9 / 16
		local dy = -(fy / 960 - .5) * 2 * c.t
		return (c.cf.LookVector + c.cf.RightVector * dx + c.cf.UpVector * dy).Unit
	end
	local function tai(c, fx, fy, d) return c.cf.Position + tia(c, fx, fy) * d end
	local function matCam(c, pos) local cp = c.cf.Position return CFrame.lookAt(pos, V(cp.X, pos.Y, cp.Z)) end
	local function ray(c, fx, fy) -- tia qua khung 540x960, bỏ diễn viên, sua-c-d, khối trong suốt
		local ex = { W } if DV then table.insert(ex, DV) end
		for _ = 1, 10 do
			local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Exclude rp.FilterDescendantsInstances = ex
			local h = workspace:Raycast(c.cf.Position, tia(c, fx, fy) * 300, rp)
			if not h then return nil end
			if h.Instance ~= workspace.Terrain and h.Instance.Transparency > .9 then table.insert(ex, h.Instance) else return h end
		end
	end
	local function dat(x, z, yTren) -- độ cao mặt đất/sàn tại (x, z)
		local ex = { W } if DV then table.insert(ex, DV) end
		for _ = 1, 10 do
			local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Exclude rp.FilterDescendantsInstances = ex
			local h = workspace:Raycast(V(x, yTren, z), V(0, -200, 0), rp)
			if not h then return nil end
			if h.Instance ~= workspace.Terrain and h.Instance.Transparency > .9 then table.insert(ex, h.Instance) else return h.Position.Y end
		end
	end
	local function ganTuong(c, fx, fy, lech, dFalse) -- cf mặt Front hướng ra khỏi tường + khoảng cách
		local h = ray(c, fx, fy)
		if h then return CFrame.lookAt(h.Position + h.Normal * (lech or .1), h.Position + h.Normal * 2), h.Distance, h end
		local pos = tai(c, fx, fy, dFalse or 12) table.insert(loi, "dot2b: khong ray duoc " .. fx .. "," .. fy) return matCam(c, pos), dFalse or 12
	end
	local function vong(par, ten, cf, r, t, mau3, vl, n) -- vòng n cạnh trong mặt phẳng XY của cf
		n = n or 10
		for i = 1, n do
			local a = (i - .5) / n * math.pi * 2
			p(par, ten .. i, V(t, 2 * r * math.sin(math.pi / n) * 1.12, t), mau3, cf * CF(math.cos(a) * r, math.sin(a) * r, 0) * A(0, 0, a), vl)
		end
	end
	local function weld(a, b) local w = Instance.new("WeldConstraint") w.Part0 = a w.Part1 = b w.Parent = b end
	local function dong(m) for _, x in m:GetDescendants() do if x:IsA("BasePart") then x.Anchored = false x.Massless = true end end end

	local C182 = cam(V(26.034255981445312, 16.77899932861328, 173.887451171875), V(-0.805907130241394, -0.04138807952404022, -0.5905934572219849), 45)
	local C341 = cam(V(-481.8, 7.3, -437.7), V(0.80, -0.03, -0.59), 45)
	local C321 = cam(V(83.5, 9.3, 37.8), V(0.64, -0.04, -0.77), 45)
	local C612 = cam(V(-127.6, 19.8, -0.6), V(0.48, -0.44, 0.76), 20)
	local C601 = cam(V(-30.7, 7.8, -18.3), V(0.01, -0.04, -1.0), 45)
	local C711 = cam(V(33.3, 15.4, 182.6), V(-0.50, -0.04, -0.87), 45)

	-------------------------------------------------- 1. S18.2 bảng ĐÓNG CỬA treo ở cửa tiệm (kịch bản: lật ba lần; chọn mặt "ĐÓNG CỬA" tĩnh)
	do
		local m = mod(D, "BangDongCua")
		local cf0, d = ganTuong(C182, 115, 330, .12, 12)
		local w = .34 * .466 * d local hh = w * .42
		local cf = cf0 * A(0, 0, R(3))
		local b = p(m, "Bang", V(w, hh, .14), rgb(168, 42, 36), cf, Enum.Material.SmoothPlastic) chu(b, "ĐÓNG CỬA", rgb(255, 244, 214))
		for _, sg in { -1, 1 } do
			p(m, "VienNgang" .. sg, V(w + .24, .12, .2), GO, cf * CF(0, sg * (hh / 2 + .06), -.02), GOK)
			p(m, "VienDoc" .. sg, V(.12, hh, .2), GO, cf * CF(sg * (w / 2 + .06), 0, -.02), GOK)
		end
		local xa = cf * CF(0, hh / 2 + .95, .05)
		p(m, "XaNgang", V(w * 1.02, .14, .18), GO, xa, GOK)
		for _, sg in { -1, 1 } do
			thanh(m, "Day" .. sg, (cf * CF(sg * w * .42, hh / 2 + .12, 0)).Position, (xa * CF(sg * w * .42, -.05, 0)).Position, .06, rgb(215, 190, 135))
			p(m, "Dinh" .. sg, V(.1, .1, .22), rgb(70, 70, 75), xa * CF(sg * w * .42, 0, -.05), Enum.Material.Metal)
		end
	end

	-------------------------------------------------- 2. S34.1 chìa khoá to treo trên móc gỗ cạnh chỗ bố ngủ gật
	do
		local m = mod(D, "ChiaKhoa")
		local cf0, d = ganTuong(C341, 465, 215, .1, 9)
		local L = .27 * .83 * d -- chìa cao ~22% chiều cao khung
		local VANG = rgb(238, 190, 62)
		p(m, "VanMoc", V(L * .62, L * 1.35, .12), rgb(98, 62, 36), cf0, GOK)
		p(m, "VanVien", V(L * .62 + .12, .1, .16), rgb(70, 42, 24), cf0 * CF(0, L * .675, -.02), GOK)
		local c = cf0 * CF(0, -L * .05, -.12)
		p(m, "VongChia", V(L * .07, L * .34, L * .34), VANG, c * CF(0, L * .36, 0) * A(0, R(90), 0), KL, Enum.PartType.Cylinder)
		p(m, "LoChia", V(L * .075, L * .17, L * .17), rgb(98, 62, 36), c * CF(0, L * .36, -.01) * A(0, R(90), 0), GOK, Enum.PartType.Cylinder)
		p(m, "ThanChia", V(L * .1, L * .74, L * .07), VANG, c * CF(0, -L * .1, 0), KL)
		p(m, "RangChia1", V(L * .2, L * .1, L * .06), VANG, c * CF(L * .1, -L * .42, 0), KL)
		p(m, "RangChia2", V(L * .16, L * .1, L * .06), VANG, c * CF(L * .08, -L * .27, 0), KL)
		p(m, "RangChia3", V(L * .12, L * .1, L * .06), VANG, c * CF(L * .06, -L * .12, 0), KL)
		p(m, "Dinh", V(.1, .1, .3), rgb(60, 60, 66), cf0 * CF(0, L * .55, -.1), Enum.Material.Metal)
		local nh = p(m, "Nhan", V(L * .46, L * .2, .05), rgb(235, 215, 165), cf0 * CF(0, -L * .6, -.1), Enum.Material.SmoothPlastic) chu(nh, "KHO", rgb(70, 40, 20))
	end

	-------------------------------------------------- 3. S35.1 hũ mồi lạ (gốm + vải bịt + dây nút thắt + ánh nhẹ), hàn vào ngực Gà
	do
		local m = mod(D, "HuMoi")
		local cf = CFrame.new(-508.618, 6.489, -420.814, 0.7054, -0.0252, 0.7084, 0.0699, 0.9970, -0.0342, -0.7054, 0.0736, 0.7050) -- trước ngực Gà @S35.1 giây 1.0
		local S = 1.6
		local u = A(0, 0, R(90))
		local GOM, DAI, DAY = rgb(205, 126, 70), rgb(236, 210, 160), rgb(244, 232, 200)
		local function cyl(ten, size, off, mau3, vl) return p(m, ten, size * S, mau3, cf * CF(off * S) * u, vl, Enum.PartType.Cylinder) end
		local function cylXY(ten, d, h, y, mau3, vl) return p(m, ten, V(h, d, d) * S, mau3, cf * CF(0, y * S, 0) * u, vl, Enum.PartType.Cylinder) end
		local body = cylXY("Hu", 1.15, .85, -.1, GOM, Enum.Material.SmoothPlastic) body.Reflectance = .08
		cylXY("HuDai", 1.2, .16, 0, DAI)
		cylXY("HuCo", .78, .22, .42, GOM)
		cylXY("HuVanh", .9, .08, .54, rgb(95, 55, 30))
		local vai = p(m, "HuVai", V(1.0, .62, 1.0) * S, DAY, cf * CF(0, .68 * S, 0), VAI) -- vải bịt miệng hũ (bọc tròn)
		local sm = Instance.new("SpecialMesh") sm.MeshType = Enum.MeshType.Sphere sm.Parent = vai
		-- dây buộc quanh cổ + nút thắt lạ (hai tai + hai đuôi) ở mặt trước
		local DAYC = rgb(196, 44, 38) -- dây đỏ nổi bật
		vong(m, "DayCo", cf * CF(0, .5 * S, 0) * A(R(90), 0, 0), .42 * S, .1 * S, DAYC, VAI, 12)
		local kf = CFrame.lookAt(cf.Position, V(-522.7, cf.Position.Y, -413.1)) -- nút thắt quay về phía máy S35.1
		local nut = kf * CF(0, .5 * S, -.46 * S)
		p(m, "NutLoi", V(.34, .34, .34) * S, DAYC, nut, VAI, Enum.PartType.Ball)
		for _, sg in { -1, 1 } do
			local e = (nut * CF(sg * .34 * S, .24 * S, 0)).Position
			thanh(m, "NutTai" .. sg, nut.Position, e, .11 * S, DAYC)
			p(m, "NutTaiDau" .. sg, V(.2, .2, .2) * S, DAYC, CF(e), VAI, Enum.PartType.Ball)
			thanh(m, "NutDuoi" .. sg, nut.Position, (nut * CF(sg * .16 * S, -.46 * S, 0)).Position, .09 * S, DAYC)
		end
		local den = Instance.new("PointLight") den.Name = "AnhNhe" den.Color = rgb(255, 228, 160) den.Brightness = 1.3 den.Range = 9 den.Shadows = false den.Parent = body
		local vo = p(m, "AnhNheVo", V(2.4, 2.4, 2.4), rgb(255, 232, 160), cf, Enum.Material.Neon, Enum.PartType.Ball) vo.Transparency = .88
	end

	-------------------------------------------------- 4. S32.1 bàn quán gỗ thay khối xám + dân làng quây quanh nghe
	do
		local m = mod(D, "BanQuan")
		local bq = KX and KX:FindFirstChild("Pho") and KX.Pho:FindFirstChild("BanQuan")
		if not bq then table.insert(loi, "dot2b: khong thay BanQuan") end
		local ct = bq and bq.Position or V(89, 5, 27)
		local sy = bq and (bq.Position.Y - bq.Size.Y / 2) or 3.7
		if bq then giu(bq, "Transparency", 1) end
		local top = sy + 2.7
		local B0 = CF(ct.X, 0, ct.Z)
		local function y(h) return sy + h end
		p(m, "MatBan", V(4.4, .28, 3.6), rgb(150, 100, 55), B0 * CF(0, top - .14 - 0, 0) + V(0, 0, 0), GOK)
		for _, sx in { -1, 1 } do for _, sz in { -1, 1 } do p(m, "ChanBan", V(.36, 2.5, .36), rgb(105, 68, 38), B0 * CF(sx * 1.9, y(1.25), sz * 1.5), GOK) end end
		p(m, "ThanhBan", V(4.0, .16, .16), rgb(105, 68, 38), B0 * CF(0, y(.6), 1.5), GOK)
		p(m, "ThanhBan2", V(4.0, .16, .16), rgb(105, 68, 38), B0 * CF(0, y(.6), -1.5), GOK)
		for i = 1, 3 do
			p(m, "Coc" .. i, V(.5, .62, .5), rgb(225, 205, 160), B0 * CF(-1.3 + i * .85, top + .31, (i - 2) * .6), Enum.Material.SmoothPlastic, Enum.PartType.Cylinder).CFrame = B0 * CF(-1.3 + i * .85, top + .45, (i - 2) * .6) * A(0, 0, R(90))
		end
		p(m, "KhayCa", V(1.3, .1, .8), rgb(190, 160, 110), B0 * CF(.4, top + .1, .4) * A(0, R(15), 0), GOK)
		local function ghe(pos)
			local g = CFrame.new(pos.X, sy, pos.Z)
			p(m, "GheMat", V(.22, 1.5, 1.5), rgb(130, 85, 48), g * CF(0, 1.6, 0) * A(0, 0, R(90)), GOK, Enum.PartType.Cylinder)
			for _, a in { 0, 120, 240 } do p(m, "GheChan", V(.28, 1.5, .28), rgb(100, 65, 36), g * A(0, R(a), 0) * CF(.5, .75, 0), GOK) end
		end
		local function nguoi(ten, pos, nhin, ao, quan, da, toc, ngoi)
			local g = m
			local h = mod(m, ten)
			local gy = dat(pos.X, pos.Z, 40) or sy
			local b = CFrame.lookAt(V(pos.X, gy, pos.Z), V(nhin.X, gy, nhin.Z))
			local yb = 1.7 -- mặt ghế
			local function pt(n, size, cfl, c, sh) return p(h, n, size, c, b * cfl, Enum.Material.SmoothPlastic, sh) end
			local ty = ngoi and (yb + 1) or 3
			pt("Than", V(2, 2, 1), CF(0, ty, 0), ao)
			local dau = pt("Dau", V(1.3, 1.2, 1.2), CF(0, ty + 1.6, 0), da)
			local mt = Instance.new("Decal") mt.Texture = "rbxasset://textures/face.png" mt.Face = Enum.NormalId.Front mt.Parent = dau
			pt("Toc", V(1.4, .5, 1.3), CF(0, ty + 2.15, .05), toc)
			for _, sg in { -1, 1 } do
				pt("Tay" .. sg, V(1, 2, 1), CF(sg * 1.5, ty + 1, -.1) * A(R(ngoi and 65 or 12), 0, 0) * CF(0, -1, 0), da)
				if ngoi then
					pt("Dui" .. sg, V(1, 1, 1.9), CF(sg * .5, yb + .5, -1.05), quan)
					pt("Chan" .. sg, V(1, 2.65, 1), CF(sg * .5, 1.375, -2.0), quan)
				else
					pt("Chan" .. sg, V(1, 2, 1), CF(sg * .5, 1, 0), quan)
				end
			end
		end
		local tam = V(ct.X, 0, ct.Z)
		-- ghế gỗ thay khối xám GheGa32 của Gà
		local gg = KX and KX:FindFirstChild("Pho") and KX.Pho:FindFirstChild("GheGa32")
		if gg then
			giu(gg, "Transparency", 1)
			local gb = gg.Position.Y - gg.Size.Y / 2
			local g2 = CFrame.new(gg.Position.X, gb, gg.Position.Z)
			p(m, "GheGaMat", V(.24, gg.Size.X + .4, gg.Size.X + .4), rgb(130, 85, 48), g2 * CF(0, gg.Size.Y - .12, 0) * A(0, 0, R(90)), GOK, Enum.PartType.Cylinder)
			for _, a in { 0, 120, 240 } do p(m, "GheGaChan", V(.3, gg.Size.Y - .2, .3), rgb(100, 65, 36), g2 * A(0, R(a), 0) * CF(.5, (gg.Size.Y - .2) / 2, 0), GOK) end
		else table.insert(loi, "dot2b: khong thay GheGa32") end
		local function chan(fx, d) local q = tai(C321, fx, 520, d) return V(q.X, 0, q.Z) end
		local ds = {
			{ "DanLang1", chan(235, 32), false, rgb(196, 78, 58), rgb(60, 70, 110), rgb(240, 200, 160), rgb(70, 45, 25) },
			{ "DanLang2", chan(270, 22), false, rgb(70, 108, 164), rgb(90, 70, 50), rgb(222, 172, 132), rgb(35, 30, 28) },
			{ "DanLang3", chan(330, 27), false, rgb(96, 142, 84), rgb(70, 60, 55), rgb(236, 190, 150), rgb(150, 150, 150) },
			{ "DanLang4", chan(385, 33), false, rgb(184, 150, 64), rgb(60, 70, 110), rgb(206, 156, 116), rgb(190, 90, 40) },
		}
		for _, q in ds do
			local pos = q[2]
			if q[3] then ghe(pos) end
			nguoi(q[1], pos, tam, q[4], q[5], q[6], q[7], q[3])
		end
	end

	-------------------------------------------------- 5. S60.1 bảng lịch cũ ố vàng ("năm đó": tháng 7 · 2005 · ngày 15)
	do
		local m = mod(D, "LichCu")
		local pos = tai(C601, 440, 215, 22)
		local nen = dat(pos.X, pos.Z, pos.Y + 30) or (pos.Y - 7)
		local cf = matCam(C601, V(pos.X, pos.Y, pos.Z))
		local w, hh = 2.9, 3.6
		p(m, "Coc", V(.4, pos.Y - nen + .5, .4), rgb(96, 62, 36), CF(pos.X, (pos.Y + nen) / 2 - .3, pos.Z - .15), GOK)
		p(m, "Khung", V(w + .5, hh + .5, .3), rgb(96, 62, 36), cf * CF(0, 0, .1), GOK)
		local g = p(m, "Giay", V(w, hh, .1), rgb(244, 218, 150), cf, Enum.Material.SmoothPlastic)
		local sg = Instance.new("SurfaceGui") sg.Face = Enum.NormalId.Front sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud sg.PixelsPerStud = 90 sg.LightInfluence = 0 sg.Parent = g
		local function tx(s, pos2, sz, c, kc)
			local t = Instance.new("TextLabel") t.BackgroundTransparency = 1 t.Position = pos2 t.Size = sz t.TextScaled = true t.TextColor3 = c t.Text = s
			t.FontFace = Font.new("rbxasset://fonts/families/Montserrat.json", kc or Enum.FontWeight.Bold) t.Parent = sg return t
		end
		local band = Instance.new("Frame") band.BorderSizePixel = 0 band.BackgroundColor3 = rgb(150, 50, 40) band.Size = UDim2.fromScale(1, .22) band.Parent = sg
		tx("THÁNG 7", UDim2.fromScale(.05, .02), UDim2.fromScale(.9, .18), rgb(250, 232, 190))
		tx("2005", UDim2.fromScale(.05, .23), UDim2.fromScale(.9, .22), rgb(60, 30, 15))
		tx("15", UDim2.fromScale(.1, .45), UDim2.fromScale(.8, .38), rgb(160, 40, 30))
		tx("CHUNG KẾT", UDim2.fromScale(.05, .84), UDim2.fromScale(.9, .13), rgb(90, 50, 25))
		for i = 1, 4 do p(m, "VetO" .. i, V(.5 + i * .2, .05, .02), rgb(180, 140, 80), cf * CF(-w / 2 + .4 + i * .5, -hh / 2 + .05 + (i % 2) * .2, -.07), Enum.Material.SmoothPlastic).Transparency = .5 end
		p(m, "Dinh", V(.14, .14, .2), rgb(60, 60, 66), cf * CF(0, hh / 2 - .15, -.1), Enum.Material.Metal)
	end

	-------------------------------------------------- 6. S61.2 20 vạch khắc trên cán cần B + cuộn vải bọc rơi dưới đất
	do
		local m = mod(D, "CanKhac")
		-- đoạn cán gỗ nằm dưới đất (trái khung S61.2), 20 vạch kem khắc đều
		local h1, h2 = ray(C612, 15, 640), ray(C612, 305, 700)
		local a = (h1 and h1.Position or V(-122.4, 12.3, 8.9)) + V(0, .2, 0)
		local b = (h2 and h2.Position or V(-120.9, 12.3, 9.9)) + V(0, .2, 0)
		local dir = (b - a).Unit
		local zz = dir:Cross(V(0, 1, 0)).Unit
		local base = CFrame.fromMatrix((a + b) / 2, dir, zz:Cross(dir), zz)
		local Lc = (b - a).Magnitude
		p(m, "Can", V(Lc, .34, .34), rgb(118, 76, 40), base, GOK)
		p(m, "CanDau", V(.16, .46, .46), rgb(238, 190, 62), base * CF(Lc / 2 + .05, 0, 0), KL)
		for i = 1, 20 do
			p(m, "Vach" .. i, V(.04, .38, .38), rgb(248, 230, 168), base * CF(-Lc / 2 + (i - .5) * Lc / 20, 0, 0), Enum.Material.SmoothPlastic)
		end
		local gx, gz = -120.4, 9.1
		local gy = dat(gx, gz, 40) or 12.1
		local cf = CF(gx, gy + .3, gz) * A(0, R(25), 0)
		local VG = rgb(172, 146, 108)
		p(m, "VaiCuon", V(2.2, .6, .6), VG, cf, VAI, Enum.PartType.Cylinder).CFrame = cf
		for j = 1, 3 do p(m, "VaiDay" .. j, V(.1, .66, .66), rgb(110, 70, 40), cf * CF((j - 2) * .65, 0, 0), VAI, Enum.PartType.Cylinder) end
		for j = 1, 2 do p(m, "VaiMut" .. j, V(.62, .62, .62), VG, cf * CF((j * 2 - 3) * 1.1, 0, 0), VAI, Enum.PartType.Ball) end
		p(m, "VaiTa", V(1.5, .06, 1.0), rgb(180, 154, 116), CF(gx + .9, gy + .05, gz + .8) * A(0, R(-30), R(4)), VAI)
	end

	-- 7. S71.1: người dùng chốt 26/11 giữ như cũ, KHÔNG thêm 2 cột treo cá (đã bỏ CotCa)

	table.insert(out, "dot2b OK: 7 muc (BangDongCua, ChiaKhoa, HuMoi+Ga, BanQuan+4 dan, LichCu, CanKhac+vai; S71.1 giu cu); cham: BanQuan.Transparency, GheGa32.Transparency")
end

-------------------------------------------------- MayDien: 20 NĂM từ đầu + ổ khoá bật ở S34.2
do
	local src = md.Source
	local n1
	src, n1 = src:gsub('bien_nam = { V%(44, 7, 74%.45%), V%(0, 0, 1%), 4, 1%.2, "19 NĂM"', 'bien_nam = { V(44, 7, 74.45), V(0, 0, 1), 4, 1.2, "20 NĂM"', 1)
	local dong = '	do local w = workspace:FindFirstChild("sua-c-d") if w and w:FindFirstChild("OKhoa_Mo") then local mo = id == "34.2" and ts > (s.t1 - s.t0) * .5 for ten, tt in { OKhoa_Mo = mo and 0 or 1, OKhoa_Dong = mo and 1 or 0 } do for _, x in w[ten]:GetDescendants() do if x:IsA("BasePart") then x.Transparency = tt end end end end end -- U13 ổ khoá bật S34.2 (sua-c-d)'
	local n2 = "da co"
	if not src:find("U13 ổ khoá bật S34.2 (sua-c-d)", 1, true) then
		local moc = '	for _, n in { "LuocGayA", "LuocGayB" } do'
		local i = src:find(moc, 1, true)
		if i then src = src:sub(1, i - 1) .. dong .. "\n" .. src:sub(i) n2 = "them" else n2 = "khong thay moc" table.insert(loi, "MayDien: khong thay dong moc LuocGay") end
	end
	md.Source = src
	table.insert(out, "MayDien 20NAM=" .. (n1 > 0 and "doi" or (md.Source:find('"20 NĂM"', 1, true) and "da co" or "khong thay")) .. " khoa=" .. n2)
end
return table.concat(out, " | ") .. (#loi > 0 and (" | LOI: " .. table.concat(loi, "; ")) or "")
