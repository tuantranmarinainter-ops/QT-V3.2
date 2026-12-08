-- BỘ NỐI CHUNG: dùng ở mọi bước chưa có ShotList (khối xám, thế giới, ánh sáng, thử vai, góc ứng viên). Chỉ cần danh sách máy.
--   D = {goc = {Instance gốc}, may = {{ten = "a1", p = Vector3, t = Vector3, fov = góc NGANG khung 9:16, sang = "A", noi = "Pho"}, ...},
--        dienVien = {Instance...}, bat = function(m) ... end, nap = function(m) ... end, cho = giây chờ khi đổi bối cảnh/ánh sáng}
--   _G.TT = _G.NAP("to_tinh.luau")(_G.NAP("noi_chung.luau")(D))   → T.chup(), T.daiDien(), T.kiem(), T.canChup()
return function(D)
	local A = {ds = {}, goc = D.goc or {}, choDoiSang = D.cho, tam = {}}
	for i, m in D.may do m.ten = tostring(m.ten or i) A.ds[i] = m.ten A.tam[m.ten] = m end
	function A.may(n) local m = A.tam[n] return m.p, m.t, m.fov or 30 end
	function A.sang(n) return A.tam[n].sang or "A" end
	function A.boiCanh(n) return A.tam[n].noi or "x" end
	function A.bat(n) if D.bat then D.bat(A.tam[n]) end end
	if D.nap then function A.nap(n) D.nap(A.tam[n]) end end
	function A.dienVien() return D.dienVien or {} end
	function A.bo(x) for _, d in D.dienVien or {} do if x == d or x:IsDescendantOf(d) then return true end end return false end
	return A
end
