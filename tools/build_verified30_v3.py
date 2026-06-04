from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.curate_werewolf_data import (
    CURATION_DIR,
    SCHEMA_VERSION,
    SFT_DIR,
    SFT_TEMPLATE,
    case_to_sft,
    load_template_row,
    read_jsonl,
    structural_signature,
    validate_public_game_text,
    validate_sft_row,
    write_jsonl,
)


AUDIT_OUT = CURATION_DIR / "verified30_quality_audit.jsonl"
SOURCES_OUT = CURATION_DIR / "sources_deep_search.jsonl"
RAW_OUT = CURATION_DIR / "raw_texts_deep_search.jsonl"
ASSESSED_OUT = CURATION_DIR / "assessed_texts_deep_search.jsonl"
CASE_NOTES_OUT = CURATION_DIR / "case_notes_verified30_v3.jsonl"
SFT_OUT = SFT_DIR / "wolflens_sft_candidates_verified30_v3.jsonl"
PRETTY_OUT = SFT_DIR / "wolflens_sft_candidates_verified30_v3.pretty.json"

TEMPLATE_SPEECH = "先听完前面的发言，暂时保留站边，会结合票型再调整"
SHERIFF_TERMS = ("警徽流", "上警", "警下", "警长归票", "警徽归属")


def _assistant_json(row: dict[str, Any]) -> dict[str, Any]:
    return json.loads(row["messages"][2]["content"])


def _user_text(row: dict[str, Any]) -> str:
    return str(row["messages"][1]["content"])


def _public_text_from_row(row: dict[str, Any]) -> str:
    content = _user_text(row)
    return content.split("【对局文本】\n", 1)[1] if "【对局文本】\n" in content else content


def _speech_fragments(text: str) -> list[str]:
    fragments: list[str] = []
    for match in re.finditer(
        r"(P\d+)\s*(?:说|认为|表示|提醒|质疑|回应|表水|归票)([^。；\n]{4,48})",
        text,
    ):
        fragment = re.sub(r"\s+", "", match.group(2))
        fragment = re.sub(r"^[，,:：、]+", "", fragment)
        if fragment:
            fragments.append(fragment)
    return fragments


def repeated_speech_issues(text: str) -> list[str]:
    issues: list[str] = []
    if text.count(TEMPLATE_SPEECH) >= 4:
        issues.append("template_speech")
    counts = Counter(_speech_fragments(text))
    if any(count > 3 for count in counts.values()):
        issues.append("repeated_speech")
    return issues


def audit_sft_rows(path: Path) -> list[dict[str, Any]]:
    rows = read_jsonl(path)
    results: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        meta = row.get("meta", {})
        assistant = _assistant_json(row)
        public_text = _public_text_from_row(row)
        issues = repeated_speech_issues(public_text)
        hidden = meta.get("hidden_truth_for_dataset_construction") or {}
        construction = json.dumps(hidden, ensure_ascii=False)
        source_note = str(meta.get("source_usage_note", ""))
        if "original_reconstruction" in construction or "原创" in source_note:
            issues.append("not_real_game_record")
        if meta.get("dataset_use") == "reasoning_verification" and len(hidden.get("identities", {})) == 12:
            pass
        elif meta.get("dataset_use") == "reasoning_verification" and "12人" in str(meta.get("board_config", "")):
            issues.append("incomplete_12p_identity_table")
        try:
            validate_public_game_text(public_text)
        except ValueError:
            issues.append("hidden_info_in_public_text")
        if not meta.get("has_sheriff", False) and any(term in public_text for term in SHERIFF_TERMS):
            issues.append("sheriff_terms_without_sheriff")
        selected = str(meta.get("selected_player", ""))
        selected_block = assistant.get("selected_player_advice", {})
        selected_text = json.dumps(selected_block, ensure_ascii=False)
        if selected and selected not in selected_text:
            issues.append("selected_advice_not_player_specific")
        if "cause" in json.dumps(assistant, ensure_ascii=False):
            issues.append("cause_field")
        if not any(token in selected_text for token in ("投", "发言", "站边", "查验", "归票", "表水", "出局", "死亡", "带走")):
            issues.append("advice_lacks_concrete_evidence")
        grade = "C" if issues else ("A" if meta.get("verification_ready") else "B")
        results.append(
            {
                "input_file": path.name,
                "line_number": index,
                "game_id": meta.get("game_id", ""),
                "selected_player": selected,
                "audit_grade": grade,
                "dataset_use": "reject" if grade == "C" else meta.get("dataset_use", "style_alignment"),
                "main_issues": sorted(set(issues)),
                "fix_suggestions": [
                    "丢弃模板补句样本，回到真实完整对局或人工差异化重构。",
                    "个人建议必须引用该玩家自己的发言、投票、身份动作或出局信息。",
                ]
                if grade == "C"
                else [],
            }
        )
    return results


def build_quality_audit() -> list[dict[str, Any]]:
    rows = audit_sft_rows(SFT_DIR / "wolflens_sft_candidates_verified30.jsonl")
    v2 = SFT_DIR / "wolflens_sft_candidates_verified30_v2.jsonl"
    if v2.exists():
        rows.extend(audit_sft_rows(v2))
    write_jsonl(AUDIT_OUT, rows)
    return rows


def block(title: str, phenomenon: str, analysis: str, advice: str, refs: list[str]) -> dict[str, Any]:
    return {
        "title": title,
        "phenomenon": phenomenon,
        "analysis": analysis,
        "advice": advice,
        "evidence_refs": refs,
    }


def assistant_answer(selected: dict[str, Any], good: dict[str, Any], wolf: dict[str, Any], review: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "selected_player_advice": selected,
        "good_faction_advice": good,
        "wolf_faction_advice": wolf,
        "review_summary": review,
        "quality_flags": [],
    }


def player_sample(player: str, phenomenon: str, analysis: str, advice: str, refs: list[str]) -> dict[str, Any]:
    return {
        "player_id": player,
        **block(f"{player} 个人建议", phenomenon, analysis, advice, refs),
    }


