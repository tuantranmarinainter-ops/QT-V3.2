-- Hiệu chuẩn bản song sinh (Task 6, 02/12): dựng cảnh mẫu ở vùng trống x=5000 y=100, chụp qua to_tinh (chup_nhanh.py),
-- xuất khối thật (/ghi) để tools/phim/hieu_chuan.py vẽ lại bằng ve3d và so trên vùng nhân vật.
-- Nạp (Edit): _G.HC = _G.NAP("hieu_chuan_studio.luau") khi chup_nhanh.py đang chạy.
-- Dọn: _G.HC.don() xoá thư mục HC_HieuChuan, trả đèn + hiệu ứng như cũ.
local HS = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local L = game:GetService("Lighting")
local HC = {}
local GOC = Vector3.new(5000, 100, 0)
local VAI = { chuan = "DV04_NguoiBan", nguoi_gia = "DV02_Ong_Cau4_BanAn", tre_em = "DV01_Be_Cau4_BanAn", hoc_sinh = "DV14_DamDong_Ngap7" }
local URL = "http://127.0.0.1:8795"
local THAN = { Head = true, Torso = true, ["Left Arm"] = true, ["Right Arm"] = true, ["Left Leg"] = true, ["Right Leg"] = true, HumanoidRootPart = true }

local cu = _G.HC_CU   -- giữ qua các lần nạp lại module (02/12: nạp lại làm mất trạng thái hiệu ứng gốc)
local function luu_den()
	if cu then return end
	cu = { ClockTime = L.ClockTime, Brightness = L.Brightness, Ambient = L.Ambient, OutdoorAmbient = L.OutdoorAmbient, hieu_ung = {} }
	for _, c in ipairs(L:GetChildren()) do
		if c:IsA("PostEffect") or c:IsA("SunRaysEffect") then cu.hieu_ung[c] = c.Enabled end
	end
	_G.HC_CU = cu
end

function HC.don()
	local f = workspace:FindFirstChild("HC_HieuChuan") if f then f:Destroy() end
	if cu then
		for k, v in pairs(cu) do if k ~= "hieu_ung" then L[k] = v end end
		for c, v in pairs(cu.hieu_ung) do if c.Parent then c.Enabled = v end end
		cu = nil _G.HC_CU = nil
	end
	_G.HC_HET = 0
	local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Fixed
	pcall(function() _G.BanDungShot.tra() end)
end

local function nen(f)
	local function tam(ten, s, cf)
		local p = Instance.new("Part") p.Name = ten p.Anchored = true p.Size = s p.CFrame = cf
		p.Color = Color3.fromRGB(255, 0, 255) p.Material = Enum.Material.Neon p.Parent = f
	end
	tam("San", Vector3.new(200, 1, 200), CFrame.new(GOC + Vector3.new(0, -0.5, 0)))
	tam("Phong", Vector3.new(200, 120, 1), CFrame.new(GOC + Vector3.new(0, 40, -30)))
end

-- đặt diễn viên: đứng trên sàn y=100, mặt nhìn +z (về phía máy) quay thêm yaw
local function dat(f, dang, x, z, yaw)
	local m = RS.R6_Chuan[VAI[dang]]:Clone() m.Name = "HC_" .. dang
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("Script") or d:IsA("LocalScript") then d:Destroy() end
		if d:IsA("BasePart") then d.Anchored = false
			if not THAN[d.Name] or d.Parent ~= m then d.Transparency = 1 end   -- vòng 2: chỉ so thân R6 (bản song sinh không dựng phụ kiện/đồ cầm tay)
		end
	end
	local hrp = m:FindFirstChild("HumanoidRootPart") or m:FindFirstChild("Torso")
	hrp.Anchored = true
	m.PrimaryPart = hrp
	m.Parent = f
	m:PivotTo(CFrame.new(GOC + Vector3.new(x, 10, z)) * CFrame.Angles(0, math.pi + (yaw or 0), 0))
	task.wait()
	local thap = math.huge
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 0.9 then
			local cf, s = p.CFrame, p.Size
			for _, sx in ipairs({ -1, 1 }) do for _, sy in ipairs({ -1, 1 }) do for _, sz in ipairs({ -1, 1 }) do
				thap = math.min(thap, (cf * Vector3.new(sx * s.X / 2, sy * s.Y / 2, sz * s.Z / 2)).Y)
			end end end
		end
	end
	m:PivotTo(m:GetPivot() + Vector3.new(0, GOC.Y - thap, 0))
	return m
