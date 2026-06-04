from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path
from typing import Any

try:
    from tools.curate_werewolf_data import (
        SFT_TEMPLATE,
        assess,
        case_to_sft,
        has_cause_key,
        read_jsonl,
        validate_public_game_text,
        validate_rule_alignment,
        write_jsonl,
    )
except ModuleNotFoundError:
    from curate_werewolf_data import (
        SFT_TEMPLATE,
        assess,
        case_to_sft,
        has_cause_key,
        read_jsonl,
        validate_public_game_text,
        validate_rule_alignment,
        write_jsonl,
    )


ROOT = Path(__file__).resolve().parents[1]
CURATION = ROOT / "data" / "curation"
SFT = ROOT / "data" / "sft"
CREATED_AT = "2026-06-02T00:00:00Z"
USAGE_NOTE = "仅保留公开来源索引与人工短备注；verified30 为原创公共局势重构，不复制网页、专栏或视频正文。"


VERIFICATION_SOURCES = [
    (
        "src_023",
        "盘一盘《PandaKill熊猫杀》第三季第一期",
        "https://movie.douban.com/review/13043588/",
        "forum_post",
        "公开全剧透复盘索引；页面按身份、夜晚和白天流程整理，适合参考验证字段设计。",
    ),
    (
        "src_024",
        "盘一盘《PandaKill熊猫杀》第三季第二期",
        "https://movie.douban.com/review/13043632/",
        "forum_post",
        "公开全剧透复盘索引；只记录 URL 和人工短备注，不复制正文。",
    ),
    (
        "src_025",
        "盘一盘《PandaKill熊猫杀》第三季第三期",
        "https://movie.douban.com/review/13043800/",
        "forum_post",
        "公开全剧透复盘索引；可参考身份表、出局顺序和赛后讨论组织方式。",
    ),
    (
        "src_026",
        "盘一盘《PandaKill熊猫杀》第三季第四期",
        "https://movie.douban.com/review/13044714/",
        "forum_post",
        "公开全剧透复盘索引；可参考完整过程记录结构。",
    ),
    (
        "src_027",
        "盘一盘《PandaKill熊猫杀》第三季第五期",
        "https://movie.douban.com/review/13044862/",
        "forum_post",
        "公开全剧透复盘索引；可参考身份与轮次交叉核对方式。",
    ),
    (
        "src_028",
        "盘一盘《PandaKill熊猫杀》第一季第九期",
        "https://movie.douban.com/review/8460080/",
        "forum_post",
        "公开全剧透复盘索引；只用于设计人工核验流程。",
    ),
    (
        "src_029",
        "JY 复盘 Pandakill 第四季第二期第二局",
        "https://www.bilibili.com/read/cv114677/",
        "web_article",
        "B站公开复盘专栏索引；默认人工浏览，只保留标题、URL 和短备注。",
    ),
    (
        "src_030",
        "狼人杀竞技场：从逻辑推理到心理博弈，全方位提升胜率秘籍",
        "https://news.17173.com/content/05312025/234420573.shtml",
        "web_article",
        "公开术语与复盘结构参考；不直接作为中文 SFT 对局。",
    ),
]


