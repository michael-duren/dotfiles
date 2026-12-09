vim.api.nvim_create_autocmd("FileType", {
	pattern = { "rust" },
	callback = function(ev)
		local root = vim.fs.root(ev.buf, { "Cargo.toml", "rust-project.json" })
		local init_options = nil
		-- Standalone .rs files (no Cargo project): let rust-analyzer handle
		-- them as detached files instead of failing workspace discovery.
		if not root then
			local file = vim.api.nvim_buf_get_name(ev.buf)
			root = vim.fs.dirname(file)
			init_options = { detachedFiles = { file } }
		end

		vim.lsp.start({
			name = "rust_analyzer",
			cmd = { "rust-analyzer" },
			root_dir = root,
			init_options = init_options,
			settings = {
				["rust-analyzer"] = {
					cargo = { allFeatures = true, buildScripts = { enable = true } },
					check = { command = "clippy" },
					procMacro = { enable = true },
					inlayHints = {
						lifetimeElisionHints = { enable = "skip_trivial" },
					},
				},
			},
		}, {
			reuse_client = function(client, config)
				return client.name == config.name
					and client.config.root_dir == config.root_dir
					and vim.deep_equal(client.config.init_options, config.init_options)
			end,
		})
	end,
})
