"""Calculate one build or write its portable Live planner shortcut."""

import argparse
import hashlib
import json
from pathlib import Path

from .exports import _write, _xml, import_code
from .planner import LIVE_URL, calculate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    calc = commands.add_parser("calc", help="Measure a PoB2 XML or paste-code file in Solved Exile Live")
    calc.add_argument("export", type=Path)
    calc.add_argument("--out", required=True, type=Path, help="Destination .json")
    calc.add_argument("--browser", choices=["chromium", "chrome", "msedge"], default="chromium")
    calc.add_argument("--timeout", type=float, default=120)
    link = commands.add_parser("link", help="Write a .url beside the XML or paste-code file")
    link.add_argument("export", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "link":
            code = import_code(_xml(args.export.read_bytes()))
            target = args.export.with_name(args.export.name + ".url")
            _write(target, f"[InternetShortcut]\r\nURL={LIVE_URL}#build={code}&tab=tree\r\n".encode("ascii"))
            print(target.resolve())
            return
        if args.out.suffix.lower() != ".json" or args.out.resolve() == args.export.resolve():
            parser.error("Use a separate .json file for the measurement.")
        result = calculate(args.export, browser=args.browser, timeout=args.timeout)
        if hashlib.sha256(args.export.read_bytes()).hexdigest() != result["inputSha256"]:
            parser.error("The input changed during calculation. Repeat the measurement.")
        _write(args.out, (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        print(f"{result['edition']} | {result['skill']} | {len(result['warnings'])} warning(s) | {args.out}")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
