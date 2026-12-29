local M = {}

local diagnostic_goto = function(next, severity)
	return function()
		vim.diagnostic.jump({
			count = (next and 1 or -1) * vim.v.count1,
			severity = severity and vim.diagnostic.severity[severity] or nil,
			float = true,
		})
	end
end

M.goto_next = diagnostic_goto(true)
M.goto_prev = diagnostic_goto(false)
M.line_diagnostics = function()
	vim.diagnostic.open_float()
end

return M
