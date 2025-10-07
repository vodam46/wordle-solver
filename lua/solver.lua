local tablex = require'lua-utils.table-extra'
local wordle = require'wordle'


local M = {}
local guessers = require'guessers'

M.play_game = function(guesser, solution)
	local history = {}
	local steps = 0
	while true do
		steps = steps+1
		local g = guesser(history)
		if g == solution then
			return steps
		end
		history[g] = wordle.compare(g, solution)
	end
end


M.map_threads = function(gen, arr)
	local max_threads = 12
	local threads = {}
	local thread_index = {}
	local res = {}

	local i = 1
	local start = os.clock()
	while i < #arr do
		for t=1, max_threads do
			if threads[t] == nil then
				threads[t] = gen(arr[i])
				thread_index[t] = i
				i = i+1
			elseif threads[t].status == 'done' then
				res[thread_index[t]] = threads[t][1]
				threads[t] = gen(arr[i])
				thread_index[t] = i
				i = i+1
			end
			if i >= #arr then break end
		end
		io.stdout:write('\r'..arr[i]..': '..i..'/'..#wordle.wordlist..' '..(os.clock()-start)/i)
		for t=1, max_threads do
			local status = (threads[t] or {status='empty'}).status
			if status ~= 'empty'
				and status ~= 'done'
				and status ~= 'running'
				and status ~= 'pending' then
				io.stdout:write('  '..t..': '..status)
			end
		end
		io.stdout:write('                      ')
		io.stdout:flush()
	end

	return res
end

M.run_all = function(guesser)

	local lanes = require'lanes'.configure()
	local gen = lanes.gen('*', function(word)return M.play_game(guesser, word)end)
	return M.map_threads(gen, wordle.wordlist)

	-- local ret = {}
	-- for i, word in pairs(wordle.wordlist) do
	-- 	ret[word] = M.play_game(guesser, word)
	-- 	io.stdout:write('\r'..word..': '..i..'/'..#wordle.wordlist)
	-- 	io.stdout:flush()
	-- end
	-- return ret

end

M.run_tests = function()
	local results = {}
	for name, guesser in pairs(guessers) do
		print(name)
		local start = os.clock()
		local res = M.run_all(guesser)
		local finish = os.clock()
		local avg_guess = tablex.sum(res)/#wordle.wordlist
		local avg_time = (finish-start)/#wordle.wordlist
		print('\r'..avg_guess..': '..avg_time)
		results[name] = {avg_guess, avg_time}
	end
	print(require'inspect'(results))
end


M.test = function(w) M.play_game(guessers.guess_iterative_very_stupid, w or 'error') end


M.interactive = function(guesser)
	local history = {}
	while true do
		local g = guesser(history)
		print()
		print(g)
		local input = io.stdin:read('*l')
		if input == 'q' then break end
		local comp = {}
		for i=1, 5 do
			comp[i] = tonumber(input:sub(i,i))
		end
		history[g] = comp
	end
end

if arg[0] then
	M.run_tests()
end

return M