COMPLETE_IDENTITIES = {
    "case_001": {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "狼人", "P5": "守卫", "P6": "平民"},
    "case_002": {"P1": "狼人", "P2": "狼人", "P3": "预言家", "P4": "平民", "P5": "守卫", "P6": "平民"},
    "case_003": {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "狼人", "P5": "守卫", "P6": "平民"},
    "case_004": {
        "P1": "预言家", "P2": "狼人", "P3": "狼人", "P4": "平民", "P5": "女巫",
        "P6": "猎人", "P7": "平民", "P8": "狼人", "P9": "平民",
    },
    "case_005": {
        "P1": "平民", "P2": "预言家", "P3": "平民", "P4": "女巫", "P5": "狼人",
        "P6": "狼人", "P7": "狼人", "P8": "猎人", "P9": "平民",
    },
    "case_006": {
        "P1": "预言家", "P2": "平民", "P3": "平民", "P4": "猎人", "P5": "女巫",
        "P6": "狼人", "P7": "狼人", "P8": "狼人", "P9": "平民",
    },
    "case_007": {
        "P1": "猎人", "P2": "预言家", "P3": "狼人", "P4": "平民", "P5": "狼人", "P6": "平民",
        "P7": "女巫", "P8": "狼人", "P9": "平民", "P10": "平民", "P11": "守卫", "P12": "狼人",
    },
    "case_008": {
        "P1": "狼人", "P2": "猎人", "P3": "预言家", "P4": "狼人", "P5": "狼人", "P6": "平民",
        "P7": "平民", "P8": "平民", "P9": "女巫", "P10": "守卫", "P11": "狼人", "P12": "平民",
    },
    "case_009": {
        "P1": "预言家", "P2": "猎人", "P3": "狼人", "P4": "平民", "P5": "狼人", "P6": "平民",
        "P7": "守卫", "P8": "狼人", "P9": "女巫", "P10": "狼人", "P11": "平民", "P12": "平民",
    },
    "case_010": {
        "P1": "平民", "P2": "狼人", "P3": "预言家", "P4": "猎人", "P5": "女巫", "P6": "白狼王",
        "P7": "平民", "P8": "平民", "P9": "狼人", "P10": "平民", "P11": "狼人", "P12": "守卫",
    },
    "case_011": {
        "P1": "平民", "P2": "预言家", "P3": "狼人", "P4": "平民", "P5": "猎人", "P6": "女巫",
        "P7": "狼美人", "P8": "狼人", "P9": "骑士", "P10": "平民", "P11": "狼人", "P12": "平民",
    },
    "case_012": {
        "P1": "预言家", "P2": "平民", "P3": "狼人", "P4": "狼人", "P5": "女巫", "P6": "猎人",
        "P7": "石像鬼", "P8": "平民", "P9": "平民", "P10": "守墓人", "P11": "狼人", "P12": "平民",
    },
    "case_013": {
        "P1": "熊", "P2": "猎人", "P3": "平民", "P4": "狼人", "P5": "平民",
        "P6": "狼人", "P7": "狼人", "P8": "女巫", "P9": "平民",
    },
    "case_014": {
        "P1": "狼人", "P2": "预言家", "P3": "平民", "P4": "平民", "P5": "野孩子",
        "P6": "女巫", "P7": "狼人", "P8": "狼人", "P9": "平民", "P10": "猎人",
    },
    "case_015": {
        "P1": "守卫", "P2": "预言家", "P3": "狼人", "P4": "平民",
        "P5": "平民", "P6": "猎人", "P7": "狼人", "P8": "平民",
    },
}


HIDDEN_ACTIONS = {
    "case_001": [{"phase": "第一夜", "wolves_kill": "P5", "guard_protects": "P1"}],
    "case_002": [{"phase": "第一夜", "wolves_kill": "P3", "guard_protects": "P5"}],
    "case_003": [{"phase": "第一夜", "wolves_kill": "P1", "guard_protects": "P6"}],
    "case_004": [{"phase": "第一夜", "wolves_kill": "P1", "witch_action": "未使用解药"}],
    "case_005": [{"phase": "第一夜", "wolves_kill": "P4", "witch_action": "未使用解药"}],
    "case_006": [
        {"phase": "第零夜", "wolves_kill": "P9", "witch_action": "未使用解药"},
        {"phase": "第一夜", "wolves_kill": "P2"},
    ],
    "case_007": [{"phase": "第一夜", "wolves_kill": "P7", "guard_protects": "P2", "witch_action": "未使用解药"}],
    "case_008": [{"phase": "第一夜", "wolves_kill": "P9", "guard_protects": "P3", "witch_action": "未使用解药"}],
    "case_009": [{"phase": "第一夜", "wolves_kill": "P6", "guard_protects": "P1", "witch_action": "未使用解药"}],
    "case_010": [{"phase": "第一夜", "wolves_kill": "P10", "guard_protects": "P3", "witch_action": "未使用解药"}],
    "case_011": [{"phase": "第一夜", "wolves_kill": "P6", "witch_action": "未使用解药"}],
    "case_012": [{"phase": "第一夜", "wolves_kill": "P5", "witch_action": "未使用解药"}],
    "case_013": [{"phase": "第一夜", "wolves_kill": "P8", "witch_action": "未使用解药"}],
    "case_014": [{"phase": "第一夜", "wolves_kill": "P5", "witch_action": "未使用解药"}],
    "case_015": [{"phase": "第一夜", "wolves_kill": "P4", "guard_protects": "P2"}],
}


