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


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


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
        "【输出要求】请输出严格 JSON，字段使用 phenomenon、analysis、advice，不要添加旧版 cause 字段。\n"
        "个人建议后依次输出好人阵营建议、狼人阵营建议、复盘总结。\n\n"
        f"【对局文本】\n{game['public_text']}"
    )


def quality_value(analysis: dict[str, Any], key: str) -> bool:
    return bool(analysis.get(key) or (analysis.get("quality") or {}).get(key))


def assert_approved(analysis: dict[str, Any]) -> None:
    required = ("manual_labeled", "chatgpt_web_labeled", "human_reviewed", "critic_passed", "bootstrap_usable_for_sft")
    missing = [key for key in required if not quality_value(analysis, key)]
    if missing:
        raise ValueError(f"{analysis.get('analysis_id') or analysis.get('task_id')} not approved: missing {missing}")


def sft_row(game: dict[str, Any], analysis: dict[str, Any], bootstrap_version: str) -> dict[str, Any]:
    assert_approved(analysis)
    refs = list(analysis.get("evidence_refs") or [])
    selected_player = analysis["selected_player"]
    assistant = {
        "schema_version": "wolflens_sft_v0",
        "selected_player_advice": {
            **analysis["selected_player_advice"],
            "player_id": selected_player,
            "title": f"{selected_player} 个人建议",
            "evidence_refs": refs,
        },
        "good_faction_advice": {**analysis["good_faction_advice"], "title": "好人阵营建议", "evidence_refs": refs},
        "wolf_faction_advice": {**analysis["wolf_faction_advice"], "title": "狼人阵营建议", "evidence_refs": refs},
        "review_summary": {**analysis["review_summary"], "title": "复盘总结", "evidence_refs": refs},
        "quality_flags": [],
    }
    return {
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_prompt(game, selected_player)},
            {"role": "assistant", "content": json.dumps(assistant, ensure_ascii=False)},
        ],
        "meta": {
            "project": "WolfLens",
            "task_type": "sft_review_advice",
            "game_id": game["game_id"],
            "selected_player": selected_player,
            "schema_version": "wolflens_sft_v0",
            "bootstrap_version": bootstrap_version,
            "board_config": game["board_config"],
            "win_condition": game["win_condition"],
            "has_sheriff": game["has_sheriff"],
            "source_truth_level": game.get("source_truth_level", ""),
            "manual_labeled": quality_value(analysis, "manual_labeled"),
            "chatgpt_web_labeled": quality_value(analysis, "chatgpt_web_labeled"),
            "human_reviewed": quality_value(analysis, "human_reviewed"),
            "critic_passed": quality_value(analysis, "critic_passed"),
            "bootstrap_usable_for_sft": quality_value(analysis, "bootstrap_usable_for_sft"),
            "truth_completeness": "complete",
            "verification_ready": True,
            "dataset_use": "bootstrap_training",
            "hidden_truth_for_dataset_construction": game.get("hidden_truth", {}),
        },
    }


def rows_for(version: str, games_dir: Path, approved_path: Path) -> list[dict[str, Any]]:
    games = {read_json(path)["game_id"]: read_json(path) for path in games_dir.glob("*.json")}
    rows: list[dict[str, Any]] = []
    for analysis in read_jsonl(approved_path):
        game = games.get(analysis.get("game_id"))
        if not game:
            raise ValueError(f"game not found for analysis {analysis.get('analysis_id')}: {analysis.get('game_id')}")
        rows.append(sft_row(game, analysis, version))
    return rows


def split_rows(rows: list[dict[str, Any]], train_path: Path, eval_path: Path, report_path: Path) -> dict[str, Any]:
    by_game: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_game.setdefault(row["meta"]["game_id"], []).append(row)
    eval_games = [
        "boot_v1_001_6p_standard_good_win",
        "boot_v1_004_9p_standard_wolf_win",
        "boot_v1_005_12p_standard_good_win",
        "boot_v1_010_10p_kill_all_wolf_win",
    ]
    eval_ids = {game for game in eval_games if game in by_game}
    train_rows: list[dict[str, Any]] = []
    eval_rows: list[dict[str, Any]] = []
    for game_id in sorted(by_game):
        target = eval_rows if game_id in eval_ids else train_rows
        target.extend(by_game[game_id])
    write_jsonl(train_path, train_rows)
    write_jsonl(eval_path, eval_rows)
    report = {
        "status": "ok",
        "train_rows": len(train_rows),
        "eval_rows": len(eval_rows),
        "eval_games": sorted(eval_ids),
        "train_games": sorted(set(by_game) - eval_ids),
        "split_note": "Grouped by game_id; eval covers 6p, 9p, 12p, kill_all, good and wolf wins.",
    }
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def run(out: Path) -> dict[str, Any]:
    rows = []
    rows.extend(rows_for("bootstrap_v1", ROOT / "data/games_bootstrap_v1", ROOT / "data/analysis_bootstrap_v1/analysis_records.approved.jsonl"))
    rows.extend(rows_for("bootstrap_v2", ROOT / "data/games_bootstrap_v2", ROOT / "data/analysis_bootstrap_v2/analysis_records.approved.jsonl"))
    if len(rows) != 60:
        raise ValueError(f"expected 60 rows, got {len(rows)}")
    write_jsonl(out, rows)
    pretty = out.with_suffix(".pretty.json")
    pretty.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    train_path = out.with_name(out.stem + "_train.jsonl")
    eval_path = out.with_name(out.stem + "_eval.jsonl")
    split_report = out.with_name(out.stem + "_split_report.json")
    split = split_rows(rows, train_path, eval_path, split_report)
    return {"status": "ok", "rows": len(rows), "out": str(out), "pretty": str(pretty), "train": str(train_path), "eval": str(eval_path), "split": split}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data/sft/exports/wolflens_sft_bootstrap_v2.jsonl")
    args = parser.parse_args()
    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    print(json.dumps(run(out), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
