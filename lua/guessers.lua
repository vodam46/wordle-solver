local helpers = require'helpers'
local wordle = require'wordle'

local M = {}

M.guess_iterative_very_stupid = function(history)
	local known, excluded, included, excluded_pos = helpers.get_filters(history)
	if helpers.first_unknown(known) == 5 then return table.concat(known) end
	local words = helpers.filter_wordlist(known, included, excluded, excluded_pos)
	return words[1] or ""
end

M.guess_iterative_single = function(history)
	local known, excluded, included, excluded_pos = helpers.get_filters(history)

	if helpers.first_unknown(known) == 5 then return table.concat(known) end

	local words = helpers.filter_wordlist(known, included, excluded, excluded_pos)

	if #words <= 1 then return words[1] or "" end

	local minpos, minlet = helpers.get_minpl(helpers.get_frequency(words), words)

	known[minpos] = minlet

	local newwords = helpers.filter_words(words, known, included, excluded, excluded_pos)

	return #newwords == 0 and words[1] or newwords[1]
end

M.guess_iterative_while = function(history)
	local known, excluded, included, excluded_pos = helpers.get_filters(history)
	if helpers.first_unknown(known) == 5 then return table.concat(known) end

	local words = helpers.filter_wordlist(known, included, excluded, excluded_pos)

	if #words == 0 then return "" end
	while #words > 1 do
		local minpos, minlet = helpers.get_minpl(helpers.get_frequency(words), words)
		known[minpos] = minlet
		local newwords = helpers.filter_words(words, known, included, excluded, excluded_pos)
		if #newwords == 0 then return words[1] end
		words = newwords
	end

	return words[1]
end

local basic_guessers = {
	guess_iterative_very_stupid = M.guess_iterative_very_stupid,
	guess_iterative_single = M.guess_iterative_single,
	guess_iterative_while = M.guess_iterative_while
}

local checkers = {
	check_simple = function(history, words)
		-- TODO: check if we know all the letters?
		local known, excluded, included, excluded_pos = helpers.get_filters(history)
		if helpers.first_unknown(known) == 5 then return table.concat(known) end
		local opts = helpers.filter_wordlist(known, included, excluded, excluded_pos)
		if #opts <= 2 then return opts[1] end

		for i=1, 5 do
			if not history[words[i]] then
				return words[i]
			end
		end
	end,

	check_letters = function(history, words)
		local letters = {}
		local count = 0
		for word, res in pairs(history) do
			for i=1, 5 do
				local c = word:sub(i,i)
				if not letters[c] and res[i] ~= wordle.states.nonexistent then
					letters[c] = true
					count = count + 1
					if count == 5 then
						return nil
					end
				end
			end
		end

		for i=1, 5 do
			if not history[words[i]] then
				return words[i]
			end
		end
	end,
	only_words = function(history, words)
		for i=1, 5 do
			if not history[words[i]] then
				return words[i]
			end
		end
	end,
}

local word_26s = {}
local file = io.open("../all")
if file == nil then os.exit(1) end
for line in file:lines() do
	local words = {}
	for word in string.gmatch(line, "([^,]+)") do
		table.insert(words, word)
	end
	table.insert(word_26s, words)
end
file:close()

for cname, checker in pairs(checkers) do
	for _, words in pairs(word_26s) do
		for gname, backup in pairs(basic_guessers) do
			M['26 letter '
			..gname..' '
			..cname..' '
			..table.concat(words, ",")
			] = function(history)
				return checker(history, words) or backup(history)
			end
		end
	end
end

print('solvers: '..helpers.table_length(M))

return M
