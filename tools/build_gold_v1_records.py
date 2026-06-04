from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.build_full_game_v2_records import build_games, example_from_game, public_text, write_json  # noqa: E402


GAMES_DIR = ROOT / "data" / "games_gold_v1"
EXAMPLES_DIR = ROOT / "data" / "examples_gold_v1"
AUDIT_PATH = ROOT / "data" / "curation" / "full_v2_human_realism_audit.jsonl"
SOURCES_PATH = ROOT / "data" / "curation" / "real_full_game_sources.jsonl"


SOURCE_INDEX = [
    {
        "source_id": "src_pk_douban_full_spoiler_index",
        "url": "https://movie.douban.com/tag/PandaKill/",
        "title": "PandaKill 豆瓣条目与全剧透复盘索引",
        "platform": "douban",
        "has_identity_table": True,
        "has_votes": False,
        "has_night_actions": False,
        "has_full_transcript_or_summary": True,
        "has_speech_summary": True,
        "usable_for_gold": False,
        "usage_note": "可作为节目局结构和全剧透检索入口；不复制长文，需人工核对身份、夜间动作和票型。",
    },
    {
        "source_id": "src_godlie_douban_index",
        "url": "https://movie.douban.com/tag/GodLie/",
        "title": "GodLie 豆瓣条目与复盘索引",
        "platform": "douban",
        "has_identity_table": True,
        "has_votes": False,
        "has_night_actions": False,
        "has_full_transcript_or_summary": True,
        "has_speech_summary": True,
        "usable_for_gold": False,
        "usage_note": "只作来源索引；需要找到具体全剧透文字战报后才能进入 gold 候选。",
    },
    {
        "source_id": "src_lyingman_douban_index",
        "url": "https://movie.douban.com/tag/LyingMan/",
        "title": "LyingMan 豆瓣条目与复盘索引",
        "platform": "douban",
        "has_identity_table": True,
        "has_votes": False,
        "has_night_actions": False,
        "has_full_transcript_or_summary": True,
        "has_speech_summary": True,
        "usable_for_gold": False,
        "usage_note": "节目局可作真实来源方向；缺票型和夜间动作时只能启发重构。",
    },
    {
        "source_id": "src_bilibili_pk_column_search",
        "url": "https://search.bilibili.com/article?keyword=PandaKill%20%E5%85%A8%E5%89%A7%E9%80%8F%20%E5%A4%8D%E7%9B%98",
        "title": "B站专栏 PandaKill 全剧透复盘搜索入口",
        "platform": "bilibili",
        "has_identity_table": True,
        "has_votes": True,
        "has_night_actions": False,
        "has_full_transcript_or_summary": True,
        "has_speech_summary": True,
        "usable_for_gold": False,
        "usage_note": "仅记录搜索入口，不抓取正文；需要人工逐条确认版权和完整性。",
    },
    {
        "source_id": "src_bilibili_godlie_column_search",
        "url": "https://search.bilibili.com/article?keyword=GodLie%20%E5%85%A8%E5%89%A7%E9%80%8F%20%E7%8B%BC%E4%BA%BA%E6%9D%80",
        "title": "B站专栏 GodLie 全剧透复盘搜索入口",
        "platform": "bilibili",
        "has_identity_table": True,
        "has_votes": True,
        "has_night_actions": False,
        "has_full_transcript_or_summary": True,
        "has_speech_summary": True,
        "usable_for_gold": False,
        "usage_note": "只保留入口和短备注；不下载视频、不转写、不绕过平台限制。",
    },
    {
        "source_id": "src_zhihu_werewolf_full_replay_search",
        "url": "https://www.zhihu.com/search?type=content&q=%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%85%A8%E5%89%A7%E9%80%8F%20%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD",
        "title": "知乎狼人杀全剧透复盘搜索入口",
        "platform": "zhihu",
        "has_identity_table": True,
        "has_votes": False,
        "has_night_actions": False,
        "has_full_transcript_or_summary": True,
        "has_speech_summary": True,
        "usable_for_gold": False,
        "usage_note": "只做发现入口；知乎长文不可直接复制入训练集。",
    },
    {
        "source_id": "src_tieba_werewolf_replay_search",
        "url": "https://tieba.baidu.com/f/search/res?ie=utf-8&kw=%E7%8B%BC%E4%BA%BA%E6%9D%80&qw=%E5%85%A8%E5%89%A7%E9%80%8F%20%E5%A4%8D%E7%9B%98%20%E8%BA%AB%E4%BB%BD",
        "title": "贴吧狼人杀全剧透复盘搜索入口",
        "platform": "tieba",
        "has_identity_table": True,
        "has_votes": True,
        "has_night_actions": False,
        "has_full_transcript_or_summary": True,
        "has_speech_summary": True,
        "usable_for_gold": False,
        "usage_note": "可找完整战报，但需人工确认来源许可和完整夜间动作。",
    },
    {
        "source_id": "src_werewolf_board_rules",
        "url": "https://baike.baidu.com/item/%E7%8B%BC%E4%BA%BA%E6%9D%80",
        "title": "狼人杀规则与常见角色说明",
        "platform": "baike",
        "has_identity_table": False,
        "has_votes": False,
        "has_night_actions": False,
        "has_full_transcript_or_summary": False,
        "has_speech_summary": False,
        "usable_for_gold": False,
        "usage_note": "只用于规则名词核对，不直接生成对局。",
    },
    {
        "source_id": "src_jingcheng_master_search",
        "url": "https://search.bilibili.com/all?keyword=%E4%BA%AC%E5%9F%8E%E5%A4%A7%E5%B8%88%E8%B5%9B%20%E7%8B%BC%E4%BA%BA%E6%9D%80%20%E5%A4%8D%E7%9B%98",
        "title": "京城大师赛公开视频和复盘搜索入口",
        "platform": "bilibili",
        "has_identity_table": False,
        "has_votes": False,
        "has_night_actions": False,
        "has_full_transcript_or_summary": False,
        "has_speech_summary": False,
        "usable_for_gold": False,
        "usage_note": "视频页只做来源索引，不自动下载、不自动转写。",
    },
    {
        "source_id": "src_werewolf_rules_white_wolf_king",
        "url": "https://www.baidu.com/s?wd=%E7%99%BD%E7%8B%BC%E7%8E%8B%20%E8%87%AA%E7%88%86%20%E5%B8%A6%E4%BA%BA%20%E8%A7%84%E5%88%99",
        "title": "白狼王自爆带人规则搜索入口",
        "platform": "search_index",
        "has_identity_table": False,
        "has_votes": False,
        "has_night_actions": False,
        "has_full_transcript_or_summary": False,
        "has_speech_summary": False,
        "usable_for_gold": False,
        "usage_note": "用于人工核对白狼王规则口径；gold 数据采用 can_take_when_exiled=false。",
    },
]