def extract_public_text(row: dict[str, Any]) -> str:
    content = str(row["messages"][1]["content"])
    marker = "【对局文本】\n"
    return content.split(marker, 1)[1] if marker in content else ""


def audit_row(row: dict[str, Any]) -> dict[str, Any]:
    meta = row["meta"]
    assistant = json.loads(row["messages"][2]["content"])
    players = [item for item in str(row["messages"][1]["content"]).split("【players】", 1)[1].split("\n", 1)[0].split(",") if item]
    identities = meta.get("hidden_truth_for_dataset_construction", {}).get("identities", {})
    public_text = extract_public_text(row)
    issues: list[str] = []
    suggestions: list[str] = []

    try:
        validate_public_game_text(public_text)
    except ValueError as exc:
        issues.append(str(exc))
        suggestions.append("把刀口、守护对象或真实身份移入 hidden_truth_for_dataset_construction。")
    try:
        validate_rule_alignment(public_text, assistant, bool(meta.get("has_sheriff")))
    except ValueError as exc:
        issues.append(str(exc))
        suggestions.append("按 has_sheriff 清理警长专属术语。")
    if has_cause_key(assistant):
        issues.append("assistant.content 出现禁用 cause 字段。")
        suggestions.append("统一改为 analysis 字段。")
    if not meta.get("board_config") or meta.get("win_condition") not in {"kill_side", "kill_all"}:
        issues.append("板子或胜利规则不完整。")
        suggestions.append("补充独立 board_config 和 win_condition。")
    if not isinstance(meta.get("has_sheriff"), bool):
        issues.append("警长规则不明确。")
        suggestions.append("补充布尔 has_sheriff。")
    if set(identities) != set(players):
        issues.append(f"身份真相不完整：已写 {len(identities)} / {len(players)} 个玩家身份。")
        suggestions.append("补齐全部玩家身份，并核对角色数量与板子配置。")
    blocks = ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary")
    if any(not assistant[name].get("evidence_refs") or len(assistant[name].get("advice", "")) < 12 for name in blocks):
        issues.append("建议块证据或操作建议偏空。")
        suggestions.append("补充具体票型、刀口、站边追问和下一轮动作。")

    hard_failure = any("hidden information" in issue or "cause" in issue or "警长" in issue for issue in issues)
    complete_truth = set(identities) == set(players)
    if hard_failure:
        grade, truth, ready, use = "C", "missing", False, "reject"
    elif complete_truth and not issues:
        grade, truth, ready, use = "A", "complete", True, "reasoning_verification"
    else:
        grade, truth, ready, use = "B", "partial", False, "style_alignment"
    return {
        "game_id": meta["game_id"],
        "selected_player": meta["selected_player"],
        "audit_grade": grade,
        "truth_completeness": truth,
        "verification_ready": ready,
        "dataset_use": use,
        "main_issues": issues,
        "fix_suggestions": suggestions,
    }


def write_audit() -> list[dict[str, Any]]:
    rows = read_jsonl(SFT / "wolflens_sft_candidates.jsonl")
    audit = [audit_row(row) for row in rows]
    write_jsonl(CURATION / "sft_candidate_audit.jsonl", audit)
    return audit


