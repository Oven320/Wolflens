from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
NO_SHERIFF_TERMS = ("上警", "警下", "警徽流", "警长归票", "警徽移交")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def assistant_json(row: dict[str, Any]) -> dict[str, Any]:
    return json.loads(row["messages"][2]["content"])


def winner(row: dict[str, Any]) -> str:
    hidden = row.get("meta", {}).get("hidden_truth_for_dataset_construction") or {}
    return str((hidden.get("full_result") or {}).get("winner") or "unknown")


def row_title(row: dict[str, Any]) -> str:
    meta = row.get("meta", {})
    assistant = assistant_json(row)
    personal = assistant.get("selected_player_advice", {})
    phenomenon = str(personal.get("phenomenon", "")).strip()
    short = phenomenon[:64] + ("..." if len(phenomenon) > 64 else "")
    return f"{meta.get('game_id')} · {meta.get('selected_player')} · {short}"


def has_no_sheriff_terms(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        meta = row.get("meta", {})
        if meta.get("has_sheriff") is not False:
            continue
        text = json.dumps(row, ensure_ascii=False)
        terms = [term for term in NO_SHERIFF_TERMS if term in text]
        if terms:
            issues.append({"line": index, "game_id": meta.get("game_id"), "selected_player": meta.get("selected_player"), "terms": terms})
    return issues


def generate_review_checklist(rows: list[dict[str, Any]], out: Path) -> dict[str, Any]:
    game_ids = sorted({str(row.get("meta", {}).get("game_id")) for row in rows})
    selected_players = sorted({str(row.get("meta", {}).get("selected_player")) for row in rows})
    winners = defaultdict(int)
    for row in rows:
        winners[winner(row)] += 1
    sheriff_issues = has_no_sheriff_terms(rows)
    lines = [
        "# WolfLens Bootstrap v1 SFT 人工审核清单",
        "",
        f"- 总条数：{len(rows)}",
        f"- 覆盖 game_id：{len(game_ids)}",
        f"- 覆盖 selected_player：{len(selected_players)}",
        f"- 好人胜样本：{winners.get('good', 0)}",
        f"- 狼人胜样本：{winners.get('wolf', 0)}",
        f"- 无警长样本禁用词问题：{'无' if not sheriff_issues else len(sheriff_issues)}",
        "",
        "## 覆盖 Game ID",
        "",
    ]
    lines.extend(f"- `{game_id}`" for game_id in game_ids)
    lines.extend(["", "## 覆盖 Selected Player", ""])
    lines.extend(f"- `{player}`" for player in selected_players)
    lines.extend(["", "## 逐条审核", ""])
    for index, row in enumerate(rows, start=1):
        meta = row.get("meta", {})
        lines.extend(
            [
                f"### {index:02d}. {row_title(row)}",
                "",
                f"- game_id：`{meta.get('game_id')}`",
                f"- selected_player：`{meta.get('selected_player')}`",
                f"- board_config：{meta.get('board_config')}",
                f"- winner：`{winner(row)}`",
                "",
                "人工审核勾选：",
                "",
                "- [ ] 个人建议是否个性化",
                "- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局",
                "- [ ] 好人建议和狼人建议是否明显不同",
                "- [ ] 是否存在模板句",
                "- [ ] 是否适合训练",
                "",
            ]
        )
    if sheriff_issues:
        lines.extend(["## 无警长禁用词问题", ""])
        for issue in sheriff_issues:
            lines.append(
                f"- line {issue['line']} `{issue['game_id']}` `{issue['selected_player']}`：{', '.join(issue['terms'])}"
            )
    out.write_text("\n".join(lines), encoding="utf-8")
    return {
        "rows": len(rows),
        "game_ids": game_ids,
        "selected_players": selected_players,
        "winners": dict(winners),
        "no_sheriff_term_issues": sheriff_issues,
        "out": str(out),
    }


def choose_eval_games(grouped: dict[str, list[dict[str, Any]]]) -> set[str]:
    by_winner: dict[str, list[str]] = defaultdict(list)
    for game_id, rows in grouped.items():
        by_winner[winner(rows[0])].append(game_id)
    for value in by_winner.values():
        value.sort()
    eval_games: set[str] = set()
    if by_winner.get("good"):
        eval_games.add(by_winner["good"][-1])
    if by_winner.get("wolf"):
        eval_games.add(by_winner["wolf"][-1])
    if len(eval_games) < 2:
        for game_id in sorted(grouped):
            eval_games.add(game_id)
            if len(eval_games) >= 2:
                break
    return eval_games


def split_rows(rows: list[dict[str, Any]], train_out: Path, eval_out: Path, report_out: Path) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get("meta", {}).get("game_id"))].append(row)
    eval_games = choose_eval_games(grouped)
    train_rows: list[dict[str, Any]] = []
    eval_rows: list[dict[str, Any]] = []
    game_split: dict[str, dict[str, Any]] = {}
    for game_id in sorted(grouped):
        target = eval_rows if game_id in eval_games else train_rows
        target.extend(grouped[game_id])
        game_split[game_id] = {
            "split": "eval" if game_id in eval_games else "train",
            "rows": len(grouped[game_id]),
            "winner": winner(grouped[game_id][0]),
            "selected_players": [row.get("meta", {}).get("selected_player") for row in grouped[game_id]],
        }
    write_jsonl(train_out, train_rows)
    write_jsonl(eval_out, eval_rows)
    payload = {
        "total_rows": len(rows),
        "train_rows": len(train_rows),
        "eval_rows": len(eval_rows),
        "split_policy": "group_by_game_id; hold out one good-win game and one wolf-win game when available",
        "game_split": game_split,
        "train_file": str(train_out),
        "eval_file": str(eval_out),
    }
    report_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def run(sft_pretty: Path, train_out: Path, eval_out: Path, report_out: Path, checklist_out: Path) -> dict[str, Any]:
    rows = read_json(sft_pretty)
    if not isinstance(rows, list):
        raise ValueError(f"{sft_pretty} must be a JSON array")
    train_out.parent.mkdir(parents=True, exist_ok=True)
    checklist = generate_review_checklist(rows, checklist_out)
    split = split_rows(rows, train_out, eval_out, report_out)
    return {"status": "ok", "checklist": checklist, "split": split}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sft-pretty", default="data/sft/exports/wolflens_sft_bootstrap_v1.pretty.json")
    parser.add_argument("--train-out", default="data/sft/exports/wolflens_sft_bootstrap_v1_train.jsonl")
    parser.add_argument("--eval-out", default="data/sft/exports/wolflens_sft_bootstrap_v1_eval.jsonl")
    parser.add_argument("--split-report", default="data/sft/exports/wolflens_sft_bootstrap_v1_split_report.json")
    parser.add_argument("--checklist-out", default="data/sft/exports/wolflens_sft_bootstrap_v1_review_checklist.md")
    args = parser.parse_args()
    print(
        json.dumps(
            run(
                ROOT / args.sft_pretty,
                ROOT / args.train_out,
                ROOT / args.eval_out,
                ROOT / args.split_report,
                ROOT / args.checklist_out,
            ),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