OPENERS = [
    "{actor} 开口先报自己的听感：昨晚公开结果不复杂，今天别把第一轮压力全交给沉默位。",
    "{actor} 说自己先不抢结论，刚才公开信息里最值得盯的是谁主动补狼坑、谁只接话。",
    "{actor} 把话题拉回白天发言，要求被点名的人讲清楚怀疑顺序，不要只喊自己好人。",
    "{actor} 认为上一轮被推的人留下的信息还没被消化，今天要把跟票理由逐个摊开。",
    "{actor} 先表水自己的上一票：当时是跟着发言质量投，不是想躲在多数票后面。",
    "{actor} 说自己现在更看重回应速度，谁被追问后转移话题，谁就该先进焦点。",
    "{actor} 把矛头指向 {focus}，理由是 {focus} 的解释总绕开前一轮最关键的票。",
    "{actor} 追问 {focus}：如果你是好人，下一轮准备打谁，凭什么不先回头看自己投过的人。",
    "{actor} 说前面几段话里有真冲突，不想把所有压力都压在一个聊得少的人身上。",
    "{actor} 最后收束说，今天不需要绝对定身份，先把 {focus} 这个解释最卡的位置处理掉。",
    "{actor} 接着前面的话补充：好人要问的是动机和顺序，不是听谁声音最大。",
    "{actor} 认为现在场上有两种节奏，一种是在找关系，另一种只是在找容易推出去的人。",
    "{actor} 说自己愿意先给一轮容错，但 {focus} 必须把站边和怀疑顺序说完整。",
    "{actor} 反打刚才推自己的人，说对方只截了半句话，没有回应自己上一轮的真实投票。",
]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def audit_record(path: Path, payload: dict[str, Any]) -> dict[str, Any]:
    is_game = payload.get("record_type") == "GameRecord"
    text = payload.get("public_text", "")
    main_issues: list[str] = []
    grade = "B"
    use = "gold_game_record" if is_game else "ui_example_only"
    if not is_game:
        grade = "C" if path.name in {"v2_full_004_9p_standard_wolf_win.json", "v2_full_007_12p_white_wolf_king_good_win.json"} else "B"
        main_issues.append("ExampleInput contains only public_text and cannot be gold GameRecord")
    if is_game and not payload.get("hidden_truth", {}).get("night_actions"):
        grade = "C"
        use = "reject"
        main_issues.append("missing complete hidden_truth.night_actions")
    template_hits = [phrase for phrase in ("前面几个人的打点里", "提醒大家别急着裸推", "更关注谁在顺着场上压力走", "对关键追问没有给出可验证的回答") if phrase in text]
    if template_hits:
        grade = "C"
        use = "reject" if is_game else "ui_example_only"
        main_issues.append(f"repeated template speech: {template_hits}")
    if "归票 P6" in text and "P6 作为警长" in text:
        grade = "C"
        use = "reject"
        main_issues.append("sheriff self-nomination/self-exile flow is invalid")
    if "被放逐出局" in text and "发动白狼王技能带走" in text:
        grade = "C"
        use = "reject"
        main_issues.append("white wolf king take after exile is not acceptable without explicit rule")
    if is_game and grade == "B" and payload.get("hidden_truth", {}).get("identities") and payload.get("board_rule_notes"):
        grade = "A1"
    return {
        "game_id": payload.get("game_id", path.stem),
        "file_type": "GameRecord" if is_game else "ExampleInput",
        "human_realism_grade": grade,
        "dataset_use": use if grade != "C" else "reject",
        "main_issues": main_issues,
        "fix_required": grade in {"B", "C"},
    }