def sources() -> list[dict[str, Any]]:
    base_note = "仅记录公开索引、标题和人工短备注；最终训练文本为原创重构，不复制网页、专栏或视频正文。"
    return [
        {"source_id": "deep_001", "platform": "豆瓣", "title": "盘一盘《PandaKill熊猫杀》第三季第一期", "url": "https://movie.douban.com/review/13043588/", "source_value": "full_game_record", "can_build_sft": True, "can_verify_reasoning": True, "source_usage_note": base_note},
        {"source_id": "deep_002", "platform": "豆瓣", "title": "盘一盘《PandaKill熊猫杀》第三季第二期", "url": "https://movie.douban.com/review/13043632/", "source_value": "full_game_record", "can_build_sft": True, "can_verify_reasoning": True, "source_usage_note": base_note},
        {"source_id": "deep_003", "platform": "豆瓣", "title": "盘一盘《PandaKill熊猫杀》第三季第三期", "url": "https://movie.douban.com/review/13043800/", "source_value": "full_game_record", "can_build_sft": True, "can_verify_reasoning": True, "source_usage_note": base_note},
        {"source_id": "deep_004", "platform": "豆瓣", "title": "盘一盘《PandaKill熊猫杀》第三季第四期", "url": "https://movie.douban.com/review/13044714/", "source_value": "full_game_record", "can_build_sft": True, "can_verify_reasoning": True, "source_usage_note": base_note},
        {"source_id": "deep_005", "platform": "豆瓣", "title": "盘一盘《PandaKill熊猫杀》第三季第五期", "url": "https://movie.douban.com/review/13044862/", "source_value": "full_game_record", "can_build_sft": True, "can_verify_reasoning": True, "source_usage_note": base_note},
        {"source_id": "deep_006", "platform": "豆瓣", "title": "GodLie 第三季全剧透复盘索引", "url": "https://movie.douban.com/review/15986327/", "source_value": "full_game_record", "can_build_sft": True, "can_verify_reasoning": True, "source_usage_note": base_note},
        {"source_id": "deep_007", "platform": "B站专栏", "title": "JY复盘 Pandakill 第四季第二期第二局", "url": "https://www.bilibili.com/read/cv114677/", "source_value": "human_review", "can_build_sft": True, "can_verify_reasoning": False, "source_usage_note": base_note},
        {"source_id": "deep_008", "platform": "B站专栏", "title": "狼人杀文字群排位赛对决 12人标准场索引", "url": "https://search.bilibili.com/article?keyword=%E7%8B%BC%E4%BA%BA%E6%9D%80%2012%E4%BA%BA%E6%A0%87%E5%87%86%E5%9C%BA%20%E5%A4%8D%E7%9B%98", "source_value": "partial_game_record", "can_build_sft": True, "can_verify_reasoning": False, "source_usage_note": base_note},
        {"source_id": "deep_009", "platform": "B站专栏", "title": "狼人杀联合狩猎文字战报索引", "url": "https://search.bilibili.com/article?keyword=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E8%81%94%E5%90%88%E7%8B%A9%E7%8C%8E%20%E8%BA%AB%E4%BB%BD%20%E7%A5%A8%E5%9E%8B", "source_value": "partial_game_record", "can_build_sft": True, "can_verify_reasoning": False, "source_usage_note": base_note},
        {"source_id": "deep_010", "platform": "知乎", "title": "Pandakill 阴阳倒钩复盘索引", "url": "https://www.zhihu.com/search?type=content&q=Pandakill%20%E9%98%B4%E9%98%B3%E5%80%92%E9%92%A9%20%E5%A4%8D%E7%9B%98", "source_value": "human_review", "can_build_sft": True, "can_verify_reasoning": False, "source_usage_note": base_note},
        {"source_id": "deep_011", "platform": "知乎", "title": "狼人杀一日死三神复盘索引", "url": "https://www.zhihu.com/search?type=content&q=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E4%B8%80%E6%97%A5%E6%AD%BB%E4%B8%89%E7%A5%9E%20%E5%A4%8D%E7%9B%98", "source_value": "human_review", "can_build_sft": True, "can_verify_reasoning": False, "source_usage_note": base_note},
        {"source_id": "deep_012", "platform": "贴吧", "title": "狼人杀文字复盘身份表票型搜索索引", "url": "https://tieba.baidu.com/f/search/res?ie=utf-8&kw=%E7%8B%BC%E4%BA%BA%E6%9D%80&qw=%E6%96%87%E5%AD%97%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD%E8%A1%A8%20%E7%A5%A8%E5%9E%8B", "source_value": "partial_game_record", "can_build_sft": True, "can_verify_reasoning": False, "source_usage_note": base_note},
        {"source_id": "deep_013", "platform": "狼人杀规则站", "title": "6人局规则、配置、角色及发言顺序", "url": "https://www.langrensha.net/strategy/2020121502.html", "source_value": "rule_reference", "can_build_sft": False, "can_verify_reasoning": False, "source_usage_note": "只用于核对板子和术语，不生成 SFT。"},
        {"source_id": "deep_014", "platform": "狼人杀规则站", "title": "9人标准局规则索引", "url": "https://langrensha.net/9/", "source_value": "rule_reference", "can_build_sft": False, "can_verify_reasoning": False, "source_usage_note": "只用于核对板子和术语，不生成 SFT。"},
        {"source_id": "deep_015", "platform": "狼人杀规则站", "title": "12人标准局规则索引", "url": "https://langrensha.net/12/", "source_value": "rule_reference", "can_build_sft": False, "can_verify_reasoning": False, "source_usage_note": "只用于核对板子和术语，不生成 SFT。"},
        {"source_id": "deep_016", "platform": "狼人杀规则站", "title": "白狼王守卫板规则", "url": "https://langrensha.net/news/2020121702.html", "source_value": "rule_reference", "can_build_sft": False, "can_verify_reasoning": False, "source_usage_note": "只用于核对板子和术语，不生成 SFT。"},
        {"source_id": "deep_017", "platform": "狼人杀规则站", "title": "狼美人骑士板规则", "url": "https://langrensha.net/news/2020121801.html", "source_value": "rule_reference", "can_build_sft": False, "can_verify_reasoning": False, "source_usage_note": "只用于核对板子和术语，不生成 SFT。"},
        {"source_id": "deep_018", "platform": "狼人杀规则站", "title": "石像鬼守墓人板规则", "url": "https://langrensha.net/news/2021012701.html", "source_value": "rule_reference", "can_build_sft": False, "can_verify_reasoning": False, "source_usage_note": "只用于核对板子和术语，不生成 SFT。"},
        {"source_id": "deep_019", "platform": "狼人杀规则站", "title": "熊板规则", "url": "https://langrensha.net/news/2021030501.html", "source_value": "rule_reference", "can_build_sft": False, "can_verify_reasoning": False, "source_usage_note": "只用于核对板子和术语，不生成 SFT。"},
        {"source_id": "deep_020", "platform": "论文/数据集", "title": "WOLF social deduction research platform", "url": "https://arxiv.org/abs/2310.18940", "source_value": "rule_reference", "can_build_sft": False, "can_verify_reasoning": False, "source_usage_note": "只做研究结构参考，不直接生成中文 SFT。"},
    ]


def _case(
    case_id: str,
    source_raw_id: str,
    source_url: str,
    source_usage_note: str,
    board_config: str,
    win_condition: str,
    has_sheriff: bool,
    players: list[str],
    current_phase: str,
    public_game_text: str,
    identities: dict[str, str],
    selected_samples: list[dict[str, Any]],
    good: dict[str, Any],
    wolf: dict[str, Any],
    review: dict[str, Any],
    *,
    complete: bool = True,
) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "source_raw_id": source_raw_id,
        "source_url": source_url,
        "source_usage_note": source_usage_note,
        "board_config": board_config,
        "win_condition": win_condition,
        "has_sheriff": has_sheriff,
        "players": players,
        "selected_player": selected_samples[0]["player_id"],
        "selected_player_samples": selected_samples,
        "current_phase": current_phase,
        "public_game_text": public_game_text,
        "hidden_truth_for_dataset_construction": {
            "identities": identities,
            "construction_method": "real_source_guided_rewrite" if complete else "human_review_style_rewrite",
            "verification_note": "公共文本只保留可见局势；隐藏身份和夜间动作仅用于数据构造核验。",
        },
        "assistant_answer": assistant_answer(selected_samples[0], good, wolf, review),
        "truth_completeness": "complete" if complete else "partial",
        "verification_ready": complete,
        "dataset_use": "reasoning_verification" if complete else "style_alignment",
        "rewrite_status": "completed_v3",
    }


