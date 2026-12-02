return {
	"nvim-treesitter/nvim-treesitter",
	branch = "master",
	lazy = false,
	build = ":TSUpdate",
	config = function()
		require("nvim-treesitter.configs").setup({
			ensure_installed = {
				"bash",
				"gitignore",
				"c",
				"cpp",
				"glsl",
				"cmake",
				"lua",
				"markdown",
				"markdown_inline",
				"vim",
				"python",
			},
			-- latex : le parser doit être généré depuis grammar.js, et cette version de
			-- nvim-treesitter appelle « tree-sitter generate --no-bindings », option
			-- retirée des CLI tree-sitter récents (≥ 0.25) → erreur à chaque lancement.
			-- Le LaTeX garde la coloration syntaxique classique de vim.
			ignore_install = { "latex" },
			auto_install = true,
			highlight = { enable = true },
		})
	end,
}
