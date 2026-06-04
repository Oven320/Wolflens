from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.build_full_game_v2_records import example_from_game, public_text, write_json  # noqa: E402


SOURCE_DIR = ROOT / "data" / "games_bootstrap_v1"
GAMES_DIR = ROOT / "data" / "games_bootstrap_v2"
EXAMPLES_DIR = ROOT / "data" / "examples_bootstrap_v2"


OPENING_LINES = [
    "{actor} 先把自己的听感放低一点：昨晚公开结果不复杂，今天重点听谁能把怀疑顺序讲清楚。",
    "{actor} 说自己不急着抢结论，先看前置位有没有主动解释上一轮压力从哪里来的。",
    "{actor} 提醒大家先分清两件事：谁在给理由，谁只是在顺着场上声音接话。",
    "{actor} 先表水：自己前一轮的判断来自当时听到的发言，不是想躲在多数人后面。",
    "{actor} 说今天要多问 {focus}，因为这个位置被点到后一直没有把怀疑顺序排出来。",
    "{actor} 接着 {prev} 的话追问 {focus}：如果你觉得自己能站住，先说下一轮准备打谁。",
    "{actor} 认为 {prev} 的提醒有用，但不能只听态度，还要看每个人有没有补出具体理由。",
    "{actor} 说自己暂时把压力放在 {focus} 身上，理由是这个位置的回应比别人更绕。",
    "{actor} 要求后置位别只重复前面观点，至少说明自己保谁、怀疑谁、为什么。",
    "{actor} 做一轮收束：今天先处理解释最卡的位置，明天再回头看谁借这个点带节奏。",
]

LATER_DAY_LINES = [
    "{actor} 先回头看上一轮：自己当时的判断主要听发言完整度，现在要补看谁在压力起来后突然改口。",
    "{actor} 说昨晚公开死亡让场上少了一个能拉票型的人，今天更要把每个人上一轮的理由摊开。",
    "{actor} 接着 {prev} 的问题补充：别只看谁投到结果上，也要看谁在白天一直推不出理由。",
    "{actor} 反打 {focus}：你上一轮只说别人像狼，但没有解释为什么自己这票更干净。",
    "{actor} 解释自己的上一轮选择：当时更相信发言连续的人，现在会重点查谁在事后补理由。",
    "{actor} 说 {prev} 这段话有一点成立，但还缺对 {focus} 的直接追问，不能让焦点散掉。",
    "{actor} 把今天的任务说清楚：先让 {focus} 交代前后判断变化，再决定要不要换目标。",
    "{actor} 说自己不怕被反打，但反打的人要拿出具体句子，不能只说“感觉不好”。",
    "{actor} 认为好人这轮要少听口号，多听谁愿意把前一天的选择重新解释一遍。",
    "{actor} 最后收束：今天先压住最难自洽的位置，剩下的人明天按上一轮互动继续排。",
]

SHERIFF_LAST_LINES = [
    "{actor} 作为警长最后发言：今天先压 {focus}，理由是这个位置的解释最晚、也最没有把前后顺序接上。",
    "{actor} 作为警长收束：我不要求大家绝对定身份，但今天的主压力先放在 {focus}，明天回看跟随位。",
    "{actor} 作为警长把话说短：前面真正给出理由的人不多，{focus} 必须先承担这一轮压力。",
]

NO_SHERIFF_LAST_LINES = [
    "{actor} 末置位收束：今天别散票，先处理 {focus} 这个最难把话说圆的位置。",
    "{actor} 最后补一句：我会先压 {focus}，明天重点回看谁在这个压力点上突然变顺。",
    "{actor} 末置位提醒大家把理由留清楚，今天先从 {focus} 这个回应最卡的位置开始。",
]


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def focus_player(phase: dict[str, Any], alive: list[str]) -> str:
    if phase.get("exile"):
        return str(phase["exile"].get("player"))
    votes = phase.get("votes") or {}
    counts: dict[str, int] = {}
    for target in votes.values():
        counts[str(target)] = counts.get(str(target), 0) + 1
    if counts:
        return max(counts, key=lambda item: (counts[item], -int(item[1:])))
    return alive[-1] if alive else "P1"