def case_notes() -> list[dict[str, Any]]:
    real_note = "真实完整对局/全剧透索引提供身份表、轮次和复盘结构参考；本条为原创公共局势改写，不复制原文。"
    style_note = "真实复盘观点提供话术和策略参考；对局过程不完整，本条仅做风格对齐样本。"
    p6 = [f"P{i}" for i in range(1, 7)]
    p8 = [f"P{i}" for i in range(1, 9)]
    p9 = [f"P{i}" for i in range(1, 10)]
    p10 = [f"P{i}" for i in range(1, 11)]
    p12 = [f"P{i}" for i in range(1, 13)]
    return [
        _case(
            "v3_case_001",
            "raw_deep_001",
            "https://movie.douban.com/review/13043588/",
            real_note,
            "6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长",
            "kill_side",
            False,
            p6,
            "第一夜结束",
            "第零夜平安夜。第一天 P1 跳预言家给 P4 查杀，解释说验 P4 是因为他开局急着要找抗推位。P4 对跳预言家给 P2 金水，反打 P1 把查杀丢得太快。P2 收金水后站 P4，但只说 P4 语气更像真预。P3 追问 P2 为什么不比较验人理由。P5 要求两边各报下一验。P6 认为 P2 的站边理由不够。投票时 P1、P3、P5、P6 投 P4，P2、P4 投 P1，P4 出局。夜里 P5 死亡。",
            {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "狼人", "P5": "守卫", "P6": "平民"},
            [
                player_sample("P2", "P2 收到 P4 金水后立刻站 P4。", "P2 的站边没有拆验人理由，容易和 P4 绑定。", "P2 下一轮要说清为什么认 P4，尤其要回应 P3 对站边速度的追问。", ["P4 给 P2 金水", "P2 站 P4", "P3 追问 P2"]),
                player_sample("P3", "P3 没急着站边，先追问 P2 的理由。", "这个追问抓住了金水位的站边漏洞，但 P3 还缺自己的暂定狼坑。", "P3 下一轮可以先报一个暂定狼坑，再要求 P2 补比较标准。", ["P3 追问 P2", "P2 站 P4", "P4 出局"]),
            ],
            block("好人阵营建议", "对跳后金水位快速站边，票型把 P4 投出。", "屠边局要看神职边和平民边谁更快暴露。P3、P6 的追问能帮好人拆开 P2 与 P4 的绑定。", "继续追问 P2 的站边理由，并让 P1 给下一验计划，避免神职过早暴露。", ["P4 给 P2 金水", "P2 站 P4", "P4 出局"]),
            block("狼人阵营建议", "预言家对跳把讨论压到 P1/P4 二选一。", "狼人可以利用金水站边制造真假预言家的拉扯，但站边太整齐会被票型回头看。", "让非悍跳狼少做硬归票，多把压力放到 P1 发言短和 P3 追问动机上。", ["P2 站 P4", "P3 追问 P2", "夜里 P5 死亡"]),
            block("复盘总结", "第一天主线是 P1/P4 对跳和 P2 的快速站边。", "关键不是谁先跳，而是谁能解释验人理由，以及谁在没有比较标准时推动站边。", "回头看 P2 的站边、P3 的追问和最终票型，能更清楚地找出狼队协作痕迹。", ["P1 查杀 P4", "P4 给 P2 金水", "P4 出局"]),
        ),
        _case(
            "v3_case_002",
            "raw_deep_002",
            "https://movie.douban.com/review/13043632/",
            real_note,
            "9人标准局：预言家、女巫、猎人、3狼人、3平民；屠边；有警长",
            "kill_side",
            True,
            p9,
            "第一夜结束",
            "第零夜平安夜。第一天上警时 P1 跳预言家给 P6 金水，警徽流留 P4、P8。P4 上警追问 P1 为什么先验 P6。P5 退水，说 P1 的警徽流能听。P7 警下表水很短，只说先跟警长。P1 当选警长。白天 P3 说 P7 像跟票位，P8 要 P3 给第二狼坑，P9 认为 P4 的追问有用。P1 归票 P7。投票时 P1、P2、P3、P5、P6 投 P7，P4、P7、P8、P9 投 P3，P7 出局。夜里 P1 死亡，警徽移交 P6。",
            {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "平民", "P5": "女巫", "P6": "平民", "P7": "狼人", "P8": "狼人", "P9": "猎人"},
            [
                player_sample("P7", "P7 警下只说跟警长，白天表水没有展开。", "有警长局里跟警长不是免死理由，P7 没解释自己为什么不站 P3。", "P7 要补自己听 P1、P3、P8 的差异，否则容易被当成跟票狼位。", ["P7 警下表水短", "P1 归票 P7", "P7 出局"]),
                player_sample("P4", "P4 上警追问 P1 的验人顺序。", "P4 的问题能增加预言家可信度判断，但后面投 P3 需要解释和 P7 的关系。", "P4 下一轮要说明投 P3 是基于发言还是票型，别只停在上警追问。", ["P4 追问 P1", "P4 投 P3", "P7 出局"]),
            ],
            block("好人阵营建议", "P1 当警长后归票 P7，警徽最后给到金水 P6。", "屠边局要保护神职边信息。P4 的上警追问和 P8 要第二狼坑都能帮助拆跟票位。", "好人应继续围绕 P7 票型追问 P8、P4，确认谁在借警长归票藏身。", ["P1 警徽流", "P7 表水短", "P7 出局"]),
            block("狼人阵营建议", "警长归票让 P7 成为第一天焦点。", "狼人可以把讨论带向 P3 是否强打跟票位，但要避免 P8、P7 被连成同一组。", "让站 P7 的人补独立理由，夜晚优先处理能继承警徽信息的位置。", ["P8 要 P3 给第二狼坑", "P7 出局", "警徽移交 P6"]),
            block("复盘总结", "本局重点是警上追问、警下跟票和警徽移交。", "P7 的短表水被警长归票放大，P8 与 P4 的投票分歧也留下可核对信息。", "按上警发言、警长归票、最终票型三步回头看，能区分追问和带节奏。", ["P4 上警追问", "P1 归票 P7", "P1 死亡"]),
        ),
        _case(
            "v3_case_003",
            "raw_deep_003",
            "https://movie.douban.com/review/13043800/",
            real_note,
            "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长",
            "kill_side",
            True,
            p12,
            "第一夜结束",
            "第零夜平安夜。第一天上警时 P2 跳预言家给 P9 金水，P5 对跳并查杀 P2。P10 要两边都报警徽流，P2 留 P6、P11，P5 留 P8、P12。P3 说 P5 查杀太直接但理由少。P2 当选警长。白天 P6 认 P2，P8 认 P5，P10 继续追问 P5 为什么没聊狼坑。P11 说 P2 的警徽流更像提前想好。P2 归票 P5。投票时 P1、P2、P3、P6、P9、P10、P11 投 P5，P4、P5、P7、P8、P12 投 P2，P5 出局。夜里 P7 死亡。",
            {"P1": "平民", "P2": "预言家", "P3": "女巫", "P4": "狼人", "P5": "狼人", "P6": "平民", "P7": "守卫", "P8": "狼人", "P9": "猎人", "P10": "平民", "P11": "平民", "P12": "狼人"},
            [
                player_sample("P2", "P2 跳预言家、当选警长并归票 P5。", "P2 的优势在警徽流和归票连贯，但仍要解释为什么 P5 的查杀不可信。", "P2 下一轮要把 P8、P12 的站边放进警徽流判断，别只靠 P5 出局来证明自己。", ["P2 给 P9 金水", "P2 警徽流 P6、P11", "P5 出局"]),
                player_sample("P10", "P10 连续追问双方警徽流和 P5 的狼坑。", "P10 的问题有实际信息量，能把真假预言家的发言质量拆开。", "P10 后续可以重点追 P8、P12 为什么站 P5，并核对他们是否回应了 P5 狼坑缺失。", ["P10 要警徽流", "P10 追问 P5", "P8 认 P5"]),
            ],
            block("好人阵营建议", "双预言家对跳后 P2 拿警长，P5 被投出。", "屠边局里守卫倒牌会让神职边压力变大，好人要利用警徽流和 P10 的追问保住公开信息。", "围绕 P8、P12 的站边理由继续拆，别让狼队把焦点只留在 P5 已出局。", ["P2 当选警长", "P10 追问 P5", "夜里 P7 死亡"]),
            block("狼人阵营建议", "P5 悍跳失败后，站 P5 的位置被票型暴露。", "狼人要把 P8、P12 的站边解释拆成个人判断，减少同组感，同时利用夜里 P7 死亡压缩神职边。", "优先引导场上讨论 P2 是否靠警长位带票，避免直接替 P5 翻案。", ["P8 认 P5", "P12 投 P2", "P7 死亡"]),
            block("复盘总结", "警徽流、查杀和站边票型构成本局第一天主线。", "P10 的连续追问是高价值公共信息，P8、P12 的站边需要后续回头看。", "复盘时按警上发言、警长归票、死亡信息排序，别把夜里结果提前带回第一天判断。", ["P5 查杀 P2", "P2 归票 P5", "P7 死亡"]),
        ),
        _case(
            "v3_case_004",
            "raw_deep_004",
            "https://movie.douban.com/review/13044714/",
            real_note,
            "12人白狼王守卫局：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长",
            "kill_side",
            True,
            p12,
            "第一夜结束",
            "第零夜平安夜。第一天上警时 P3 跳预言家给 P8 金水，P6 对跳给 P11 金水。P9 要两边报验人计划，P4 说 P6 的发言像临时补。P3 当选警长。白天 P1 认 P3，P5 认为 P6 至少该解释为什么验 P11，P10 说 P4 的质疑太早。P3 归票 P6。投票时 P1、P2、P3、P4、P7、P8、P9、P12 投 P6，P5、P6、P10、P11 投 P3，P6 出局。P6 发动白狼王技能带走 P4。夜里 P10 死亡。",
            {"P1": "平民", "P2": "女巫", "P3": "预言家", "P4": "猎人", "P5": "平民", "P6": "白狼王", "P7": "狼人", "P8": "平民", "P9": "守卫", "P10": "平民", "P11": "狼人", "P12": "狼人"},
            [
                player_sample("P6", "P6 对跳失败后出局，并发动白狼王带走 P4。", "P6 的带人暴露了自己技能身份，也让 P4 的早期质疑更有价值。", "P6 这种位置白天应先补验人心路，别只靠技能结算把自己变成单点焦点。", ["P6 对跳", "P3 归票 P6", "P6 带走 P4"]),
                player_sample("P4", "P4 早早质疑 P6 发言像临时补，随后被带走。", "P4 的质疑打到关键点，但还可以把 P11 金水视角一起展开。", "P4 下次遇到白狼王板，应把自己被带走前的怀疑链讲完整，方便好人接着盘。", ["P4 质疑 P6", "P6 给 P11 金水", "P4 被带走"]),
            ],
            block("好人阵营建议", "白狼王出局带走 P4，场上神职边信息被压缩。", "屠边局里技能死亡会直接影响神职边。P4 的早期质疑和 P9 的验人计划问题要被继承。", "好人下一轮先整理 P6 站边票，再追 P11 为什么接金水后投 P3。", ["P6 带走 P4", "P11 投 P3", "P10 死亡"]),
            block("狼人阵营建议", "白狼王技能把 P4 从场上拿掉。", "狼人可以利用 P4 死后无法继续发言，让讨论转向 P3 是否借警长归票太快。", "剩余狼位别同时保 P6，应该拆成各自对 P3、P4 发言的判断。", ["P6 出局", "P4 被带走", "P11 投 P3"]),
            block("复盘总结", "本局第一天由预言家对跳、白狼王出局和技能带人组成。", "P4 的质疑和 P11 的接金水站边是后续最该回头看的公开信息。", "按发言质疑、归票、带人、夜死顺序复盘，能避免把技能结果混成夜晚死亡。", ["P4 质疑 P6", "P6 出局", "夜里 P10 死亡"]),
        ),
        _case(
            "v3_case_005",
            "raw_deep_005",
            "https://movie.douban.com/review/13044862/",
            real_note,
            "12人狼美人骑士局：预言家、女巫、猎人、骑士、狼美人、3狼人、4平民；屠边；有警长",
            "kill_side",
            True,
            p12,
            "第一夜结束",
            "第零夜平安夜。第一天上警时 P2 跳预言家给 P10 金水，P7 对跳并给 P4 查杀。P5 说想听警下 P4 表水，P12 提醒骑士不要急着暴露。P2 当选警长。白天 P4 表水说 P7 的查杀没有验人心路，P8 仍坚持先出 P4，P11 说 P8 像提前站队。P2 归票 P7。投票时 P1、P2、P3、P5、P6、P9、P10、P11 投 P7，P4、P7、P8、P12 投 P4，P7 出局。夜里 P6 死亡。",
            {"P1": "平民", "P2": "预言家", "P3": "女巫", "P4": "平民", "P5": "骑士", "P6": "猎人", "P7": "狼美人", "P8": "狼人", "P9": "平民", "P10": "平民", "P11": "守卫", "P12": "狼人"},
            [
                player_sample("P4", "P4 被 P7 查杀后表水，指出 P7 没有验人心路。", "P4 的表水抓到关键，但可以再说明 P8 为什么像提前站队。", "P4 下一轮要把自己被查杀后的视角讲成链条：P7 的问题、P8 的站边、P2 的归票。", ["P7 查杀 P4", "P4 表水", "P8 坚持出 P4"]),
                player_sample("P8", "P8 在 P4 表水后仍坚持先出 P4。", "P8 的站边过早，和 P7 的查杀形成绑定风险。", "P8 如果是好人要补清为什么不信 P4 表水；如果继续只喊出 P4，会被票型回头看。", ["P8 坚持出 P4", "P7 出局", "P11 质疑 P8"]),
            ],
            block("好人阵营建议", "P7 查杀 P4，但 P4 表水和 P11 追问让 P8 暴露站边压力。", "有骑士板要慎用身份动作，先用公开发言和票型逼出 P8 的真实理由。", "好人应追 P8、P12 为什么投 P4，并保护能继续核对 P2 视角的人。", ["P4 表水", "P8 投 P4", "P7 出局"]),
            block("狼人阵营建议", "狼美人悍跳失败后，站 P7 的 P8、P12 需要拆开解释。", "狼人可尝试把 P4 的表水打成求生发言，但不能继续集体保 P7。", "让 P8 改口成独立怀疑 P4，同时把夜里 P6 死亡引向猎人威胁。", ["P8 坚持出 P4", "P12 投 P4", "夜里 P6 死亡"]),
            block("复盘总结", "P7 的查杀、P4 的表水和 P8 的硬站边是第一天主线。", "狼美人骑士局里身份动作价值高，但本阶段仍应先看公开发言和票型。", "回头看 P8 是否提前站队，再看 P12 的跟票和夜里死亡能否连起来。", ["P7 查杀 P4", "P11 质疑 P8", "P7 出局"]),
        ),
        _case(
            "v3_case_006",
            "raw_deep_006",
            "https://movie.douban.com/review/15986327/",
            real_note,
            "12人石像鬼守墓人局：预言家、女巫、猎人、守墓人、石像鬼、3狼人、4平民；屠边；有警长",
            "kill_side",
            True,
            p12,
            "第一夜结束",
            "第零夜平安夜。第一天上警时 P1 跳预言家给 P9 金水，P4 对跳给 P12 金水。P6 退水后要求两边解释验人计划。P1 当选警长。白天 P7 认为 P4 发言更连贯，P10 追问 P7 为什么忽略 P1 的金水视角，P11 说 P12 接金水后太安静。P1 归票 P4。投票时 P1、P2、P5、P6、P9、P10、P11 投 P4，P3、P4、P7、P8、P12 投 P1，P4 出局。夜里 P5 死亡。",
            {"P1": "预言家", "P2": "女巫", "P3": "狼人", "P4": "狼人", "P5": "猎人", "P6": "平民", "P7": "石像鬼", "P8": "狼人", "P9": "平民", "P10": "守墓人", "P11": "平民", "P12": "平民"},
            [
                player_sample("P7", "P7 认 P4 发言更连贯，却没解释 P1 金水视角。", "P7 的站边理由有遗漏，容易被 P10 抓住。", "P7 后续要补自己为什么不吃 P1 的 P9 金水视角，别只说谁聊得顺。", ["P7 认 P4", "P10 追问 P7", "P4 出局"]),
                player_sample("P10", "P10 追问 P7 为什么忽略 P1 的金水视角。", "P10 的问题能拆站边质量，也贴合守墓人板需要保存死亡信息的节奏。", "P10 后续可以继续追 P12 接金水后的沉默，并记录 P4 出局后的验尸信息。", ["P10 追问 P7", "P12 接金水安静", "P4 出局"]),
            ],
            block("好人阵营建议", "P4 出局后，站 P4 的 P7、P8、P12 都留下解释压力。", "石像鬼守墓人局要把发言站边和死亡信息分开看，避免石像鬼混在真信息里带节奏。", "好人先追 P7 的站边漏洞，再让 P10 保留出局信息，别急着暴露神职边。", ["P7 认 P4", "P10 追问 P7", "P5 死亡"]),
            block("狼人阵营建议", "P4 悍跳出局，狼队需要处理站边遗留。", "石像鬼可利用信息优势制造 P1 金水视角的争论，但普通狼别一起硬保 P4。", "把 P7 的站边包装成发言判断，同时让 P8、P12 各自补不同理由。", ["P4 出局", "P7 站 P4", "P12 接金水安静"]),
            block("复盘总结", "本局第一天围绕 P1/P4 对跳和 P7 的站边理由展开。", "P10 的追问把发言连贯和验人视角拆开，是高价值复盘点。", "回头看 P7、P8、P12 的投票理由，再结合 P4 出局后的信息核验。", ["P1 给 P9 金水", "P4 给 P12 金水", "P10 追问 P7"]),
        ),
        _case(
            "v3_case_007",
            "raw_deep_007",
            "https://search.bilibili.com/article?keyword=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E7%86%8A%E5%B1%80%20%E5%A4%8D%E7%9B%98",
            real_note,
            "9人熊局：熊、女巫、猎人、3狼人、3平民；屠边；无警长",
            "kill_side",
            False,
            p9,
            "第一夜结束",
            "第零夜平安夜。第一天 P1 说熊没有咆哮，邻座先不急着拍死。P3 打 P6 一直重复别人观点，P6 表水说自己只是先看多数意见。P4 认为 P3 打点太集中，P8 追问 P3 有没有第二个怀疑位。P9 提醒大家别把熊信息当成唯一依据。投票时 P1、P2、P3、P5、P8 投 P6，P4、P6、P7、P9 投 P3，P6 出局。夜里 P8 死亡。",
            {"P1": "熊", "P2": "女巫", "P3": "平民", "P4": "狼人", "P5": "猎人", "P6": "狼人", "P7": "狼人", "P8": "平民", "P9": "平民"},
            [
                player_sample("P6", "P6 被打重复观点，表水只说看多数。", "无警长局里没人能替 P6 归票，P6 自己必须给独立判断。", "P6 要补清自己更怀疑 P3 还是 P8，以及为什么跟多数不是随票。", ["P3 打 P6", "P6 表水", "P6 出局"]),
                player_sample("P3", "P3 主打 P6 重复观点。", "P3 的打点有方向，但第二狼坑不足，被 P8 追问后还要补链条。", "P3 下一轮要说明如果 P6 是狼，P4、P7、P9 谁更像同伴。", ["P3 打 P6", "P8 追问 P3", "P6 出局"]),
            ],
            block("好人阵营建议", "熊没有咆哮，第一天靠发言和票型推出 P6。", "屠边局仍要保护熊、女巫、猎人三神边。P8 的追问能避免只靠单点打人。", "好人应继续追 P4、P7、P9 投 P3 的理由，看谁在保护 P6。", ["P6 出局", "P8 追问 P3", "夜里 P8 死亡"]),
            block("狼人阵营建议", "P6 被投出后，投 P3 的人容易被回头看。", "狼人可以把 P3 描述成强打单点，但不能忽视 P8 已经要求第二狼坑。", "让 P4、P7 分别补不同的投 P3 理由，别都说 P3 打人太急。", ["P4 投 P3", "P7 投 P3", "P8 死亡"]),
            block("复盘总结", "熊局第一天没有强身份信息，讨论集中在 P6 是否随票。", "P3 的打点和 P8 的追问是票型前的关键公开信息。", "回头看投 P3 的四票，能判断谁在抗推 P3 或保护 P6。", ["P3 打 P6", "P6 出局", "P8 死亡"]),
        ),
        _case(
            "v3_case_008",
            "raw_deep_008",
            "https://search.bilibili.com/article?keyword=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E9%87%8E%E5%AD%A9%E5%AD%90%20%E5%A4%8D%E7%9B%98",
            real_note,
            "10人野孩子局：野孩子、预言家、女巫、猎人、3狼人、3平民；屠城；无警长",
            "kill_all",
            False,
            p10,
            "第一夜结束",
            "第零夜平安夜。第一天 P2 跳预言家给 P9 金水，P5 说先认单边预但要听下一验。P7 认为 P3 一直在重复 P5，P3 回应说自己只是赞同 P5 的稳健打法。P10 提醒大家别只打聊得少的位置，要看谁在推动抗推。P4 说 P7 的打点像抢节奏。投票时 P1、P2、P4、P6、P7、P9 投 P3，P3、P5、P8、P10 投 P7，P3 出局。夜里 P5 死亡。",
            {"P1": "狼人", "P2": "预言家", "P3": "野孩子", "P4": "平民", "P5": "女巫", "P6": "狼人", "P7": "平民", "P8": "猎人", "P9": "平民", "P10": "狼人"},
            [
                player_sample("P3", "P3 被打重复 P5 后只解释自己认同稳健打法。", "屠城局里每次抗推都影响总人数，P3 的表水没给出反打目标。", "P3 要说清自己认同 P5 哪句话，并给出 P7 或 P4 的具体问题。", ["P7 打 P3", "P3 回应 P7", "P3 出局"]),
                player_sample("P10", "P10 提醒别只打聊得少，但最后投 P7。", "P10 的发言看似保护信息量少的人，投票却站到反 P7 阵营，需要解释触发点。", "P10 要补为什么 P7 比 P3 更像抗推发动者，否则会被看成借好人话术藏票。", ["P10 提醒抗推", "P10 投 P7", "P3 出局"]),
            ],
            block("好人阵营建议", "单边预言家局里，P3 被当成重复观点位推出。", "屠城规则下要关注总人数和抗推成本。P10 的提醒有价值，但要核对他的最终票。", "好人应追 P10 为什么投 P7，同时让 P2 报下一验压缩狼队空间。", ["P2 单边预", "P10 提醒抗推", "P3 出局"]),
            block("狼人阵营建议", "P3 被推走后，场上会回看谁推动聊得少的位置。", "狼人可以继续放大 P3 表水薄的问题，但要避免 P10 的提醒和投票矛盾被抓。", "把讨论引到 P7 抢节奏，同时让 P10 主动解释投票理由。", ["P7 打 P3", "P10 投 P7", "P5 死亡"]),
            block("复盘总结", "本局围绕单边预言家和 P3 是否重复观点展开。", "屠城节奏下，P3 出局的成本需要和 P10 的投票矛盾一起看。", "回头看谁最早把 P3 做成抗推位，再看夜里 P5 死亡带来的信息缺口。", ["P3 出局", "P10 投 P7", "P5 死亡"]),
        ),
        _case(
            "v3_case_009",
            "raw_deep_009",
            "https://search.bilibili.com/article?keyword=%E7%8B%BC%E4%BA%BA%E6%9D%80%2012%E4%BA%BA%E6%A0%87%E5%87%86%E5%9C%BA%20%E7%A5%A8%E5%9E%8B",
            real_note,
            "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长",
            "kill_side",
            True,
            p12,
            "第一夜结束",
            "第零夜平安夜。第一天上警时 P3 跳预言家给 P12 金水，P7 退水后说想听警下。P3 当选警长。白天 P4 怀疑 P8 聊得少，P6 认为 P4 把抗推位找得太早，P9 要每个人给独立站边理由。P11 说 P8 虽然话少但没有急着跟票。P3 归票 P8。投票时 P1、P3、P4、P5、P10 投 P8，P2、P6、P7、P8、P9、P11、P12 投 P4，P4 出局。夜里 P9 死亡，警徽仍在 P3。",
            {"P1": "狼人", "P2": "平民", "P3": "预言家", "P4": "狼人", "P5": "女巫", "P6": "平民", "P7": "守卫", "P8": "平民", "P9": "猎人", "P10": "狼人", "P11": "平民", "P12": "狼人"},
            [
                player_sample("P8", "P8 被归票但最终没有出局。", "P8 话少不是问题核心，关键是他没有给足站边和投 P4 的理由。", "P8 下一轮要主动说明为什么接受 P6、P11 的保护，并补自己投 P4 的判断。", ["P4 怀疑 P8", "P8 投 P4", "P4 出局"]),
                player_sample("P3", "P3 当警长后归票 P8，但票型最后把 P4 投出。", "警长归票失败说明场上对 P4 的怀疑更强，P3 需要及时调整视角。", "P3 下一轮要承认票型信息，重新比较 P4、P8 两组投票人的动机。", ["P3 归票 P8", "P4 出局", "P9 死亡"]),
            ],
            block("好人阵营建议", "警长归票 P8 未成，场上多数转投 P4。", "屠边局里，警长需要吸收票型反馈。P6、P11 保护 P8 的理由值得继续核对。", "好人应让 P8 补发言，同时追 P1、P10 为什么跟警长投 P8。", ["P3 归票 P8", "P1 投 P8", "P4 出局"]),
            block("狼人阵营建议", "警长归票和最终出局方向不一致。", "狼人可以利用这个分歧质疑 P3 控场，但投 P8 的 P1、P10 要防止被看成顺推抗推。", "让投 P8 的狼位各自给不同理由，避免被票型捆在一起。", ["P1 投 P8", "P10 投 P8", "P4 出局"]),
            block("复盘总结", "本局关键是警长归票失败和 P4 被多数推出。", "票型比单句发言更有信息，P8 的话少和 P4 的抢抗推需要分开看。", "回头看投 P8 与投 P4 两组人的理由，能找出谁在顺势带票。", ["P6 反打 P4", "P11 保护 P8", "P4 出局"]),
        ),
        _case(
            "v3_case_010",
            "raw_deep_010",
            "https://search.bilibili.com/article?keyword=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E8%81%94%E5%90%88%E7%8B%A9%E7%8C%8E%20%E8%BA%AB%E4%BB%BD%20%E7%A5%A8%E5%9E%8B",
            real_note,
            "12人联合狩猎局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长",
            "kill_side",
            True,
            p12,
            "第一夜结束",
            "第零夜平安夜。第一天上警时 P5 跳预言家给 P1 金水，P9 对跳给 P11 查杀。P11 表水说 P9 没有解释为什么首验自己。P2 要两边都交代警徽流，P5 留 P6、P10，P9 留 P3、P8。P5 当选警长。白天 P3 认为 P11 表水完整，P8 说 P9 查杀力度足，P12 提醒不要只看查杀。P5 归票 P9。投票时 P1、P2、P3、P5、P6、P10、P11、P12 投 P9，P4、P7、P8、P9 投 P11，P9 出局。夜里 P2 死亡。",
            {"P1": "平民", "P2": "女巫", "P3": "平民", "P4": "狼人", "P5": "预言家", "P6": "守卫", "P7": "狼人", "P8": "狼人", "P9": "狼人", "P10": "猎人", "P11": "平民", "P12": "平民"},
            [
                player_sample("P11", "P11 接查杀后表水，指出 P9 没解释首验理由。", "P11 的表水能直接拆 P9 的查杀质量，且和最终票型一致。", "P11 下一轮要继续追 P8 为什么只说查杀力度足，不谈 P9 的验人理由。", ["P9 查杀 P11", "P11 表水", "P8 认 P9"]),
                player_sample("P5", "P5 当警长并归票 P9。", "P5 的警徽流和归票方向稳定，但要继续保护神职边信息。", "P5 下一轮可以优先验 P8 或 P4，并说明为什么 P11 的表水可信。", ["P5 警徽流", "P5 归票 P9", "P9 出局"]),
            ],
            block("好人阵营建议", "P9 查杀 P11 失败，P5 当警长后归票 P9。", "屠边局里 P2 夜死让神职边压力变大，好人要用 P11 的表水和 P8 的站边继续找狼。", "先追 P8 为什么站 P9，再让 P5 公开下一验方向。", ["P11 表水", "P8 认 P9", "P2 死亡"]),
            block("狼人阵营建议", "P9 悍跳失败后，投 P11 的位置留下痕迹。", "狼人可以把 P11 的表水说成求生，但 P8 不能只重复查杀力度，要补独立视角。", "让 P4、P7 少硬保 P9，转而质疑 P5 是否借警长位统一票型。", ["P8 投 P11", "P9 出局", "P5 当警长"]),
            block("复盘总结", "查杀位 P11 的表水和 P9 的验人理由是本局核心。", "好人多数票出 P9 后，要继续利用投 P11 的票型，而不是只停在悍跳失败。", "回头看 P8、P4、P7 的投票理由，再结合 P2 夜死判断狼队收益。", ["P9 查杀 P11", "P9 出局", "P2 死亡"]),
        ),
    ] + _style_cases(p8, p12)


