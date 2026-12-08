--[[ tua_nguoc.luau: cổng tất định L6 / B7.902 — chụp trạng thái 20 mốc rải cả phim khi tua XUÔI rồi tua NGƯỢC (từ cuối phim). CHƯA THỬ STUDIO.
Chạy trong Play (lần 1), lưu chuỗi JSON vào <tập>/b7/do/tua_lan1.json; Play lần hai chạy lại, lưu <tập>/b7/do/tua_lan2.json.
  python -I -X utf8 tools/v32/kiem/tua_nguoc.py --phim <tập>   -> so xuôi/ngược và lần 1/lần 2, ghi b7/tat_dinh.json (kiem_b8 đọc)
Cấu hình _G.TUA = {
  dat_t = function(t) ... end      -- hàm đặt cảnh đúng giây t của phim (đọc DopeSheet: Dien.dat(t), May.may(t), Vfx.dat(t)...), BẮT BUỘC
  het = <giây cuối phim>           -- lấy từ b6/shotlist.json (t1 shot cuối)
  moc = {giây...}                  -- bỏ trống: 20 mốc rải đều 0,5 .. het-0,5
  goc = {workspace.RX_DIEN_VIEN, workspace.PHIM_B3, ...}  -- gốc chụp: diễn viên, đạo cụ, cửa, VFX (mặc định workspace)
  bo = {"Terrain", "Camera"}       -- tên bỏ qua
}
Mỗi mốc ghi: CFrame + Transparency + Color của mọi BasePart; Enabled/Rate của ParticleEmitter, Light; Text của TextLabel;
Lighting (ClockTime, Brightness, ExposureCompensation, các hậu kỳ), camera (CFrame, FOV). Gồm cửa, đạo cụ, ánh sáng, phản chiếu (Reflectance).
]]
return function()
	local H = game:GetService("HttpService")
	local L = game:GetService("Lighting")
	local C = _G.TUA or {}
	assert(C.dat_t, "_G.TUA.dat_t là bắt buộc")
	local het = C.het or 30
	local moc = C.moc
	if not moc then
		moc = {}
		for i = 0, 19 do table.insert(moc, math.floor((0.5 + i * (het - 1) / 19) * 1000 + .5) / 1000) end
	end
	local boTen = {}
	for _, t in C.bo or {"Terrain", "Camera"} do boTen[t] = true end
	local function r(x) return math.floor(x * 1000 + .5) / 1000 end
	local function chup()
		local s = {}
		for _, g in C.goc or {workspace} do
			for _, d in g:GetDescendants() do
				local p = d
				local b = false
				while p and p ~= game do if boTen[p.Name] then b = true break end p = p.Parent end
				if not b then
					local k = d:GetFullName()
					if d:IsA("BasePart") then
						local x, y, z, a, bb, c, e, f, gg, h, i, j = d.CFrame:GetComponents()
						s[k] = {r(x), r(y), r(z), r(a), r(bb), r(c), r(e), r(f), r(gg), r(h), r(i), r(j), r(d.Transparency), r(d.Color.R), r(d.Color.G), r(d.Color.B), r(d.Reflectance)}
					elseif d:IsA("ParticleEmitter") then
						s[k] = {d.Enabled and 1 or 0, r(d.Rate)}
					elseif d:IsA("Light") then
						s[k] = {d.Enabled and 1 or 0, r(d.Brightness)}
					elseif d:IsA("TextLabel") then
						s[k] = d.Text
					elseif d:IsA("Decal") then
						s[k] = {d.Texture, r(d.Transparency)}
					end
				end
			end
		end
		s["#Lighting"] = {r(L.ClockTime), r(L.Brightness), r(L.ExposureCompensation)}
		for _, e in L:GetChildren() do
			if e:IsA("PostEffect") then s["#" .. e.Name] = {e.Enabled and 1 or 0} end
		end
		local cam = workspace.CurrentCamera
		local cx, cy, cz = cam.CFrame.Position.X, cam.CFrame.Position.Y, cam.CFrame.Position.Z
		local lv = cam.CFrame.LookVector
		s["#Camera"] = {r(cx), r(cy), r(cz), r(lv.X), r(lv.Y), r(lv.Z), r(cam.FieldOfView)}
		return s
	end
	local out = {moc = moc, het = het, xuoi = {}, nguoc = {}}
	for _, t in moc do
		C.dat_t(t) task.wait() task.wait()
		out.xuoi[tostring(t)] = chup()
	end
	C.dat_t(het) task.wait()
	for i = #moc, 1, -1 do
		local t = moc[i]
		C.dat_t(t) task.wait() task.wait()
		out.nguoc[tostring(t)] = chup()
	end
	return H:JSONEncode(out)
end
