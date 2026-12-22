return {
	{
		"georgeguimaraes/review.nvim",
		version = "*",
		event = "VeryLazy",
		dependencies = {
			"esmuellert/codediff.nvim",
			"MunifTanjim/nui.nvim",
		},
		keys = {
			{ "<leader>rr", "<cmd>Review<cr>", desc = "Review working tree" },
			{ "<leader>rc", "<cmd>Review commits<cr>", desc = "Review commits" },
			{ "<leader>rb", "<cmd>Review branch<cr>", desc = "Review branch" },
			{ "<leader>rn", ":Review note<cr>", mode = { "n", "v" }, desc = "Note here" },
			{ "<leader>re", "<cmd>Review edit<cr>", desc = "Edit comment" },
			{ "<leader>rd", "<cmd>Review delete<cr>", desc = "Delete comment" },
			{ "<leader>rl", "<cmd>Review list<cr>", desc = "List comments" },
			{ "<leader>rx", "<cmd>Review export<cr>", desc = "Export comments" },
			{ "<leader>rp", "<cmd>Review preview<cr>", desc = "Preview export" },
			{ "<leader>rq", "<cmd>Review close<cr>", desc = "Close review" },
		},
		opts = {},
	},
}
