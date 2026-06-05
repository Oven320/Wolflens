from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
IN_PATH = ROOT / "data" / "agent_v1_expansion_v1" / "analysis_records.agent_v1_expanded.approved.jsonl"
OUT_DIR = ROOT / "data" / "sft" / "exports"
OUT_JSONL = OUT_DIR / "wolflens_sft_agent_v1.jsonl"
OUT_PRETTY = OUT_DIR / "wolflens_sft_agent_v1.pretty.json"
OUT_TRAIN = OUT_DIR / "wolflens_sft_agent_v1_train.jsonl"
OUT_EVAL = OUT_DIR / "wolflens_sft_agent_v1_eval.jsonl"
OUT_SPLIT = OUT_DIR / "wolflens_sft_agent_v1_split_report.json"


SYSTEM_PROMPT = (
    "你是 WolfLens 狼人杀复盘助手。你的任务是根据自然语言对局文本，输出 selected_player 的个人建议、"
    "好人阵营建议、狼人阵营建议和复盘总结。必须使用严格 JSON；字段必须使用 phenomenon、analysis、advice；"
    "禁止使用旧版 cause 字段；不要给出绝对身份定论；所有判断应基于当前文本中的可见现象。"
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def assistant_payload(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": "wolflens_agent_v1_sft",
        "selected_player_advice": row["selected_player_advice"],
        "good_faction_advice": row["good_faction_advice"],
        "wolf_faction_advice": row["wolf_faction_advice"],
        "review_summary": row["review_summary"],
        "quality_flags": row.get("quality_flags", []) + ["agent_v1_expansion_sft"],
    }


def user_content(row: dict[str, Any]) -> str:
    win_text = "屠边" if row.get("win_condition") == "kill_side" else "屠城"
    sheriff_text = "有" if row.get("has_sheriff") else "无"
    players = "、".join(row.get("players") or [])
    return (
        "【任务】生成 WolfLens 复盘建议。\n"
        f"【game_id】{row['game_id']}\n"
        f"【task_type】{row['task_type']}\n"
        f"【players】{players}\n"
        f"【board_config】{row.get('board_config', '')}\n"
        f"【win_condition】{win_text}\n"
        f"【has_sheriff】{sheriff_text}\n"
        f"【selected_player】{row['selected_player']}\n"
        "【perspective】postgame_public_replay\n"
        "【输出要求】请输出严格 JSON，字段使用 phenomenon、analysis、advice，不要添加旧版 cause 字段。"
        "个人建议后依次输出好人阵营建议、狼人阵营建议、复盘总结。\n\n"
        "【对局文本】\n"
        f"{row.get('public_game_text', '')}"
    )


def to_sft(row: dict[str, Any]) -> dict[str, Any]:
    assistant = assistant_payload(row)
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content(row)},
            {"role": "assistant", "content": json.dumps(assistant, ensure_ascii=False)},
        ],
        "meta": {
            "project": "WolfLens",
            "task_type": row["task_type"],
            "game_id": row["game_id"],
            "case_id": row.get("case_id"),
            "selected_player": row["selected_player"],
            "schema_version": "wolflens_agent_v1_sft",
            "board_config": row.get("board_config", ""),
            "win_condition": row.get("win_condition"),
            "has_sheriff": row.get("has_sheriff"),
            "truth_completeness": row.get("truth_completeness", "partial"),
            "verification_ready": bool(row.get("verification_ready")),
            "dataset_use": "agent_v1_expansion_smoke",
            "source_level": row.get("source_level"),
            "generated_by": row.get("generated_by"),
            "dataset_status": row.get("dataset_status"),
            "not_gold": bool(row.get("not_gold")),
            "hidden_truth_for_dataset_construction": {},
        },
    }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def main() -> None:
    rows = load_jsonl(IN_PATH)
    if len(rows) < 60:
        raise SystemExit(f"approved rows must be >=60, got {len(rows)}")
    sft_rows = [to_sft(row) for row in rows]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    write_jsonl(OUT_JSONL, sft_rows)
    OUT_PRETTY.write_text(json.dumps(sft_rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    by_game: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in sft_rows:
        by_game[row["meta"]["game_id"]].append(row)
    train_rows: list[dict[str, Any]] = []
    eval_rows: list[dict[str, Any]] = []
    split: dict[str, dict[str, Any]] = {}
    for game_id, items in sorted(by_game.items()):
        eval_count = max(2, round(len(items) * 0.2))
        eval_part = items[-eval_count:]
        train_part = items[:-eval_count]
        train_rows.extend(train_part)
        eval_rows.extend(eval_part)
        split[game_id] = {"train": len(train_part), "eval": len(eval_part)}
    write_jsonl(OUT_TRAIN, train_rows)
    write_jsonl(OUT_EVAL, eval_rows)
    report = {
        "status": "ok",
        "total": len(sft_rows),
        "train": len(train_rows),
        "eval": len(eval_rows),
        "split": split,
        "jsonl": str(OUT_JSONL),
        "pretty": str(OUT_PRETTY),
    }
    OUT_SPLIT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