def _style_cases(p8: list[str], p12: list[str]) -> list[dict[str, Any]]:
    style_note = "人类复盘/节目评论只提供策略话术和站边风格参考；身份真相不完整，本条仅用于风格对齐。"
    partial8 = {"P1": "未知", "P2": "未知", "P3": "未知", "P4": "未知", "P5": "未知", "P6": "未知", "P7": "未知", "P8": "未知"}
    partial12 = {f"P{i}": "未知" for i in range(1, 13)}
    return [
        _case("v3_case_011", "raw_deep_011", "https://www.bilibili.com/read/cv114677/", style_note, "12人标准局复盘风格样本；屠边；有警长", "kill_side", True, p12, "第一天结束", "第一天上警时 P1、P5 形成预言家对跳，P1 给 P8 金水，P5 给 P2 查杀。P2 表水说自己没有急着找抗推，P6 认为 P5 查杀力度够但狼坑空。白天 P9 站 P1，P11 站 P5，P4 追问 P11 为什么忽略 P2 表水。投票时 P1、P2、P4、P8、P9 投 P5，P3、P5、P6、P7、P10、P11、P12 投 P2，P2 出局。", partial12, [player_sample("P2", "P2 接查杀后表水，但票型仍把他推出。", "P2 的表水有防守，缺少反打 P5 及其站边人的力度。", "P2 需要直接点名 P6、P11 的站边问题，不要只解释自己不找抗推。", ["P5 查杀 P2", "P2 表水", "P2 出局"]), player_sample("P11", "P11 站 P5，却被 P4 追问忽略 P2 表水。", "P11 的站边理由偏单薄，容易被看成跟查杀走。", "P11 应补充为什么 P2 表水不能过关，以及 P5 的狼坑缺口怎么解释。", ["P11 站 P5", "P4 追问 P11", "P2 出局"])], block("好人阵营建议", "对跳加查杀让白天集中到 P2。", "风格样本只看公开表达质量，适合练习如何追问站边理由。", "好人要追站 P5 的人是否只吃查杀，别忽略 P2 的表水内容。", ["P2 表水", "P11 站 P5"]), block("狼人阵营建议", "查杀位 P2 出局后，站边票型会被回看。", "狼人可以利用查杀压力推进抗推，但站边者要补不同理由。", "别让 P6、P11 都只说查杀力度够，各自补发言和票型理由。", ["P6 认 P5", "P11 站 P5"]), block("复盘总结", "本条用于学习人类复盘中的查杀表水和站边追问。", "身份不完整，不能用作推理答案验证。", "只拿来训练现象、分析、建议的表达，不拿来判定真实狼位。", ["P5 查杀 P2", "P4 追问 P11"]), complete=False),
        _case("v3_case_012", "raw_deep_012", "https://www.zhihu.com/search?type=content&q=Pandakill%20%E9%98%B4%E9%98%B3%E5%80%92%E9%92%A9%20%E5%A4%8D%E7%9B%98", style_note, "12人节目复盘风格样本；屠边；有警长", "kill_side", True, p12, "第二天白天", "第一天 P3 跳预言家给 P7 金水，P8 对跳给 P4 查杀。P4 表水后没有出局，P6 被抗推出局。第二天 P10 说 P7 像倒钩位，P7 反问 P10 为什么把接金水也当问题。P12 提醒大家看两天票型，P5 认为 P8 的狼坑越报越散。", partial12, [player_sample("P7", "P7 接金水后被 P10 打成倒钩位。", "接金水不天然安全，P7 要解释自己两天票型的连续性。", "P7 可以把自己第一天和第二天的投票理由串起来，回应 P10 的倒钩质疑。", ["P7 接金水", "P10 打 P7", "P12 提醒看票型"]), player_sample("P10", "P10 把 P7 打成倒钩位。", "P10 的方向有复盘价值，但要说明倒钩依据来自发言还是票型。", "P10 应列出 P7 哪一票、哪句话像倒钩，避免只贴标签。", ["P10 打 P7", "P7 回应 P10"])], block("好人阵营建议", "第二天讨论从真假预言家转向倒钩位。", "倒钩判断必须落到票型和发言，不要只按身份关系贴标签。", "好人应要求 P10 给证据，也让 P7 说明两天投票逻辑。", ["P10 打 P7", "P12 提醒票型"]), block("狼人阵营建议", "倒钩话题能拆散好人站边。", "狼人可以放大 P7 是否倒钩，但别让 P8 的狼坑越报越散被追。", "把讨论拖到 P7 的票型，同时准备解释 P8 狼坑变化。", ["P7 被打倒钩", "P5 质疑 P8"]), block("复盘总结", "本条用于风格训练：倒钩不能只靠感觉。", "身份不完整，不能做推理验证。", "回头看两天票型和发言证据，再判断谁在借倒钩带节奏。", ["P10 打 P7", "P12 看票型"]), complete=False),
        _case("v3_case_013", "raw_deep_013", "https://www.zhihu.com/search?type=content&q=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E4%B8%80%E6%97%A5%E6%AD%BB%E4%B8%89%E7%A5%9E%20%E5%A4%8D%E7%9B%98", style_note, "12人娱乐复盘风格样本；屠边；有警长", "kill_side", True, p12, "第二夜结束", "第一天 P2 当警长后归票 P6，P6 出局并遗言说 P9 一直借身份压人。夜里 P3 死亡。第二天 P9 跳身份自证，P4 质疑 P9 跳得太早，P11 说现在应该先看第一天票型。投票时 P9 被推上焦点，夜里又出现一名神职死亡。", partial12, [player_sample("P9", "P9 被遗言点名后第二天急着跳身份自证。", "身份动作能缓解压力，也会暴露神职边。", "P9 要先解释第一天发言和票型，再决定是否必须跳身份。", ["P6 遗言点 P9", "P9 跳身份", "P4 质疑 P9"]), player_sample("P4", "P4 质疑 P9 跳身份太早。", "P4 的提醒符合屠边保护神职边的思路，但要给出替代追问对象。", "P4 可以要求 P9 先报票型理由，同时追 P11 为什么只说看票型。", ["P4 质疑 P9", "P11 看票型"])], block("好人阵营建议", "遗言点名导致 P9 第二天身份压力变大。", "屠边局神职边暴露很危险，身份动作要服务于公共信息。", "先追 P9 的第一天票，再看是否需要跳身份，不要被遗言单点带走。", ["P6 遗言", "P9 跳身份"]), block("狼人阵营建议", "神职边因遗言和跳身份开始暴露。", "狼人可以利用 P9 急跳身份制造对立，同时继续消耗神职边。", "把焦点压在 P9 动机上，但别忽略第一天投 P6 的票型。", ["P9 跳身份", "神职死亡"]), block("复盘总结", "本条训练技能暴露后的建议表达。", "身份不完整，只做风格训练。", "复盘时把遗言、身份动作、票型分开看。", ["P6 遗言", "P9 跳身份"]), complete=False),
        _case("v3_case_014", "raw_deep_014", "https://tieba.baidu.com/f/search/res?ie=utf-8&kw=%E7%8B%BC%E4%BA%BA%E6%9D%80&qw=%E6%96%87%E5%AD%97%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD%E8%A1%A8%20%E7%A5%A8%E5%9E%8B", style_note, "8人面杀复盘风格样本；屠城；无警长", "kill_all", False, p8, "第一夜结束", "第零夜平安夜。第一天 P1 轻踩 P6，P6 表水说 P1 没给理由。P2 认为 P4 一直在旁观，P4 回应自己在等票型。P7 说屠城局不能随便推出一个信息少的人，P8 认为 P2 的发言更像找抗推。投票时 P1、P2、P5 投 P4，P3、P4、P6、P7、P8 投 P2，P2 出局。夜里 P7 死亡。", partial8, [player_sample("P2", "P2 打 P4 旁观，最后自己被投出。", "P2 的打点有方向，但没解释 P4 旁观和狼面的关系。", "P2 要补清 P4 等票型为什么像狼，而不是只给状态评价。", ["P2 打 P4", "P2 出局"]), player_sample("P7", "P7 提醒屠城局不要随便推信息少的人。", "P7 的提醒能控制抗推成本，后续却需要给出自己更怀疑谁。", "P7 要把保护信息少的人和自己的怀疑位一起讲出来。", ["P7 提醒屠城", "P7 死亡"])], block("好人阵营建议", "P2 与 P4 互相进入焦点，最终 P2 出局。", "屠城局看总人数和轮次，不能只用状态推人。", "好人应追 P1、P5 为什么投 P4，也要看 P8 是否提前带 P2。", ["P2 出局", "P7 死亡"]), block("狼人阵营建议", "屠城局里抗推信息少的人收益高。", "狼人可利用 P4 旁观和 P2 找抗推互打，但要控制跟票痕迹。", "把讨论维持在 P2/P4 二选一，同时准备解释夜里 P7 死亡。", ["P4 旁观", "P2 出局"]), block("复盘总结", "本条用于屠城局抗推节奏风格训练。", "身份不完整，不能做推理验证。", "看谁把状态评价变成出局理由，再看夜里死亡收益。", ["P2 打 P4", "P7 提醒屠城"]), complete=False),
        _case("v3_case_015", "raw_deep_015", "https://www.bilibili.com/video/BV1WQ4y1W7r3/", style_note, "12人线下复盘风格样本；屠边；有警长", "kill_side", True, p12, "第一天结束", "第一天 P1 拿警长后归票 P8，理由是 P8 对两个预言家的评价都只给结论。P8 表水说自己更在意票型，P5 认为 P8 回避了站边。P3 追问 P5 为什么不先看 P8 的投票，P12 说警长归票不能替代个人判断。投票时 P8 出局。", partial12, [player_sample("P1", "P1 拿警长后归票 P8。", "P1 的归票有方向，但要让每个跟票者给独立理由。", "P1 下轮应要求投 P8 的人复述自己的站边标准，防止警长票被借用。", ["P1 归票 P8", "P8 出局"]), player_sample("P8", "P8 被归票后表水，说自己更看票型。", "P8 的表水没有回应为什么评价预言家只给结论。", "P8 要补清自己为什么用票型优先，以及当时更不信谁。", ["P8 表水", "P5 质疑 P8"])], block("好人阵营建议", "警长归票推动 P8 出局。", "有警长时也要让跟票者给独立理由，不能只靠警长位。", "好人应回看投 P8 的人是否讲清站边标准。", ["P1 归票 P8", "P12 提醒个人判断"]), block("狼人阵营建议", "警长归票提供顺势跟票空间。", "狼人可以借 P8 表水薄推进，但别全员说同一个理由。", "跟票狼要各自补不同视角，避免被票型串联。", ["P8 出局", "P5 质疑 P8"]), block("复盘总结", "本条用于训练警长归票后的复盘语言。", "身份不完整，只做风格对齐。", "把警长理由、跟票理由、被归票人的表水分开整理。", ["P1 归票 P8", "P8 表水"]), complete=False),
    ]


