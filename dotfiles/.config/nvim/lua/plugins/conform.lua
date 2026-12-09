return {
	"stevearc/conform.nvim",
	event = { "BufReadPre", "BufWritePre" },
	cmd = { "ConformInfo" },
	opts = {
		formatters_by_ft = {
			-- JavaScript/TypeScript
			typescript = { "prettierd", "prettier" },
			typescriptreact = { "prettierd", "prettier" },
			javascript = { "prettierd", "prettier" },
			javascriptreact = { "prettierd", "prettier" },

			-- Web files
			json = { "prettier" },
			jsonc = { "prettier" },
			css = { "prettier" },
			scss = { "prettier" },
			html = { "prettier" },
			markdown = { "prettier" },
			mdx = { "prettier" },
			yaml = { "prettier" },
			vue = { "prettier" },
			svelte = { "prettier" },
			astro = { "prettier" },

			-- Shell
			sh = { "shfmt" },
			bash = { "shfmt" },
			zsh = { "shfmt" },

			c = { "clang-format" },
			cpp = { "clang-format" },
			go = { "goimports", "gofmt" },
			templ = { "templ" },
			lua = { "stylua" },
			rust = { "rustfmt" },
			cmake = { "cmake_format" },

			-- Terraform / OpenTofu (tofu fmt, since terraform isn't installed)
			terraform = { "tofu_fmt" },
			["terraform-vars"] = { "tofu_fmt" },

			-- Python (ruff replaces black + isort)
			python = { "ruff_fix", "ruff_format", "ruff_organize_imports" },

			-- LaTeX
			tex = { "latexindent" },
			plaintex = { "latexindent" },
		},

		format_on_save = {
			timeout_ms = 1500,
			lsp_fallback = true,
		},
		formatters = {
			["clang-format"] = {
				prepend_args = { "--style", "{IndentWidth: 4, TabWidth: 4, UseTab: Always}" },
			},
		},
	},
	keys = {
		{
			"<leader>cf",
			function()
				require("conform").format({ async = true, lsp_fallback = true })
			end,
			mode = "",
			desc = "Format buffer",
		},
	},
}
