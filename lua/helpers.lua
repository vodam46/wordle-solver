local wordle = require'wordle'

local M = {}

M.first_unknown = function(t)
	for i=1, #t+1 do if t[i] == nil then return i-1 end end
end

M.table_length = function(t)
	local length = 1
	for _, _ in pairs(t) do length = length + 1 end
	return length
end

M.get_filters = function(history)
	local known = {}
	local excluded = {}
	local included = {}
	local excluded_pos = {}
	for i=1, 5 do excluded_pos[i] = {} end

	for word, result in pairs(history) do
		for i=1, 5 do
			local l = word:sub(i, i)
			if result[i] == wordle.states.correct then
				known[i] = l
				included[l] = true
			elseif result[i] == wordle.states.wrong_place then
				excluded_pos[i][l] = true
				included[l] = true
			end
		end
		for i=1, 5 do
			local l = word:sub(i, i)
			if result[i] == wordle.states.nonexistent then
				if included[l] then
					excluded_pos[i][l] = true
				else
					excluded[l] = true
				end
			end
		end
	end

	return known, excluded, included, excluded_pos
end

M.filter_func = function(word, known, included, excluded, excluded_pos)
	local letters = {}
	for i=1, 5 do
		local c = word:sub(i,i)
		local k = known[i]
		if excluded[c] or (k and c ~= k) or excluded_pos[i][c] then
			return false
		end
		letters[c] = true
	end

	for l, _ in pairs(included) do
		if not letters[l] then return false end
	end
	return true
end

M.filter_words = function(words, known, included, excluded, excluded_pos)
	local ret = {}
	for i=1, #words do
		local word = words[i]
		if M.filter_func(word, known, included, excluded, excluded_pos) then
			ret[#ret+1] = word
		end
	end
	return ret
end

M.filter_wordlist = function(known, included, excluded, excluded_pos)
	return M.filter_words(wordle.wordlist, known, included, excluded, excluded_pos)
end

M.get_frequency = function(words)
	local frequencies = {}
	for i=1, 5 do
		frequencies[i] = {}
		for c=97,122 do frequencies[i][string.char(c)] = 0 end
	end
	for wi=1, #words do
		local word = words[wi]
		for i=1, 5 do
			frequencies[i][word:sub(i,i)] = frequencies[i][word:sub(i,i)] + 1
		end
	end
	return frequencies
end

M.get_minpl = function(frequencies, words)
	local minpos, minlet, minval = 0, "", 10
	for i=1, 5 do
		for l, f in pairs(frequencies[i]) do
			if math.abs(f/#words-0.5) < minval then
				minpos = i
				minlet = l
				minval = math.abs(f/#words-0.5)
			end
		end
	end
	return minpos, minlet
end

return M
