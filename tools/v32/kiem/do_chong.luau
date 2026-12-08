--[[ do_chong.luau (bản chung, từ 29.11…/sua_b3/do_chong.luau): đo mảng chồng / xuyên vật / vùng cấm trong Studio (Edit hoặc Play).
CHƯA THỬ STUDIO ở bản chung (bản gốc đã chạy ở tập Rửa xe 29.11).
Gọi (Studio, command bar hoặc execute_luau), đặt cấu hình trước:
  _G.DO_CHONG = {kieu = "chong" | "xuyen" | "vung", ...}  ; local json = _G.NAP("do_chong.luau")()   -- hoặc loadstring nội dung file
Kết quả là chuỗi JSON; lưu nguyên vào tập (tools/v32/kiem/do_chong.py đọc):
  B2 cuối:  <tập>/b2/do/do_chong.json (chong) · <tập>/b2/do/do_xuyen.json (xuyen) · <tập>/b2/do/do_vung.json (vung)
  B3:       <tập>/b3/do/do_chong_truoc.json (đồ mới, trước khi lắp) · <tập>/b3/do/do_chong.json (cả map sau khi lắp)
  B8:       <tập>/b8/do/do_chong.json (cả phim) · <tập>/b8/do/do_xuyen.json (xuyên vật theo thời gian, Play)
  cfg.gui = "http://127.0.0.1:8795/ghi/do_chong.json" thì POST thẳng vào máy chụp đang chạy (chup_nhanh.py ghi vào thư mục ra của nó).
Cấu hình chung: goc = {Instance...} (mặc định {workspace}); bo = {"Tên tổ tiên bỏ qua", ...} (diễn viên, marker máy, khối xám đã ẩn...).
 chong: min_s 0.25 (stud², phần chồng tối thiểu) · sat 0.05 (hai mặt cách nhau nhỏ hơn = cùng phẳng) · sat_xa 0.2 khi xa máy > xa (100) stud
        may = {Vector3...} (vị trí máy mọi shot; có thì chỉ tính cặp trong tầm `tam` stud, mặc định 300) · mesh = true (MeshPart tính theo hộp bao)
        Kèm: model/part trùng tên, trùng chỗ (pivot lệch < 0.05, cùng cỡ).  Luật: LUẬT GHI THÊM 29/11 ý 1, mã B3.902, B8.901.
 xuyen: dien = {Model diễn viên...}; t = {giây...}; dat_t = function(t) ... end (đặt cảnh đúng giây t, hàm của phim: ví dụ Dien.dat);
        sau = 0.25 (stud, sâu hơn là xuyên); bo_xuyen = {"tên vật được chạm/ngồi/cầm"}.  Mã B2.902, B5.905, B8.901.
 vung:  cam = {{x0,x1,z0,z1,"tên"}...} (mặc định: quanh (0,0,0) |x|,|z| <= 300 và x 300..1030, luật dự án không sửa bản dựng cũ).
]]
return function()
	local H = game:GetService("HttpService")
	local C = _G.DO_CHONG or {}
	local kieu = C.kieu or "chong"
	local goc = C.goc or {workspace}
	local boTen = {}
	for _, t in C.bo or {} do boTen[t] = true end
	local function bo(d)
		local p = d
		while p and p ~= game do
			if boTen[p.Name] then return true end
			p = p.Parent
		end
		return false
	end
	local function ten(d) return d:GetFullName() end
	local function v3(v) return {math.floor(v.X * 1000 + .5) / 1000, math.floor(v.Y * 1000 + .5) / 1000, math.floor(v.Z * 1000 + .5) / 1000} end
	local out = {kieu = kieu, luc = os.time(), cfg = {min_s = C.min_s or .25, sat = C.sat or .05, sat_xa = C.sat_xa or .2, xa = C.xa or 100, tam = C.tam or 300, sau = C.sau or .25}}

	local P = {}
	for _, g in goc do
		for _, d in g:GetDescendants() do
			if d:IsA("BasePart") and d.Transparency < .95 and not bo(d) and d ~= workspace.Terrain then
				local khoi = (d:IsA("Part") and d.Shape == Enum.PartType.Block) or (C.mesh ~= false and (d:IsA("MeshPart") or d:IsA("UnionOperation")))
				if khoi or kieu == "vung" then table.insert(P, d) end
			end
		end
	end
	out.so_part = #P

	if kieu == "chong" then
		local MIN_S, SAT, SATX, XA, TAM = out.cfg.min_s, out.cfg.sat, out.cfg.sat_xa, out.cfg.xa, out.cfg.tam
		local may = C.may or {}
		local function gan_may(c)
			if #may == 0 then return 0 end
			local m = math.huge
			for _, p in may do m = math.min(m, (p - c).Magnitude) end
			return m
		end
		local H2 = {}
		local function R(x, s) return math.floor(x / s + 0.5) end
		for _, p in P do
			local cf, sz = p.CFrame, p.Size
			for ax = 1, 3 do
				local u = ax == 1 and cf.RightVector or ax == 2 and cf.UpVector or -cf.LookVector
				local e = {ax == 1 and cf.UpVector or cf.RightVector, ax == 3 and cf.UpVector or -cf.LookVector}
				local se = {ax == 1 and sz.Y or sz.X, ax == 3 and sz.Y or sz.Z}
				local h = (ax == 1 and sz.X or ax == 2 and sz.Y or sz.Z) / 2
				for _, s in {1, -1} do
					if se[1] * se[2] >= MIN_S then
						local nn = u * s
						local c = cf.Position + nn * h
						local f = {p = p, n = nn, c = c, a = e[1], b = e[2], ha = se[1] / 2, hb = se[2] / 2, d = nn:Dot(c)}
						local kn = R(nn.X, .02) .. "," .. R(nn.Y, .02) .. "," .. R(nn.Z, .02)
						H2[kn] = H2[kn] or {}
						table.insert(H2[kn], f)
					end
				end
			end
		end
		local cap, n = {}, 0
		for _, L in H2 do
			table.sort(L, function(x, y) return x.d < y.d end)
			for i = 1, #L do
				local A = L[i]
				for j = i + 1, #L do
					local B = L[j]
					if B.d - A.d >= SATX then break end
					if A.p ~= B.p then
						n += 1
						if n % 60000 == 0 then task.wait() end
						local v = B.c - A.c
						local x, y = math.abs(v:Dot(A.a)), math.abs(v:Dot(A.b))
						local rx = math.abs(B.a:Dot(A.a)) * B.ha + math.abs(B.b:Dot(A.a)) * B.hb
						local ry = math.abs(B.a:Dot(A.b)) * B.ha + math.abs(B.b:Dot(A.b)) * B.hb
						local ox = math.min(2 * A.ha, 2 * rx, A.ha + rx - x)
						local oy = math.min(2 * A.hb, 2 * ry, A.hb + ry - y)
						local c = A.c + v / 2
						local dm = gan_may(c)
						local sat = dm > XA and SATX or SAT
						if ox > .02 and oy > .02 and ox * oy >= MIN_S and B.d - A.d < sat and dm <= TAM then
							table.insert(cap, {a = ten(A.p), b = ten(B.p), s = math.floor(ox * oy * 100 + .5) / 100, d = math.floor((B.d - A.d) * 1000 + .5) / 1000, c = v3(c), may = dm < math.huge and math.floor(dm) or nil})
						end
					end
				end
			end
		end
		out.cap = cap
		-- model / part trùng tên trùng chỗ
		local seen, trung = {}, {}
		for _, g in goc do
			for _, d in g:GetDescendants() do
				if (d:IsA("Model") or d:IsA("BasePart")) and not bo(d) and d ~= workspace.Terrain then
					local ok, pv = pcall(function() return d:GetPivot().Position end)
					if ok then
						local sz = d:IsA("BasePart") and d.Size or select(2, d:GetBoundingBox())
						local k = d.Name .. "|" .. math.floor(pv.X / .05 + .5) .. "," .. math.floor(pv.Y / .05 + .5) .. "," .. math.floor(pv.Z / .05 + .5) .. "|" .. math.floor(sz.Magnitude * 10 + .5)
						if seen[k] and seen[k].Parent == d.Parent then table.insert(trung, {a = ten(seen[k]), b = ten(d)}) else seen[k] = d end
					end
				end
			end
		end
		out.trung = trung
	elseif kieu == "xuyen" then
		local SAU = out.cfg.sau
		local boX = {}
		for _, t in C.bo_xuyen or {} do boX[t] = true end
		local dien, laDien = C.dien or {}, {}
		local op = OverlapParams.new()
		op.FilterType = Enum.RaycastFilterType.Exclude
		op.FilterDescendantsInstances = dien
		for _, m in dien do laDien[m] = true end
		local kq = {}
		local function sau(pA, pB)
			-- lưới 3x3x3 trong bộ phận diễn viên; điểm nằm trong hộp vật B: độ sâu = khoảng cách tới mặt gần nhất của B
			local best = 0
			local hb = pB.Size / 2
			for i = -1, 1 do for j = -1, 1 do for k = -1, 1 do
				local w = pA.CFrame:PointToWorldSpace(Vector3.new(i, j, k) * pA.Size / 2 * .9)
				local l = pB.CFrame:PointToObjectSpace(w)
				local dx, dy, dz = hb.X - math.abs(l.X), hb.Y - math.abs(l.Y), hb.Z - math.abs(l.Z)
				if dx > 0 and dy > 0 and dz > 0 then best = math.max(best, math.min(dx, dy, dz)) end
			end end end
			return best
		end
		for _, t in C.t or {0} do
			if C.dat_t then C.dat_t(t) end
			task.wait()
			for _, m in dien do
				for _, a in m:GetDescendants() do
					if a:IsA("BasePart") and a.Transparency < .95 then
						for _, b in workspace:GetPartsInPart(a, op) do
							if b.Transparency < .95 and not bo(b) and not boX[b.Name] and not (b.Parent and boX[b.Parent.Name]) then
								local s = sau(a, b)
								if s > SAU then
									local k = m.Name .. "/" .. a.Name .. " x " .. ten(b)
									local r = kq[k] or {n = 0, t0 = t, t1 = t, sau = 0}
									r.n += 1; r.t1 = t; r.sau = math.max(r.sau, math.floor(s * 100 + .5) / 100)
									kq[k] = r
								end
							end
						end
					end
				end
			end
		end
		out.xuyen = kq
		out.so_moc = #(C.t or {0})
	elseif kieu == "vung" then
		local cam = C.cam or {{-300, 300, -300, 300, "quanh_0_0_0"}, {300, 1030, -math.huge, math.huge, "x_300_1030"}}
		local bb = {math.huge, -math.huge, math.huge, -math.huge}
		local trong = {}
		for _, p in P do
			local x, z = p.Position.X, p.Position.Z
			bb[1] = math.min(bb[1], x); bb[2] = math.max(bb[2], x); bb[3] = math.min(bb[3], z); bb[4] = math.max(bb[4], z)
			for _, c in cam do
				if x >= c[1] and x <= c[2] and z >= c[3] and z <= c[4] then
					trong[c[5]] = trong[c[5]] or {}
					if #trong[c[5]] < 50 then table.insert(trong[c[5]], ten(p)) end
				end
			end
		end
		out.vung = {minx = bb[1], maxx = bb[2], minz = bb[3], maxz = bb[4], tong = #P, trong = trong}
	end
	local s = H:JSONEncode(out)
	if C.gui then pcall(function() H:PostAsync(C.gui, s) end) end
	return s
end
