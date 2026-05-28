from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_ROOT = ROOT / "examples" / "public_games"


SOURCES = {
    "werewolf_among_us": {
        "manual_path": "data/raw/werewolf_among_us/",
        "note": "Check the original PersuasionGames / Werewolf Among Us license before conversion.",
    },
    "aiwolf": {
        "manual_path": "data/raw/aiwolf/",
        "note": "Use AIWolf logs only under their published terms; convert action/talk/vote/status separately.",
    },
    "mafiascum": {
        "manual_path": "data/raw/mafiascum/",
        "note": "Do not crawl forums by default. Only convert user-supplied local files with permission.",
    },
    "boluoweifenda_werewolf": {
        "manual_path": "data/raw/boluoweifenda_werewolf/",
        "note": "Check repository LICENSE before use or redistribution.",
    },
}


def schema_example(source: str) -> dict:
    return {
        "game_id": f"{source}_example_001",
        "source": source,
        "language": "zh/en/ja",
        "ruleset": "werewolf/mafia/avalon",
        "players": [],
        "events": [],
        "speeches": [],
        "votes": [],
        "night_actions": [],
        "final_roles": {},
        "winner": "",
        "license_note": "Fill this from the source license or terms before using the data.",
    }


def init_dirs() -> None:
    for source in SOURCES:
        out_dir = PUBLIC_ROOT / source
        out_dir.mkdir(parents=True, exist_ok=True)
        readme = out_dir / "README.md"
        if not readme.exists():
            readme.write_text(
                f"# {source}\n\n"
                "Place converted `games.jsonl` here only after checking the source license.\n\n"
                f"Manual raw path suggestion: `{SOURCES[source]['manual_path']}`\n\n"
                f"License note: {SOURCES[source]['note']}\n",
                encoding="utf-8",
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare public dataset adapter directories without downloading data.")
    parser.add_argument("--init-dirs", action="store_true", help="Create examples/public_games/{source}/ directories.")
    parser.add_argument("--print-schema", action="store_true", help="Print one JSONL schema example per source.")
    args = parser.parse_args()

    if args.init_dirs:
        init_dirs()
        print(f"Initialized adapter directories under {PUBLIC_ROOT}")
    if args.print_schema:
        for source in SOURCES:
            print(json.dumps(schema_example(source), ensure_ascii=False))
    if not args.init_dirs and not args.print_schema:
        parser.print_help()


if __name__ == "__main__":
    main()
