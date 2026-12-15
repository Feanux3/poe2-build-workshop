# PoE2 Build Workshop

Give [SETUP.md](SETUP.md) to Claude Code to start a character-planning workspace. It checks an existing poe2brain MCP installation, installs missing components and verifies a sample character. Open future sessions in the same workspace so Claude reads [CLAUDE.md](CLAUDE.md) and can resume the player's plan.

The workspace uses [poe2brain](https://github.com/lifan-builds/poe2brain) for poe.ninja character imports, leaderboard comparisons, game data, official trade searches, crafting and local Path of Building calculations. The Python calculator adapts the Atlas browser integration to read the [Solved Exile Live](https://app.solvedexile.com/poe2) planner directly. It works with full PoB2 XML or a paste code saved as a text file. It records the input hash, selected skill, edition, displayed stats, damage sections and warnings.

Character exports, dated shopping guides and notes live under the locally ignored `characters/` folder. The workshop includes a synthetic Eviscerate example for setup.

## Commands

```text
uv sync --locked
uv run --locked playwright install chromium
uv run --locked python -m workshop calc examples/training.xml --out characters/example.json
uv run --locked python -m workshop link examples/training.xml
```

The calculator uses a temporary browser session. The shortcut includes the build in its URL fragment. For a comparison, save the original, edit a copy and calculate both with the same skill and encounter settings. Use the workflow in [CLAUDE.md](CLAUDE.md) to interpret the results and create the HTML plan.