end

-- ngồi: hai hông gập 90° về phía trước (dấu chọn theo chân đi về hướng mặt)
local function ngoi(m)
	local t = m.Torso
	for _, ten in ipairs({ "Left Hip", "Right Hip" }) do
		local j = t:FindFirstChild(ten)
		local c0 = j.C0
		local tot, dau = -math.huge, 1
		for _, s in ipairs({ 1, -1 }) do
			j.C0 = c0 * CFrame.Angles(0, 0, s * math.pi / 2) task.wait()
			local chan = j.Part1
			local truoc = (chan.Position - t.Position):Dot(t.CFrame.LookVector)
			if truoc > tot then tot, dau = truoc, s end
		end
		j.C0 = c0 * CFrame.Angles(0, 0, dau * math.pi / 2)   -- 90° = hipL/hipR π/2 bên nguoi.py
	end
	task.wait()
end

local function xuat(f)
	local ds = {}
	for _, m in ipairs(f:GetChildren()) do
		if m:IsA("Model") then
			for _, p in ipairs(m:GetDescendants()) do
				if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 0.9 then
					local mesh = p:FindFirstChildOfClass("SpecialMesh")
					local x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22 = p.CFrame:GetComponents()
					table.insert(ds, { vai = m.Name, ten = p.Name, cha = p.Parent.Name, lop = p.ClassName,
						hinh = mesh and mesh.MeshType.Name or (p:IsA("Part") and p.Shape.Name or "Block"),
						p = { x, y, z }, R = { r00, r01, r02, r10, r11, r12, r20, r21, r22 }, s = { p.Size.X, p.Size.Y, p.Size.Z },
						m = { math.floor(p.Color.R * 255 + .5), math.floor(p.Color.G * 255 + .5), math.floor(p.Color.B * 255 + .5) } })
				end
			end
		end
	end
	return ds
end

local SHOT = {
	{ ten = "1_can_mat", vai = { { "chuan", 0, 0, 0 } }, may = { 0, 4.9, 7 }, nhin = { 0, 4.6, 0 }, fov = 30 },
	{ ten = "2_nhom", vai = { { "chuan", -4, 0, 0 }, { "nguoi_gia", -1.3, -1, 0.3 }, { "tre_em", 1.3, 0.5, -0.2 }, { "hoc_sinh", 4, -0.5, -0.5 } },
		may = { 0, 4, 16 }, nhin = { 0, 2.6, 0 }, fov = 40 },
	{ ten = "3_dao_cu", vai = { { "chuan", 0, 0, 0.6 } }, dao_cu = true, may = { 6, 5, 9 }, nhin = { 0, 2.5, 0 }, fov = 40 },
	{ ten = "4_toi", vai = { { "nguoi_gia", -1.5, 0, 0.8 }, { "tre_em", 1.5, 0, -0.8 } }, toi = true, may = { -5, 3.5, 10 }, nhin = { 0, 2.6, 0 }, fov = 40 },
	{ ten = "5_ngoi", vai = { { "chuan", 0, 0, -0.5 } }, ngoi = true, may = { 3, 3.5, 9 }, nhin = { 0, 2, 0 }, fov = 40 },
}
HC.SHOT = SHOT

