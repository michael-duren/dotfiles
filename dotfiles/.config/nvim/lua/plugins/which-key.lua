return {
	"folke/which-key.nvim",
	event = "VeryLazy",
	opts = {
		preset = "helix",
		defaults = {},
		defer = function()
			return false
		end,
		spec = {
			{
				mode = { "n", "v" },
				{ "<leader>a", group = "ai (sidekick)" },
				{ "<leader>c", group = "code" },
				{ "<leader>C", group = "supercollider" },
				{ "<leader>d", group = "debug" },
				{ "<leader>f", group = "file/find" },
				{ "<leader>g", group = "git" },
				{ "<leader>gh", group = "hunks" },
				{ "<leader>gr", group = "pr review" },
				{ "<leader>gw", group = "worktrees" },
				{ "<leader>h", group = "haunt bookmarks" },
				{ "<leader>k", group = "diagnostics" },
				{ "<leader>l", group = "lsp" },
				{ "<leader>m", group = "markdown" },
				{ "<leader>n", group = "noice" },
				{ "<leader>N", group = "notebook" },
				{ "<leader>o", group = "open" },
				{ "<leader>p", group = "project notes" },
				{ "<leader>q", group = "quit" },
				{ "<leader>r", group = "review" },
				{ "<leader>R", group = "http requests" },
				{ "<leader>s", group = "search" },
				{ "<leader>t", group = "test" },
				{ "<leader>T", group = "theme" },
				{ "<leader>u", group = "ui" },
				{ "<leader>y", group = "yaml" },
				{ "<leader>Z", group = "zig" },
				{ "[", group = "prev" },
				{ "]", group = "next" },
				{ "g", group = "goto" },
				{ "z", group = "fold" },
				{
					"<leader>b",
					group = "buffer",
					expand = function()
						return require("which-key.extras").expand.buf()
					end,
				},
				{
					"<leader>w",
					group = "windows",
					proxy = "<c-w>",
					expand = function()
						return require("which-key.extras").expand.win()
					end,
				},
				-- better descriptions
				{ "gx", desc = "Open with system app" },
			},
		},
	},
	keys = {
		{
			"<leader>?",
			function()
				require("which-key").show({ global = false })
			end,
			desc = "Buffer Local Keymaps (which-key)",
		},
	},
}