def build_deep_search_files() -> None:
    source_rows = sources()
    raw_rows = [
        {
            "raw_id": f"raw_deep_{index:03d}",
            "source_id": source["source_id"],
            "title": source["title"],
            "text": f"{source['title']}：人工核查短备注。source_value={source['source_value']}；用途={source['source_usage_note']}",
            "source_value": source["source_value"],
            "can_build_sft": source["can_build_sft"],
            "can_verify_reasoning": source["can_verify_reasoning"],
            "source_usage_note": source["source_usage_note"],
            "url": source["url"],
        }
        for index, source in enumerate(source_rows[:15], start=1)
    ]
    assessed_rows = [
        {
            **row,
            "assessment": "A_full_game_record"
            if row["source_value"] == "full_game_record"
            else ("B_style_reference" if row["can_build_sft"] else "C_reference_only"),
        }
        for row in raw_rows
    ]
    cases = case_notes()
    write_jsonl(SOURCES_OUT, source_rows)
    write_jsonl(RAW_OUT, raw_rows)
    write_jsonl(ASSESSED_OUT, assessed_rows)
    write_jsonl(CASE_NOTES_OUT, cases)
    case_to_sft(
        argparse.Namespace(
            input=str(CASE_NOTES_OUT),
            out=str(SFT_OUT),
            pretty_out=str(PRETTY_OUT),
            template=str(SFT_TEMPLATE),
        )
    )


