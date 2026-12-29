local utils = require("helpers.utils")

if not utils.is_windows() then
	return {}
end

return {
	{ "folke/noice.nvim", enabled = false },
	{ "MagicDuck/grug-far.nvim", enabled = true },
}
