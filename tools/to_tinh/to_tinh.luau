-- TÔ TINH: chụp nhanh + shot bị ảnh hưởng + máy kiểm trước. Chỉ ĐỌC cảnh (trừ camera và bật shot qua bộ nối).
-- Bộ nối A (mỗi đoạn phim một bộ): A.ds = {số shot} · A.bat(n) dựng trạng thái shot · A.may(n) -> máy, đích, góc ngang khung 9:16 (độ)
--   A.sang(n) -> tên kiểu sáng · A.boiCanh(n) -> tên bối cảnh · A.goc = {Instance gốc chứa đồ tĩnh} · A.bo(inst) -> true nếu là diễn viên
--   A.dienVien() -> mảng Instance diễn viên (bỏ khi bắn tia) · A.nap(n) việc thêm trước khi chụp (vẽ lại chữ)
--   A.kiem(n) -> mảng chữ lỗi che mặt/chắn máy · A.kiemGoc[n] = chữ lỗi đã có từ trước (không báo lại) · A.thuocTinhAn = attribute của khối gốc đã ẩn
return function(A)
	local T = {}
	local HS = game:GetService("HttpService")
	local CP = game:GetService("ContentProvider")
	local V = Vector3.new
	local U = A.url or "http://127.0.0.1:8795/"
	local TILE = 16 / 9
	local function hien(p) return p.Transparency < .6 and p.LocalTransparencyModifier < .6 end
	local function cf(n) local m, d, f = A.may(n) return CFrame.lookAt(m, d), f, (d - m).Magnitude end
	local function fovDoc(f) return math.clamp(math.deg(2 * math.atan(math.tan(math.rad(f / 2)) * TILE)), 1, 120) end
	local function tong(t) local n = 0 for _ in t do n += 1 end return n end

	---------------------------------------------------------------- 1. chụp nhanh
	function T.nhom(ds, dCu, dGoc) -- gom góc máy gần nhau, cùng bối cảnh + cùng kiểu sáng; đại diện = góc rộng nhất
		local g = {}
		for _, n in ds or A.ds do
			local c, f = cf(n)
			local k = A.boiCanh(n) .. "|" .. A.sang(n)
			local vao
			for _, h in g do
				local goc = math.deg(math.acos(math.clamp(h.c.LookVector:Dot(c.LookVector), -1, 1)))
				if h.k == k and (h.c.Position - c.Position).Magnitude < (dCu or 4) and goc < (dGoc or 15) then vao = h break end
			end
			if vao then
				table.insert(vao.ds, n)
				if f > vao.f then vao.f, vao.n, vao.c = f, n, c end
			else table.insert(g, {n = n, c = c, f = f, k = k, ds = {n}}) end
		end
		return g
	end
	function T.daiDien(ds) local r = {} for _, h in T.nhom(ds) do r[#r + 1] = h.n end return r end
	-- E1: chờ mặt theo tín hiệu thật. Chỉ xét ảnh mặt ĐANG HIỆN (cả chuỗi cha) của diễn viên trong khung; trả danh sách chưa tải
	local function coHien(x)
		while x and x ~= workspace do
			if x:IsA("GuiObject") and not x.Visible then return false end
			if x:IsA("LayerCollector") and not x.Enabled then return false end
			if x:IsA("BasePart") and not hien(x) then return false end
			x = x.Parent
		end
		return x == workspace
	end
	local function thayKhung(x, c, f)
		local p = x:FindFirstAncestorWhichIsA("BasePart")
		if not p then return false end
		local q = c:PointToObjectSpace(p.Position)
		local r = p.Size.Magnitude / 2
		local w = math.tan(math.rad(f / 2)) * math.max(-q.Z, 0)
		return q.Z < r and math.abs(q.X) <= w + r and math.abs(q.Y) <= w * TILE + r
	end
	function T.matChuaTai(n)
		local c, f = cf(n)
		local r = {}
		for _, dv in A.dienVien and A.dienVien() or {} do
			for _, x in dv:GetDescendants() do
				local du = true
				if (x:IsA("ImageLabel") or x:IsA("ImageButton")) and x.Image ~= "" and x.ImageTransparency < .99 then du = x.IsLoaded
				elseif x:IsA("Decal") and x.Texture ~= "" and x.Transparency < .99 then
					local ok, s = pcall(CP.GetAssetFetchStatus, CP, x.Texture)
					du = not ok or (s ~= Enum.AssetFetchStatus.Loading and s ~= Enum.AssetFetchStatus.Failure and s ~= Enum.AssetFetchStatus.TimedOut)
				end
				if not du and coHien(x) and thayKhung(x, c, f) then r[#r + 1] = dv.Name .. "." .. x.Name end
			end
		end
		return r
	end
	function T.choMat(n, han)
		local t, r = os.clock(), T.matChuaTai(n)
		while #r > 0 and os.clock() - t < (han or A.hanMat or 3) do task.wait() r = T.matChuaTai(n) end
		return r
	end
	function T.dat(n) -- bật shot, đặt máy, vẽ lại chữ nếu cần, chờ tài nguyên tải xong
		A.bat(n)
		local c, f = cf(n)
		local cam = workspace.CurrentCamera
		local function may() cam.CFrame = c cam.FieldOfView = fovDoc(f) end
		may() task.wait() task.wait()
		if A.nap then A.nap(n) end
		local t = os.clock()
		while CP.RequestQueueSize > 0 and os.clock() - t < 2 do task.wait(.05) end
		may()
		-- phải có khung MỚI thật: đếm khung vẽ, và chờ lâu hơn khi đổi bối cảnh/ánh sáng
		local k = A.boiCanh(n) .. "|" .. A.sang(n)
		local toiThieu = k ~= T.khoaCu and (A.choDoiSang or 2) or (A.choThuong or .25)
		T.khoaCu = k
		local dem, t1 = 0, os.clock()
		local thieu = T.choMat(n)
		while dem < 6 or os.clock() - t1 < toiThieu do task.wait() dem += 1 if os.clock() - t1 > 4 then break end end
		return thieu
	end
	-- xếp cùng bối cảnh + ánh sáng cạnh nhau để ít lần phải chờ đổi sáng
	function T.xep(ds)
		local r, hang, d = table.clone(ds or A.ds), {}, 0
		for _, n in r do local k = A.boiCanh(n) .. "|" .. A.sang(n) if not hang[k] then d += 1 hang[k] = d end end
		table.sort(r, function(a, b) local x, y = hang[A.boiCanh(a) .. "|" .. A.sang(a)], hang[A.boiCanh(b) .. "|" .. A.sang(b)] if x ~= y then return x < y end return a < b end)
		return r
	end
	function T.chup(ds, hau)
		local t0 = os.clock()
		local loi = {}
		local con = {}
		T.ngat = false -- E2: lệnh khác đặt T.ngat = true thì vòng này dừng ở shot kế, không chạy nền mãi
		for _, n in T.xep(ds) do
			if T.ngat or os.clock() - t0 > (A.hanLo or 45) then con[#con + 1] = n continue end
			local thieu = T.dat(n)
			if #thieu > 0 then -- E1: mặt không tải được thì báo đỏ, KHÔNG chụp tấm sai
				loi[tostring(n)] = "MẶT CHƯA TẢI: " .. table.concat(thieu, ", ")
				pcall(HS.GetAsync, HS, U .. "hong/" .. HS:UrlEncode(tostring(n) .. (hau or "") .. "|" .. loi[tostring(n)]), true)
				continue
			end
			local ok, e = pcall(HS.GetAsync, HS, U .. "chup/" .. tostring(n) .. (hau or ""), true)
			if not ok then loi[tostring(n)] = e end
		end
		return {anh = #(ds or A.ds) - #con, giay = math.round((os.clock() - t0) * 10) / 10, loi = loi, con = con} -- #con > 0: gọi tiếp T.chup(con)
	end

	---------------------------------------------------------------- 2. shot bị ảnh hưởng
	local function aabb(ds)
		local a, b = Vector3.one * 1e9, Vector3.one * -1e9
		for _, d in ds do
			local c, h = d.CFrame, d.Size / 2
			local r, u, l = c.RightVector, c.UpVector, c.LookVector
			local e = V(math.abs(r.X) * h.X + math.abs(u.X) * h.Y + math.abs(l.X) * h.Z, math.abs(r.Y) * h.X + math.abs(u.Y) * h.Y + math.abs(l.Y) * h.Z, math.abs(r.Z) * h.X + math.abs(u.Z) * h.Y + math.abs(l.Z) * h.Z)
			a = a:Min(c.Position - e) b = b:Max(c.Position + e)
		end
		return a, b
	end
	local function khoi(m) local t = {} if m:IsA("BasePart") then t[1] = m end for _, d in m:GetDescendants() do if d:IsA("BasePart") then t[#t + 1] = d end end return t end
	local function so(v) return ("%.2f,%.2f,%.2f"):format(v.X, v.Y, v.Z):gsub("%-0%.00", "0.00") end
	local function dau(p)
		local s = table.concat({p.Name, so(p.Position), so(p.CFrame.LookVector), so(p.CFrame.UpVector), so(p.Size), p.Material.Name, p.MaterialVariant, p.Color:ToHex(), ("%.2f"):format(p.Transparency), p:IsA("MeshPart") and p.MeshId .. p.TextureID or "", p.CastShadow and "b" or ""}, "|")
		for _, d in p:GetChildren() do
			if d:IsA("Decal") then s ..= "|" .. d.Texture .. d.Face.Name .. d.Color3:ToHex() .. ("%.2f"):format(d.Transparency)
			elseif d:IsA("SurfaceAppearance") then s ..= "|" .. d.ColorMap
			elseif d:IsA("SpecialMesh") then s ..= "|" .. d.MeshId .. d.TextureId .. so(d.Scale)
			elseif d:IsA("Light") then s ..= ("|%s%.2f%s%s"):format(d.ClassName, d.Brightness, d.Color:ToHex(), d.Enabled and "1" or "0") end
		end
		return s
	end
	-- "món" = Model có khối hoặc BasePart lẻ, tính từ các gốc, đi xuyên Folder và Model vỏ (model chứa model)
	local function laVo(x) return x:IsA("Folder") or (x:IsA("Model") and x:FindFirstChildWhichIsA("Model") ~= nil) end
	function T.mon()
		local r = {}
		local function di(x, goc)
			for _, c in x:GetChildren() do
				if A.bo and A.bo(c) then continue end
				if laVo(c) then di(c, goc)
				elseif c:IsA("Model") or c:IsA("BasePart") then r[#r + 1] = {x = c, goc = goc} end
			end
		end
		for _, g in A.goc do di(g, g.Name) end
		return r
	end
	function T.anhChup()
		if A.chuan then A.chuan() end -- đưa cảnh về cùng một trạng thái trước khi lấy vân tay
		local o = {}
		for i, m in T.mon() do
			local ds = khoi(m.x)
			if #ds > 0 then
				local t, coHien = {}, false
				for _, p in ds do t[#t + 1] = dau(p) if hien(p) then coHien = true end end
				table.sort(t)
				local a, b = aabb(ds)
				o[#o + 1] = {ten = m.goc .. "/" .. m.x.Name, s = m.goc .. table.concat(t, ";"), a = a, b = b, hien = coHien, den = m.x:FindFirstChildWhichIsA("Light", true) ~= nil}
			end
			if i % 150 == 0 then task.wait() end
		end
		return o
	end
	function T.nhoLai() T.cu = T.anhChup() return #T.cu end
	function T.khac(cu, moi)
		local function tru(x, y, kieu, kq)
			local d = {}
			for _, m in x do d[m.s] = (d[m.s] or 0) + 1 end
			for _, m in y do
				if (d[m.s] or 0) > 0 then d[m.s] -= 1
				elseif m.hien or m.den then table.insert(kq, {ten = m.ten, a = m.a, b = m.b, kieu = kieu, den = m.den}) end
			end
		end
		local kq = {}
		tru(cu, moi, "mới", kq)
		tru(moi, cu, "cũ", kq)
		return kq
	end
	local function tia(a, b, bo)
		local rp = RaycastParams.new()
		rp.FilterType = Enum.RaycastFilterType.Exclude
		local ds = table.clone(bo or {})
		for _ = 1, 30 do
			rp.FilterDescendantsInstances = ds
			local h = workspace:Raycast(a, b - a, rp)
			if not h then return nil end
			if hien(h.Instance) then return h end
			table.insert(ds, h.Instance)
		end
	end
	local function dv() return A.dienVien and A.dienVien() or {} end
	-- hộp a..b có lọt khung shot không: lưới 27 điểm chiếu vào khung 9:16 → có/không, điểm trong khung, tỉ lệ khung
	local function trongKhung(c, f, a, b)
		local w = math.tan(math.rad(f / 2))
		local ra, lx, hx, ly, hy, truoc, sau = {}, 9, -9, 9, -9, false, false
		for i = 0, 2 do for j = 0, 2 do for k = 0, 2 do
			local q = V(a.X + (b.X - a.X) * i / 2, a.Y + (b.Y - a.Y) * j / 2, a.Z + (b.Z - a.Z) * k / 2)
			local p = c:PointToObjectSpace(q)
			if p.Z < -.05 then
				truoc = true
				local x, y = p.X / -p.Z / w, p.Y / -p.Z / (w * TILE)
				lx, hx, ly, hy = math.min(lx, x), math.max(hx, x), math.min(ly, y), math.max(hy, y)
				if math.abs(x) <= 1 and math.abs(y) <= 1 then ra[#ra + 1] = q end
			else sau = true end
		end end end
		if not truoc then return false end
		if sau then return true, ra, 1 end -- hộp cắt ngang máy: coi như có thể thấy
		if hx < -1 or lx > 1 or hy < -1 or ly > 1 then return false end
		return true, ra, math.max(0, math.min(hx, 1) - math.max(lx, -1)) * math.max(0, math.min(hy, 1) - math.max(ly, -1)) / 4
	end
	-- bóng: 27 điểm của món, bắn theo hướng nắng; điểm rơi nằm trong khung và máy nhìn thấy → shot đổi dù món ngoài khung
	local function dinhBong(c, f, a, b)
		local L = game:GetService("Lighting")
		local dir = L:GetSunDirection()
		if dir.Y < .02 then dir = L:GetMoonDirection() end
		local w = math.tan(math.rad(f / 2)) * 1.08
		for i = 0, 2 do for j = 0, 2 do for k = 0, 2 do
			local q = V(a.X + (b.X - a.X) * i / 2, a.Y + (b.Y - a.Y) * j / 2, a.Z + (b.Z - a.Z) * k / 2)
			local h = tia(q - dir * .05, q - dir * 60)
			-- tia có thể trúng chính món: đi tiếp tới khi ra khỏi hộp món
			local lan = 0
			while h and lan < 6 and (h.Position:Max(a - Vector3.one * .06):Min(b + Vector3.one * .06) - h.Position).Magnitude < .01 do lan += 1 h = tia(h.Position - dir * .08, h.Position - dir * 60) end
			if h then
				local p = c:PointToObjectSpace(h.Position)
				if p.Z < -.05 and math.abs(p.X / -p.Z) <= w and math.abs(p.Y / -p.Z) <= w * TILE then
					local g = tia(c.Position, c.Position + (h.Position - c.Position) * 1.02)
					if not g or (g.Position - h.Position).Magnitude < 1.2 then return true end
				end
			end
		end end end
		return false
	end
	function T.anhHuong(dsMon, ds)
		local kq, vi, bo = {}, {}, dv()
		for i, n in ds or A.ds do
			local l = {}
			A.bat(n) -- để nắng và người đúng shot
			local c, f = cf(n)
			for _, m in dsMon do
				if m.den and (c.Position - (m.a + m.b) / 2).Magnitude < 60 then l[#l + 1] = m.ten .. "(đèn)" continue end
				local ok, ra, tl = trongKhung(c, f, m.a, m.b)
				if ok and tl > .0015 then
					local thay = tl > .25 or #ra == 0
					if not thay then
						local du = math.max(.4, (m.b - m.a).Magnitude * .35)
						for _, q in ra do
							local h = tia(c.Position, q, bo)
							if not h or (h.Position - q).Magnitude < du then thay = true break end
						end
					end
					if thay then l[#l + 1] = m.ten continue end
				end
				if #l < 5 and (c.Position - (m.a + m.b) / 2).Magnitude < 90 and dinhBong(c, f, m.a, m.b) then l[#l + 1] = m.ten .. "(bóng)" end
			end
			if #l > 0 then kq[#kq + 1] = n vi[tostring(n)] = #l > 4 and (table.concat(l, ", ", 1, 4) .. " +" .. #l - 4) or table.concat(l, ", ") end
			if i % 4 == 0 then task.wait() end
		end
		return kq, vi
	end
	function T.canChup(ds) -- so với lần nhớ trước rồi nhớ lại; trả shot phải chụp
		assert(T.cu, "chưa T.nhoLai()")
		local moi = T.anhChup()
		local d = T.khac(T.cu, moi)
		local kq, vi = T.anhHuong(d, ds)
		T.cu = moi
		local ten = {}
		for _, m in d do local k = m.kieu .. " " .. m.ten ten[k] = (ten[k] or 0) + 1 end
		return {shot = kq, vi = vi, mon = ten, soMon = #d}
	end

	---------------------------------------------------------------- 3. máy kiểm trước
	-- "xám thô": khối trơn màu xám, không hoạ tiết, không phải mesh
	function T.laXam(p)
		if not p:IsA("BasePart") or p:IsA("MeshPart") or p:IsA("Terrain") then return false end
		if p.Material ~= Enum.Material.SmoothPlastic and p.Material ~= Enum.Material.Plastic then return false end
		if p:FindFirstChildWhichIsA("Decal") or p:FindFirstChildWhichIsA("SpecialMesh") or p:FindFirstChildWhichIsA("SurfaceGui") then return false end
		local _, s, v = p.Color:ToHSV()
		return s < .12 and v > .15 and v < .95
	end
	-- lưới tia trên khung 9:16 của từng góc → % khung mỗi khối, và % xám thô còn lộ
	function T.nhinThay(ds, cot, hang)
		cot, hang = cot or 12, hang or 21
		local mon, kx = {}, {}
		for i, n in ds or A.ds do
			A.bat(n)
			local bo = dv()
			local c, f = cf(n)
			local w = math.tan(math.rad(f / 2))
			local tg, xam, e = cot * hang, 0, {}
			for x = 0, cot - 1 do for y = 0, hang - 1 do
				local d = c:VectorToWorldSpace(V(((x + .5) / cot * 2 - 1) * w, (1 - (y + .5) / hang * 2) * w * TILE, -1)).Unit
				local h = tia(c.Position, c.Position + d * 300, bo)
				if h then
					local p = h.Instance
					mon[p] = (mon[p] or 0) + 1 / tg
					if T.laXam(p) then xam += 1 e[p.Name] = (e[p.Name] or 0) + 1 end
				end
			end end
			if xam / tg > .02 then
				local l = {}
				for k, v in e do l[#l + 1] = ("%s %.0f%%"):format(k, v / tg * 100) end
				kx[tostring(n)] = ("%.0f%%: "):format(xam / tg * 100) .. table.concat(l, ", ")
			end
			if i % 2 == 0 then task.wait() end
		end
		return mon, kx
	end
	local function nhomMon(mon) -- khối nhìn thấy → món; Model lồng nhau: lấy model lá gần khối nhất
		local nhom = {}
		for p, v in mon do
			if p.Parent and p:IsA("BasePart") and not p:IsA("Terrain") then
				local trong = false
				for _, r in A.goc do if p:IsDescendantOf(r) then trong = true break end end
				if trong then
					local g, x = p, p.Parent
					while x and not table.find(A.goc, x) and not laVo(x) do g = x x = x.Parent end
					if not (A.bo and A.bo(g)) then nhom[g] = (nhom[g] or 0) + v end
				end
			end
		end
		return nhom
	end
	function T.kiemMon(mon)
		local loi, n = {}, 0
		local op = OverlapParams.new()
		op.FilterType = Enum.RaycastFilterType.Exclude
		for g, v in nhomMon(mon) do
			n += 1 if n % 40 == 0 then task.wait() end
			local ds = {}
			for _, p in khoi(g) do if hien(p) then ds[#ds + 1] = p end end
			if #ds > 0 and v > .01 then
				local bo = dv() bo[#bo + 1] = g
				op.FilterDescendantsInstances = bo
				local duong = g:GetFullName():gsub("^Workspace%.", "")
				local pct = math.round(v * 1000) / 10
				-- lơ lửng: nở từng khối 0,12 stud mà không chạm khối hiện nào của món khác
				local cham = false
				for _, p in ds do
					for _, q in workspace:GetPartBoundsInBox(p.CFrame, p.Size + Vector3.one * .24, op) do if hien(q) then cham = true break end end
					if cham then break end
				end
				if not cham then local a, b = aabb(ds) table.insert(loi, {l = "lơ lửng", m = duong, pct = pct, o = so((a + b) / 2)}) end
				-- chìm: khối lớn nhất bị một khối hộp khác món nuốt quá nửa
				local to = ds[1]
				for _, p in ds do if p.Size.Magnitude > to.Size.Magnitude then to = p end end
				if to.Size.Magnitude < 12 then
					for _, q in workspace:GetPartBoundsInBox(to.CFrame, to.Size * .6, op) do
						if hien(q) and q:IsA("Part") and q.Shape == Enum.PartType.Block then
							local trong = 0
							for i = -1, 1, 2 do for j = -1, 1, 2 do for k = -1, 1, 2 do
								local r = q.CFrame:PointToObjectSpace((to.CFrame * CFrame.new(to.Size * V(i, j, k) * .4)).Position)
								if math.abs(r.X) < q.Size.X / 2 and math.abs(r.Y) < q.Size.Y / 2 and math.abs(r.Z) < q.Size.Z / 2 then trong += 1 end
							end end end
							if trong >= 5 then table.insert(loi, {l = "chìm trong " .. q.Name, m = duong, pct = pct}) break end
						end
					end
				end
				-- cỡ lạ so với khối gốc (món ghi attribute CoGoc = cỡ gốc)
				local goc = g:GetAttribute("CoGoc")
				if typeof(goc) == "Vector3" then
					local a, b = aabb(ds)
					for _, t in {"X", "Y", "Z"} do
						local k = (b - a)[t] / math.max(goc[t], .05)
						if k > 1.4 or k < .6 then table.insert(loi, {l = ("cỡ %s x%.2f"):format(t, k), m = duong, pct = pct}) end
					end
				end
			end
		end
		return loi
	end
	function T.kiemChan() -- chân/trụ đứng của MỘT món dừng hở sàn (món chạm sàn nhờ khối khác nên "lơ lửng" không bắt được)
		local tru = {}
		local i = 0
		for _, g in A.goc do
			for _, p in g:GetDescendants() do
				i += 1 if i % 800 == 0 then task.wait() end
				if p:IsA("BasePart") and hien(p) and p.Size.Magnitude < 12 and not (A.bo and A.bo(p)) then
					local a, b = aabb({p})
					local s = b - a
					if s.Y > .5 and s.Y > math.max(s.X, s.Z) * 1.5 and math.max(s.X, s.Z) < 1.2 then
						local day = V((a.X + b.X) / 2, a.Y, (a.Z + b.Z) / 2)
						local bo = dv() bo[#bo + 1] = p
						local ho, phang = 9, true -- 5 tia từ đáy: hộp bao của MeshPart không đáng tin nên không dùng hộp
						for k = 0, 4 do
							local dx, dz = k > 0 and (k % 2 * 2 - 1) * s.X * .4 or 0, k > 0 and (k < 3 and 1 or -1) * s.Z * .4 or 0
							local h = tia(day + V(dx, .04, dz), day + V(dx, -1.6, dz), bo)
							if h and day.Y - h.Position.Y < ho then ho = day.Y - h.Position.Y phang = h.Normal.Y > .9 end
						end
						if ho > .12 and ho < 1.5 and phang then table.insert(tru, {p = p, day = day, ho = ho}) end
					end
				end
			end
		end
		-- ≥ 3 trụ cùng độ cao đáy, trong 12 stud, cùng món lớn (tổ tiên chung không phải gốc) = chân món đồ
		local r, dung = {}, {}
		for x, u in tru do
			if not dung[x] then
				local nhom, to = {u}, u.p
				for y, w in tru do
					if y > x and not dung[y] and math.abs(w.day.Y - u.day.Y) < .06 and (w.day - u.day).Magnitude < 12 then
						local c = u.p.Parent
						while c and not table.find(A.goc, c) and not w.p:IsDescendantOf(c) do c = c.Parent end
						if c and c ~= workspace and not table.find(A.goc, c) and not (c:IsA("Folder") and c.Parent and table.find(A.goc, c.Parent)) then table.insert(nhom, w) dung[y] = true to = c end
					end
				end
				if #nhom >= 3 then
					local shot = {}
					for _, n in A.ds do
						local c, f = cf(n)
						local w = math.tan(math.rad(f / 2))
						for _, v in nhom do
							local q = c:PointToObjectSpace(v.day)
							if q.Z < 0 and q.Z > -80 and math.abs(q.X / q.Z) < w and math.abs(q.Y / q.Z) < w * TILE then shot[#shot + 1] = n break end
						end
					end
					table.insert(r, {l = ("%d chân hở sàn %.2f"):format(#nhom, u.ho), m = (to:GetFullName():gsub("^Workspace%.", "")), o = so(u.day), shot = shot})
				end
			end
		end
		return r
	end
	function T.khongThay() -- khối gốc đã ẩn mà không có gì thế chỗ
		local r = {}
		local tt = A.thuocTinhAn
		if not tt then return r end
		for _, g in A.goc do
			for i, p in g:GetDescendants() do
				if p:IsA("BasePart") and (p:GetAttribute(tt) or 1) < .6 and p.Transparency > .9 then
					local co = false
					for _, q in workspace:GetPartBoundsInBox(p.CFrame, p.Size * .9 + Vector3.one * .1) do
						if q ~= p and hien(q) and not (A.bo and A.bo(q)) then co = true break end
					end
					if not co then r[#r + 1] = p:GetFullName():gsub("^Workspace%.", "") end
				end
				if i % 400 == 0 then task.wait() end
			end
		end
		return r
	end
	function T.kiem(ds)
		local t0 = os.clock()
		local o = {}
		local mon, xam = T.nhinThay(ds)
		o.xam = xam o.soKhoiThay = tong(mon)
		o.mon = T.kiemMon(mon)
		o.khongThay = T.khongThay()
		o.chan = T.kiemChan()
		o.che = {}
		if A.kiem then
			for i, n in ds or A.ds do
				local l = A.kiem(n)
				if #l > 0 then
					local s = table.concat(l, "; ")
					if not A.kiemGoc or A.kiemGoc[n] ~= s then o.che[tostring(n)] = s end
				end
				if i % 8 == 0 then task.wait() end
			end
		end
		o.giay = math.round((os.clock() - t0) * 10) / 10
		return o
	end
	function T.gui(ten, o) HS:PostAsync(U .. "ghi/" .. ten, HS:JSONEncode(o)) end
	return T
end
