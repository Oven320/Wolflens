from __future__ import annotations

import json
from difflib import SequenceMatcher
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_PATH = ROOT / "data" / "analysis_simulated_v1" / "manual_draft_analysis.jsonl"
GAMES_DIR = ROOT / "data" / "games_simulated_v1"
OUT_PATH = ROOT / "data" / "curation" / "simulated_v1_analysis_quality_audit.jsonl"


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def block_text(row: dict, block: str) -> str:
    value = row.get(block) or {}
    return "\n".join(str(value.get(key, "")) for key in ("phenomenon", "analysis", "advice"))


def run() -> dict:
    rows = read_jsonl(ANALYSIS_PATH)
    by_game: dict[str, list[dict]] = {}
    for row in rows:
        by_game.setdefault(str(row.get("game_id")), []).append(row)
    audits: list[dict] = []
    for row in rows:
        game_rows = by_game.get(str(row.get("game_id")), [])
        repeated_blocks: list[str] = []
        for block in ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary"):
            current = block_text(row, block)
            if any(other is not row and similarity(current, block_text(other, block)) > 0.92 for other in game_rows):
                repeated_blocks.append(block)
        public_text = (GAMES_DIR / f"{row.get('game_id')}.json").read_text(encoding="utf-8") if (GAMES_DIR / f"{row.get('game_id')}.json").exists() else ""
        template_hits = [
            phrase
            for phrase in ("不要被带节奏", "制造混乱", "回头看票型", "对关键追问没有给出可验证的回答")
            if phrase in json.dumps(row, ensure_ascii=False) or phrase in public_text
        ]
        audits.append(
            {
                "analysis_id": row.get("analysis_id"),
                "game_id": row.get("game_id"),
                "selected_player": row.get("selected_player"),
                "reject_for_sft": True,
                "selected_player_advice_repeated": "selected_player_advice" in repeated_blocks,
                "good_faction_advice_repeated": "good_faction_advice" in repeated_blocks,
                "wolf_faction_advice_repeated": "wolf_faction_advice" in repeated_blocks,
                "review_summary_repeated": "review_summary" in repeated_blocks,
                "template_hits": template_hits,
                "evidence_refs_present": bool(row.get("evidence_refs")),
                "main_issues": [
                    "legacy simulated_v1 manual draft is not teacher-generated",
                    "human_reviewed=false",
                    "usable_for_sft=false",
                    *([f"near_duplicate:{block}" for block in repeated_blocks]),
                ],
            }
        )
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in audits) + "\n", encoding="utf-8")
    return {"status": "ok", "audited": len(audits), "rejected_for_sft": len(audits), "out": str(OUT_PATH)}


def main() -> None:
    print(json.dumps(run(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