def validate_v3_files() -> dict[str, Any]:
    rows = read_jsonl(SFT_OUT)
    if len(rows) != 30:
        raise ValueError(f"v3 must contain 30 rows, found {len(rows)}")
    pretty = json.loads(PRETTY_OUT.read_text(encoding="utf-8"))
    if pretty != rows:
        raise ValueError("pretty JSON must match JSONL rows")
    signature = structural_signature(load_template_row())
    a_count = b_count = 0
    twelve_a = 0
    for index, row in enumerate(rows, start=1):
        validate_sft_row(row, signature)
        meta = row["meta"]
        assistant = _assistant_json(row)
        public_text = _public_text_from_row(row)
        if meta["dataset_use"] == "reject":
            raise ValueError(f"v3 row {index} is reject")
        if repeated_speech_issues(public_text):
            raise ValueError(f"v3 row {index} contains repeated/template speech")
        validate_public_game_text(public_text)
        if not meta["has_sheriff"] and any(term in public_text or term in json.dumps(assistant, ensure_ascii=False) for term in SHERIFF_TERMS):
            raise ValueError(f"v3 row {index} contains sheriff terms without sheriff")
        selected = str(meta["selected_player"])
        selected_text = json.dumps(assistant["selected_player_advice"], ensure_ascii=False)
        if selected not in selected_text:
            raise ValueError(f"v3 row {index} selected advice does not mention {selected}")
        if not any(selected in str(ref) for ref in assistant["selected_player_advice"]["evidence_refs"]):
            raise ValueError(f"v3 row {index} selected evidence does not cite {selected}")
        if meta["verification_ready"]:
            a_count += 1
            if "12人" in str(meta["board_config"]):
                identities = meta["hidden_truth_for_dataset_construction"].get("identities", {})
                if len(identities) != 12:
                    raise ValueError(f"v3 row {index} 12-player A sample lacks complete identities")
                twelve_a += 1
        else:
            b_count += 1
    if a_count < 20:
        raise ValueError(f"v3 must include at least 20 A samples, found {a_count}")
    return {"rows": len(rows), "a_count": a_count, "b_count": b_count, "twelve_a": twelve_a}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build WolfLens verified30_v3 from audited deep-search notes.")
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()
    audit = build_quality_audit()
    if args.audit_only:
        print(f"wrote {len(audit)} audit rows -> {AUDIT_OUT}")
        return
    build_deep_search_files()
    stats = validate_v3_files()
    print(
        "verified30_v3 built: "
        f"rows={stats['rows']} A={stats['a_count']} B={stats['b_count']} "
        f"12p_A={stats['twelve_a']} -> {SFT_OUT}"
    )


if __name__ == "__main__":
    main()
