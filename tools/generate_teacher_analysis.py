from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.generate_rule_simulated_games import selected_players, teacher_prompt, visible_refs  # noqa: E402


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def pending_task(game: dict[str, Any], player: str) -> dict[str, Any]:
    return {
        "task_id": f"pending_analysis_{game['game_id']}_{player}",
        "game_id": game["game_id"],
        "selected_player": player,
        "visible_until_phase": "END",
        "teacher_generated": False,
        "teacher_reviewed": False,
        "critic_passed": False,
        "bootstrap_usable_for_sft": False,
        "human_reviewed": False,
        "evidence_refs": visible_refs(game, player),
        "status": "pending_teacher_or_human_labeling",
        "note": "No teacher API was configured. This is not a trainable AnalysisRecord.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--games-dir", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    games_dir = ROOT / args.games_dir
    out_dir = ROOT / args.out
    provider = os.getenv("WOLFLENS_TEACHER_PROVIDER", "").strip()
    model = os.getenv("WOLFLENS_TEACHER_MODEL", "").strip()
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    prompts: list[dict[str, Any]] = []
    pending: list[dict[str, Any]] = []
    for path in sorted(games_dir.glob("*.json")):
        game = read_json(path)
        for player in selected_players(game):
            prompt = teacher_prompt(game, player)
            prompt["provider"] = provider or None
            prompt["model"] = model or None
            prompts.append(prompt)
            pending.append(pending_task(game, player))
    write_jsonl(out_dir / "teacher_prompts.jsonl", prompts)
    write_jsonl(out_dir / "pending_annotation_tasks.jsonl", pending)
    print(
        json.dumps(
            {
                "status": "ok",
                "teacher_available": bool(provider and model and api_key),
                "teacher_generated": False,
                "prompts": len(prompts),
                "pending_tasks": len(pending),
                "out": str(out_dir),
                "reason": "" if provider and model and api_key else "No teacher provider/model/API key configured; generated prompts only.",
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
