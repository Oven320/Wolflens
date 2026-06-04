from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.build_gold_v1_records import build_gold, example_from_game, write_json  # noqa: E402


GAMES_DIR = ROOT / "data" / "games_simulated_v1"
EXAMPLES_DIR = ROOT / "data" / "examples_simulated_v1"
ANALYSIS_DIR = ROOT / "data" / "analysis_simulated_v1"
TEACHER_PROMPTS = ANALYSIS_DIR / "teacher_prompts.jsonl"
MANUAL_DRAFTS = ANALYSIS_DIR / "manual_draft_analysis.jsonl"

SYSTEM_PROMPT = (
    "你是 WolfLens 狼人杀复盘标注助手。只基于给定 GameRecord 的公共信息和证据引用，"
    "生成 selected_player 的 AnalysisRecord 草稿。不要输出 cause 字段。"
)


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def visible_refs(game: dict[str, Any], player: str) -> list[str]:
    refs: list[str] = []
    for phase in game.get("phases", []):
        phase_id = phase.get("phase_id")
        if phase.get("phase_type") == "day":
            for speech in phase.get("speeches", []):
                actor = speech.get("actor")
                if actor == player or player in speech.get("speech_summary", ""):
                    refs.append(f"{phase_id}:speech:{actor}")
            for voter, target in phase.get("votes", {}).items():
                if voter == player or target == player:
                    refs.append(f"{phase_id}:vote:{voter}->{target}")
            if (phase.get("exile") or {}).get("player") == player:
                refs.append(f"{phase_id}:exile:{player}")
        for death in phase.get("public_deaths", []):
            if death.get("player") == player:
                refs.append(f"{phase_id}:death:{player}")
    return refs[:6]


def selected_players(game: dict[str, Any]) -> list[str]:
    identities = game.get("hidden_truth", {}).get("identities", {})
    priority_roles = ("预言家", "白狼王", "狼人", "女巫", "猎人", "守卫")
    chosen: list[str] = []
    for role in priority_roles:
        for player, player_role in identities.items():
            if role in str(player_role) and player not in chosen:
                chosen.append(player)
                break
    for player in game.get("players", []):
        if len(chosen) >= 3:
            break
        if player not in chosen:
            chosen.append(player)
    return chosen[:3]


def analysis_for(game: dict[str, Any], player: str) -> dict[str, Any]:
    refs = visible_refs(game, player)
    if not refs:
        refs = [f"{game['phases'][0]['phase_id']}:public_event"]
    role = game.get("hidden_truth", {}).get("identities", {}).get(player, "未知")
    winner = game.get("game_result", {}).get("winner", "unknown")
    wolf_side_hint = "刀口和抗推节奏" if game.get("win_condition") == "kill_all" else "屠边收益和神民边压力"
    return {
        "analysis_id": f"analysis_{game['game_id']}_{player}",
        "game_id": game["game_id"],
        "selected_player": player,
        "visible_until_phase": "END",
        "source_truth_level": game["source_truth_level"],
        "teacher_generated": False,
        "teacher_model": None,
        "evidence_refs": refs,
        "selected_player_advice": {
            "phenomenon": f"{player} 在本局的关键公共行为集中在发言、投票或出局节点，身份配置中其模拟底牌为{role}。",
            "analysis": f"{player} 的复盘重点应落在自己公开说过什么、投向谁、是否回应了场上的主要追问，而不是事后用真实身份倒推。",
            "advice": f"{player} 下次要把自己的怀疑顺序说清楚：先说明认谁、打谁，再解释为什么这个投票或站边在当时信息下成立。",
        },
        "good_faction_advice": {
            "phenomenon": "好人阵营需要把跳身份、站边、票型和夜间公开死亡串起来看。",
            "analysis": "对好人来说，关键是区分当时可见信息和事后真相，尤其要追问每个投票位的理由是否和发言一致。",
            "advice": "好人应围绕发言矛盾、投票动机和死亡收益逐个追问，不要只因为某人声音大或归票早就直接跟票。",
        },
        "wolf_faction_advice": {
            "phenomenon": f"狼人阵营可以利用公共冲突制造抗推，并围绕{wolf_side_hint}安排节奏。",
            "analysis": "狼人收益来自把好人注意力固定在单一冲突上，同时用刀口打断能串联关系的人。",
            "advice": "狼人应让一名玩家承担主线压力，另一名玩家控制跟票和倒钩距离，夜晚优先处理能复盘票型的人。",
        },
        "review_summary": {
            "phenomenon": f"本局结果为{winner}胜，公共过程包含身份争夺、投票出局、夜间死亡和最终胜负。",
            "analysis": "复盘应先按阶段看当时信息，再看后续票型、刀口和出局是否验证了前面的站边。",
            "advice": "先审第一天核心冲突，再审中后期谁借势归票，最后把死亡顺序和胜负条件连起来看。",
        },
        "quality": {
            "evidence_grounded": True,
            "human_reviewed": False,
            "usable_for_sft": False,
            "manual_draft": True,
            "review_note": "No teacher API or human reviewer was available in this run.",
        },
    }