function HC.chup(i)
	local sh = SHOT[i]
	local f = workspace:FindFirstChild("HC_HieuChuan") if f then f:Destroy() end
	luu_den()
	for c in pairs(cu.hieu_ung) do c.Enabled = false end   -- bloom/DOF/tia nắng làm nhoè viền: tắt khi đo
	for k, v in pairs(cu) do if k ~= "hieu_ung" then L[k] = v end end
	f = Instance.new("Folder") f.Name = "HC_HieuChuan" f.Parent = workspace
	nen(f)
	local ms = {}
	for _, v in ipairs(sh.vai) do table.insert(ms, dat(f, v[1], v[2], v[3], v[4])) end
	if sh.ngoi then
		local ghe = Instance.new("Part") ghe.Name = "Ghe" ghe.Anchored = true ghe.Size = Vector3.new(2.4, 2, 2.4)
		ghe.Color = Color3.fromRGB(120, 80, 50) ghe.CFrame = CFrame.new(GOC + Vector3.new(0, 1, -0.6)) ghe.Parent = f
		ngoi(ms[1])
		local m = ms[1]
		local hong = m.Torso.Position.Y - m.Torso.Size.Y / 2
		m:PivotTo(m:GetPivot() + Vector3.new(0, (GOC.Y + 2 + 0.5) - hong, 0))
	end
	if sh.dao_cu then
		local b = Instance.new("Part") b.Name = "Hop" b.Anchored = true b.Size = Vector3.new(1.6, 1.2, 1.2)
		b.Color = Color3.fromRGB(200, 150, 60) b.CFrame = CFrame.new(GOC + Vector3.new(1.2, 3.2, 1.4)) * CFrame.Angles(0, 0.4, 0) b.Parent = f
		local ban = Instance.new("Part") ban.Name = "Ban" ban.Anchored = true ban.Size = Vector3.new(3, 2.6, 2)
		ban.Color = Color3.fromRGB(90, 60, 40) ban.CFrame = CFrame.new(GOC + Vector3.new(2.6, 1.3, 2.2)) ban.Parent = f
	end
	if sh.toi then L.ClockTime = 20.5 L.Brightness = 0.6 end
	local c = workspace.CurrentCamera
	_G.HC_CF = CFrame.lookAt(GOC + Vector3.new(table.unpack(sh.may)), GOC + Vector3.new(table.unpack(sh.nhin)))
	_G.HC_FOV = sh.fov _G.HC_HET = os.clock() + 20
	task.wait(1.2)
	local kq = HS:GetAsync(URL .. "/chup/" .. sh.ten, true)
	-- khối thật (kể cả đạo cụ) + máy -> JSON cho hieu_chuan.py
	local ds = xuat(f)
	for _, p in ipairs(f:GetChildren()) do
		if p:IsA("BasePart") and p.Name ~= "San" and p.Name ~= "Phong" then
			local x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22 = p.CFrame:GetComponents()
			table.insert(ds, { vai = "dao_cu", ten = p.Name, lop = "Part", hinh = "Block", p = { x, y, z }, R = { r00, r01, r02, r10, r11, r12, r20, r21, r22 },
				s = { p.Size.X, p.Size.Y, p.Size.Z }, m = { math.floor(p.Color.R * 255 + .5), math.floor(p.Color.G * 255 + .5), math.floor(p.Color.B * 255 + .5) } })
		end
	end
	local vp = c.ViewportSize
	local dang = {} for _, v in ipairs(sh.vai) do table.insert(dang, { dang = v[1], x = v[2], z = v[3], yaw = v[4] }) end
	local goi = { ten = sh.ten, may = { p = { (_G.HC_CF.Position):Dot(Vector3.xAxis), _G.HC_CF.Position.Y, _G.HC_CF.Position.Z },
		t = { (GOC + Vector3.new(table.unpack(sh.nhin))).X, (GOC + Vector3.new(table.unpack(sh.nhin))).Y, (GOC + Vector3.new(table.unpack(sh.nhin))).Z }, fov = sh.fov },
		vp = { vp.X, vp.Y }, goc = { GOC.X, GOC.Y, GOC.Z }, ngoi = sh.ngoi or false, toi = sh.toi or false, dang = dang, khoi = ds }
	HS:PostAsync(URL .. "/ghi/" .. sh.ten .. ".json", HS:JSONEncode(goi))
	return kq
end

return HC
