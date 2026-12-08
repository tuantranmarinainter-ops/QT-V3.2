-- sua_ca_that.luau (27/11): cá treo 5 nhà (sua-c-d NhaCa.Nha1..5) thật hơn: thay cá khối bằng mesh cá diếc có texture sẵn trong place
-- (BTV32_DoVat.Ben.thungca ... "Fish (karasyonok karasyonok)"), dài ~7 stud, đầu xuống, đưa ra khỏi tường _G.CA_RA (mặc định .8). Dây nối lại từ đinh. Chạy lại an toàn.
-- Bản gốc: bao_test_v32/sua_1126/sua_ca_that.luau
return function()
	local mau
	for _, d in workspace.BTV32_DoVat.Ben:GetDescendants() do if d:IsA("MeshPart") and d.Name:find("karasyonok") then mau = d break end end
	assert(mau, "khong thay mau ca")
	local RA, DAI = _G.CA_RA or .8, _G.CA_DAI or 7
	local n = Vector3.new(.7071, 0, .7071) local t = Vector3.new(.7071, 0, -.7071)
	local k = 0
	for _, g in workspace["sua-c-d"].Dot1.NhaCa:GetChildren() do
		local ca = g:FindFirstChild("Ca") local dinh = g:FindFirstChild("Dinh") local day = g:FindFirstChild("Day")
		if ca and dinh then
			for _, p in ca:GetDescendants() do if p:IsA("BasePart") then p.Transparency = 1 p.CastShadow = false end end
			local c = ca:GetAttribute("Tam0") if not c then c = ca:GetBoundingBox().Position ca:SetAttribute("Tam0", c) end
			local cu = g:FindFirstChild("CaThat") if cu then cu:Destroy() end
			local m = mau:Clone() m.Name = "CaThat" m.Anchored = true m.CanCollide = false
			local s = DAI / mau.Size.X m.Size = mau.Size * s
			local tam = c + n * RA
			m.CFrame = CFrame.fromMatrix(tam, Vector3.new(0, _G.CA_DAU or -1, 0), t)
			m.Parent = g
			if day then
				local tren = tam + Vector3.new(0, DAI / 2 - .2, 0)
				day.Size = Vector3.new(day.Size.X, day.Size.Y, (dinh.Position - tren).Magnitude)
				if day:IsA("Part") and day.Shape == Enum.PartType.Cylinder then
					day.Size = Vector3.new((dinh.Position - tren).Magnitude, day.Size.Y, day.Size.Z)
					day.CFrame = CFrame.lookAt((dinh.Position + tren) / 2, dinh.Position) * CFrame.Angles(0, math.rad(90), 0)
				else day.CFrame = CFrame.lookAt((dinh.Position + tren) / 2, dinh.Position) end
			end
			k += 1
		end
	end
	return "thay " .. k .. " ca, ra=" .. RA
end
