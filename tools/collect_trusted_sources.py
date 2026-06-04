from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "data" / "curation" / "trusted_data_sources_v1.jsonl"
OUT_PATH_V2 = ROOT / "data" / "curation" / "trusted_data_sources_v2.jsonl"

SOURCES = [
    {
        "source_id": "trusted_werewolf_among_us_acl",
        "source_url": "https://aclanthology.org/2023.findings-acl.411/",
        "title": "Werewolf Among Us: A Multimodal Dataset for Modeling Persuasion Behaviors",
        "platform": "ACL Anthology",
        "license_or_copyright_note": "Research paper page; use citation and dataset license only, do not copy paper text.",
        "available_fields": ["paper", "dataset_description", "persuasion_labels"],
        "direct_download_available": False,
        "usable_for_gold": False,
        "recommended_use": ["speech_style_source", "persuasion_strategy_source"],
        "processing_note": "Use as style/strategy reference; game mechanics do not directly match Chinese Werewolf boards.",
    },
    {
        "source_id": "trusted_werewolf_among_us_hf",
        "source_url": "https://huggingface.co/datasets/bolinlai/Werewolf-Among-Us",
        "title": "bolinlai/Werewolf-Among-Us",
        "platform": "Hugging Face",
        "license_or_copyright_note": "Follow dataset card license/terms before downloading.",
        "available_fields": ["dialogue", "game_transcript", "persuasion_annotations"],
        "direct_download_available": True,
        "usable_for_gold": False,
        "recommended_use": ["speech_style_source", "external_dialogue_reference"],
        "processing_note": "Can be downloaded in a later approved network run into data/raw_external; not converted in this run.",
    },
    {
        "source_id": "trusted_persuasion_games_github",
        "source_url": "https://github.com/SALT-NLP/PersuationGames",
        "title": "SALT-NLP PersuationGames",
        "platform": "GitHub",
        "license_or_copyright_note": "Check repository license before use.",
        "available_fields": ["code", "dataset_scripts", "paper_links"],
        "direct_download_available": True,
        "usable_for_gold": False,
        "recommended_use": ["data_pipeline_reference", "speech_style_source"],
        "processing_note": "Reference only unless repository data license is checked.",
    },
    {
        "source_id": "trusted_pandakill_douban_spoiler",
        "source_url": "https://m.douban.com/movie/review/13897703/",
        "title": "PandaKill 豆瓣全剧透复盘锚点",
        "platform": "douban",
        "license_or_copyright_note": "Copyrighted review page; do not copy long text into training data.",
        "available_fields": ["spoiler_review", "identity_discussion", "strategy_discussion"],
        "direct_download_available": False,
        "usable_for_gold": False,
        "recommended_use": ["real_inspired_anchor", "human_strategy_reference"],
        "processing_note": "Only source index/short notes; requires manual structural rewrite and verification.",
    },
    {
        "source_id": "trusted_pandakill_zhihu_dao_gou",
        "source_url": "https://zhuanlan.zhihu.com/p/34715600",
        "title": "知乎 Pandakill 阴阳倒钩复盘",
        "platform": "zhihu",
        "license_or_copyright_note": "Copyrighted article; do not copy long text.",
        "available_fields": ["strategy_review", "standing_side_analysis", "deception_discussion"],
        "direct_download_available": False,
        "usable_for_gold": False,
        "recommended_use": ["strategy_reference", "real_speech_style_anchor"],
        "processing_note": "Use only as human strategy reference after manual reading.",
    },
    {
        "source_id": "trusted_boluoweifenda_werewolf",
        "source_url": "https://github.com/boluoweifenda/werewolf",
        "title": "boluoweifenda/werewolf",
        "platform": "GitHub",
        "license_or_copyright_note": "Check repository license and data availability.",
        "available_fields": ["code", "possible_logs"],
        "direct_download_available": True,
        "usable_for_gold": False,
        "recommended_use": ["simulation_framework_reference"],
        "processing_note": "Not used as training data until data files and license are reviewed.",
    },
    {
        "source_id": "trusted_makto_werewolf",
        "source_url": "https://github.com/ReneeYe/MaKTO-Werewolf",
        "title": "MaKTO-Werewolf",
        "platform": "GitHub",
        "license_or_copyright_note": "Check repository license and data availability.",
        "available_fields": ["agent_logs", "code", "evaluation_framework"],
        "direct_download_available": True,
        "usable_for_gold": False,
        "recommended_use": ["simulation_framework_reference", "state_machine_reference"],
        "processing_note": "Reference for multi-agent logs; not Chinese SFT data by default.",
    },
    {
        "source_id": "trusted_xuyuzhuang_werewolf",
        "source_url": "https://github.com/xuyuzhuang11/Werewolf",
        "title": "xuyuzhuang11/Werewolf",
        "platform": "GitHub",
        "license_or_copyright_note": "Check repository license and data availability.",
        "available_fields": ["code", "possible_game_logs"],
        "direct_download_available": True,
        "usable_for_gold": False,
        "recommended_use": ["simulation_framework_reference"],
        "processing_note": "Only reference unless structured logs are found.",
    },
    {
        "source_id": "trusted_werewolf_arena",
        "source_url": "https://arxiv.org/abs/2407.13943",
        "title": "Werewolf Arena",
        "platform": "arXiv",
        "license_or_copyright_note": "Research paper; use as architecture reference.",
        "available_fields": ["environment_design", "agent_protocol"],
        "direct_download_available": False,
        "usable_for_gold": False,
        "recommended_use": ["state_machine_reference", "evaluation_reference"],
        "processing_note": "Not used directly as Chinese training data.",
    },
    {
        "source_id": "trusted_avalonbench",
        "source_url": "https://arxiv.org/abs/2310.05036",
        "title": "AvalonBench",
        "platform": "arXiv",
        "license_or_copyright_note": "Research paper; use as benchmark design reference.",
        "available_fields": ["deception_game_benchmark", "evaluation_schema"],
        "direct_download_available": False,
        "usable_for_gold": False,
        "recommended_use": ["evaluation_reference"],
        "processing_note": "Different game, useful for evaluation design only.",
    },
]

