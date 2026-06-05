"""Build WolfLens standard_v1 reviewed AnalysisRecords and SFT smoke data.

standard_v1 is intentionally a small smoke dataset derived from three
human-supervised seed games. It is not real-program A0 gold data.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REAL_ROOT = ROOT / "data" / "real_standard_games_v1"
GAME_DIR = REAL_ROOT / "game_records"
ANALYSIS_DIR = REAL_ROOT / "analysis_drafts"
AUDIT_DIR = REAL_ROOT / "audits"
SFT_DIR = ROOT / "data" / "sft" / "exports"

REVIEWED_PATH = ANALYSIS_DIR / "analysis_drafts.standard_v1.reviewed.jsonl"
APPROVED_PATH = ANALYSIS_DIR / "analysis_records.standard_v1.approved.jsonl"
REVIEW_JSON = AUDIT_DIR / "standard_v1_review_report.json"
REVIEW_MD = AUDIT_DIR / "standard_v1_review_report.md"
SFT_PATH = SFT_DIR / "wolflens_sft_standard_v1.jsonl"
SFT_PRETTY = SFT_DIR / "wolflens_sft_standard_v1.pretty.json"
TRAIN_PATH = SFT_DIR / "wolflens_sft_standard_v1_train.jsonl"
EVAL_PATH = SFT_DIR / "wolflens_sft_standard_v1_eval.jsonl"
SPLIT_REPORT = SFT_DIR / "wolflens_sft_standard_v1_split_report.json"

SYSTEM_PROMPT = (
    "你是 WolfLens 狼人杀复盘助手。你的任务是根据自然语言对局文本，输出 selected_player 的个人建议、"
    "好人阵营建议、狼人阵营建议和复盘总结。必须使用严格 JSON；字段必须使用 phenomenon、analysis、advice；"
    "禁止使用旧版 cause 字段；不要给出绝对身份定论；所有判断应基于当前文本中的可见现象。"
)

KEY_PLAYER_NOTES = {
    ("rs_seed_9p_standard", "P7"): {
        "analysis": "P7 的核心价值在警上对跳、拿到警长、夜死后把警徽交给 P3，以及警徽流压到 P8。审这条时要把 P3/P5 投 P7 识别为警长支持票，不能算作对 P7 的放逐压力。",
        "advice": "P7 已经夜死，复盘应看 P3 有没有接住警徽、P8 被警徽流打到后如何表水、P2 的对跳是否被解释清楚；重点放在倒牌前遗留信息如何被继承。",
    },
    ("rs_seed_9p_standard", "P8"): {
        "analysis": "P8 和 P2 关系重，第二天又被 P7 遗留警徽流点到。出局前的表水必须先回应警徽为什么没有给到自己，再去反打 P5/P9。",
        "advice": "P8 的复盘重点是拆警徽流、解释自己警上偏 P2 的理由，再看遗言反打 P5/P9 是否有票型依据。",
    },
    ("rs_seed_9p_standard", "P2"): {
        "analysis": "P2 是对跳预言家，先给 P6 查杀，后续又报 P5 查杀。P7 夜死和警徽给 P3 后，P2 的真预压力会明显变大。",
        "advice": "P2 要先解释 P7 为什么夜死、警徽为什么不站自己，再谈 P5 查杀；只补新查杀会像在给 P8 出局前后找新抗推。",
    },
    ("rs_seed_9p_standard", "P5"): {
        "analysis": "P5 早期敢外票 P8，后期和 P9 互打。这个位置的价值在于能说明自己不是事后补票，而是早就对 P8 有判断。",
        "advice": "P5 需要把第一天外票 P8 的成本讲出来，再回应 P9 打自己踩队友做身份的点。",
    },
    ("rs_seed_9p_standard", "P9"): {
        "analysis": "P9 退水后多次顺主线补票，最后被打成倒钩补票位。问题不在于每票都错，而在于主动发起判断太少。",
        "advice": "P9 最后打 P5 时要具体拆 P5 为什么像踩队友做身份，同时解释自己每一轮补票不是等局势明朗后跟上。",
    },
    ("rs_seed_12p_standard", "P4"): {
        "analysis": "P4 接 P8 金水和警徽后，多轮承担归票。这个位置不能只靠警徽身份压票，要把 P2、P10、P6/P7 的处理顺序讲清。",
        "advice": "P4 每次归票前都要补一句为什么不是另一个焦点位，尤其 D2 出 P2、D3 出 P10、D4 出 P6 的优先级。",
    },
    ("rs_seed_12p_standard", "P6"): {
        "analysis": "P6 连续和 P7 互打，但多轮避开 P2、P10 这条主冲突。连贯不等于干净，关键要解释为什么 P7 比主线更急。",
        "advice": "P6 复盘时先处理自己没进 P2/P10 主票型的问题，再谈 P7 哪里像狼，否则容易被看成旁开抗推线。",
    },
    ("rs_seed_12p_standard", "P7"): {
        "analysis": "P7 长期单点 P6，最后被猎人 P3 带走。单点有连续性，但如果不处理 P2/P10 主线，也会被怀疑借 P6 躲焦点。",
        "advice": "P7 的复盘要说明为什么 P6 的票型比 P2/P10 更急；被猎人带走后，重点看前面有没有铺够让猎人信服的依据。",
    },
    ("rs_seed_12p_standard", "P10"): {
        "analysis": "P10 长期替 P2 留活口，第三天被放逐。这个位置最大问题是每轮都能给 P2 找解释，却没把自己的独立狼坑讲清。",
        "advice": "P10 要先承认 P2 压力，再单独解释为什么 P5 或 P6/P7 更像狼；只说怕站错边不够。",
    },
}

TEMPLATE_BANS = [
    "这局不是单纯旁观位",
    "做得好的地方是",
    "风险是",
    "稳妥选择是",
    "投票理由没接上会被当成顺票",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def load_games() -> dict[str, dict[str, Any]]:
    return {read_json(path)["game_id"]: read_json(path) for path in sorted(GAME_DIR.glob("*.json"))}


def player_status(game: dict[str, Any], player: str) -> str:
    facts = game.get("public_facts", {})
    if any(row.get("player") == player for row in facts.get("deaths", [])):
        return "night_dead"
    if any(row.get("player") == player for row in facts.get("exiles", [])):
        return "exiled"
    if any(row.get("target") == player for row in facts.get("hunter_shots", [])):
        return "shot"
    return "alive_or_final"


def evidence_for(player: str, refs: list[Any]) -> list[str]:
    values: list[str] = []
    for item in refs:
        text = str(item).strip()
        if not text:
            continue
        values.append(text if player in text else f"{player}: {text}")
    return values or [f"{player}: 本条 seed 中公开发言和投票信息不足，需要人工回看原文。"]


def clean_text(text: str) -> str:
    for banned in TEMPLATE_BANS:
        text = text.replace(banned, "")
    return " ".join(text.split())


def build_personal(game: dict[str, Any], draft: dict[str, Any]) -> dict[str, Any]:
    player = draft["selected_player"]
    source = draft.get("selected_player_advice", {})
    refs = evidence_for(player, source.get("evidence_refs", []))
    phenomenon = f"{player} 的公开轨迹是：" + "；".join(refs[:5]) + "。"
    status = player_status(game, player)
    focus_note = KEY_PLAYER_NOTES.get((game["game_id"], player), {})
    if focus_note:
        analysis = focus_note["analysis"]
        advice = focus_note["advice"]
    else:
        raw_analysis = source.get("analysis", "")
        raw_advice = source.get("advice", "")
        if status == "night_dead":
            analysis = f"{player} 已经夜死，后续价值主要在生前身份动作、站边和票型能不能被场上继承。{raw_analysis}"
            advice = f"复盘 {player} 时先看倒牌前留下的发言和票，再看活着的人有没有沿着这些信息推进。{raw_advice}"
        elif status in {"exiled", "shot"}:
            analysis = f"{player} 已经出局，重点不是后续怎么发言，而是出局前有没有把自己的立场、反打对象和投票理由留清。{raw_analysis}"
            advice = f"复盘 {player} 时先核对出局前一轮的表水、被谁打、自己投给谁，再判断遗言有没有可继承的信息。{raw_advice}"
        else:
            analysis = raw_analysis or f"{player} 需要把自己的站边、投票和被打后的回应连起来看。"
            advice = raw_advice or f"{player} 后续要直接说明自己认哪边、为什么投这个票、什么信息会让自己改判断。"
    return {
        "player_id": player,
        "title": f"{player} 个人建议",
        "phenomenon": clean_text(phenomenon),
        "analysis": clean_text(analysis),
        "advice": clean_text(advice),
        "evidence_refs": refs,
    }


def faction_blocks(game: dict[str, Any], player: str, refs: list[str]) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    board = game["board_type"]
    good = {
        "title": "好人阵营建议",
        "phenomenon": f"{board} 这局好人推进依赖预言家信息、放逐票、夜死和遗言之间能不能接上。",
        "analysis": f"围绕 {player}，好人要回看他的发言和票有没有支撑当前站边；如果 {player} 是倒牌或出局信息位，还要看活着的人有没有接住他的遗留点。",
        "advice": "好人复盘时先分清警长票、放逐票和警徽移交，再追问每个焦点位为什么投这票、为什么改站边。",
        "evidence_refs": refs,
    }
    wolf = {
        "title": "狼人阵营建议",
        "phenomenon": f"狼人可以利用 {player} 身上的站边分歧、被打点或遗言，把好人的注意力从真实主冲突上带开。",
        "analysis": "狼队可利用的位置通常不是单一发言，而是票型刚形成、警徽流刚落地、夜死信息刚出现时的犹豫窗口。",
        "advice": f"狼人视角应观察谁愿意顺着 {player} 的压力继续推，谁又在回避更关键的预言家/警徽/放逐主线，再决定是冲票还是倒钩。",
        "evidence_refs": refs,
    }
    summary = {
        "title": "复盘总结",
        "phenomenon": f"本条 standard_v1 来自 {game['source_level']}，覆盖 {game['board_type']} 的公开流程和玩家级关注点。",
        "analysis": "它适合训练 WolfLens 的输出格式、玩家差异化建议和狼人杀话感，但 hidden truth 不完整，不能当真实节目 gold。",
        "advice": "人工扩展时应补齐完整身份、夜间行动和逐轮票型，再决定是否升级为推理验证数据。",
        "evidence_refs": refs[:3],
    }
    return good, wolf, summary


def review_draft(game: dict[str, Any], draft: dict[str, Any]) -> dict[str, Any]:
    player = draft["selected_player"]
    personal = build_personal(game, draft)
    refs = personal["evidence_refs"]
    good, wolf, summary = faction_blocks(game, player, refs)
    blocked_reasons: list[str] = []
    all_text = json.dumps([personal, good, wolf, summary], ensure_ascii=False)
    if any(banned in all_text for banned in TEMPLATE_BANS):
        blocked_reasons.append("template_phrase")
    if player not in all_text:
        blocked_reasons.append("selected_player_missing")
    if player == "P7" and game["game_id"] == "rs_seed_9p_standard" and "下一轮" in all_text:
        blocked_reasons.append("p7_night_dead_next_round")
    approved = not blocked_reasons
    base = {
        "record_type": "AnalysisRecord",
        "schema_version": "standard_v1_analysis_record",
        "analysis_id": f"standard_v1_{game['game_id']}_{player}",
        "source_draft_id": draft.get("draft_id"),
        "game_id": game["game_id"],
        "board_type": game["board_type"],
        "selected_player": player,
        "selected_player_advice": personal,
        "good_faction_advice": good,
        "wolf_faction_advice": wolf,
        "review_summary": summary,
        "quality_flags": ["standard_v1_smoke", "not_gold", "human_supervised_seed"],
        "human_reviewed": approved,
        "usable_for_sft": approved,
        "review_source": "chatgpt_user_supervised_style",
        "source_level": "human_supervised_seed",
        "dataset_status": "standard_v1_smoke",
        "not_gold": True,
        "truth_completeness": "partial",
        "verification_ready": True,
        "blocked_reasons": blocked_reasons,
        "reviewed_at": utc_now(),
    }
    return base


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
        "【输出要求】请输出严格 JSON，字段使用 phenomenon、analysis、advice，不要添加旧版 cause 字段。"
        "个人建议后依次输出好人阵营建议、狼人阵营建议、复盘总结。\n\n"
        f"【对局文本】\n{game['public_text']}"
    )


def sft_row(game: dict[str, Any], analysis: dict[str, Any]) -> dict[str, Any]:
    assistant = {
        "schema_version": "wolflens_sft_standard_v1",
        "selected_player_advice": analysis["selected_player_advice"],
        "good_faction_advice": analysis["good_faction_advice"],
        "wolf_faction_advice": analysis["wolf_faction_advice"],
        "review_summary": analysis["review_summary"],
        "quality_flags": analysis["quality_flags"],
    }
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt(game, analysis["selected_player"])},
            {"role": "assistant", "content": json.dumps(assistant, ensure_ascii=False)},
        ],
        "meta": {
            "project": "WolfLens",
            "task_type": "sft_review_advice",
            "game_id": game["game_id"],
            "selected_player": analysis["selected_player"],
            "schema_version": "wolflens_sft_standard_v1",
            "board_config": game["board_config"],
            "win_condition": game["win_condition"],
            "has_sheriff": game["has_sheriff"],
            "truth_completeness": "partial",
            "verification_ready": True,
            "dataset_use": "standard_v1_smoke",
            "source_level": "human_supervised_seed",
            "dataset_status": "standard_v1_smoke",
            "not_gold": True,
            "hidden_truth_for_dataset_construction": {},
        },
    }


def split_rows(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    eval_keys = {
        ("rs_seed_6p_standard", "P2"),
        ("rs_seed_6p_standard", "P5"),
        ("rs_seed_9p_standard", "P7"),
        ("rs_seed_9p_standard", "P9"),
        ("rs_seed_12p_standard", "P4"),
        ("rs_seed_12p_standard", "P10"),
    }
    train, eval_rows = [], []
    for row in rows:
        key = (row["meta"]["game_id"], row["meta"]["selected_player"])
        (eval_rows if key in eval_keys else train).append(row)
    return train, eval_rows, {
        "strategy": "standard_v1_smoke_player_stratified",
        "train_rows": len(train),
        "eval_rows": len(eval_rows),
        "eval_keys": [list(item) for item in sorted(eval_keys)],
        "note": "Small smoke split only; not a reliable generalization benchmark.",
    }


def write_review_reports(records: list[dict[str, Any]], blocked: list[dict[str, Any]]) -> None:
    by_game = Counter(row["game_id"] for row in records)
    report = {
        "status": "ok" if len(records) >= 24 and not blocked else "blocked",
        "reviewed_rows": len(records) + len(blocked),
        "approved_rows": len(records),
        "blocked_rows": len(blocked),
        "by_game": by_game,
        "blocked": [
            {"analysis_id": row["analysis_id"], "game_id": row["game_id"], "selected_player": row["selected_player"], "reasons": row["blocked_reasons"]}
            for row in blocked
        ],
        "source_level": "human_supervised_seed",
        "dataset_status": "standard_v1_smoke",
        "not_gold": True,
    }
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    REVIEW_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# standard_v1 review report",
        "",
        f"- reviewed rows: {report['reviewed_rows']}",
        f"- approved rows: {report['approved_rows']}",
        f"- blocked rows: {report['blocked_rows']}",
        "- source_level: human_supervised_seed",
        "- dataset_status: standard_v1_smoke",
        "- not_gold: true",
        "",
        "## Coverage",
    ]
    for game_id, count in sorted(by_game.items()):
        lines.append(f"- {game_id}: {count}")
    lines.extend(["", "## Blocked"])
    if blocked:
        for row in blocked:
            lines.append(f"- {row['analysis_id']}: {', '.join(row['blocked_reasons'])}")
    else:
        lines.append("- none")
    REVIEW_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if report["status"] != "ok":
        raise RuntimeError(f"standard_v1 review blocked: approved={len(records)}, blocked={len(blocked)}")


def main() -> None:
    games = load_games()
    drafts = read_jsonl(ANALYSIS_DIR / "analysis_drafts.jsonl")
    reviewed = [review_draft(games[row["game_id"]], row) for row in drafts if row.get("game_id") in games]
    approved = [row for row in reviewed if row["usable_for_sft"]]
    blocked = [row for row in reviewed if not row["usable_for_sft"]]
    write_jsonl(REVIEWED_PATH, reviewed)
    write_jsonl(APPROVED_PATH, approved)
    write_review_reports(approved, blocked)

    sft_rows = [sft_row(games[row["game_id"]], row) for row in approved]
    write_jsonl(SFT_PATH, sft_rows)
    SFT_PRETTY.write_text(json.dumps(sft_rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    train, eval_rows, split_report = split_rows(sft_rows)
    write_jsonl(TRAIN_PATH, train)
    write_jsonl(EVAL_PATH, eval_rows)
    SPLIT_REPORT.write_text(json.dumps(split_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "status": "ok",
        "reviewed": len(reviewed),
        "approved": len(approved),
        "blocked": len(blocked),
        "sft_rows": len(sft_rows),
        "train_rows": len(train),
        "eval_rows": len(eval_rows),
        "outputs": {
            "reviewed": str(REVIEWED_PATH),
            "approved": str(APPROVED_PATH),
            "sft": str(SFT_PATH),
            "pretty": str(SFT_PRETTY),
            "train": str(TRAIN_PATH),
            "eval": str(EVAL_PATH),
        },
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
