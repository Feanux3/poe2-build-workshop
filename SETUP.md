# Set up my PoE2 build workshop in Claude Code

Give this file to Claude Code and say, **“Follow SETUP.md on this computer, run the checks, then start my first character session.”** If you already have your profile URL, budget and league, put them in the same message.

## Instructions for Claude Code

1. Locate the workspace. If this file is beside `CLAUDE.md`, `pyproject.toml` and the `workshop` folder, use that directory. If you received just this file, clone `https://github.com/Feanux3/poe2-build-workshop.git` into a new local folder and read its `CLAUDE.md`. If GitHub requires access, use the provided workshop ZIP when available. Extract all files together. Run setup and future Claude sessions from the workshop root. Reuse a matching checkout on subsequent runs.
2. Check for Git and uv. If uv is missing, install it using the appropriate platform instructions from [Astral](https://docs.astral.sh/uv/getting-started/installation/). Run `uv sync --locked` at the workshop root. uv can install a compatible Python. Then run `uv run --locked playwright install chromium`. On a Linux machine missing browser libraries, use Playwright's `install --with-deps chromium` with the machine owner's normal package permissions. To use an already installed Chrome or Edge instead, pass `--browser chrome` or `--browser msedge` to the calculator.
3. In this workspace, discover the available MCP servers and call `poe2_status` if exposed. Reuse a working poe2brain connection. The upstream core profile exposes more tools through `poe2_module`. List its modules, describe the relevant module, then call the named tool. A full profile exposes the tool names directly. Use the installation instructions below if the server is missing. If the server responds and the PoB engine needs bootstrapping, run just that step using the same poe2brain installation.
4. Run the checks below. Record which integrations work and the engine/data versions reported. If an upstream service is temporarily unavailable, complete the independent checks. If I supplied a character and budget, continue directly with the import and first upgrade plan. Otherwise ask for my profile link or full PoB2 export, league, budget, main skill and what I want to preserve.

## If poe2brain needs installing

The upstream project provides its own data and PoB engine. Keep it in an ignored local folder so it can be upgraded separately. The following commands run from the workshop root. Create the `.local` directory first. Reuse the checkout if it already exists.

```text
git clone https://github.com/lifan-builds/poe2brain.git .local/poe2brain
uv sync --directory .local/poe2brain --locked
uv run --directory .local/poe2brain --locked poe2 init international
uv run --directory .local/poe2brain --locked poe2 bootstrap pob2
uv run --directory .local/poe2brain --locked poe2 doctor --network --json
```

Use the player's existing realm preference. The example selects the international realm for the official international trade site. Use `cn` for the China realm when requested. The bootstrap downloads the local PoB runtime and may compile LuaJIT on Linux and macOS. Use the upstream bootstrap diagnostic if the host lacks a build dependency.

Register a missing server from the workshop root with local scope. Substitute the real **absolute** path to the cloned poe2brain folder, keeping it quoted. If `uv` is absent from Claude Code's launch environment, use its absolute executable path. Use a single line.

```text
claude mcp add --transport stdio --scope local poe2brain -- uv --directory "<absolute path to poe2brain>" run --locked poe2brain-mcp --profile full
```

Check `claude mcp get poe2brain` and open `/mcp` in Claude Code. Reconnect or reopen Claude Code in the same workshop folder if the server was added during the session. Use the poe2brain CLI for the remaining setup checks while the new connection becomes available. Avoid registering a second copy of an existing working server.

## Check the workflow

- **Game data and build imports.** Call `poe2_status`, inspect the gem Eviscerate, then load `examples/training.xml` with `poe2_pob_load` into the `setup_check` slot. Supply the actual absolute path. Inspect its stats or audit. The fixture is a synthetic level 70 Master at Arms with a plain sword. Compare the source skill with the calculated skill. An older PoB runtime can import the character and still report an unconfirmed skill. In that case, use the Live result below for the damage check.
- **Solved Exile Live.** Run the commands below. Read the JSON and confirm it says Live, selects Eviscerate and gives a numeric hit DPS. Review its warnings. The shortcut should open the Live tree. Keep the JSON and XML together for actual character work.
- **Trade.** Determine the player's current league. Use `poe2_trade_link` for a ring with life under the stated budget and request a live sample. Verify that the link opens the correct league on the official Trade2 site. When only the query URL is available, say so and save the search as a fallback.
- **Crafting.** Use `poe2_craft_odds` or `poe2_craft_plan` on a level 80 Stellar Amulet with life and fire resistance as targets. Confirm the tool identifies the base and reports modelled odds or costs. Use fresh exchange prices for a player's purchase decision.
- **Session output.** Save a short `characters/setup-check/Shopping.html` with the observed sample DPS, league, trade link, listing status and crafting result. Open or parse it to check its links. Use an actual character name and dated folder on the first real session.

```text
uv run --locked python -m workshop calc examples/training.xml --out characters/setup-check/result.json
uv run --locked python -m workshop link examples/training.xml
```

## First character request

> Here is my poe.ninja profile: [URL]. I have [budget] divines in [league]. I use [skill] and want to keep [defence, item or playstyle]. Compare three characters with the same skill and ascendancy. Price the best upgrade, check whether I should craft or buy it, and calculate my DPS and EHP before and after. Save Shopping.html with the trade searches, passive changes and a link to the finished build.

For a later session, open Claude Code in the same folder and say which items you bought and how much currency remains. Claude can read the previous HTML, build files and character notes before updating the plan.

[poe2brain documentation](https://github.com/lifan-builds/poe2brain) · [Claude Code MCP setup](https://code.claude.com/docs/en/mcp) · [Solved Exile Live](https://app.solvedexile.com/poe2)
