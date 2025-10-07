local M = {}

M.states = {
	nonexistent=0,
	wrong_place=1,
	correct=2,
}

M.wordlist = {}

M.wordlist = {}
local known_words = {}
local wordfiles = {
	-- 'english.txt',
	'valid-wordle-words.txt'
}
for _, wordfile in ipairs(wordfiles) do
	local file = io.open('../'..wordfile, "r")
	if file == nil then os.exit(1) end
	for line in file:lines() do
		if not known_words[line] then
			known_words[line] = true
			table.insert(M.wordlist, line)
		end
	end
	file:close()
end

M.compare = function(guess, solution)
	local ret = {}
	for i=1, 5 do ret[i] = M.states.nonexistent end

	local g = {}
	local s = {}
	for i=1, 5 do
		g[i] = guess:sub(i,i)
		s[i] = solution:sub(i,i)
	end

	local indexes = {}

	for i=1, 5 do
		local l = g[i]
		if s[i] == l then
			g[i] = nil
			s[i] = nil
			ret[i] = M.states.correct
		else
			indexes[s[i]] = i
		end
	end

	for i=1, 5 do
		local l = g[i]
		if l then
			local j = indexes[l]
			if j then
				g[i] = nil
				s[j] = nil
				ret[i] = M.states.wrong_place
			end
		end
	end

	return ret
end


return M
