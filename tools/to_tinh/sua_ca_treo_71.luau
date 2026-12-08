-- sua_ca_treo_71.luau (27/11, bản 4): shot 7.2 (bà D4, 0:17) thiếu cá treo tường. Nguyên nhân: khối xám giữ chỗ
-- BTV32_KhoiXam.DayNha.Nha1..5_Ca (3x8.8x2) và Nha1..5_BienKG chưa ẩn, bọc kín cá thật + biển KG của sua-c-d (NhaCa.Nha1..5).
-- Sửa: ẩn các khối giữ chỗ đó, bỏ cá thêm tạm của các bản trước. Chạy lại an toàn. Bản gốc: bao_test_v32/sua_1126/sua_ca_treo_71.luau
return function()
	local nc = workspace["sua-c-d"].Dot1.NhaCa
	for _, n in { "Nha5b", "CaDen71", "CaTuong72" } do local cu = nc:FindFirstChild(n) if cu then cu:Destroy() end end
	local k = 0
	for _, p in workspace.BTV32_KhoiXam.DayNha:GetChildren() do
		if p:IsA("BasePart") and (p.Name:match("^Nha%d_Ca$") or p.Name:match("^Nha%d_BienKG$")) then
			p.Transparency = 1 p.CanCollide = false p.CastShadow = false p.CanQuery = false k += 1
		end
	end
	return "an " .. k .. " khoi giu cho"
end
