return {
	"mistweaverco/kulala.nvim",
	ft = "http",
	keys = {
		{ "<leader>Rr", "<cmd>lua require('kulala').run()<cr>", desc = "Run request" },
		{ "<leader>Rt", "<cmd>lua require('kulala').toggle_view()<cr>", desc = "Toggle result view" },
		{ "<leader>Rp", "<cmd>lua require('kulala').jump_prev()<cr>", desc = "Jump to previous request" },
		{ "<leader>Rn", "<cmd>lua require('kulala').jump_next()<cr>", desc = "Jump to next request" },
		{ "<leader>Ri", "<cmd>lua require('kulala').inspect()<cr>", desc = "Inspect current request" },
		{ "<leader>Rc", "<cmd>lua require('kulala').copy()<cr>", desc = "Copy as cURL" },
		{ "<leader>Re", "<cmd>lua require('kulala').set_selected_env()<cr>", desc = "Select env" },
	},
	opts = {
		default_view = "body",
		default_env = "dev",
		debug = false,
		-- Disable the broken LSP feature
		enable_lsp = false,
	},
}
