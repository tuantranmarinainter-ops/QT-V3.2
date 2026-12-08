--[[ do_anh_sang.luau: đọc Lighting + hậu kỳ sau khi áp preset (Bước 4) -> chuỗi JSON. CHƯA THỬ STUDIO.
Gọi: _G.DO_AS = {ap = function() require(<PresetAnhSang>).Ap("A") end, exposure_do = <mức Exposure đã dò cho A>}  rồi chạy.
Lưu vào <tập>/b4/do/do_anh_sang_A.json (kiem_b4.py so với preset A của prompt V3.2 Bước 4; Exposure so với exposure_do).
exposure_do bỏ trống thì đọc attribute "ExposureDo" của Lighting hoặc của module (ghi mức đã dò vào module theo prompt).
]]
return function()
	local H = game:GetService("HttpService")
	local L = game:GetService("Lighting")
	local C = _G.DO_AS or {}
	if C.ap then C.ap() task.wait(.2) end
	local function c3(c) return {math.floor(c.R * 255 + .5), math.floor(c.G * 255 + .5), math.floor(c.B * 255 + .5)} end
	local o = {luc = os.time()}
	local ok, st = pcall(function() return L.LightingStyle.Name end)
	o.LightingStyle = ok and st or nil
	local ok2, te = pcall(function() return L.Technology.Name end)
	o.Technology = ok2 and te or nil
	local ok3, pq = pcall(function() return L.PrioritizeLightingQuality end)
	o.PrioritizeLightingQuality = ok3 and pq or nil
	for _, k in {"ClockTime", "Brightness", "ExposureCompensation", "EnvironmentDiffuseScale", "EnvironmentSpecularScale", "GlobalShadows", "ShadowSoftness", "GeographicLatitude"} do
		o[k] = L[k]
	end
	for _, k in {"Ambient", "OutdoorAmbient", "ColorShift_Top"} do o[k] = c3(L[k]) end
	local sd = L:GetSunDirection()
	o.do_cao_mat_troi = math.deg(math.asin(sd.Y))
	local function dau(cls)
		for _, d in L:GetChildren() do if d:IsA(cls) and (not d:IsA("PostEffect") or d.Enabled) then return d end end
	end
	local cc, bl, sr, at = dau("ColorCorrectionEffect"), dau("BloomEffect"), dau("SunRaysEffect"), dau("Atmosphere")
	if cc then o.ColorCorrection = {Saturation = cc.Saturation, Contrast = cc.Contrast, TintColor = c3(cc.TintColor)} end
	if bl then o.Bloom = {Intensity = bl.Intensity, Threshold = bl.Threshold, Size = bl.Size} end
	if sr then o.SunRays = {Intensity = sr.Intensity} end
	if at then o.Atmosphere = {Density = at.Density, Offset = at.Offset, Haze = at.Haze, Glare = at.Glare} end
	o.exposure_do = C.exposure_do or L:GetAttribute("ExposureDo")
	return H:JSONEncode(o)
end