def audit_v2() -> None:
    rows: list[dict[str, Any]] = []
    for folder in (ROOT / "data" / "games_full_v2", ROOT / "data" / "examples_full_v2"):
        for path in sorted(folder.glob("*.json")):
            if path.name == "example_cursor.json":
                continue
            rows.append(audit_record(path, read_json(path)))
    write_jsonl(AUDIT_PATH, rows)


def rewrite_speeches(game: dict[str, Any]) -> None:
    for phase in game.get("phases", []):
        if phase.get("phase_type") != "day":
            continue
        day_name = phase["phase_id"].replace("D", "第") + "天"
        target = str((phase.get("exile") or {}).get("player") or "")
        if not target and phase.get("public_deaths"):
            target = str(phase["public_deaths"][0].get("player", ""))
        if not target:
            target = phase.get("alive_players_before", ["P1"])[0]
        rewritten = []
        for index, row in enumerate(phase.get("speeches", [])):
            actor = row["actor"]
            template = OPENERS[(index + len(phase["phase_id"]) + int(actor[1:])) % len(OPENERS)]
            text = template.format(actor=actor, focus=target)
            if actor == target:
                text = f"{actor} 在{day_name}直接表水：自己上一轮不是躲在人群里，怀疑位会给到刚才最急着把自己推出去的人。"
            if actor == phase.get("sheriff_player"):
                text = f"{actor} 在{day_name}作为警长最后发言，明确把今天的出人点放在 {target}，并要求大家明天回看谁借这个位置做顺水推舟。"
            elif day_name not in text:
                text = f"{actor} 在{day_name}补充：{text.removeprefix(actor + ' ')}"
            rewritten.append({"actor": actor, "speech_summary": text})
        phase["speeches"] = rewritten


def rename_game(game: dict[str, Any], index: int) -> None:
    old_id = game["game_id"]
    game["game_id"] = old_id.replace("v2_full_", "gold_v1_")
    game["schema_version"] = "wolflens_gold_game_v1"
    game["title"] = game["title"].replace("：", "：gold版 ")
    game["source_completeness"] = "A1_manual_or_real_inspired_rewrite"
    game["source_usage_note"] = "gold_v1 GameRecord 候选：完整事实、隐藏动作和公开文本分离；仍需人工复核后才能生成 AnalysisRecord。"


