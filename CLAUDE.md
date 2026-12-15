# PoE2 character sessions

Work from this directory. Use poe2brain for character and comparison imports, item and skill data, official trade searches and crafting models. Use the included calculator for released-game Solved Exile measurements. In the core MCP profile, discover the tool through `poe2_module` when its name is absent. A CLI from the same installation is also available. Check schemas or CLI help when versions differ.

## Start with the player's character

1. Take the character link or export, league, budget and goal from the conversation. Respect any EHP floor, favourite skill, movement habit or item the player wants to keep. Carry purchases and remaining currency forward.
2. Create `characters/<character>/<date>/`. Import the poe.ninja link with `poe2_ninja_character`. Save the original full PoB2 XML or code before edits. With a CLI checkout, `poe2 ninja character "<url>" --league "<league>" --load-pob --slot main` followed by `poe2 pob export --slot main --format xml --out <path>` can produce a working copy. Preserve the source export separately when available. Check the imported level, ascendancy, equipped weapons, gems and recent purchases against the profile. A ladder snapshot can lag the profile. If it does, use the profile's actual PoB copy/export via a browser when available or a supplied full build code/XML. A GGG .build file can describe a passive tree alone. Inspect its contents before using it for gear comparisons.
3. Save the untouched baseline and a copy for each tested change. Inventory the main skill, supports, weapons and weapon sets, jewels, socketables, passives, anoint, attributes, Spirit, mana and resists. Use the equipped rolls. Explain the particular constraint that matters for the proposed upgrade.
4. For comparisons, use supplied links or `poe2_ninja_search` with the same league, skill and ascendancy. Inspect individual references for the actual enabling roll, passive, link or rotation. Compare candidates against the player's baseline at the same level and under the same encounter conditions.

## Measure a playable upgrade

From the workshop root, run the following on the baseline and each serious candidate. Substitute the real file paths.

```text
uv run --locked python -m workshop calc characters/example/baseline.xml --out characters/example/baseline.json
uv run --locked python -m workshop calc characters/example/proposed.xml --out characters/example/proposed.json
uv run --locked python -m workshop link characters/example/proposed.xml
```

Check the selected skill, weapon set, edition, input hash and warnings in the JSON. Read the damage component and its units in `sections`, e.g. `HitDamage` for a hit build. Use `stats` for defensive comparisons. For conditional effects, change one condition and repeat, such as one enemy versus a pack, close range versus distance, or charges ready versus a cold start. Report how the player activates and pays for the effect. Include setup and recovery when reporting sustained or rotation DPS. If the calculator cannot model a mechanic, name the gap and use poe2brain's PoB for a matched pair when supported. Keep original exports alongside edits.

Check life, ES, effective HP, physical and relevant elemental max hit, resistances, accuracy, attribute and gem requirements, Spirit and mana costs on every set used. For a respec, count refunds and allocations, name nearby landmarks, distinguish shared from weapon-set points, and check connectivity, attribute choices and jewels. For a swap that breaks a requirement temporarily, give a workable equip order.

## Shop or craft

Use `poe2_trade_link` for the player's exact league, budget and required rolls. Use live results or `--fetch-sample` if the installed trade CLI supports it. Open the official search in the available browser if the response gives only a URL or you need to verify a listing. Respect rate-limit delays. If live listings remain unavailable, provide the filter link and label the price as unverified. Capture searched-at time, item name, price and currency, rolls, gold fee when shown, and a broader fallback search. Price the whole swap including runes, quality, sockets, anoint, supporting gear and currency conversion.

For a craft, use the pasted item text when possible. Inspect item level, base, current mods, available affixes, corruption and mod conflicts. Use `poe2_craft_next` or `poe2_craft_odds` for an existing item and `poe2_craft_plan` for a target. Distinguish per-attempt odds, average cost and percentile costs. Explain the first action, what to keep, the reroll or stop condition and the price of buying the finished item. If a lever is unmodelled, label it. An average inside budget can still carry a high chance of running out of currency.

## Keep the plan usable between sessions

Write a standalone local `Shopping.html` in the character's dated folder when the player requests a plan. Put the best next action first. Show a buy order, links, exact minimum rolls, all-in cost, measured damage and defensive changes, and any breakpoints. Link sibling files through relative paths. Include the final planner shortcut and XML for a delivered build. Escape item text and validate link targets. For later purchases mark bought rows and make the next recommendation against the new gear and remaining budget. Save a short `notes.md` entry with the latest gear, budget, date, source and calculation settings so a new Claude session can resume.
