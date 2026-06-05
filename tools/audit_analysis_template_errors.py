"""Detect repeated/template-like language in ReferenceAnalysisDraft rows."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path


BANNED_PHRASES = [
    "票落到 X 后，如果理由没接上，会被当成顺票或借势压人",
    "这张牌更像预言家、被点名、表水",
    "复盘时可以回到这条发言或动作核对",
    "下一轮先处理",
    "前面几个人的打点里",
    "提醒大家别急着裸推",
    "更关注谁在顺着场上压力走",
    "对关键追问没有给出可验证的回答",
    "进行分析",
    "该模块",
    "这局不是单纯旁观位",
    "D1首置位表达位",
    "做得好的地方是",
    "风险是",
    "稳妥选择是",
    "他至少说过",
    "公开记录是",
    "和 P1 直接相关",
    "少一点噪音，判断会更稳",
    "你先说站边的第一理由",
    "票落到 X 后，如果理由没接上",
    "狼队可以顺势把他包装成抗推位",
    "这张牌更像预言家、被点名、表水",
    "复盘时可以回到这条发言或动作核对",
]
BANNED_REGEXES = [
    re.compile(r"P(\d+)、P\1、P\1 已经给到压力"),
    re.compile(r"这张牌更像[^。]{0,20}预言家[^。]{0,20}被点名"),
]


def _iter_texts(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from _iter_texts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _iter_texts(item)
    elif isinstance(value, str):
        yield value


def _load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for index, line in enumerate(f, start=1):
            if line.strip():
                row = json.loads(line)
                row["_line"] = index
                rows.append(row)
    return rows


def _audit_row(row: dict) -> dict:
    text = "\n".join(_iter_texts(row))
    matches = []
    for phrase in BANNED_PHRASES:
        if phrase in text:
            matches.append({"type": "phrase", "pattern": phrase})
    for regex in BANNED_REGEXES:
        if regex.search(text):
            matches.append({"type": "regex", "pattern": regex.pattern})
    advice = row.get("selected_player_advice", {})
    selected = row.get("selected_player")
    if selected and selected not in "\n".join(_iter_texts(advice)):
        matches.append({"type": "selected_player", "pattern": "selected_player_missing_in_personal_advice"})
    return {
        "line": row.get("_line"),
        "draft_id": row.get("draft_id"),
        "game_id": row.get("game_id"),
        "selected_player": selected,
        "passed": not matches,
        "matches": matches,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    rows = _load_jsonl(Path(args.input))
    audits = [_audit_row(row) for row in rows]
    report = {
        "status": "ok" if all(row["passed"] for row in audits) else "failed",
        "total_rows": len(audits),
        "passed_rows": sum(1 for row in audits if row["passed"]),
        "blocked_rows": sum(1 for row in audits if not row["passed"]),
        "matches_by_type": Counter(match["type"] for row in audits for match in row["matches"]),
        "rows": audits,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    if report["status"] != "ok":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
