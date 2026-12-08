-- BỘ NỐI Đ3–Đ5 (Phần Cuối, S47–S109) cho to_tinh.luau. Cần _G.NN = {C = buoc3_cau, N = buoc3_nguoi, J = ...} đã nạp (buoc3_chay.luau).
return function()
	local C, J = _G.NN.C, _G.NN.J
	local PT = workspace.V31_B3_B.PhimTruong
	local PC = PT.PhanCuoi
	local A = {thuocTinhAn = "NN_Tr"}
	A.ds = {}
	for _, l in J.C do for _, s in l do table.insert(A.ds, s.n) end end
	table.sort(A.ds)
	function A.bat(n) C.bat(n) end
	function A.may(n) return C.may(n) end
	function A.sang(n) local _, c = C.tim(n) return C.kieuSang(n, c) end
	function A.boiCanh(n) local m = C.may(n) return m.Z > 3900 and m.X > -400 and "Pho" or m.X < -650 and "Tiem" or m.X < -550 and "Nha" or m.X < -400 and "Hien" or "Pho" end
	A.goc = {}
	for _, x in PT:GetChildren() do if x ~= PC then table.insert(A.goc, x) end end
	for _, x in PC:GetChildren() do if x.Name ~= "DienVien" then table.insert(A.goc, x) end end
	function A.bo(x) return x:IsDescendantOf(PC.DienVien) or x.Name:find("^PC_DV") ~= nil end
	function A.dienVien() return {PC.DienVien} end
	-- chữ trên sổ/thẻ: chỉ vẽ lại khi có bảng chữ trong tầm 40 stud trước máy
	function A.nap(n)
		local c = workspace.CurrentCamera.CFrame
		local gs = {}
		for _, f in PC:GetChildren() do
			for _, g in f:GetDescendants() do
				if g:IsA("SurfaceGui") and g.Parent and g.Parent:IsA("BasePart") then
					local r = c:PointToObjectSpace(g.Parent.Position)
					if r.Z < 0 and r.Z > -40 and math.abs(r.X) < -r.Z * .8 + 2 then gs[g] = g.CanvasSize g.CanvasSize += Vector2.new(20, 20) end
				end
			end
		end
		if next(gs) then task.wait(.15) for g, s in gs do g.CanvasSize = s end task.wait(.2) end
	end
	function A.chuan() C.bat(A.ds[1]) end
	function A.kiem(n) return C.do1(n) end
	return A
end
