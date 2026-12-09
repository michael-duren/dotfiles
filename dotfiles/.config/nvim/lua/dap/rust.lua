-- Relies on the codelldb adapter registered in dap/c.lua.

local function cargo_root()
	return vim.fs.root(0, { "Cargo.toml" }) or vim.fn.getcwd()
end

-- Builds with `cargo build --message-format=json` and returns the executable
-- paths it produced (bins, or test binaries when `tests` is true).
local function cargo_executables(tests)
	local cmd = tests and { "cargo", "test", "--no-run", "--message-format=json" }
		or { "cargo", "build", "--message-format=json" }
	vim.notify("Running: " .. table.concat(cmd, " "), vim.log.levels.INFO)
	local result = vim.system(cmd, { cwd = cargo_root(), text = true }):wait()
	if result.code ~= 0 then
		vim.notify("cargo failed:\n" .. (result.stderr or ""), vim.log.levels.ERROR)
		return {}
	end

	local exes = {}
	for line in (result.stdout or ""):gmatch("[^\n]+") do
		local ok, msg = pcall(vim.json.decode, line)
		if ok and type(msg) == "table" and msg.reason == "compiler-artifact" and msg.executable ~= vim.NIL and msg.executable then
			local is_test = msg.profile and msg.profile.test
			if (tests and is_test) or (not tests and not is_test) then
				table.insert(exes, msg.executable)
			end
		end
	end
	return exes
end

local function pick_executable(tests)
	return coroutine.create(function(co)
		local exes = cargo_executables(tests)
		if #exes == 0 then
			coroutine.resume(co, vim.fn.input("Path to executable: ", cargo_root() .. "/target/debug/", "file"))
		elseif #exes == 1 then
			coroutine.resume(co, exes[1])
		else
			vim.ui.select(exes, { prompt = "Select executable" }, function(choice)
				coroutine.resume(co, choice or require("dap").ABORT)
			end)
		end
	end)
end

---@param dap table The nvim-dap module
return function(dap)
	local function program(tests)
		return function()
			return pick_executable(tests)
		end
	end

	dap.configurations.rust = {
		{
			type = "codelldb",
			name = "Debug (cargo build)",
			request = "launch",
			program = program(false),
			cwd = "${workspaceFolder}",
			stopOnEntry = false,
			sourceLanguages = { "rust" },
		},
		{
			type = "codelldb",
			name = "Debug (cargo build, arguments)",
			request = "launch",
			program = program(false),
			args = function()
				return vim.split(vim.fn.input("Arguments: "), " +", { trimempty = true })
			end,
			cwd = "${workspaceFolder}",
			stopOnEntry = false,
			sourceLanguages = { "rust" },
		},
		{
			type = "codelldb",
			name = "Debug tests (cargo test --no-run)",
			request = "launch",
			program = program(true),
			args = function()
				local filter = vim.fn.input("Test filter (optional): ")
				return filter ~= "" and { filter } or {}
			end,
			cwd = "${workspaceFolder}",
			stopOnEntry = false,
			sourceLanguages = { "rust" },
		},
		{
			type = "codelldb",
			name = "Attach to Process",
			request = "attach",
			pid = function()
				return require("dap.utils").pick_process()
			end,
			sourceLanguages = { "rust" },
		},
	}
end