def teacher_prompt(game: dict[str, Any], player: str) -> dict[str, Any]:
    return {
        "prompt_id": f"teacher_prompt_{game['game_id']}_{player}",
        "game_id": game["game_id"],
        "selected_player": player,
        "teacher_generated": False,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "task": "draft_analysis_record",
                        "game_id": game["game_id"],
                        "selected_player": player,
                        "board_config": game["board_config"],
                        "win_condition": game["win_condition"],
                        "has_sheriff": game["has_sheriff"],
                        "public_text": game["public_text"],
                        "evidence_refs": visible_refs(game, player),
                    },
                    ensure_ascii=False,
                ),
            },
        ],
    }


def convert_to_s0(game: dict[str, Any]) -> dict[str, Any]:
    game = json.loads(json.dumps(game, ensure_ascii=False))
    game["game_id"] = game["game_id"].replace("gold_v1_", "sim_v1_")
    game["schema_version"] = "wolflens_rule_simulated_game_v1"
    game["source_truth_level"] = "rule_simulated_full_game"
    game["is_real_game"] = False
    game["is_rule_simulated"] = True
    game["simulation_policy"] = (
        "Rule-constrained deterministic simulation: identities, deaths, votes, speech order, "
        "win condition, and public text are generated from structured facts and then verified. "
        "This record does not claim to be a real human game."
    )
    game["human_realism_reviewed"] = False
    game["usable_for_training"] = True
    game["usable_for_eval"] = False
    game["source_type"] = "rule_simulated_full_game"
    game["source_usage_note"] = "S0 rule-simulated full game for pipeline/SFT format experiments; not real-world gold."
    game["title"] = game["title"].replace("gold版", "S0规则模拟")
    for phase in game.get("phases", []):
        if phase.get("game_result"):
            phase["game_result"]["source_truth_level"] = game["source_truth_level"]
    return game


def main() -> None:
    games = [convert_to_s0(game) for game in build_gold()]
    analysis_rows: list[dict[str, Any]] = []
    prompt_rows: list[dict[str, Any]] = []
    for game in games:
        write_json(GAMES_DIR / f"{game['game_id']}.json", game)
        write_json(EXAMPLES_DIR / f"{game['game_id']}.json", example_from_game(game))
        for player in selected_players(game):
            analysis = analysis_for(game, player)
            analysis_rows.append(analysis)
            prompt_rows.append(teacher_prompt(game, player))
    write_jsonl(TEACHER_PROMPTS, prompt_rows)
    write_jsonl(MANUAL_DRAFTS, analysis_rows)
    print(
        json.dumps(
            {
                "status": "ok",
                "games": len(games),
                "analysis_drafts": len(analysis_rows),
                "games_dir": str(GAMES_DIR),
                "examples_dir": str(EXAMPLES_DIR),
                "teacher_prompts": str(TEACHER_PROMPTS),
                "manual_drafts": str(MANUAL_DRAFTS),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