V2_EXTRA_SOURCES = [
    {
        "source_id": "trusted_v2_pandakill_bilibili_article_search",
        "url": "https://search.bilibili.com/article?keyword=PandaKill%20%E5%85%A8%E5%89%A7%E9%80%8F%20%E5%A4%8D%E7%9B%98",
        "title": "B站专栏 PandaKill 全剧透复盘搜索入口",
        "platform": "bilibili",
        "source_type": "review",
        "has_identity_table": True,
        "has_votes": True,
        "has_night_actions": False,
        "has_speech_summary": True,
        "has_game_result": True,
        "usable_for_a0": False,
        "usable_for_a1": True,
        "usage_note": "只作为人工发现入口；不自动抓取正文，不下载视频，不绕过平台限制。",
        "copyright_note": "专栏/视频页内容受版权保护；只保留索引和短备注。",
    },
    {
        "source_id": "trusted_v2_godlie_bilibili_article_search",
        "url": "https://search.bilibili.com/article?keyword=GodLie%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%85%A8%E5%89%A7%E9%80%8F",
        "title": "B站专栏 GodLie 狼人杀全剧透搜索入口",
        "platform": "bilibili",
        "source_type": "review",
        "has_identity_table": True,
        "has_votes": True,
        "has_night_actions": False,
        "has_speech_summary": True,
        "has_game_result": True,
        "usable_for_a0": False,
        "usable_for_a1": True,
        "usage_note": "用于人工寻找完整战报；本轮不复制正文。",
        "copyright_note": "遵守平台和作者版权。",
    },
    {
        "source_id": "trusted_v2_lyingman_bilibili_article_search",
        "url": "https://search.bilibili.com/article?keyword=LyingMan%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E6%88%98%E6%8A%A5",
        "title": "B站专栏 LyingMan 战报搜索入口",
        "platform": "bilibili",
        "source_type": "review",
        "has_identity_table": True,
        "has_votes": True,
        "has_night_actions": False,
        "has_speech_summary": True,
        "has_game_result": True,
        "usable_for_a0": False,
        "usable_for_a1": True,
        "usage_note": "优先找含身份表、票型、胜负的战报；只做索引。",
        "copyright_note": "不复制长文进入训练数据。",
    },
    {
        "source_id": "trusted_v2_jingcheng_master_bilibili_search",
        "url": "https://search.bilibili.com/all?keyword=%E4%BA%AC%E5%9F%8E%E5%A4%A7%E5%B8%88%E8%B5%9B%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%A4%8D%E7%9B%98",
        "title": "京城大师赛 狼人杀复盘搜索入口",
        "platform": "bilibili",
        "source_type": "review",
        "has_identity_table": False,
        "has_votes": False,
        "has_night_actions": False,
        "has_speech_summary": False,
        "has_game_result": False,
        "usable_for_a0": False,
        "usable_for_a1": False,
        "usage_note": "视频页只做人工检索入口；不自动转写。",
        "copyright_note": "不下载视频、不抓取弹幕或字幕。",
    },
    {
        "source_id": "trusted_v2_zhihu_full_spoiler_search",
        "url": "https://www.zhihu.com/search?type=content&q=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%85%A8%E5%89%A7%E9%80%8F%20%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD%E8%A1%A8",
        "title": "知乎 狼人杀全剧透复盘身份表搜索入口",
        "platform": "zhihu",
        "source_type": "review",
        "has_identity_table": True,
        "has_votes": False,
        "has_night_actions": False,
        "has_speech_summary": True,
        "has_game_result": True,
        "usable_for_a0": False,
        "usable_for_a1": True,
        "usage_note": "只作人工发现入口；完整性需人工核验。",
        "copyright_note": "知乎长文不可直接复制进训练数据。",
    },
    {
        "source_id": "trusted_v2_tieba_werewolf_full_replay_search",
        "url": "https://tieba.baidu.com/f/search/res?ie=utf-8&kw=%E7%8B%BC%E4%BA%BA%E6%9D%80&qw=%E5%85%A8%E5%89%A7%E9%80%8F%20%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD%20%E7%A5%A8%E5%9E%8B",
        "title": "贴吧 狼人杀全剧透复盘身份票型搜索入口",
        "platform": "tieba",
        "source_type": "review",
        "has_identity_table": True,
        "has_votes": True,
        "has_night_actions": False,
        "has_speech_summary": True,
        "has_game_result": True,
        "usable_for_a0": False,
        "usable_for_a1": True,
        "usage_note": "只保留搜索入口；需要人工挑选并结构化改写。",
        "copyright_note": "不复制帖子正文作为训练文本。",
    },
    {
        "source_id": "trusted_v2_werewolf_rules_baike",
        "url": "https://baike.baidu.com/item/%E7%8B%BC%E4%BA%BA%E6%9D%80",
        "title": "狼人杀常见规则和角色说明",
        "platform": "baike",
        "source_type": "rule_reference",
        "has_identity_table": False,
        "has_votes": False,
        "has_night_actions": False,
        "has_speech_summary": False,
        "has_game_result": False,
        "usable_for_a0": False,
        "usable_for_a1": False,
        "usage_note": "仅用于规则名词核对，不直接生成对局。",
        "copyright_note": "规则参考不进入训练样本正文。",
    },
    {
        "source_id": "trusted_v2_white_wolf_king_rule_search",
        "url": "https://www.baidu.com/s?wd=%E7%99%BD%E7%8B%BC%E7%8E%8B%20%E8%87%AA%E7%88%86%20%E5%B8%A6%E4%BA%BA%20%E8%A7%84%E5%88%99",
        "title": "白狼王自爆带人规则搜索入口",
        "platform": "search_index",
        "source_type": "rule_reference",
        "has_identity_table": False,
        "has_votes": False,
        "has_night_actions": False,
        "has_speech_summary": False,
        "has_game_result": False,
        "usable_for_a0": False,
        "usable_for_a1": False,
        "usage_note": "用于人工核对白狼王规则；本项目默认 can_take_when_exiled=false。",
        "copyright_note": "只记录规则检索入口。",
    },
]


