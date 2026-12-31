local auto_reload = vim.api.nvim_create_augroup("AutoReload", { clear = true })

vim.api.nvim_create_autocmd({ "FocusGained", "BufEnter", "CursorHold", "TermLeave" }, {
	group = auto_reload,
	callback = function()
		if vim.fn.getcmdwintype() == "" then
			vim.cmd("checktime")
		end
	end,
})

vim.api.nvim_create_autocmd("FileChangedShellPost", {
	group = auto_reload,
	callback = function(event)
		if not vim.bo[event.buf].modified and vim.fn.filereadable(event.file) == 1 then
			vim.notify("Reloaded: " .. vim.fn.fnamemodify(event.file, ":~:."), vim.log.levels.INFO)
		end
	end,
})

-- set tab size to 2 for json, css, html files
vim.api.nvim_create_autocmd("FileType", {
	pattern = {
		"json",
		"css",
		"html",
		"typescriptreact",
		"javascriptreact",
		"scss",
		"sass",
		"lua",
		"yaml",
		"markdown",
		"dockerfile",
		"vcl",
		"terraform",
		"terraform-vars",
		"hcl",
	},
	callback = function()
		vim.opt_local.tabstop = 2
		vim.opt_local.softtabstop = 2
		vim.opt_local.shiftwidth = 2
	end,
})

-- highlight yanked text
vim.api.nvim_create_autocmd("TextYankPost", {
	callback = function()
		vim.hl.on_yank({ higroup = "IncSearch", timeout = 200 })
	end,
})

vim.api.nvim_create_augroup("RazorVirtualFiles", { clear = true })
vim.api.nvim_create_autocmd({ "BufEnter", "BufLeave", "BufReadPost" }, {
	group = "RazorVirtualFiles",
	pattern = "*__virtual*",
	callback = function(args)
		vim.bo[args.buf].modified = false
		vim.bo[args.buf].bufhidden = "wipe"
		vim.bo[args.buf].buflisted = false
		vim.bo[args.buf].buftype = "nofile"
		vim.bo[args.buf].swapfile = false
	end,
})

-- C files main method
vim.api.nvim_create_autocmd("FileType", {
	pattern = "c",
	callback = function()
		vim.keymap.set("n", "<leader>cc", ":!gcc % -o /tmp/a.out && /tmp/a.out<CR>", { buffer = 0, desc = "Compile and run C file" })
	end,
})

-- Makefiles require hard tabs
vim.api.nvim_create_autocmd("FileType", {
	pattern = "make",
	callback = function()
		vim.bo.expandtab = false
		vim.bo.tabstop = 4
		vim.bo.softtabstop = 4
		vim.bo.shiftwidth = 4
	end,
})

-- Go uses hard tabs (gofmt)
vim.api.nvim_create_autocmd("FileType", {
	pattern = "go",
	callback = function()
		vim.bo.expandtab = false
		vim.bo.tabstop = 4
		vim.bo.softtabstop = 4
		vim.bo.shiftwidth = 4
	end,
})

-- Bash/Shell run from buffer
vim.api.nvim_create_autocmd("FileType", {
	pattern = "sh",
	callback = function()
		vim.keymap.set("n", "<leader>cc", ":!bash %<CR>", { buffer = 0, desc = "Run bash script" })
	end,
})

-- Resolve symlinks in buffer paths for Go files.
-- This ensures tools like neotest-golang and delve see the real filesystem
-- path, preventing "directory outside main module" errors when the project
-- is accessed through a symlink (e.g. ~/.config/nvim -> dotfiles/...).
vim.api.nvim_create_autocmd("BufReadPost", {
	pattern = "*.go",
	callback = function(args)
		local bufname = vim.api.nvim_buf_get_name(args.buf)
		if bufname == "" then
			return
		end
		local resolved = vim.fn.resolve(bufname)
		if resolved ~= bufname then
			vim.cmd("silent! file " .. vim.fn.fnameescape(resolved))
		end
	end,
})
