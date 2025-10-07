local M = {}

-- TODO: recursive tables?
-- a = {}
-- a[1] = a
M.copy = function(t)
	if type(t) ~= 'table' then
		return t
	end
	local new = {}
	for k, v in pairs(t) do
		new[k] = M.copy(v)
	end
	return new
end

-- TODO: changing the index?
M.map = function(t, f)
	local new = {}
	for k, v in pairs(t) do
		new[k] = f(v, k)
	end
	return new
end
M.filter = function(t, f)
	local new = {}
	for k, v in pairs(t) do
		if f(v) then
			new[k] = v
		end
	end
	return new
end

M.exists = function(t, e)
	for _, v in pairs(t) do
		if v == e then return true end
	end
	return false
end

M.index = function(t, e)
	for i, v in pairs(t) do
		if v == e then return i end
	end
	return nil
end

M.sum = function(t)
	local s = 0
	for _, v in pairs(t) do
		s = s + v
	end
	return s
end

-- TODO: optimize those
M.iremove = function(t, f)
	for i=#t, 1, -1 do
		if f(t[i]) then
			table.remove(t, i)
		end
	end
	return t
end
M.remove = function(t, f)
	local to_remove = {}
	for k, v in pairs(t) do
		if f(v, k) then
			to_remove[k] = v
		end
	end
	for k, _ in pairs(to_remove) do
		if type(k) == 'number' then
			table.remove(t, k)
		else
			t[k] = nil
		end
	end
end

return M
