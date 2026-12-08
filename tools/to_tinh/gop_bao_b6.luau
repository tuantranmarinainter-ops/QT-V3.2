-- ap_dung.luau phiên bao-b6 (26/11). Dựng lại Terrain hồ + làng bắc do phiên con kiem-tra-studio sửa trên master (chưa chắc có trong GOC_20261126).
-- Sinh tự động từ bao_test_v32/b3/*.luau theo THU_TU_TERRAIN_HO.md. Chạy 1 lệnh execute_luau ở Edit.
-- CHƯA THỬ. Không idempotent hoàn toàn: bước 4 (don_manh_bay) dò theo trạng thái; chạy lại trên place đã có thì phần lớn bước thành rỗng.
-- KHÔNG gồm các 'bước bổ sung' chỉ ghi bằng chữ ở cuối san_dai_lang_bac (vỏ k22) và duong_lang_bac (lối R3, cầu ván, dời bụi, thay cây) — cần làm tay hoặc viết thêm.
-- B3h (vỏ đạo cụ) đã nằm sẵn trong master v45 nên không có ở đây. Workspace/BAO_B6 chưa dùng. Phần B: miệng cá quỷ sáng hơn; phần C: đèn mồi phát sáng (sửa mẫu dùng chung RS.BTV32_VoMau.Quy); phần D: tia sáng lúc cá xuất hiện (RS.BAO_B6.TiaMoi + vá RS.BTV32_VoDaoCu).
local kq = {}
local RS = game:GetService("ReplicatedStorage")

-- ===== A. Terrain hồ + làng bắc (phiên con kiem-tra-studio) =====
-- Đã kiểm 26/11 trên GOC_20261126: có sẵn (Terrain có thuộc tính NuocGoc_1126, vùng vòng 1: 1048/1048 cột nước, vòng 2: 2624/2695) → bỏ qua.
-- Chỉ chạy khi place chưa có (không có thuộc tính đó). _G.BAO_B6_TERRAIN = true để ép chạy.
local function terrain()


-- ===== bước 0: b3/san_dai_lang_bac.luau =====
local function b0()
-- Sửa 26/11 (phiên kiểm tra Studio): san phẳng dải làng phía bắc hồ — phần sót của các đồi FillBall chân trời 64.3
-- (vòng cỏ, đá lởm chởm, đồi k22). Người dùng duyệt: "san hết", nhà/bến/mặt nước giữ.
-- Vùng: nền DatBac + DatDong (đệm 6), dải Nuoc sát làng (a = (x+z)/√2 < -120, tránh mỏm/chòi), cầu k22 (r 62).
-- Gỡ voxel Grass/Rock/Ground/LeafyGrass/Mud có tâm y >= 10 (giữ nền ~4–8). _G.SAN_XEM = true chỉ đếm.
local T = workspace.Terrain
local V = Vector3.new
local xem = _G.SAN_XEM
local KX = workspace.BTV32_KhoiXam
local S2 = math.sqrt(2)
local MATS = { [Enum.Material.Grass] = true, [Enum.Material.Rock] = true, [Enum.Material.Ground] = true, [Enum.Material.LeafyGrass] = true, [Enum.Material.Mud] = true }
local function trong(p, pos, dem)
	local o = p.CFrame:PointToObjectSpace(pos)
	return math.abs(o.X) <= p.Size.X / 2 + dem and math.abs(o.Z) <= p.Size.Z / 2 + dem
end
local K22 = V(-311, -3, 8) -- tâm cầu k22; ngoài nền DatBac chỉ gỡ đúng trong cầu (r 61) để không cắt núi gốc phía ngoài
local function vung(x, z)
	local pos = V(x, 0, z)
	if trong(KX.Dat.DatBac, pos, 6) or trong(KX.Dat.DatDong, pos, 6) then return true end
	if (V(x, 0, z) - V(K22.X, 0, K22.Z)).Magnitude <= 62 then return "k22" end
	local a, b = (x + z) / S2, (x - z) / S2
	if trong(KX.Dat.Nuoc, pos, 0) and a < -120 then
		if a > -125 and b > -220 and b < -75 then return false end -- đệm mỏm/chòi
		return true
	end
	return false
end
local X0, X1, Z0, Z1 = -384, 192, -392, 80
local nO, nCot = 0, 0
for x0 = X0, X1 - 1, 32 do
	for z0 = Z0, Z1 - 1, 32 do
		local r = Region3.new(V(x0, -4, z0), V(x0 + 32, 72, z0 + 32))
		local m, o = T:ReadVoxels(r, 4)
		local doi = false
		for i = 1, m.Size.X do for k = 1, m.Size.Z do
			local sx, sz = x0 + (i - .5) * 4, z0 + (k - .5) * 4
			local vg = vung(sx, sz)
			if vg then
				local cot = false
				for j = 1, m.Size.Y do
					local y = -4 + (j - .5) * 4
					if y >= 10 and MATS[m[i][j][k]] and o[i][j][k] > 0 and (vg ~= "k22" or (V(sx, y, sz) - K22).Magnitude <= 61) then m[i][j][k] = Enum.Material.Air o[i][j][k] = 0 nO += 1 cot = true doi = true end
				end
				if cot then nCot += 1 end
			end
		end end
		if doi and not xem then T:WriteVoxels(r, 4, m, o) end
	end
	task.wait()
end
return ("%s %d ô, %d cột"):format(xem and "sẽ san" or "đã san", nO, nCot)
-- Bước bổ sung đã chạy 26/11: gỡ lớp vỏ đồi k22 (ô lấp một phần ngoài r 61) — cầu tâm (-311,-3,8) r 64, y >= 10, cùng MATS: 245 ô.
-- Kết quả đo: 2934 điểm trong dải, 0 điểm đất > 15, cao nhất 12.9, trung bình 4.1.

end
do local ok, r = pcall(b0) kq[#kq+1] = "0 san_dai_lang_bac: " .. tostring(r) if not ok then kq[#kq+1] = "DỪNG Terrain ở bước 0" return end end

-- ===== bước 1: b3/duong_lang_bac.luau =====
local function b1()
-- 26/11 (phiên kiểm tra Studio): đường đất làng bắc → bến (BenDa_San) + cây alpha Beechwood + phụ kiện vỉa hè.
-- Hệ làng xoay 45°: a = (x+z)/√2, b = (x−z)/√2. Tuyến (tâm, theo prompt V3.2: lòng 20, vỉa hè 7 mỗi bên):
--   R1 trước dãy NhaBac  : a = -254, b -170..200
--   R2 trước dãy NhaDong : b = 192,  a -262..8
--   R3 nối xuống bến      : a = 1.5,  b 200..37 (đoạn hẹp giữa NhaSan và NhaBo1: lòng 16, không vỉa hè)
-- Lòng đường: Terrain Grass/LeafyGrass/Mud/Rock → Ground; vỉa hè → LeafyGrass. Gỡ lại: đổi Ground→Grass trong cùng dải.
-- Đồ đặt vào workspace.BTV32_DoVat.DuongLang (xoá folder là gỡ hết). Cây: ServerStorage.UV_CayBeechwood (đã bỏ script lạ).
local T = workspace.Terrain
local V, CF = Vector3.new, CFrame.new
local MAT = Enum.Material
local S2 = math.sqrt(2)
local function w(a, b, y) return V((a + b) / S2, y or 0, (a - b) / S2) end
local DV = workspace.BTV32_DoVat
local F = DV:FindFirstChild("DuongLang") if F then F:Destroy() end
F = Instance.new("Folder") F.Name = "DuongLang"
local rnd = Random.new(1126)

-- đoạn: {trục, hằng, từ, đến, lòng/2, hè}
local R = {
	{ "b", -254, -170, 200, 10, 7 }, -- R1: chạy theo b ở a cố định
	{ "a", 192, -262, 8, 10, 7 },     -- R2: chạy theo a ở b cố định
	{ "a3", 1.5, 37, 200, 8, 0 },     -- R3: chạy theo b ở a cố định, hẹp
}
local function diem(d, t, n) -- t dọc tuyến, n ngang
	if d[1] == "a" then return t, d[2] + n end
	return d[2] + n, t
end

-- 1. mặt đường
local nO = 0
for _, d in R do
	for t = d[3], d[4], 4 do
		for n = -(d[5] + d[6]), d[5] + d[6], 4 do
			local a, b = diem(d, t, n)
			local c = w(a, b, 4)
			local rg = Region3.new(c - V(2, 6, 2), c + V(2, 3, 2)):ExpandToGrid(4)
			local moi = math.abs(n) <= d[5] and MAT.Ground or MAT.LeafyGrass
			for _, mt in { MAT.Grass, MAT.LeafyGrass, MAT.Mud, MAT.Rock } do if mt ~= moi then T:ReplaceMaterial(rg, 4, mt, moi) end end
			nO += 1
		end
	end
	task.wait()
end

-- 2. mặt đất tại 1 điểm (chỉ Terrain + part nền)
local RT = RaycastParams.new() RT.FilterType = Enum.RaycastFilterType.Include
RT.FilterDescendantsInstances = { T, workspace.BTV32_KhoiXam.Dat, workspace.BTV32_KhoiXam.Ben } RT.IgnoreWater = true
local function dat(p) local h = workspace:Raycast(p + V(0, 60, 0), V(0, -90, 0), RT) return h and h.Position.Y, h and h.Instance end
local OP = OverlapParams.new() OP.FilterType = Enum.RaycastFilterType.Include
OP.FilterDescendantsInstances = { workspace.BTV32_Nha, workspace.BTV32_KhoiXam.Pho, workspace.BTV32_KhoiXam.Ben }
local function trong(p, r) for _, x in workspace:GetPartBoundsInRadius(p, r, OP) do if x.Transparency < .9 then return false end end return true end

local function datMon(src, p, k, yaw)
	local m = src:Clone()
	if k and k ~= 1 then m:ScaleTo(k) end
	m:PivotTo(CF(p) * CFrame.Angles(0, math.rad(yaw), 0))
	local cf, sz = m:GetBoundingBox()
	m:PivotTo(m:GetPivot() + V(0, p.Y - (cf.Position.Y - sz.Y / 2) - .3, 0))
	for _, x in m:GetDescendants() do if x:IsA("BasePart") then x.Anchored = true x.CanCollide = false x.CanTouch = false end end
	m.Parent = F
	return m
end

-- 3. cây alpha ở hè phía hồ, đèn ở hè phía nhà, bụi xen giữa cây
local CAY = game.ServerStorage.UV_CayBeechwood:FindFirstChildOfClass("Model")
local DEN = DV.Ben:FindFirstChild("den")
local BUI = DV.ThienNhien:FindFirstChild("bui")
local nC, nD, nB = 0, 0, 0
for i, d in R do
	if d[6] > 0 then
		local hHo = (i == 1) and 1 or -1     -- R1: hè hồ ở +a; R2: hè hồ ở −b
		local nHe = (d[5] + d[6] / 2)
		local k = 0
		for t = d[3] + 10, d[4] - 10, 26 do
			k += 1
			local a, b = diem(d, t + rnd:NextNumber(-3, 3), hHo * nHe)
			local y = dat(w(a, b)) local p = y and w(a, b, y)
			if p and y < 8 and trong(p, 6) then datMon(CAY, p, rnd:NextNumber(.85, 1.1), rnd:NextInteger(0, 359)).Name = "CayAlpha" nC += 1 end
			if BUI and k % 2 == 0 then
				local a2, b2 = diem(d, t + 13, hHo * nHe)
				local y2 = dat(w(a2, b2)) if y2 and y2 < 8 and trong(w(a2, b2, y2), 4) then datMon(BUI, w(a2, b2, y2), 1, rnd:NextInteger(0, 359)).Name = "Bui" nB += 1 end
			end
			if DEN and k % 2 == 1 then
				local a3, b3 = diem(d, t + 6, -hHo * nHe)
				local y3 = dat(w(a3, b3)) if y3 and y3 < 8 and trong(w(a3, b3, y3), 3) then datMon(DEN, w(a3, b3, y3), 1, 45).Name = "DenDuong" nD += 1 end
			end
		end
	end
	task.wait()
end
F.Parent = DV
return ("mặt đường %d ô; cây alpha %d, đèn %d, bụi %d"):format(nO, nC, nD, nB)
-- Đã chạy 26/11: 1654 ô mặt đường; 24 cây alpha, 12 đèn, 12 bụi (sau đó bỏ 3 món rơi vào lòng ở góc giao R1/R2).
-- Bước bổ sung đã chạy (inline): gỡ đá/cỏ nhô y>=8 trên lối R3 (a -8..10, b 56..200), lấp Ground b 74..120;
--   cầu ván CauVanMuong 16×16 qua MuongDoc tại (a 1.5, b 64, y 4); dời 7 bụi/đá cũ (ThienNhien) ra khỏi lòng (attr DuongLang_Doi);
--   thay 9 cây khối ThienNhien.cay bằng CayAlpha_Thay cùng chỗ (cây cũ ẩn: attr TrGoc, DuongLang_An).
-- Đo: R1/R2 Ground 99%, lòng trống 100%; R3 Ground 80%, trống 99%.

end
do local ok, r = pcall(b1) kq[#kq+1] = "1 duong_lang_bac: " .. tostring(r) if not ok then kq[#kq+1] = "DỪNG Terrain ở bước 1" return end end

-- ===== bước 2: b3/dao_lai_ho.luau =====
_G.HO_XEM = false
local function b2()
-- 26/11 (phiên kiểm tra Studio): người dùng khoanh vùng hồ bị lấp (ảnh nhìn từ trên, trên = +a, phải = −b) → đào lại.
-- Vùng = đa giác (a,b) quy từ nét khoanh (mốc: đầu cầu gỗ BenGo a −50, b 0; chòi giữa hồ b ≈ −93) ∩ nền nước Nuoc.
-- Gỡ mọi voxel đất (không phải Air/Water) có tâm y >= −2 → lộ mặt part Nuoc (y 0). Giữ đệm quanh chòi/mỏm (Mom/Doi/Nha_Choi).
-- _G.HO_XEM = true chỉ đếm.
local T = workspace.Terrain
local V = Vector3.new
local MAT = Enum.Material
local S2 = math.sqrt(2)
local xem = _G.HO_XEM
local KX = workspace.BTV32_KhoiXam
local POLY = { { -52, 55 }, { -61, -53 }, { -77, -47 }, { -109, -72 }, { -120, -77 }, { -136, -142 }, { -150, -142 }, { -150, 93 }, { -112, 99 }, { -61, 92 } }
local function trongDa(a, b)
	local c = false local j = #POLY
	for i = 1, #POLY do
		local ai, bi, aj, bj = POLY[i][1], POLY[i][2], POLY[j][1], POLY[j][2]
		if ((bi > b) ~= (bj > b)) and (a < (aj - ai) * (b - bi) / (bj - bi) + ai) then c = not c end
		j = i
	end
	return c
end
local function trongPart(p, pos, dem)
	local o = p.CFrame:PointToObjectSpace(pos)
	return math.abs(o.X) <= p.Size.X / 2 + dem and math.abs(o.Z) <= p.Size.Z / 2 + dem
end
-- đệm chòi/mỏm: hộp bao các part Mom/Doi/Nha_Choi + 10
local giu = {}
for _, ten in { "Mom", "Doi" } do local f = KX:FindFirstChild(ten) if f then for _, p in (f:IsA("BasePart") and { f } or f:GetDescendants()) do if p:IsA("BasePart") then giu[#giu + 1] = p end end end end
local nc = workspace:FindFirstChild("Nha_Choi", true) if nc then for _, p in nc:GetDescendants() do if p:IsA("BasePart") then giu[#giu + 1] = p end end end
local function giuLai(pos) for _, p in giu do if trongPart(p, pos, 10) then return true end end return false end
local function vung(x, z)
	local a, b = (x + z) / S2, (x - z) / S2
	if not trongDa(a, b) then return false end
	if not trongPart(KX.Dat.Nuoc, V(x, 0, z), 0) then return false end
	if giuLai(V(x, 0, z)) then return false end
	return true
end
local nO, nCot = 0, 0
for x0 = -224, 63, 32 do
	for z0 = -192, 95, 32 do
		local r = Region3.new(V(x0, -4, z0), V(x0 + 32, 64, z0 + 32))
		local m, o = T:ReadVoxels(r, 4)
		local doi = false
		for i = 1, m.Size.X do for k = 1, m.Size.Z do
			local sx, sz = x0 + (i - .5) * 4, z0 + (k - .5) * 4
			if vung(sx, sz) then
				local cot = false
				for j = 1, m.Size.Y do
					local mt = m[i][j][k]
					if mt ~= MAT.Air and mt ~= MAT.Water then m[i][j][k] = MAT.Air o[i][j][k] = 0 nO += 1 cot = true doi = true end
				end
				if cot then nCot += 1 end
			end
		end end
		if doi and not xem then T:WriteVoxels(r, 4, m, o) end
	end
	task.wait()
end
return ("%s %d ô, %d cột; giữ %d part chòi/mỏm"):format(xem and "sẽ đào" or "đã đào", nO, nCot, #giu)
-- Đã chạy 26/11: gỡ 1152 ô (827 cột). Phát hiện: part Nuoc trong suốt (Transparency 1), mặt hồ là Terrain Water
-- (đáy Sand y −14, nước tới y −2) → bước 2 (inline) đổ lại theo cột trong cùng vùng, lớp y −20..8:
--   giữa: Sand 1, Sand .5, Water 1, Water 1, Water .5, Air, Air · ven (cách mép đa giác < 10): Sand 1, Sand 1, Sand .5, Water 1, Water .5, Air, Air
--   1048 cột; đo 1043/1058 điểm là mặt nước.

end
do local ok, r = pcall(b2) kq[#kq+1] = "2 dao_lai_ho: " .. tostring(r) if not ok then kq[#kq+1] = "DỪNG Terrain ở bước 2" return end end

-- ===== bước 3: b3/do_lai_ho.luau =====
local function b3()
-- 26/11 bước 2 sau dao_lai_ho.luau (bản đã chạy, chép nguyên): đổ lại đáy + nước theo cột trong vùng hồ vòng 1 ∩ Nuoc.
-- Lớp y −20..8 (7 ô 4 stud). Giữa: Sand 1, Sand .5, Water 1, Water 1, Water .5, Air, Air → đáy cát ~y −12, mặt nước y −2.
-- Ven (< 10 stud tới mép đa giác): Sand 1, Sand 1, Sand .5, Water 1, Water .5, Air, Air. Kết quả gốc: 1048 cột; 1043/1058 điểm là nước.
local T=workspace.Terrain local V=Vector3.new local MAT=Enum.Material local S2=math.sqrt(2) local KX=workspace.BTV32_KhoiXam
local POLY={{-52,55},{-61,-53},{-77,-47},{-109,-72},{-120,-77},{-136,-142},{-150,-142},{-150,93},{-112,99},{-61,92}}
local function trongDa(a,b) local c=false local j=#POLY for i=1,#POLY do local ai,bi,aj,bj=POLY[i][1],POLY[i][2],POLY[j][1],POLY[j][2] if ((bi>b)~=(bj>b)) and (a<(aj-ai)*(b-bi)/(bj-bi)+ai) then c=not c end j=i end return c end
local function dCanh(a,b) local best=1e9 local j=#POLY for i=1,#POLY do local ax,ay,bx,by=POLY[j][1],POLY[j][2],POLY[i][1],POLY[i][2] local dx,dy=bx-ax,by-ay local t=math.clamp(((a-ax)*dx+(b-ay)*dy)/(dx*dx+dy*dy),0,1) local ex,ey=ax+t*dx-a,ay+t*dy-b best=math.min(best,math.sqrt(ex*ex+ey*ey)) j=i end return best end
local function trongPart(p,pos,dem) local o=p.CFrame:PointToObjectSpace(pos) return math.abs(o.X)<=p.Size.X/2+dem and math.abs(o.Z)<=p.Size.Z/2+dem end
local giu={} for _,ten in {"Mom","Doi"} do local f=KX:FindFirstChild(ten) if f then for _,p in (f:IsA("BasePart") and {f} or f:GetDescendants()) do if p:IsA("BasePart") then giu[#giu+1]=p end end end end
local nc=workspace:FindFirstChild("Nha_Choi",true) if nc then for _,p in nc:GetDescendants() do if p:IsA("BasePart") then giu[#giu+1]=p end end end
local function giuLai(pos) for _,p in giu do if trongPart(p,pos,10) then return true end end return false end
local nCot=0
for x0=-224,63,32 do for z0=-192,95,32 do
 local r=Region3.new(V(x0,-20,z0),V(x0+32,8,z0+32)) -- 7 lớp: -20..-16,-16..-12,-12..-8,-8..-4,-4..0,0..4,4..8
 local m,o=T:ReadVoxels(r,4) local doi=false
 for i=1,m.Size.X do for k=1,m.Size.Z do local sx,sz=x0+(i-.5)*4,z0+(k-.5)*4 local a,b=(sx+sz)/S2,(sx-sz)/S2
  if trongDa(a,b) and trongPart(KX.Dat.Nuoc,V(sx,0,sz),0) and not giuLai(V(sx,0,sz)) then
   local ven=dCanh(a,b)<10
   local L
   if ven then L={{MAT.Sand,1},{MAT.Sand,1},{MAT.Sand,.5},{MAT.Water,1},{MAT.Water,.5},{MAT.Air,0},{MAT.Air,0}}
   else L={{MAT.Sand,1},{MAT.Sand,.5},{MAT.Water,1},{MAT.Water,1},{MAT.Water,.5},{MAT.Air,0},{MAT.Air,0}} end
   for j=1,m.Size.Y do m[i][j][k]=L[j][1] o[i][j][k]=L[j][2] end
   doi=true nCot+=1 end end end
 if doi then T:WriteVoxels(r,4,m,o) end
end task.wait() end
-- đo
local RP=RaycastParams.new() RP.FilterType=Enum.RaycastFilterType.Include RP.FilterDescendantsInstances={T} RP.IgnoreWater=false
local tot,nuoc=0,0 for a=-150,-52,4 do for b=-142,99,4 do if trongDa(a,b) then local x,z=(a+b)/S2,(a-b)/S2 if trongPart(KX.Dat.Nuoc,V(x,0,z),0) and not giuLai(V(x,0,z)) then tot+=1 local h=workspace:Raycast(V(x,40,z),V(0,-80,0),RP) if h and h.Material==MAT.Water then nuoc+=1 end end end end end
return ("đổ nước %d cột | đo: %d/%d điểm là mặt nước"):format(nCot,nuoc,tot)

end
do local ok, r = pcall(b3) kq[#kq+1] = "3 do_lai_ho: " .. tostring(r) if not ok then kq[#kq+1] = "DỪNG Terrain ở bước 3" return end end

-- ===== bước 4: b3/don_manh_bay.luau =====
local function b4()
-- 26/11 dọn đất lơ lửng (bản đã chạy, gộp từ 4 lệnh). Chạy SAU do_lai_ho.luau, TRƯỚC nuoc_toi.luau.
-- Phần A: flood-fill từ đáy/biên miền x,z −512..320, y −24..168; ô rắn không nối đất, y>=0 → Air (gốc: 98 ô).
-- Phần B: tấm treo mỏng (<=2 ô dày, hở dưới >=8 stud, đáy y>=12) → Air (gốc: 88 ô). Tổng 186 ô.
local function phanA()
local T=workspace.Terrain local V=Vector3.new local A=Enum.Material.Air local W=Enum.Material.Water
local X0,X1,Z0,Z1,Y0,Y1=-512,320,-512,320,-24,168
local NX,NY,NZ=(X1-X0)/4,(Y1-Y0)/4,(Z1-Z0)/4
local S=buffer.create(NX*NY*NZ) -- 1 = solid
local function id(i,j,k) return (k*NY+j)*NX+i end
local nS=0
for cx=0,NX-1,16 do for cz=0,NZ-1,16 do
 local r=Region3.new(V(X0+cx*4,Y0,Z0+cz*4),V(X0+(cx+16)*4,Y1,Z0+(cz+16)*4))
 local m,o=T:ReadVoxels(r,4)
 for i=1,m.Size.X do for j=1,m.Size.Y do for k=1,m.Size.Z do local mt=m[i][j][k] if mt~=A and mt~=W and o[i][j][k]>0 then buffer.writeu8(S,id(cx+i-1,j-1,cz+k-1),1) nS+=1 end end end end
end task.wait() end
-- flood from bottom layer and from domain sides (pieces cut by the boundary count as grounded)
local q={} local qh=1
local function push(i,j,k) local n=id(i,j,k) if buffer.readu8(S,n)==1 then buffer.writeu8(S,n,2) q[#q+1]=n end end
for i=0,NX-1 do for k=0,NZ-1 do push(i,0,k) end end
for j=0,NY-1 do for i=0,NX-1 do push(i,j,0) push(i,j,NZ-1) end for k=0,NZ-1 do push(0,j,k) push(NX-1,j,k) end end
local c=0
while qh<=#q do local n=q[qh] qh+=1 local i=n%NX local j=(n//NX)%NY local k=n//(NX*NY)
 if i>0 then push(i-1,j,k) end if i<NX-1 then push(i+1,j,k) end if j>0 then push(i,j-1,k) end if j<NY-1 then push(i,j+1,k) end if k>0 then push(i,j,k-1) end if k<NZ-1 then push(i,j,k+1) end
 c+=1 if c%200000==0 then task.wait() end end
-- remaining 1 = floating
local nf=0 local cl={}
for n=0,NX*NY*NZ-1 do if buffer.readu8(S,n)==1 then nf+=1 local i=n%NX local j=(n//NX)%NY local k=n//(NX*NY)
 local key=(i//8)..","..(k//8) cl[key]=cl[key] or {0,X0+i*4,Y0+j*4,Z0+k*4} cl[key][1]+=1 end end
 local L={S=S,NX=NX,NY=NY,NZ=NZ,X0=X0,Y0=Y0,Z0=Z0}
 local n=0
for idx=0,L.NX*L.NY*L.NZ-1 do if buffer.readu8(L.S,idx)==1 then local i=idx%L.NX local j=(idx//L.NX)%L.NY local k=idx//(L.NX*L.NY)
 local y=L.Y0+j*4 if y>=0 then local p=V(L.X0+i*4,y,L.Z0+k*4) T:FillBlock(CFrame.new(p+V(2,2,2)),V(4,4,4),Enum.Material.Air) n+=1 end end end
 return n end
local function phanB()
local T=workspace.Terrain local V=Vector3.new local A=Enum.Material.Air local W=Enum.Material.Water
local X0,X1,Z0,Z1,Y0,Y1=-512,320,-512,320,-24,168
local tot=0 local cl={} local list={}
for cx=X0,X1-1,64 do for cz=Z0,Z1-1,64 do
 local m,o=T:ReadVoxels(Region3.new(V(cx,Y0,cz),V(cx+64,Y1,cz+64)),4)
 for i=1,m.Size.X do for k=1,m.Size.Z do
  local j=m.Size.Y
  while j>=1 do
   local s=function(jj) local mt=m[i][jj][k] return mt~=A and mt~=W and o[i][jj][k]>0 end
   if s(j) then local top=j while j>=1 and s(j) do j-=1 end local bot=j+1 -- solid run bot..top
    local gap=0 local jj=j while jj>=1 and not s(jj) do gap+=1 jj-=1 end
    local y=Y0+(bot-1)*4
    if jj>=1 and gap>=2 and (top-bot+1)<=2 and y>=12 then for t=bot,top do list[#list+1]=V(cx+(i-1)*4,Y0+(t-1)*4,cz+(k-1)*4) end
     local key=((cx+i*4)//32)..","..((cz+k*4)//32) cl[key]=cl[key] or {0,cx+i*4,y,cz+k*4} cl[key][1]+=top-bot+1 end
   else j-=1 end
  end
 end end
end task.wait() end
 for _,p in list do T:FillBlock(CFrame.new(p+V(2,2,2)),V(4,4,4),Enum.Material.Air) end
 return #list end
local a=phanA() local b=phanB()
return ("gỡ lơ lửng %d ô + tấm treo %d ô"):format(a,b)

end
do local ok, r = pcall(b4) kq[#kq+1] = "4 don_manh_bay: " .. tostring(r) if not ok then kq[#kq+1] = "DỪNG Terrain ở bước 4" return end end

-- ===== bước 5: b3/nuoc_toi.luau =====
local function b5()
-- 26/11 nước tối/sâu (bản đã chạy, gộp 2 lệnh). Chạy SAU don_manh_bay.luau, TRƯỚC got_them_ho.luau.
-- Gốc trước khi đổi: WaterColor (28,120,125) Transp .45 Refl .08 (lưu ở attribute Terrain.NuocGoc_1126).
local T=workspace.Terrain
local o=("TRUOC WaterColor %s Transp %.2f Refl %.2f"):format(tostring(T.WaterColor),T.WaterTransparency,T.WaterReflectance)
T:SetAttribute("NuocGoc_1126",o)
T.WaterColor=Color3.fromRGB(18,52,64) T.WaterTransparency=0.35 T.WaterReflectance=0.6
-- đáy hồ: cát → bùn tối, chỉ trong khung Nuoc
local n=workspace.BTV32_KhoiXam.Dat.Nuoc local V=Vector3.new
local cf,sz=n.CFrame,n.Size
local cnt=0
for x=-sz.X/2,sz.X/2,16 do for z=-sz.Z/2,sz.Z/2,16 do local p=cf:PointToWorldSpace(V(x,0,z))
 local rg=Region3.new(V(p.X-8,-24,p.Z-8),V(p.X+8,-4,p.Z+8)):ExpandToGrid(4) T:ReplaceMaterial(rg,4,Enum.Material.Sand,Enum.Material.Mud) cnt+=1 end task.wait() end
T.WaterReflectance=0.2 -- chỉnh lại sau (lệnh thứ 2)
return o.." | SAU (18,52,64) 0.35 0.2 | đáy Sand→Mud "..cnt.." ô vùng"

end
do local ok, r = pcall(b5) kq[#kq+1] = "5 nuoc_toi: " .. tostring(r) if not ok then kq[#kq+1] = "DỪNG Terrain ở bước 5" return end end

-- ===== bước 6: b3/got_them_ho.luau =====
_G.HO2_XEM = false
local function b6()
-- 26/11 (phiên kiểm tra Studio): người dùng vòng đen lần 2 (ảnh 8, nhìn từ trên: trên = +a, phải = −b) → gọt thêm hồ.
-- Quy ảnh: cầu gỗ x 680 ↔ b 0; mép trái hồ cũ x 385 ↔ b 95; đáy cầu y 190 ↔ a −50; đáy hồ cũ y 495 ↔ a −150
--   → a = −50 − (y−190)/3.05, b = (680 − x)/3.1. Kẹp b ≤ 165 (chừa hè R2 ở b 175), a ≥ −200 (chừa R1 hè ở a −237).
-- Mỗi cột trong vùng (trừ đệm 10 quanh chòi/mỏm, đệm 6 quanh part thấy được: bến, phố, nhà, đường làng, Dat thấy được):
--   lớp y −20..8 như hồ cũ (giữa: Sand, Sand .5, Water, Water, Water .5, Air, Air; ven < 10 stud: Sand, Sand, Sand .5, Water, Water .5, Air, Air),
--   y 8..64 → Air. _G.HO2_XEM = true chỉ đếm.
local T = workspace.Terrain
local V = Vector3.new
local MAT = Enum.Material
local S2 = math.sqrt(2)
local xem = _G.HO2_XEM
local KX = workspace.BTV32_KhoiXam
local POLY = { { -29, 55 }, { -47, 64 }, { -58, 164 }, { -197, 165 }, { -200, 165 }, { -200, -182 }, { -152, -184 }, { -130, -173 },
	{ -127, -135 }, { -129, -90 }, { -119, -84 }, { -70, -81 }, { -63, -71 }, { -61, 13 }, { -50, 26 }, { -34, 39 } }
local function trongDa(a, b)
	local c = false local j = #POLY
	for i = 1, #POLY do
		local ai, bi, aj, bj = POLY[i][1], POLY[i][2], POLY[j][1], POLY[j][2]
		if ((bi > b) ~= (bj > b)) and (a < (aj - ai) * (b - bi) / (bj - bi) + ai) then c = not c end
		j = i
	end
	return c
end
local function dCanh(a, b)
	local best = 1e9 local j = #POLY
	for i = 1, #POLY do
		local ax, ay, bx, by = POLY[j][1], POLY[j][2], POLY[i][1], POLY[i][2]
		local dx, dy = bx - ax, by - ay
		local t = math.clamp(((a - ax) * dx + (b - ay) * dy) / (dx * dx + dy * dy), 0, 1)
		local ex, ey = ax + t * dx - a, ay + t * dy - b
		best = math.min(best, math.sqrt(ex * ex + ey * ey)) j = i
	end
	return best
end
local function trongPart(p, pos, dem)
	local o = p.CFrame:PointToObjectSpace(pos)
	return math.abs(o.X) <= p.Size.X / 2 + dem and math.abs(o.Z) <= p.Size.Z / 2 + dem
end
local giu = {}
for _, ten in { "Mom", "Doi" } do local f = KX:FindFirstChild(ten) if f then for _, p in f:GetDescendants() do if p:IsA("BasePart") then giu[#giu + 1] = p end end end end
local nc = workspace:FindFirstChild("Nha_Choi", true) if nc then for _, p in nc:GetDescendants() do if p:IsA("BasePart") then giu[#giu + 1] = p end end end
local function giuLai(pos) for _, p in giu do if trongPart(p, pos, 10) then return true end end return false end
-- part thấy được (đệm 6)
local chan = {}
local function them(root) for _, p in root:GetDescendants() do if p:IsA("BasePart") and p.Transparency < .9 and p.Position.Y + p.Size.Y / 2 > -3 then chan[#chan + 1] = p end end end
for _, ten in { "Ben", "BenGo", "Pho", "Dat", "LanCan", "DaoCuCau" } do local f = KX:FindFirstChild(ten) if f then them(f) end end
them(workspace.BTV32_Nha) local dl = workspace.BTV32_DoVat:FindFirstChild("DuongLang") if dl then them(dl) end
local function biChan(pos) for _, p in chan do if trongPart(p, pos, 6) then return true end end return false end
local LG = { MAT.Mud, MAT.Mud, MAT.Water, MAT.Water, MAT.Water, MAT.Air, MAT.Air } local OG = { 1, .5, 1, 1, .5, 0, 0 }
local LV = { MAT.Mud, MAT.Sand, MAT.Sand, MAT.Water, MAT.Water, MAT.Air, MAT.Air } local OV = { 1, 1, .5, 1, .5, 0, 0 }
local nCot, nChan = 0, 0
for x0 = -288, 127, 32 do
	for z0 = -288, 127, 32 do
		local r = Region3.new(V(x0, -20, z0), V(x0 + 32, 64, z0 + 32))
		local m, o = T:ReadVoxels(r, 4)
		local doi = false
		for i = 1, m.Size.X do for k = 1, m.Size.Z do
			local sx, sz = x0 + (i - .5) * 4, z0 + (k - .5) * 4
			local a, b = (sx + sz) / S2, (sx - sz) / S2
			if trongDa(a, b) and not giuLai(V(sx, 0, sz)) then
				if biChan(V(sx, 0, sz)) then nChan += 1
				else
					local ven = dCanh(a, b) < 10
					local L, O = ven and LV or LG, ven and OV or OG
					for j = 1, m.Size.Y do
						if j <= 7 then m[i][j][k] = L[j] o[i][j][k] = O[j] else m[i][j][k] = MAT.Air o[i][j][k] = 0 end
					end
					doi = true nCot += 1
				end
			end
		end end
		if doi and not xem then T:WriteVoxels(r, 4, m, o) end
	end
	task.wait()
end
return ("%s %d cột; chừa %d cột vì part (bến/phố/nhà/đường)"):format(xem and "sẽ gọt" or "đã gọt", nCot, nChan)
-- Đã chạy 26/11 (bản thật): đáy đổi thành Mud (lớp y −20..−12) cho hợp phần hồ đã chỉnh tối, ven: Mud, Sand, Sand .5.
--   Gọt 2654 cột; chừa 30 cột vì part (Leaves×23, Trunk×1, CotBenGo2×6). Đo: 2482/2750 điểm trong vùng là mặt nước
--   (phần còn lại: đệm quanh chòi/mỏm/bến/cây); ảnh: logs/duyet_duong_lang/ho2_truoc_sau.png

end
do local ok, r = pcall(b6) kq[#kq+1] = "6 got_them_ho: " .. tostring(r) if not ok then kq[#kq+1] = "DỪNG Terrain ở bước 6" return end end
end
if workspace.Terrain:GetAttribute("NuocGoc_1126") and not _G.BAO_B6_TERRAIN then kq[#kq+1] = "A Terrain: đã có (NuocGoc_1126), bỏ qua"
else terrain() end

-- ===== B. Cá quỷ Q4 (RS.BTV32_VoMau.Quy): miệng/răng sáng hơn — người dùng chọn 26/11 ("2a") =====
-- Đặt giá trị tuyệt đối → chạy lại nhiều lần vẫn vậy. Vỏ đã dựng (workspace.BTV32_VoDaoCu.Vo_QuySo_Dau) bị xoá để lần chạy sau clone lại từ mẫu.
do
	local q = RS:FindFirstChild("BTV32_VoMau") and RS.BTV32_VoMau:FindFirstChild("Quy")
	if not q then kq[#kq+1] = "B Quy: KHÔNG THẤY RS.BTV32_VoMau.Quy" else
		local h = q:FindFirstChildOfClass("Highlight")
		if h then h.FillTransparency = .6 h.OutlineTransparency = .1 end -- lộ vân/hàm răng, viền đỏ rõ hơn
		local md = q:FindFirstChild("MiengDo")
		if md then
			local pv = q:GetPivot()
			md.CFrame = pv * CFrame.new(0, -.2, -3.3) * CFrame.Angles(0, math.pi, 0) -- ngay trước miệng, nhìn vào miệng (+Z mẫu)
			-- ScaleTo không co giãn Range đèn: cá quỷ trong cảnh ~13 lần mẫu (scale 6.15/0.469) nên Range đặt theo cỡ trong cảnh
			local d = md:FindFirstChild("Do") if d then d.Range = 12 d.Brightness = 2 d.Color = Color3.fromRGB(255, 70, 50) end
			local sp = md:FindFirstChild("SoiRang") or Instance.new("SpotLight")
			sp.Name = "SoiRang" sp.Face = Enum.NormalId.Front sp.Angle = 30 sp.Range = 25 sp.Brightness = 3 sp.Color = Color3.fromRGB(255, 225, 200) sp.Shadows = false sp.Parent = md
		end
		q:SetAttribute("BaoB6_MiengSang", true)
		local vo = workspace:FindFirstChild("BTV32_VoDaoCu") local v = vo and vo:FindFirstChild("Vo_QuySo_Dau") if v then v:Destroy() end
		kq[#kq+1] = ("B Quy: Highlight %s, MiengDo %s"):format(h and "ok" or "THIẾU", md and "ok" or "THIẾU")
	end
end

-- ===== C. Cá quỷ: đèn mồi trên đầu phát sáng (người dùng hỏi 26/11 "đèn của cá ở đầu ko phát sáng vfx à") =====
-- Quả cầu MoiDen hiện neon xanh ngọc ở đầu cần câu (đo bằng ảnh 39.2) + quầng neon "Quang" nửa trong suốt + PointLight vừa.
-- KHÔNG dùng ParticleEmitter: thử 26/11 làm cả khung phủ sương xanh (Size hạt không co giãn theo ScaleTo).
do
	local q = RS:FindFirstChild("BTV32_VoMau") and RS.BTV32_VoMau:FindFirstChild("Quy")
	local md = q and q:FindFirstChild("MoiDen")
	if not md then kq[#kq+1] = "C MoiDen: KHÔNG THẤY RS.BTV32_VoMau.Quy.MoiDen" else
		local XANH = Color3.fromRGB(120, 255, 210)
		md.CFrame = q:GetPivot() * CFrame.new(-0.236, 0.600, -2.639)
		md.Shape = Enum.PartType.Ball md.Size = Vector3.new(.22, .22, .22) md.Material = Enum.Material.Neon md.Color = XANH md.Transparency = 0 md.CastShadow = false
		local pe = md:FindFirstChild("HaoQuang") if pe then pe:Destroy() end
		local l = md:FindFirstChildOfClass("PointLight") or Instance.new("PointLight", md)
		l.Range = 14 l.Brightness = 2 l.Color = XANH l.Shadows = false l.Enabled = true
		local hq = q:FindFirstChild("Quang") or Instance.new("Part")
		hq.Name = "Quang" hq.Shape = Enum.PartType.Ball hq.Material = Enum.Material.Neon hq.Color = XANH hq.Transparency = .82 hq.Size = Vector3.new(.6, .6, .6)
		hq.CastShadow = false hq.Anchored = true hq.CanCollide = false hq.CanQuery = false hq.CanTouch = false hq.CFrame = md.CFrame hq.Parent = q
		local vo = workspace:FindFirstChild("BTV32_VoDaoCu") local v = vo and vo:FindFirstChild("Vo_QuySo_Dau") if v then v:Destroy() end
		kq[#kq+1] = "C MoiDen: ok"
	end
end

-- ===== D. Cá quỷ mới xuất hiện: đèn mồi bung tia sáng toả ra (người dùng yêu cầu 26/11) =====
-- Tạo ReplicatedStorage.BAO_B6.TiaMoi (nguồn places/bao-b6/TiaMoi.luau) + vá ReplicatedStorage.BTV32_VoDaoCu: gọi M.HOOK(ten, vo, dangHien) cho khối tĩnh.
-- Vá theo chuỗi neo; đã vá (có dấu "BAO_B6 TiaMoi") thì bỏ qua → chạy lại vẫn vậy.
do
	local SES = game:GetService("ScriptEditorService")
	local f = RS:FindFirstChild("BAO_B6") or Instance.new("Folder") f.Name = "BAO_B6" f.Parent = RS
	local tm = f:FindFirstChild("TiaMoi") or Instance.new("ModuleScript") tm.Name = "TiaMoi" tm.Parent = f
	local SRC_TIA = [==[-- ModuleScript ReplicatedStorage.BAO_B6.TiaMoi (phiên bao-b6, 26/11). Nguồn: bao_test_v32/places/bao-b6/TiaMoi.luau
-- Lúc cá quỷ (QuySo_Dau) MỚI XUẤT HIỆN: đèn mồi bung nhiều tia sáng xanh ngọc toả ra rồi tắt dần (người dùng yêu cầu 26/11).
-- VoDaoCu gọi M.hook(ten, voModel, dangHien) mỗi khung. Tia nằm trong mặt phẳng vuông góc hướng máy (luôn thấy hình sao).
-- Thử ở Edit: đặt _G.TIA_T = giây kể từ lúc xuất hiện để dựng đúng khung đó.
local V = Vector3.new
local N, DUR, DAI = 16, .85, 26 -- số tia, thời gian (s), độ dài tối đa (stud, cỡ trong cảnh)
local TRE = .4 -- chờ sau lúc xuất hiện: 39.2 máy lia, 0–0,35 s đèn mồi bị đầu nhân vật C39_102 che (đo raycast 26/11); 39.2 dài 1,26 s
local XANH = Color3.fromRGB(40, 220, 180) -- neon + bloom làm trắng màu sáng → dùng xanh ngọc đậm
local M = {}
local tia, den, KHO = {}, nil, nil
local hien, t0 = false, nil

local function kho()
	if KHO and KHO.Parent then return KHO end
	local cu = workspace:FindFirstChild("BAO_B6_TiaMoi") if cu then cu:Destroy() end
	KHO = Instance.new("Folder") KHO.Name = "BAO_B6_TiaMoi"
	table.clear(tia)
	for i = 1, N do
		local p = Instance.new("Part") p.Name = "Tia" .. i p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false
		p.Material = Enum.Material.Neon p.Color = XANH p.Transparency = 1 p.Size = V(.2, .2, .2) p.CFrame = CFrame.new(0, -900, 0) p.Parent = KHO
		tia[i] = p
	end
	local g = Instance.new("Part") g.Name = "TamDen" g.Anchored = true g.CanCollide = false g.CanQuery = false g.CanTouch = false g.Transparency = 1 g.Size = V(.2, .2, .2) g.CFrame = CFrame.new(0, -900, 0) g.Parent = KHO
	den = Instance.new("PointLight") den.Color = XANH den.Shadows = false den.Brightness = 0 den.Range = 30 den.Parent = g
	KHO.Parent = workspace
	return KHO
end

local function an()
	if not KHO then return end
	for _, p in tia do if p.Transparency ~= 1 then p.Transparency = 1 p.CFrame = CFrame.new(0, -900, 0) end end
	if den then den.Brightness = 0 end
end

function M.hook(ten, m, dangHien)
	if ten ~= "QuySo_Dau" then return end
	-- mốc = lúc đèn mồi LẦN ĐẦU VÀO KHUNG (Play 26/11: cá đã hiện từ 39.1 nhưng ngoài khung → tia bung mất ở ngoài khung)
	if not dangHien then t0 = nil
	elseif not t0 then local md0 = m:FindFirstChild("MoiDen") local _, on = workspace.CurrentCamera:WorldToViewportPoint(md0 and md0.Position or m:GetPivot().Position) if on then t0 = os.clock() end end
	hien = dangHien
	local t = _G.TIA_T or (t0 and os.clock() - t0)
	t = t and t - TRE
	if not dangHien or not t or t < 0 or t > DUR then an() return end
	local md = m:FindFirstChild("MoiDen") if not md then return end
	kho()
	local cam = workspace.CurrentCamera
	local c = md.Position
	local x, y = cam.CFrame.RightVector, cam.CFrame.UpVector
	local u = t / DUR
	local mo = 1 - (1 - u) ^ 3 -- bung nhanh rồi chậm lại
	for i, p in tia do
		local g = (i - 1) / N * math.pi * 2 + (i % 3) * .11
		local d = x * math.cos(g) + y * math.sin(g)
		local dai = DAI * mo * (.55 + .45 * (((i * 7) % 5) / 4)) + .5
		local w = .55 * (1 - u) + .12
		local goc = c + d * 1.2
		p.Size = V(w, w, dai)
		p.CFrame = CFrame.lookAt(goc + d * dai / 2, goc + d * (dai + 1))
		p.Transparency = .1 + .9 * u -- mờ đều, gần tắt trước cuối 39.2
	end
	den.Parent.Position = c den.Brightness = 6 * (1 - u) den.Range = 30
end

return M
]==]
	SES:UpdateSourceAsync(tm, function() return SRC_TIA end)
	local vd = RS:FindFirstChild("BTV32_VoDaoCu")
	if not vd then kq[#kq+1] = "D: KHÔNG THẤY RS.BTV32_VoDaoCu"
	elseif vd.Source:find("BAO_B6 TiaMoi", 1, true) then kq[#kq+1] = "D: VoDaoCu đã vá, TiaMoi cập nhật"
	else
		local src = vd.Source
		local A1 = 'local dc = KX:FindFirstChild("DaoCuCau")'
		local N1 = [[-- BAO_B6 TiaMoi: móc hiệu ứng khối tĩnh (tia đèn mồi cá quỷ)
	if M.HOOK == nil then local b = RS:FindFirstChild("BAO_B6") local tm = b and b:FindFirstChild("TiaMoi") if tm then local ok, r = pcall(require, tm) M.HOOK = ok and r.hook or false end end
	]] .. A1
		local A2 = [[datCo(m, dai, "Z") m:PivotTo(cf) p.Transparency = 1
			elseif m:GetPivot().Position.Y > -500 then m:PivotTo(XA) end]]
		local N2 = [[datCo(m, dai, "Z") m:PivotTo(cf) p.Transparency = 1
				if M.HOOK then pcall(M.HOOK, ten, m, true) end
			else
				if M.HOOK then pcall(M.HOOK, ten, m, false) end
				if m:GetPivot().Position.Y > -500 then m:PivotTo(XA) end
			end]]
		local i1 = src:find(A1, 1, true) local i2 = src:find(A2, 1, true)
		if not i1 or not i2 then kq[#kq+1] = ("D: KHÔNG THẤY chuỗi neo trong VoDaoCu (%s %s), không vá"):format(tostring(i1), tostring(i2))
		else
			src = src:sub(1, i2 - 1) .. N2 .. src:sub(i2 + #A2)
			src = src:sub(1, i1 - 1) .. N1 .. src:sub(i1 + #A1)
			SES:UpdateSourceAsync(vd, function() return src end)
			kq[#kq+1] = "D: đã vá VoDaoCu + tạo TiaMoi"
		end
	end
end
return table.concat(kq, "\n")