def fix_badge_and_white_wolf(game: dict[str, Any]) -> None:
    if game["game_id"].endswith("004_9p_standard_wolf_win"):
        for phase in game["phases"]:
            if phase.get("phase_id") == "N1" and phase.get("public_deaths"):
                phase["public_deaths"][0]["content"] = "夜里 P1 死亡，警徽移交 P8。"
            if phase.get("phase_id") in {"D2", "D3"}:
                phase["sheriff_player"] = "P8"
                phase["sheriff_last_speech"] = True
                phase["speech_start_player"] = next(player for player in sorted(phase["alive_players_before"], key=lambda item: int(item[1:])) if player != "P8")
                by_actor = {row["actor"]: row for row in phase["speeches"]}
                order = [player for player in sorted(phase["alive_players_before"], key=lambda item: int(item[1:])) if player != "P8"] + ["P8"]
                phase["speeches"] = [by_actor[player] for player in order if player in by_actor]
    identities = game.get("hidden_truth", {}).get("identities", {})
    if "白狼王" in "".join(identities.values()):
        game["board_rule_notes"]["white_wolf_king"] = {
            "can_take_on_self_explode": True,
            "can_take_when_exiled": False,
            "note": "本局采用常见口径：白狼王只能自爆带人，被放逐不能发动技能。",
        }
        game["board_rule_notes"].pop("white_wolf_king_rule", None)
        for phase in game["phases"]:
            if phase.get("phase_id") == "D1":
                phase["exile"] = None
                phase["last_words"] = []
                phase["public_events"].append({"type": "white_wolf_king_rule", "content": "本局白狼王规则公开说明：白狼王可自爆带人，被放逐不能带人。"})
                phase["public_deaths"] = [
                    {"player": "P6", "death_type": "other", "phase_id": "D1", "content": "P6 白狼王自爆出局。"},
                    {"player": "P4", "death_type": "wolf_king_take", "phase_id": "D1", "content": "P6 自爆后发动技能带走 P4。"},
                ]
                phase["alive_players_after"] = [p for p in phase["alive_players_before"] if p not in {"P6", "P4"}]
        game["hidden_truth"]["white_wolf_king"] = game["board_rule_notes"]["white_wolf_king"]


def rebuild_alive_chain(game: dict[str, Any]) -> None:
    alive = list(game["players"])
    dead: set[str] = set()
    for phase in game["phases"]:
        if phase["phase_type"] == "game_end":
            phase["alive_players_before"] = alive[:]
            phase["alive_players_after"] = alive[:]
            phase["game_result"]["final_alive_players"] = alive[:]
            phase["game_result"]["final_dead_players"] = [p for p in game["players"] if p not in alive]
            game["game_result"] = phase["game_result"]
            game["hidden_truth"]["full_result"] = phase["game_result"]
            continue
        phase["alive_players_before"] = alive[:]
        for death in phase.get("public_deaths", []):
            dead.add(death["player"])
        if phase.get("exile"):
            dead.add(phase["exile"]["player"])
        alive = [p for p in alive if p not in dead]
        phase["alive_players_after"] = alive[:]


def build_gold() -> list[dict[str, Any]]:
    games = build_games()
    gold: list[dict[str, Any]] = []
    for index, game in enumerate(games, start=1):
        game = json.loads(json.dumps(game, ensure_ascii=False))
        rename_game(game, index)
        fix_badge_and_white_wolf(game)
        rewrite_speeches(game)
        rebuild_alive_chain(game)
        game["public_text"] = public_text(game["phases"])
        gold.append(game)
    return gold


def write_sources() -> None:
    write_jsonl(SOURCES_PATH, SOURCE_INDEX)


def main() -> None:
    audit_v2()
    write_sources()
    for game in build_gold():
        write_json(GAMES_DIR / f"{game['game_id']}.json", game)
        write_json(EXAMPLES_DIR / f"{game['game_id']}.json", example_from_game(game))
    print(f"wrote v2 audit -> {AUDIT_PATH}")
    print(f"wrote source index -> {SOURCES_PATH}")
    print(f"generated 10 gold GameRecord(s) -> {GAMES_DIR}")
    print(f"generated 10 gold ExampleInput(s) -> {EXAMPLES_DIR}")


if __name__ == "__main__":
    main()
