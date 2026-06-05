"""Collect source leads for standard Werewolf game records.

This script intentionally records source *leads* and audit notes. It does not
scrape long-form copyrighted text, bypass access controls, or promote external
links into gold records without manual verification.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path("data/real_standard_games_v1")
SOURCES_DIR = ROOT / "sources"
RAW_NOTES_DIR = ROOT / "raw_notes"
AUDITS_DIR = ROOT / "audits"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _source(
    source_id: str,
    title: str,
    platform: str,
    board_scope: list[str],
    url: str,
    *,
    source_level: str,
    access_status: str,
    usable_for_candidate: bool,
    usage_note: str,
    has_identity_table: bool = False,
    has_votes: bool = False,
    has_night_actions: bool = False,
    has_full_transcript_or_summary: bool = False,
) -> dict:
    return {
        "source_id": source_id,
        "url": url,
        "title": title,
        "platform": platform,
        "source_type": "source_index",
        "board_scope": board_scope,
        "source_level": source_level,
        "access_status": access_status,
        "has_identity_table": has_identity_table,
        "has_votes": has_votes,
        "has_night_actions": has_night_actions,
        "has_full_transcript_or_summary": has_full_transcript_or_summary,
        "usable_for_candidate": usable_for_candidate,
        "candidate_status": "seed_ready" if usable_for_candidate else "blocked_needs_manual_verification",
        "usage_note": usage_note,
        "copyright_note": "Only index metadata and short notes are stored; do not copy long-form source text into training data.",
        "accessed_at": _now(),
    }


def build_sources() -> list[dict]:
    sources: list[dict] = [
        _source(
            "seed_case_6p_standard",
            "WolfLens human-supervised 6-player standard evaluation seed",
            "local_seed",
            ["6p_standard"],
            "data/eval_cases_human_style_v1/case_6p_standard",
            source_level="human_supervised_seed",
            access_status="local_available",
            usable_for_candidate=True,
            usage_note="Local user-provided evaluation seed; suitable for pretrain-check human review, not a real full gold game.",
            has_votes=True,
            has_full_transcript_or_summary=True,
        ),
        _source(
            "seed_case_9p_standard",
            "WolfLens human-supervised 9-player standard evaluation seed",
            "local_seed",
            ["9p_standard"],
            "data/eval_cases_human_style_v1/case_9p_standard",
            source_level="human_supervised_seed",
            access_status="local_available",
            usable_for_candidate=True,
            usage_note="Local user-provided evaluation seed; suitable for pretrain-check human review, not a real full gold game.",
            has_votes=True,
            has_full_transcript_or_summary=True,
        ),
        _source(
            "seed_case_12p_standard",
            "WolfLens human-supervised 12-player standard evaluation seed",
            "local_seed",
            ["12p_standard"],
            "data/eval_cases_human_style_v1/case_12p_standard",
            source_level="human_supervised_seed",
            access_status="local_available",
            usable_for_candidate=True,
            usage_note="Local user-provided evaluation seed; suitable for pretrain-check human review, not a real full gold game.",
            has_votes=True,
            has_full_transcript_or_summary=True,
        ),
    ]

    # External leads are intentionally conservative: without a verified full
    # transcript/identity table in the repository, they remain blocked leads.
    leads = [
        ("lead_bilibili_pandakill_standard", "Bilibili search lead: PandaKill 狼人杀 标准局 全剧透 复盘", "bilibili", ["12p_standard"], "https://search.bilibili.com/all?keyword=PandaKill%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%85%A8%E5%89%A7%E9%80%8F%20%E5%A4%8D%E7%9B%98"),
        ("lead_bilibili_godlie_standard", "Bilibili search lead: GodLie 狼人杀 标准局 身份表 复盘", "bilibili", ["9p_standard", "12p_standard"], "https://search.bilibili.com/all?keyword=GodLie%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E8%BA%AB%E4%BB%BD%E8%A1%A8%20%E5%A4%8D%E7%9B%98"),
        ("lead_bilibili_lyingman_standard", "Bilibili search lead: LyingMan 狼人杀 战报 身份表", "bilibili", ["12p_standard"], "https://search.bilibili.com/all?keyword=LyingMan%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E6%88%98%E6%8A%A5%20%E8%BA%AB%E4%BB%BD%E8%A1%A8"),
        ("lead_bilibili_jcms_standard", "Bilibili search lead: 京城大师赛 狼人杀 全剧透 复盘", "bilibili", ["12p_standard"], "https://search.bilibili.com/all?keyword=%E4%BA%AC%E5%9F%8E%E5%A4%A7%E5%B8%88%E8%B5%9B%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%85%A8%E5%89%A7%E9%80%8F%20%E5%A4%8D%E7%9B%98"),
        ("lead_zhihu_9p_review", "Zhihu search lead: 9人 狼人杀 复盘 身份 票型", "zhihu", ["9p_standard"], "https://www.zhihu.com/search?type=content&q=9%E4%BA%BA%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD%20%E7%A5%A8%E5%9E%8B"),
        ("lead_zhihu_12p_review", "Zhihu search lead: 12人 狼人杀 标准局 复盘 身份表", "zhihu", ["12p_standard"], "https://www.zhihu.com/search?type=content&q=12%E4%BA%BA%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E6%A0%87%E5%87%86%E5%B1%80%20%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD%E8%A1%A8"),
        ("lead_douban_werewolf_review", "Douban search lead: 狼人杀 复盘 身份表 票型", "douban", ["9p_standard", "12p_standard"], "https://www.douban.com/search?q=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD%E8%A1%A8%20%E7%A5%A8%E5%9E%8B"),
        ("lead_tieba_werewolf_battle_report", "Tieba search lead: 狼人杀 战报 身份 票型", "tieba", ["6p_standard", "9p_standard", "12p_standard"], "https://tieba.baidu.com/f/search/res?ie=utf-8&qw=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E6%88%98%E6%8A%A5%20%E8%BA%AB%E4%BB%BD%20%E7%A5%A8%E5%9E%8B"),
        ("lead_baidu_6p_review", "Baidu search lead: 6人 狼人杀 标准局 复盘 投票", "baidu_search", ["6p_standard"], "https://www.baidu.com/s?wd=6%E4%BA%BA%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E6%A0%87%E5%87%86%E5%B1%80%20%E5%A4%8D%E7%9B%98%20%E6%8A%95%E7%A5%A8"),
        ("lead_baidu_9p_review", "Baidu search lead: 9人预女猎 狼人杀 战报 票型", "baidu_search", ["9p_standard"], "https://www.baidu.com/s?wd=9%E4%BA%BA%E9%A2%84%E5%A5%B3%E7%8C%8E%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E6%88%98%E6%8A%A5%20%E7%A5%A8%E5%9E%8B"),
        ("lead_baidu_12p_standard_review", "Baidu search lead: 12人标准 狼人杀 全剧透 身份表", "baidu_search", ["12p_standard"], "https://www.baidu.com/s?wd=12%E4%BA%BA%E6%A0%87%E5%87%86%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%85%A8%E5%89%A7%E9%80%8F%20%E8%BA%AB%E4%BB%BD%E8%A1%A8"),
        ("lead_aiwolf_research", "AIWolf research/dataset page lead", "research_reference", ["standard_reference"], "http://aiwolf.org/"),
        ("lead_aiwolfdial_reference", "AIWolfDial paper/dataset reference lead", "research_reference", ["standard_reference"], "https://aclanthology.org/2023.nlp4convai-1.7/"),
        ("lead_werewolf_rules_standard", "Werewolf role/rule reference lead", "rules_reference", ["6p_standard", "9p_standard", "12p_standard"], "https://werewolf.chat/"),
        ("lead_boardgamegeek_werewolf", "BoardGameGeek Werewolf reference lead", "rules_reference", ["standard_reference"], "https://boardgamegeek.com/boardgame/925/werewolf"),
    ]
    for source_id, title, platform, board_scope, url in leads:
        sources.append(
            _source(
                source_id,
                title,
                platform,
                board_scope,
                url,
                source_level="external_lead_unverified",
                access_status="indexed_only",
                usable_for_candidate=False,
                usage_note="Needs human opening and extraction of full identity table, night actions, votes, deaths, last words, and result before it can become a candidate GameRecord.",
            )
        )
    return sources


def main() -> None:
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    RAW_NOTES_DIR.mkdir(parents=True, exist_ok=True)
    AUDITS_DIR.mkdir(parents=True, exist_ok=True)

    sources = build_sources()
    sources_path = SOURCES_DIR / "sources_real_standard_v1.jsonl"
    with sources_path.open("w", encoding="utf-8") as f:
        for row in sources:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    counts = {
        "total_sources": len(sources),
        "by_source_level": Counter(row["source_level"] for row in sources),
        "usable_for_candidate": sum(1 for row in sources if row["usable_for_candidate"]),
        "blocked_or_needs_manual_verification": sum(1 for row in sources if not row["usable_for_candidate"]),
        "board_scope_counts": Counter(board for row in sources for board in row["board_scope"]),
    }
    report = {
        "status": "ok",
        "sources_file": str(sources_path),
        "note": "External records are indexed conservatively; only local human-supervised seeds are usable without further manual extraction.",
        **counts,
    }
    (AUDITS_DIR / "source_audit_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (RAW_NOTES_DIR / "source_collection_notes.md").write_text(
        "# Real Standard Source Collection Notes\n\n"
        "- This pass stores source leads and local seed references only.\n"
        "- No long copyrighted text was copied.\n"
        "- Non-seed external leads remain blocked until a human extracts complete public facts.\n"
        "- Required facts before promotion: board type, players, public phase flow, votes, deaths, last words, result, and hidden truth if used for reasoning verification.\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
