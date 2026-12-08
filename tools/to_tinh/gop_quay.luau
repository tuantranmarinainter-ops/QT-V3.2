-- gop_quay.luau (27/11): quay cả phim bản gộp trong Studio Edit, từng khung tất định, không SYNC.
-- Gọi: _G.FPS=15 _G.F0=0 _G.F1=nil task.spawn(_G.NAP("gop_quay.luau"))  · dừng: _G.DUNG_QUAY=true (máy chụp: --can <số khung>, thiếu khung thì thoát đỏ) · tiến độ: _G.QUAY
return function()
	local H = game:GetService("HttpService") local RS = game.ReplicatedStorage local RunS = game:GetService("RunService")
	local CONG = _G.CONG_QUAY or "http://127.0.0.1:8795"
	_G.QUAY_LOI = nil
	local M = require((_G.MAY_DIEN or RS.BTV32_MayDien):Clone())
	local VFX = nil
	pcall(function() VFX = require(RS.BAO_B0_VFX.VFX:Clone()) VFX.dung() end)
	local cam = workspace.CurrentCamera
	cam.CameraType = Enum.CameraType.Scriptable cam.FieldOfViewMode = Enum.FieldOfViewMode.Vertical
	local fps = _G.FPS or 15
	local HET = M.DS[#M.DS].t1
	local N = math.floor(HET * fps)
	local i, cu, t0 = 1, nil, os.clock()
	_G.DUNG_QUAY = false
	for f = _G.F0 or 0, math.min(_G.F1 or N, N) do
		if _G.DUNG_QUAY then break end
		local t = f / fps + 1e-4
		while i < #M.DS and t >= M.DS[i].t1 do i += 1 end
		local s = M.DS[i]
		local ok, e = pcall(function()
			M.xem(s.id, t - s.t0)
			local cf, fv = M.may(s.id, t - s.t0)
			cam.CFrame = cf cam.FieldOfView = fv cam.Focus = cf * CFrame.new(0, 0, -10)
			if VFX then VFX.capNhat(t) end
		end)
		if not ok then _G.QUAY_LOI = (_G.QUAY_LOI or "") .. s.id .. "@" .. f .. ": " .. tostring(e):sub(1, 80) .. "\n" end
		-- 27/11 T2: sang shot mới thì chờ cảnh nạp (cỏ/terrain/LOD) đủ lâu rồi mới chụp, tránh "tới rồi mới hiện cỏ"
		task.wait(cu ~= s.id and (_G.CHO_CANH or 1.0) or .04) cu = s.id
		-- E10: bắt tay. Vẽ xong 2 khung hình mới báo chụp; máy chụp trả `yen`; trễ hoặc lỗi thì đặt lại đúng khung f và chụp lại.
		local xong, vi = false, ""
		for lan = 1, 3 do
			if lan > 1 then
				pcall(function() M.xem(s.id, t - s.t0) if VFX then VFX.capNhat(t) end end)
				task.wait(.3)
			end
			RunS.RenderStepped:Wait() RunS.RenderStepped:Wait()
			local ok2, r = pcall(function() return H:JSONDecode(H:GetAsync(("%s/chup/v_%05d"):format(CONG, f), true)) end)
			if ok and ok2 and r.yen then xong = true break end
			vi = ok2 and (ok and "hinh_chua_yen" or "dat_khung_loi") or "may_chup_loi"
		end
		if not xong then
			_G.QUAY_LOI = (_G.QUAY_LOI or "") .. ("v_%05d: %s
"):format(f, vi)
			pcall(function() H:GetAsync(CONG .. "/hong/" .. H:UrlEncode(("v_%05d|%s"):format(f, vi)), true) end)
		end
		_G.QUAY = ("%d/%d %ds"):format(f, N, math.floor(os.clock() - t0))
	end
	_G.QUAY = "XONG " .. tostring(_G.QUAY)
end
