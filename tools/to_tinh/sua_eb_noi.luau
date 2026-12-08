-- sua_eb_noi.luau (27/11): chèn hiệu chỉnh em bé nằm giữa nôi (shot 4.1, 4.2) vào RS.BTV32_MayDien, chạy lại an toàn.
-- Bản gốc: bao_test_v32/sua_1126/sua_eb_noi.luau
local m = game.ReplicatedStorage.BTV32_MayDien
local s = m.Source
if s:find("27/11: em bé nằm lệch nôi", 1, true) then return "da co" end
local a = s:find('DC["4.2"] = function()', 1, true) assert(a, "khong thay DC 4.2")
local j = s:find("\n", a, true)
local add = [[

-- 27/11: em bé nằm lệch nôi (nổi cao ~2,2 stud trên đáy, lệch 0,3 về phía đầu) -> hạ vào lòng nôi, căn giữa theo trục nôi
local EBM
for _, id in { "4.1", "4.2" } do local cu = DC[id] DC[id] = function(t, d, k, q) if cu then cu(t, d, k, q) end
	if not (EBM and EBM.Parent) then EBM = nil for _, x in workspace:GetDescendants() do if x.Name == "EB" and x:IsA("Model") then EBM = x break end end end
	local kx = workspace:FindFirstChild("BTV32_KhoiXam") local n = kx and kx:FindFirstChild("DaoCuCau") and kx.DaoCuCau:FindFirstChild("Noi")
	if EBM and n and EBM:GetPivot().Position.Y > -500 then EBM:PivotTo(EBM:GetPivot() + n.CFrame:VectorToWorldSpace(Vector3.new(0, _G.EB_DY or -1.3, _G.EB_DZ or -.32))) end
end end]]
m.Source = s:sub(1, j - 1) .. add .. s:sub(j)
return "da chen"
