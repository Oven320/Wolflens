from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SYSTEM = (
    "你是 WolfLens 狼人杀复盘助手。你的任务是根据自然语言对局文本，输出 selected_player 的个人建议、"
    "好人阵营建议、狼人阵营建议和复盘总结。必须使用严格 JSON；字段必须使用 phenomenon、analysis、advice；"
    "禁止使用旧版 cause 字段；不要给出绝对身份定论；所有判断应基于当前文本中的可见现象。"
)


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def load_analysis(path: Path, *, prefer_approved: bool = False) -> list[dict[str, Any]]:
    if prefer_approved and path.is_dir():
        approved = path / "analysis_records.approved.jsonl"
        if approved.exists():
            return read_jsonl(approved)
    rows: list[dict[str, Any]] = []
    for item in sorted(path.glob("*.jsonl")):
        rows.extend(read_jsonl(item))
    for item in sorted(path.glob("*.json")):
        rows.append(read_json(item))
    return [row for row in rows if "analysis_id" in row]


def user_prompt(game: dict[str, Any], selected_player: str) -> str:
    return (
        "【任务】生成 WolfLens 复盘建议。\n"
        f"【game_id】{game['game_id']}\n"
        f"【players】{','.join(game['players'])}\n"
        f"【board_config】{game['board_config']}\n"
        f"【win_condition】{'屠边' if game['win_condition'] == 'kill_side' else '屠城'}\n"
        f"【has_sheriff】{'有' if game['has_sheriff'] else '无'}\n"
        f"【selected_player】{selected_player}\n"
        "【perspective】postgame_public_replay\n"
        "【输出要求】请输出严格 JSON，字段使用 phenomenon、analysis、advice，不要添加旧版 cause 字段。\n\n"
        f"【对局文本】\n{game['public_text']}"
    )


def sft_row(game: dict[str, Any], analysis: dict[str, Any]) -> dict[str, Any]:
    assistant = {
        "schema_version": "wolflens_sft_v0",
        "selected_player_advice": {
            **analysis["selected_player_advice"],
            "player_id": analysis["selected_player"],
            "title": f"{analysis['selected_player']} 个人建议",
            "evidence_refs": analysis["evidence_refs"],
        },
        "good_faction_advice": {**analysis["good_faction_advice"], "title": "好人阵营建议", "evidence_refs": analysis["evidence_refs"]},
        "wolf_faction_advice": {**analysis["wolf_faction_advice"], "title": "狼人阵营建议", "evidence_refs": analysis["evidence_refs"]},
        "review_summary": {**analysis["review_summary"], "title": "复盘总结", "evidence_refs": analysis["evidence_refs"]},
        "quality_flags": [],
    }
    return {
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_prompt(game, analysis["selected_player"])},
            {"role": "assistant", "content": json.dumps(assistant, ensure_ascii=False)},
        ],
        "meta": {
            "project": "WolfLens",
            "task_type": "sft_review_advice",
            "game_id": game["game_id"],
            "selected_player": analysis["selected_player"],
            "schema_version": "wolflens_sft_v0",
            "board_config": game["board_config"],
            "win_condition": game["win_condition"],
            "has_sheriff": game["has_sheriff"],
            "source_truth_level": game.get("source_truth_level", ""),
            "teacher_reviewed": bool(analysis.get("teacher_reviewed") or (analysis.get("quality") or {}).get("teacher_reviewed")),
            "manual_labeled": bool(analysis.get("manual_labeled") or (analysis.get("quality") or {}).get("manual_labeled")),
            "chatgpt_web_labeled": bool(analysis.get("chatgpt_web_labeled") or (analysis.get("quality") or {}).get("chatgpt_web_labeled")),
            "critic_passed": bool(analysis.get("critic_passed") or (analysis.get("quality") or {}).get("critic_passed")),
            "human_reviewed": bool(analysis.get("human_reviewed") or (analysis.get("quality") or {}).get("human_reviewed")),
            "bootstrap_usable_for_sft": bool(
                analysis.get("bootstrap_usable_for_sft") or (analysis.get("quality") or {}).get("bootstrap_usable_for_sft")
            ),
            "truth_completeness": "complete",
            "verification_ready": True,
            "dataset_use": "simulated_training" if game.get("source_truth_level") == "rule_simulated_full_game" else "gold_train",
            "hidden_truth_for_dataset_construction": game.get("hidden_truth", {}),
        },
    }


def run(
    games_dir: Path,
    analysis_dir: Path,
    out: Path,
    *,
    allow_bootstrap_reviewed: bool = False,
    allow_approved_bootstrap: bool = False,
) -> dict[str, Any]:
    games = {read_json(path)["game_id"]: read_json(path) for path in games_dir.glob("*.json")}
    rows = load_analysis(analysis_dir, prefer_approved=allow_approved_bootstrap)
    eligible: list[dict[str, Any]] = []
    blocked: list[str] = []
    for row in rows:
        quality = row.get("quality") or {}
        bootstrap_ok = (
            allow_bootstrap_reviewed
            and row.get("teacher_reviewed") is True
            and row.get("critic_passed") is True
            and row.get("bootstrap_usable_for_sft") is True
        )
        approved_bootstrap_ok = (
            allow_approved_bootstrap
            and row.get("human_reviewed") is True
            and row.get("critic_passed") is True
            and row.get("bootstrap_usable_for_sft") is True
        )
        final_ok = quality.get("evidence_grounded") and quality.get("human_reviewed") and quality.get("usable_for_sft")
        if final_ok or bootstrap_ok or approved_bootstrap_ok:
            game = games.get(row.get("game_id"))
            if game:
                eligible.append(sft_row(game, row))
            else:
                blocked.append(f"{row.get('analysis_id') or row.get('task_id')}:game_not_found")
        else:
            blocked.append(f"{row.get('analysis_id') or row.get('task_id')}:not_reviewed_or_not_usable_for_sft")
    if len(eligible) < 30:
        block_path = out.with_suffix(out.suffix + ".blocked.json")
        block_path.parent.mkdir(parents=True, exist_ok=True)
        block_path.write_text(
            json.dumps(
                {
                    "status": "blocked",
                    "reason": f"Need at least 30 eligible SFT rows, got {len(eligible)}.",
                    "blocked": blocked[:50],
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        raise RuntimeError(f"SFT export blocked: need >=30 eligible rows, got {len(eligible)}. See {block_path}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in eligible) + "\n", encoding="utf-8")
    pretty = out.with_suffix(".pretty.json")
    pretty.write_text(json.dumps(eligible, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"status": "ok", "rows": len(eligible), "out": str(out), "pretty": str(pretty)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--games-dir", required=True)
    parser.add_argument("--analysis-dir", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--allow-bootstrap-reviewed", action="store_true")
    parser.add_argument("--allow-approved-bootstrap", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            run(
                ROOT / args.games_dir,
                ROOT / args.analysis_dir,
                ROOT / args.out,
                allow_bootstrap_reviewed=args.allow_bootstrap_reviewed,
                allow_approved_bootstrap=args.allow_approved_bootstrap,
            ),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
