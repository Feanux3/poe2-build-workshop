import re


def _jewels(root):
    for item in root.findall("Items/Item"):
        lines = [line.strip() for line in "".join(item.itertext()).splitlines() if line.strip()]
        if not lines or not lines[0].startswith("Rarity:"):
            continue
        base_index = 1 if lines[0] in {"Rarity: NORMAL", "Rarity: MAGIC"} else 2
        if len(lines) <= base_index or not re.search(r"\bTime-Lost (?:Ruby|Sapphire|Emerald|Diamond)\b", lines[base_index]):
            continue
        radius_lines = [line for line in lines if line.startswith("Radius:")]
        radii = [line for line in radius_lines if line.removeprefix("Radius:").strip()]
        # The exporter moves the Corrupted line. Match all other item text,
        # including the name, base and actual rolls, before restoring a radius.
        key = (item.get("id"), tuple(lines[:base_index + 1]),
               tuple(sorted(line for line in lines[base_index + 1:] if line not in radius_lines)))
        yield item, key, radii


def missing_radii(root):
    return [item.get("id", "?") for item, _, radii in _jewels(root) if not radii]