def enrich_sources_and_raw_notes() -> None:
    sources = read_jsonl(CURATION / "sources.jsonl")
    by_id = {row["source_id"]: row for row in sources}
    for source_id, title, url, source_type, note in VERIFICATION_SOURCES:
        by_id[source_id] = {
            "source_id": source_id,
            "title": title,
            "url": url,
            "source_type": source_type,
            "license_note": "公开页面索引；默认人工浏览，不抓取或复制长文。",
            "crawl_allowed": "manual_only",
            "expected_value": "reasoning_verification_reference",
            "notes": note,
            "source_usage_note": USAGE_NOTE,
        }
    write_jsonl(CURATION / "sources.jsonl", list(by_id.values()))

    raw_rows = read_jsonl(CURATION / "raw_texts.jsonl")
    preserved = [row for row in raw_rows if not str(row.get("raw_id", "")).startswith("verify_ref_")]
    for index, (source_id, title, url, _, note) in enumerate(VERIFICATION_SOURCES, start=1):
        text = f"来源索引人工短备注：{title}。{note} 只用于回头看身份表、轮次、票型和出局顺序如何组织；最终样本需原创改写。"
        preserved.append(
            {
                "raw_id": f"verify_ref_{index:03d}",
                "source_id": source_id,
                "title": title + "人工短备注",
                "text": text,
                "text_length": len(text),
                "source_type": "source_index_note",
                "created_at": CREATED_AT,
                "notes": "公开来源索引短备注，不含网页长文。",
                "source_url": url,
                "source_usage_note": USAGE_NOTE,
                "status": "ok",
            }
        )
    write_jsonl(CURATION / "raw_texts.jsonl", preserved)
    assess(
        argparse.Namespace(
            input=str(CURATION / "raw_texts.jsonl"),
            assessed_out=str(CURATION / "assessed_texts.jsonl"),
            candidates_out=str(CURATION / "reconstruction_candidates.jsonl"),
            rejected_out=str(CURATION / "rejected_texts.jsonl"),
        )
    )


def write_verified_case_notes() -> list[dict[str, Any]]:
    source_notes = {item[0]: item[2] for item in VERIFICATION_SOURCES}
    cases = read_jsonl(CURATION / "case_notes.jsonl")
    verified: list[dict[str, Any]] = []
    references = list(source_notes.values())
    for case in cases:
        item = deepcopy(case)
        case_id = item["case_id"]
        identities = COMPLETE_IDENTITIES[case_id]
        if set(identities) != set(item["players"]):
            raise ValueError(f"{case_id} complete identities do not match players")
        item["truth_completeness"] = "complete"
        item["verification_ready"] = True
        item["dataset_use"] = "reasoning_verification"
        item["verification_reference_urls"] = references[:3]
        item["hidden_truth_for_dataset_construction"] = {
            "identities": identities,
            "night_actions": HIDDEN_ACTIONS[case_id],
            "construction_method": "original_reconstruction_with_complete_hidden_truth",
            "verification_note": "隐藏真相仅供数据构造和推理答案验证；模型输入只包含 public_game_text。",
        }
        item["human_analysis_notes"] = (
            "verified30 原创公共局势重构。完整身份和隐藏夜间动作只放在隐藏字段；"
            "可用于验证模型是否基于公开证据给出克制、可追溯的建议。"
        )
        verified.append(item)
    write_jsonl(CURATION / "case_notes_verified30.jsonl", verified)
    return verified


def export_verified_sft() -> None:
    case_to_sft(
        argparse.Namespace(
            input=str(CURATION / "case_notes_verified30.jsonl"),
            out=str(SFT / "wolflens_sft_candidates_verified30.jsonl"),
            pretty_out=str(SFT / "wolflens_sft_candidates_verified30.pretty.json"),
            template=str(SFT_TEMPLATE),
        )
    )


def main() -> None:
    audit = write_audit()
    enrich_sources_and_raw_notes()
    verified = write_verified_case_notes()
    export_verified_sft()
    grades = {grade: sum(row["audit_grade"] == grade for row in audit) for grade in ("A", "B", "C")}
    print(f"audited {len(audit)} original candidate(s): {grades}")
    print(f"generated {len(verified)} verified case note(s) and {len(verified) * 2} verified SFT sample(s)")


if __name__ == "__main__":
    main()
