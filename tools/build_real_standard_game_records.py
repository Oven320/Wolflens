"""Build conservative standard-game GameRecords and analysis drafts.

The output is a pretraining review layer, not a formal SFT export. Only the
three local human-supervised seed cases are promoted to GameRecord candidates;
external leads stay blocked until manually extracted.
"""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path("data/real_standard_games_v1")
SEED_SOURCE = Path("data/eval_cases_human_style_v1")
SEED_DIR = ROOT / "seed_cases"
GAME_DIR = ROOT / "game_records"
ANALYSIS_DIR = ROOT / "analysis_drafts"
EXPORT_DIR = ROOT / "exports_pretrain_check"
SOURCES_PATH = ROOT / "sources" / "sources_real_standard_v1.jsonl"


CASE_TO_BOARD = {
    "case_6p_standard": "6p_standard",
    "case_9p_standard": "9p_standard",
    "case_12p_standard": "12p_standard",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _phase_type(phase_id: str) -> str:
    if phase_id == "END":
        return "game_end"
    if phase_id.startswith("N"):
        return "night"
    if phase_id.startswith("D"):
        return "day"
    if phase_id.startswith("VOTE"):
        return "vote"
    if phase_id.startswith("LW"):
        return "last_words"
    if phase_id.startswith("SHERIFF"):
        return "sheriff_election"
    if "HUNTER" in phase_id:
        return "skill"
    return "public_event"


def _compact_reference_summary(markdown: str) -> str:
    lines = [line.strip() for line in markdown.splitlines() if line.strip()]
    selected = [line for line in lines if not line.startswith("#")][:8]
    return "\n".join(selected)


def _make_game_record(case_dir: Path) -> dict:
    case_id = case_dir.name
    facts = _load_json(case_dir / "expected_key_facts.json")
    focus = _load_json(case_dir / "expected_player_focus.json")
    public_text = _read_text(case_dir / "input.txt")
    reference_analysis = _read_text(case_dir / "reference_analysis.md")
    game_id = f"rs_seed_{case_id.removeprefix('case_')}"
    phase_records = [
        {
            "phase_id": phase_id,
            "phase_type": _phase_type(phase_id),
            "public_summary": phase_id,
        }
        for phase_id in facts["phase_order"]
    ]
    return {
        "record_type": "GameRecord",
        "schema_version": "real_standard_games_v1",
        "game_id": game_id,
        "source_level": "human_supervised_seed",
        "source_ids": [f"seed_{case_id}"],
        "source_case_id": case_id,
        "board_type": CASE_TO_BOARD[case_id],
        "board_config": facts["board_config"],
        "win_condition": facts["win_condition"],
        "has_sheriff": facts["has_sheriff"],
        "players": facts["players"],
        "player_count": len(facts["players"]),
        "public_text": public_text,
        "phases": phase_records,
        "public_facts": {
            "phase_order": facts["phase_order"],
            "sheriff_election": facts.get("sheriff_election", {}),
            "sheriff_transfers": facts.get("sheriff_transfers", []),
            "prophet_claims": facts.get("prophet_claims", []),
            "exiles": facts.get("exiles", []),
            "deaths": facts.get("deaths", []),
            "hunter_shots": facts.get("hunter_shots", []),
            "key_votes": facts.get("key_votes", []),
        },
        "reference_assets": {
            "input_path": str(case_dir / "input.txt"),
            "expected_key_facts_path": str(case_dir / "expected_key_facts.json"),
            "expected_player_focus_path": str(case_dir / "expected_player_focus.json"),
            "reference_analysis_path": str(case_dir / "reference_analysis.md"),
            "reference_analysis_excerpt": _compact_reference_summary(reference_analysis),
        },
        "expected_player_focus": focus,
        "truth_completeness": "partial",
        "complete_hidden_truth_available": False,
        "human_reviewed": True,
        "usable_for_pretrain_check": True,
        "usable_for_sft": False,
        "dataset_use": "pretrain_human_review_seed",
        "known_limitations": [
            "Seed is human supervised and useful for output review, but does not include complete hidden night actions or full role table.",
            "Do not treat as real full gold reasoning data without further hidden-truth reconstruction.",
        ],
        "created_at": _now(),
    }


def _draft_for_player(game: dict, player_id: str, focus: dict) -> dict:
    actions = focus.get("core_actions", [])
    focus_type = "、".join(focus.get("focus_type", [])[:3]) or "本局发言/票型位"
    action_text = "；".join(actions[:4]) if actions else f"{player_id} 的公开动作较少"
    good_text = "；".join(focus.get("good_points", [])[:2]) or "有可回看的公开动作"
    risk_text = "；".join(focus.get("risks", [])[:2]) or "需要补清自己的发言和票型理由"
    advice_focus = focus.get("advice_focus") or f"围绕 {player_id} 自己的发言、投票和被打点复盘。"
    human_tone = focus.get("human_tone_reference") or f"{player_id} 需要把自己为什么这么投讲清楚。"
    dead = any(row.get("player") == player_id for row in game["public_facts"].get("deaths", []))
    exiled = any(row.get("player") == player_id for row in game["public_facts"].get("exiles", []))
    status_note = "已经倒牌/出局，建议只复盘生前遗留信息。" if dead or exiled else "仍按后续发言怎么补逻辑来审。"
    return {
        "record_type": "ReferenceAnalysisDraft",
        "schema_version": "real_standard_analysis_draft_v1",
        "draft_id": f"{game['game_id']}_{player_id}",
        "game_id": game["game_id"],
        "source_case_id": game["source_case_id"],
        "board_type": game["board_type"],
        "selected_player": player_id,
        "draft_source": "expected_player_focus_profile_rule_v1_hybrid",
        "selected_player_advice": {
            "title": f"{player_id} 复盘重点",
            "phenomenon": f"{player_id} 在这局属于{focus_type}，公开动作包括：{action_text}。",
            "analysis": f"可取处是：{good_text}。风险点是：{risk_text}。{status_note}",
            "advice": f"{player_id} 的人工审核建议先看这一点：{advice_focus} 话术可以接近：{human_tone}",
            "evidence_refs": actions,
        },
        "good_faction_advice": {
            "title": "好人阵营复盘重点",
            "phenomenon": "好人需要把预言家信息、死亡信息、放逐票和遗言连起来看。",
            "analysis": f"这条 seed 的关键玩家是 {player_id}，审核时要确认建议有没有回到他自己的公开动作，而不是套全局模板。",
            "advice": "人工审稿时优先核对站边理由、被打后的回应、以及每轮票和发言是否同向。",
            "evidence_refs": game["public_facts"].get("key_votes", []),
        },
        "wolf_faction_advice": {
            "title": "狼人阵营复盘重点",
            "phenomenon": "狼人可以利用好人对预言家、警徽流或放逐票的分歧制造抗推。",
            "analysis": f"围绕 {player_id} 的压力点，要看狼队是否有顺势推票、借遗言扩狼坑或淡化夜死信息。",
            "advice": "人工审稿时要确认狼人建议真的在谈狼队怎么利用局势，而不是写成好人提醒。",
            "evidence_refs": game["public_facts"].get("exiles", []),
        },
        "review_summary": {
            "title": "全局复盘",
            "phenomenon": f"{game['board_type']} seed 已有公开阶段、关键票型和胜负。",
            "analysis": "它适合检验 WolfLens 输出是否按玩家个体差异写建议，但隐藏真相不完整，不能当 full gold。",
            "advice": "进入训练前必须由人工补齐/确认完整身份和夜间行动，或明确只做风格与产品审核。",
            "evidence_refs": [game["reference_assets"]["expected_key_facts_path"]],
        },
        "quality_flags": ["needs_human_review", "not_full_gold"],
        "human_reviewed": False,
        "usable_for_sft": False,
        "usable_for_pretrain_check": True,
        "created_at": _now(),
    }


def _load_sources() -> list[dict]:
    if not SOURCES_PATH.exists():
        return []
    rows = []
    with SOURCES_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _blocked_from_sources(sources: list[dict]) -> list[dict]:
    blocked = []
    for row in sources:
        if row.get("usable_for_candidate"):
            continue
        blocked.append(
            {
                "record_type": "BlockedRecord",
                "source_id": row["source_id"],
                "title": row["title"],
                "board_scope": row.get("board_scope", []),
                "block_reason": "insufficient_structured_public_facts_for_game_record",
                "details": [
                    "No verified full player list, phase flow, votes, deaths, last words, and hidden truth is stored locally.",
                    "Manual extraction is required before this can become a GameRecord candidate.",
                ],
                "usage_note": row.get("usage_note", ""),
            }
        )
    return blocked


def main() -> None:
    for path in [SEED_DIR, GAME_DIR, ANALYSIS_DIR, EXPORT_DIR]:
        path.mkdir(parents=True, exist_ok=True)

    games: list[dict] = []
    drafts: list[dict] = []
    for case_id in ["case_6p_standard", "case_9p_standard", "case_12p_standard"]:
        src = SEED_SOURCE / case_id
        dst = SEED_DIR / case_id
        if src.exists():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        game = _make_game_record(dst)
        games.append(game)
        (GAME_DIR / f"{game['game_id']}.json").write_text(json.dumps(game, ensure_ascii=False, indent=2), encoding="utf-8")
        for player_id, focus in game["expected_player_focus"].items():
            drafts.append(_draft_for_player(game, player_id, focus))

    drafts_path = ANALYSIS_DIR / "analysis_drafts.jsonl"
    with drafts_path.open("w", encoding="utf-8") as f:
        for draft in drafts:
            f.write(json.dumps(draft, ensure_ascii=False) + "\n")

    blocked = _blocked_from_sources(_load_sources())
    blocked_path = EXPORT_DIR / "blocked_records.jsonl"
    with blocked_path.open("w", encoding="utf-8") as f:
        for row in blocked:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    report = {
        "status": "ok",
        "game_records": len(games),
        "analysis_drafts": len(drafts),
        "blocked_records": len(blocked),
        "game_records_dir": str(GAME_DIR),
        "analysis_drafts_path": str(drafts_path),
        "blocked_records_path": str(blocked_path),
    }
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
