-- ab_studio.luau (26/11): đặt shot bằng máy diễn sẵn trong place (BTV32_MayDien, không cần SYNC) + khung 9:16 viền vàng để OBS cắt.
-- Dán vào execute_luau một lần: _G.AB.dat("S10.1", 0.5) · _G.AB.khung(false) · _G.AB.tra()
local RS = game:GetService("ReplicatedStorage")
local CG = game:GetService("CoreGui")
local AB = _G.AB or {}
AB.M = AB.M or require(RS.BTV32_MayDien:Clone())
local cam = workspace.CurrentCamera
function AB.khung(bat)
	local g = CG:FindFirstChild("AB_Khung")
	if not bat then if g then g:Destroy() end pcall(function() _G.BanDungShot.tra() end) return end
	pcall(function() _G.BanDungShot.nhuong(60) end)   -- plugin Bàn dựng shot: nhường camera, ẩn khung
	if not g then
		g = Instance.new("ScreenGui") g.Name = "AB_Khung" g.IgnoreGuiInset = true g.DisplayOrder = 10
		for _, n in {"Trai", "Phai"} do local f = Instance.new("Frame") f.Name = n f.BorderSizePixel = 0 f.BackgroundColor3 = Color3.new(0, 0, 0) f.Parent = g end
		local v = Instance.new("Frame") v.Name = "Vien" v.BackgroundTransparency = 1 v.BorderSizePixel = 0 v.Parent = g
		local sk = Instance.new("UIStroke") sk.Color = Color3.fromRGB(255, 214, 90) sk.Thickness = 2 sk.Parent = v
		g.Parent = CG
	end
	local vp = cam.ViewportSize
	local rx = vp.Y * 9 / 16 local lx = (vp.X - rx) / 2
	g.Trai.Size = UDim2.fromOffset(lx, vp.Y) g.Phai.Size = UDim2.fromOffset(lx, vp.Y) g.Phai.Position = UDim2.fromOffset(vp.X - lx, 0)
	g.Vien.Size = UDim2.fromOffset(rx - 4, vp.Y - 4) g.Vien.Position = UDim2.fromOffset(lx + 2, 2)
end
function AB.dat(id, ts)
	id = tostring(id):gsub("^S", "")
	if not AB.cam0 then AB.cam0 = {cam.CameraType, cam.CFrame, cam.FieldOfView} end
	AB.M.xem(id, ts)
	local cf, f = AB.M.may(id, ts)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfViewMode = Enum.FieldOfViewMode.Vertical
	cam.CFrame = cf cam.FieldOfView = f
	AB.khung(true)
	return cf, f
end
function AB.tra()
	AB.khung(false)
	if AB.cam0 then cam.CameraType, cam.CFrame, cam.FieldOfView = AB.cam0[1], AB.cam0[2], AB.cam0[3] AB.cam0 = nil end
end
_G.AB = AB
return "AB san sang"