def to_v2(row: dict) -> dict:
    available = set(row.get("available_fields", []))
    recommended = set(row.get("recommended_use", []))
    platform = str(row.get("platform", ""))
    source_type = "style_reference"
    if platform in {"ACL Anthology", "Hugging Face", "arXiv"} or "dataset" in str(row.get("title", "")).lower():
        source_type = "open_dataset"
    elif "规则" in str(row.get("title", "")) or "rule" in str(row.get("source_id", "")):
        source_type = "rule_reference"
    elif "spoiler" in available or "identity_discussion" in available:
        source_type = "review"
    elif "possible_logs" in available or "agent_logs" in available:
        source_type = "transcript"
    return {
        "source_id": row["source_id"].replace("trusted_", "trusted_v2_"),
        "url": row["source_url"],
        "title": row["title"],
        "platform": row["platform"],
        "source_type": source_type,
        "has_identity_table": bool({"identity_discussion", "spoiler_review"} & available),
        "has_votes": False,
        "has_night_actions": False,
        "has_speech_summary": bool({"spoiler_review", "strategy_review", "dialogue", "game_transcript"} & available),
        "has_game_result": bool({"spoiler_review", "game_transcript"} & available),
        "usable_for_a0": False,
        "usable_for_a1": "real_inspired_anchor" in recommended or "human_strategy_reference" in recommended,
        "usage_note": row.get("processing_note", ""),
        "copyright_note": row.get("license_or_copyright_note", ""),
    }


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in SOURCES) + "\n", encoding="utf-8")
    sources_v2 = [to_v2(row) for row in SOURCES] + V2_EXTRA_SOURCES
    OUT_PATH_V2.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in sources_v2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "ok",
                "sources": len(SOURCES),
                "out": str(OUT_PATH),
                "out_v2": str(OUT_PATH_V2),
                "v2_sources": len(sources_v2),
                "usable_for_a1": sum(1 for row in sources_v2 if row["usable_for_a1"]),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
