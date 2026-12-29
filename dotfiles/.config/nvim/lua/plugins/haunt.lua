return {
	"TheNoeTrevino/haunt.nvim",
	-- replaces harpoon; keymaps follow the upstream <leader>h prefix
	opts = {
		picker = "snacks",
	},
	keys = {
		{
			"<leader>ha",
			function()
				require("haunt.api").annotate()
			end,
			mode = { "n", "x" },
			desc = "Annotate",
		},
		{
			"<leader>ht",
			function()
				require("haunt.api").toggle_annotation()
			end,
			desc = "Toggle annotation",
		},
		{
			"<leader>hT",
			function()
				require("haunt.api").toggle_all_lines()
			end,
			desc = "Toggle all annotations",
		},
		{
			"<leader>hd",
			function()
				require("haunt.api").delete()
			end,
			desc = "Delete bookmark",
		},
		{
			"<leader>hC",
			function()
				require("haunt.api").clear_all()
			end,
			desc = "Delete all bookmarks",
		},
		{
			"<leader>hp",
			function()
				require("haunt.api").prev()
			end,
			desc = "Previous bookmark",
		},
		{
			"<leader>hn",
			function()
				require("haunt.api").next()
			end,
			desc = "Next bookmark",
		},
		{
			"<leader>hl",
			function()
				require("haunt.picker").show()
			end,
			desc = "Show picker",
		},
		{
			"<leader>hq",
			function()
				require("haunt.api").to_quickfix()
			end,
			desc = "Hauntings to quickfix (all)",
		},
		{
			"<leader>hQ",
			function()
				require("haunt.api").to_quickfix({ current_buffer = true })
			end,
			desc = "Hauntings to quickfix (buffer)",
		},
		{
			"<leader>hy",
			function()
				require("haunt.api").yank_locations({ current_buffer = true })
			end,
			desc = "Yank hauntings (buffer)",
		},
		{
			"<leader>hY",
			function()
				require("haunt.api").yank_locations()
			end,
			desc = "Yank hauntings (all)",
		},
	},
}