def rewrite_day_speeches(game: dict[str, Any]) -> None:
    for phase in game.get("phases", []):
        if phase.get("phase_type") != "day":
            continue
        speeches = phase.get("speeches", [])
        if not speeches:
            continue
        phase_id = str(phase.get("phase_id", "D1"))
        focus = focus_player(phase, [str(player) for player in phase.get("alive_players_before", [])])
        day_index = int(re.sub(r"\D", "", phase_id) or "1")
        day_label = f"第{day_index}天"
        templates = OPENING_LINES if day_index == 1 else LATER_DAY_LINES
        rewritten: list[dict[str, Any]] = []
        for idx, speech in enumerate(speeches):
            actor = str(speech.get("actor"))
            prev = str(speeches[idx - 1].get("actor")) if idx else "前置位"
            order_note = f"{day_label}第{idx + 1}位"
            if idx == len(speeches) - 1:
                if game.get("has_sheriff") and phase.get("sheriff_player") == actor:
                    text = SHERIFF_LAST_LINES[(day_index + int(actor[1:])) % len(SHERIFF_LAST_LINES)]
                else:
                    text = NO_SHERIFF_LAST_LINES[(day_index + int(actor[1:])) % len(NO_SHERIFF_LAST_LINES)]
            else:
                text = templates[(idx + day_index + int(actor[1:])) % len(templates)]
            if actor == focus:
                if day_index == 1:
                    text = "{actor} 被点到后表水：自己不是没有态度，只是前置位信息少；现在愿意先给出两个怀疑顺序并接受后置位追问。"
                else:
                    text = "{actor} 回应上一轮压力：自己当时选择不够果断，但不是为了躲票，今天会把怀疑顺序和理由补完整。"
            rendered = text.format(actor=actor, prev=prev, focus=focus)
            rendered += f"（{order_note}，这轮先把自己的理由留清楚。）"
            speech["speech_summary"] = rendered
            rewritten.append(speech)
        phase["speeches"] = rewritten


def convert_game(game: dict[str, Any]) -> dict[str, Any]:
    game = json.loads(json.dumps(game, ensure_ascii=False))
    game["game_id"] = game["game_id"].replace("boot_v1_", "boot_v2_")
    game["schema_version"] = "wolflens_bootstrap_game_v2"
    game["source_truth_level"] = "rule_simulated_full_game"
    game["source_type"] = "rule_simulated_full_game"
    game["source_title"] = "bootstrap_v2 规则模拟完整对局"
    game["source_usage_note"] = (
        "S0 rule-simulated full GameRecord for annotation preparation only; "
        "not a real human full-game transcript and not final gold data."
    )
    game["is_real_game"] = False
    game["is_rule_simulated"] = True
    game["human_realism_reviewed"] = False
    game["usable_for_training"] = False
    game["usable_for_annotation"] = True
    game["simulation_policy"] = (
        "规则约束模拟：身份、夜间动作、死亡、发言顺序、投票和胜负由结构化规则构造；"
        "发言只作为人工标注上下文，不声称来自真实玩家逐字记录。"
    )
    game["title"] = str(game.get("title", "")).replace("S0规则模拟", "S0规则模拟v2")
    rewrite_day_speeches(game)
    game["public_text"] = public_text(game["phases"])
    for phase in game.get("phases", []):
        if phase.get("game_result"):
            phase["game_result"]["source_truth_level"] = game["source_truth_level"]
    return game


def main() -> None:
    games = [convert_game(read_json(path)) for path in sorted(SOURCE_DIR.glob("*.json"))]
    if len(games) != 10:
        raise ValueError(f"expected 10 source games, found {len(games)}")
    for game in games:
        write_json(GAMES_DIR / f"{game['game_id']}.json", game)
        example = example_from_game(game)
        example["schema_version"] = "wolflens_example_bootstrap_v2"
        write_json(EXAMPLES_DIR / f"{game['game_id']}.json", example)
    winners: dict[str, int] = {}
    for game in games:
        winner = str((game.get("game_result") or {}).get("winner", "unknown"))
        winners[winner] = winners.get(winner, 0) + 1
    print(json.dumps({"status": "ok", "games": len(games), "winners": winners, "games_dir": str(GAMES_DIR), "examples_dir": str(EXAMPLES_DIR)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
