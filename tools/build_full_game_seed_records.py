from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
GAMES_FULL_DIR = ROOT / "data" / "games_full"
EXAMPLES_FULL_DIR = ROOT / "data" / "examples_full"


def p(count: int) -> list[str]:
    return [f"P{i}" for i in range(1, count + 1)]


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def speech(actor: str, summary: str, simulated: bool = False) -> dict[str, Any]:
    row = {"actor": actor, "speech_summary": summary}
    if simulated:
        row.update(
            {
                "is_simulated": True,
                "simulated_by": "manual",
                "simulation_reason": "真实来源缺少普通发言细节，人工补全非关键发言摘要。",
            }
        )
    return row


def event(event_type: str, **kwargs: Any) -> dict[str, Any]:
    return {"type": event_type, **kwargs}


def make_phase(
    phase_id: str,
    phase_type: str,
    alive_before: list[str],
    *,
    public_events: list[dict[str, Any]] | None = None,
    speeches: list[dict[str, Any]] | None = None,
    votes: dict[str, str] | None = None,
    public_deaths: list[dict[str, Any]] | None = None,
    exile: dict[str, Any] | None = None,
    last_words: list[dict[str, Any]] | None = None,
    game_result: dict[str, Any] | None = None,
    sheriff_player: str | None = None,
    speech_order_rule: str = "",
    speech_start_player: str = "",
    speech_direction: str = "clockwise",
    sheriff_last_speech: bool = False,
) -> dict[str, Any]:
    dead = {item["player"] for item in public_deaths or []}
    if exile:
        dead.add(exile["player"])
    alive_after = [player for player in alive_before if player not in dead]
    return {
        "phase_id": phase_id,
        "phase_type": phase_type,
        "alive_players_before": alive_before,
        "speech_order_rule": speech_order_rule,
        "sheriff_player": sheriff_player,
        "speech_start_player": speech_start_player,
        "speech_direction": speech_direction,
        "sheriff_last_speech": sheriff_last_speech,
        "speeches": speeches or [],
        "votes": votes or {},
        "public_events": public_events or [],
        "public_deaths": public_deaths or [],
        "exile": exile,
        "last_words": last_words or [],
        "alive_players_after": alive_after,
        "game_result": game_result,
    }


def public_text(phases: list[dict[str, Any]]) -> str:
    chunks: list[str] = []
    for phase in phases:
        if phase["phase_type"] == "night":
            chunks.extend(item["content"] for item in phase["public_events"] if item.get("content"))
            chunks.extend(item["content"] for item in phase["public_deaths"] if item.get("content"))
        elif phase["phase_type"] in {"sheriff_election", "day"}:
            chunks.extend(item["content"] for item in phase["public_events"] if item.get("content"))
            chunks.extend(f"{item['actor']}：{item['speech_summary']}" for item in phase["speeches"])
            if phase.get("votes"):
                grouped: dict[str, list[str]] = {}
                for voter, target in phase["votes"].items():
                    grouped.setdefault(target, []).append(voter)
                vote_text = "；".join(f"{'、'.join(voters)} 投 {target}" for target, voters in grouped.items())
                chunks.append(f"投票时 {vote_text}。")
            if phase.get("exile"):
                chunks.append(f"{phase['exile']['player']} 出局。")
            for last in phase.get("last_words", []):
                chunks.append(f"{last['player']} 遗言：{last['content']}")
            for death in phase.get("public_deaths", []):
                chunks.append(death["content"])
        elif phase["phase_type"] == "game_end" and phase.get("game_result"):
            result = phase["game_result"]
            chunks.append(f"游戏结束，{result['winner_label']}获胜，原因是{result['win_reason_label']}。")
    return "".join(chunks)


def record(
    game_id: str,
    title: str,
    source_type: str,
    source_url: str,
    source_title: str,
    source_platform: str,
    source_completeness: str,
    board_config: str,
    win_condition: str,
    has_sheriff: bool,
    players: list[str],
    phases: list[dict[str, Any]],
    identities: dict[str, str],
    night_actions: list[dict[str, Any]],
    result: dict[str, Any],
    simulated_fields: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "record_type": "GameRecord",
        "schema_version": "wolflens_full_game_v1",
        "game_id": game_id,
        "title": title,
        "source_type": source_type,
        "source_url": source_url,
        "source_title": source_title,
        "source_platform": source_platform,
        "source_completeness": source_completeness,
        "source_usage_note": "完整局种子数据；公共文本为原创整理，不复制网页或节目正文。",
        "copyright_note": "仅保留公开来源索引与短备注；训练或展示文本为原创整理。",
        "board_config": board_config,
        "win_condition": win_condition,
        "has_sheriff": has_sheriff,
        "players": players,
        "hidden_truth": {"identities": identities, "night_actions": night_actions, "full_result": result},
        "phases": phases,
        "public_text": public_text(phases),
        "game_result": result,
        "simulated_completion_fields": simulated_fields or [],
    }


def example_from_game(game: dict[str, Any]) -> dict[str, Any]:
    return {
        "record_type": "ExampleInput",
        "schema_version": "wolflens_full_game_v1",
        "example_id": f"example_{game['game_id']}",
        "game_id": game["game_id"],
        "title": game["title"],
        "board_config": game["board_config"],
        "win_condition": game["win_condition"],
        "has_sheriff": game["has_sheriff"],
        "players": game["players"],
        "selected_player": game["players"][0],
        "public_text": game["public_text"],
        "source_type": game["source_type"],
        "source_url": game["source_url"],
        "source_title": game["source_title"],
        "source_platform": game["source_platform"],
        "source_completeness": game["source_completeness"],
        "source_usage_note": game["source_usage_note"],
        "copyright_note": game["copyright_note"],
    }


def build_games() -> list[dict[str, Any]]:
    # 1. 6-player no-sheriff full game.
    alive = p(6)
    phases1 = [
        make_phase("N0", "night", alive, public_events=[event("night_result", content="第零夜平安夜。")]),
        make_phase(
            "D1",
            "day",
            alive,
            speech_order_rule="no_sheriff_peace_random_clockwise",
            speech_start_player="P3",
            speech_direction="clockwise",
            speeches=[
                speech("P3", "P3 先说昨晚平安夜，今天不要急着裸投，等后面身份牌和发言出来再判断。"),
                speech("P4", "P4 跳预言家给 P2 金水，说验 P2 是因为 P2 开局一直在看 P3 的态度。"),
                speech("P5", "P5 追问 P4 为什么先验 P2，以及如果 P4 晚上还活着下一验会放在哪里。"),
                speech("P6", "P6 认为 P4 的金水理由有点绕，P2 接金水后也要讲自己的站边标准。"),
                speech("P1", "P1 跳预言家查杀 P4，理由是 P4 开局急着找抗推。"),
                speech("P2", "P2 接 P4 金水后站 P4，但承认自己主要是听感，还没完整比较 P1、P4 的验人理由。"),
            ],
            votes={"P1": "P4", "P2": "P1", "P3": "P4", "P4": "P1", "P5": "P4", "P6": "P4"},
            exile={"player": "P4", "death_type": "day_exile", "phase_id": "D1"},
            last_words=[{"player": "P4", "content": "P4 遗言坚持 P1 是悍跳，P2 是自己的金水。"}],
        ),
        make_phase(
            "N1",
            "night",
            ["P1", "P2", "P3", "P5", "P6"],
            public_deaths=[{"player": "P5", "death_type": "night_kill", "phase_id": "N1", "content": "夜里 P5 死亡。"}],
        ),
        make_phase(
            "D2",
            "day",
            ["P1", "P2", "P3", "P6"],
            speech_order_rule="no_sheriff_after_death_next_clockwise",
            speech_start_player="P6",
            speech_direction="clockwise",
            speeches=[
                speech("P6", "P6 认为夜里 P5 死亡像是在压掉要求补验人的位置。"),
                speech("P1", "P1 说 P4 出局后 P2 的金水关系要回头看，今天优先出 P2。"),
                speech("P2", "P2 表水说自己只是听感站边，反打 P1 借夜死带节奏。"),
                speech("P3", "P3 认为 P2 两天都没有补出独立逻辑，愿意跟 P1 出 P2。"),
            ],
            votes={"P1": "P2", "P2": "P1", "P3": "P2", "P6": "P2"},
            exile={"player": "P2", "death_type": "day_exile", "phase_id": "D2"},
            last_words=[{"player": "P2", "content": "P2 遗言说 P1 还可能是狼，P6 不要只跟票。"}],
        ),
        make_phase(
            "END",
            "game_end",
            ["P1", "P3", "P6"],
            game_result={
                "winner": "good",
                "winner_label": "好人阵营",
                "win_reason": "wolves_exiled",
                "win_reason_label": "两名狼人均被放逐",
                "final_alive_players": ["P1", "P3", "P6"],
                "final_dead_players": ["P2", "P4", "P5"],
            },
        ),
    ]
    game1 = record(
        "full_001_6p_standard_good_win",
        "6人标准局完整局：双预言家对跳后好人胜利",
        "manual_test_case",
        "",
        "人工完整测试局",
        "local_manual",
        "A1",
        "6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长",
        "kill_side",
        False,
        alive,
        phases1,
        {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "狼人", "P5": "守卫", "P6": "平民"},
        [{"phase_id": "N1", "wolves_kill": "P5", "guard_protects": "P1"}],
        phases1[-1]["game_result"],
    )

    # 2. 9-player sheriff full game.
    players9 = p(9)
    phases2 = [
        make_phase("N0", "night", players9, public_events=[event("night_result", content="第零夜平安夜。")]),
        make_phase(
            "D1",
            "day",
            players9,
            sheriff_player="P1",
            speech_order_rule="sheriff_decides_direction_sheriff_last",
            speech_start_player="P2",
            speech_direction="clockwise",
            sheriff_last_speech=True,
            public_events=[event("sheriff_election", content="警上 P1 跳预言家给 P6 金水，警徽流留 P4、P8，随后 P1 当选警长。")],
            speeches=[
                speech("P2", "P2 警下说暂时认 P1，但要看 P7 怎么表水。"),
                speech("P3", "P3 打 P7 像跟票位，要求他给独立理由。"),
                speech("P4", "P4 追问 P1 为什么先验 P6，保留警上意见。"),
                speech("P5", "P5 认为 P1 的警徽流能听，但还要等白天结束后再回头看票型。"),
                speech("P6", "P6 接金水后站 P1，提醒别把警长票当身份。"),
                speech("P7", "P7 表水很短，只说先跟警长，没有解释 P3 的问题。"),
                speech("P8", "P8 要 P3 给第二狼坑，不接受只打 P7。"),
                speech("P9", "P9 认为 P4 的追问有用，想回看警上顺序。"),
                speech("P1", "P1 警长末置位归票 P7，理由是 P7 表水没有独立判断。"),
            ],
            votes={"P1": "P7", "P2": "P7", "P3": "P7", "P4": "P3", "P5": "P7", "P6": "P7", "P7": "P3", "P8": "P3", "P9": "P3"},
            exile={"player": "P7", "death_type": "day_exile", "phase_id": "D1"},
            last_words=[{"player": "P7", "content": "P7 遗言说自己只是跟警长，P3 打点太急。"}],
        ),
        make_phase(
            "N1",
            "night",
            ["P1", "P2", "P3", "P4", "P5", "P6", "P8", "P9"],
            public_deaths=[{"player": "P1", "death_type": "night_kill", "phase_id": "N1", "content": "夜里 P1 死亡，警徽移交 P6。"}],
        ),
        make_phase(
            "D2",
            "day",
            ["P2", "P3", "P4", "P5", "P6", "P8", "P9"],
            sheriff_player="P6",
            speech_order_rule="sheriff_decides_direction_sheriff_last",
            speech_start_player="P5",
            speech_direction="counterclockwise",
            sheriff_last_speech=True,
            speeches=[
                speech("P5", "P5 认为 P8 昨天保 P7 的方式像补位。"),
                speech("P4", "P4 说自己投 P3 是因为 P3 只打单点，不代表保 P7。"),
                speech("P3", "P3 反问 P4 为什么不先看 P7 表水。"),
                speech("P2", "P2 继续站 P1 视角，认为 P8 比 P4 更像狼。"),
                speech("P9", "P9 说 P4 的解释能听，但 P8 要交代昨天投 P3。"),
                speech("P8", "P8 表水说自己只是觉得 P3 打人太猛，不是保 P7。"),
                speech("P6", "P6 末置位归票 P8，要求先处理昨天站 P7 的位置。"),
            ],
            votes={"P2": "P8", "P3": "P8", "P4": "P3", "P5": "P8", "P6": "P8", "P8": "P3", "P9": "P8"},
            exile={"player": "P8", "death_type": "day_exile", "phase_id": "D2"},
            last_words=[{"player": "P8", "content": "P8 遗言说 P4 才是顺推抗推的人。"}],
        ),
        make_phase(
            "N2",
            "night",
            ["P2", "P3", "P4", "P5", "P6", "P9"],
            public_deaths=[{"player": "P5", "death_type": "night_kill", "phase_id": "N2", "content": "夜里 P5 死亡。"}],
        ),
        make_phase(
            "D3",
            "day",
            ["P2", "P3", "P4", "P6", "P9"],
            sheriff_player="P6",
            speech_order_rule="sheriff_decides_direction_sheriff_last",
            speech_start_player="P4",
            speech_direction="counterclockwise",
            sheriff_last_speech=True,
            speeches=[
                speech("P4", "P4 说自己两天都在质疑 P3 的单点打法，不是狼队保护。"),
                speech("P3", "P3 指出 P2 从第一天开始就替 P8 轻轻带过。"),
                speech("P2", "P2 表水说自己一直站 P1 真预视角，反打 P3 借票型找抗推。"),
                speech("P9", "P9 认为 P2 对 P8 的解释最薄，今天想出 P2。"),
                speech("P6", "P6 归票 P2，理由是 P2 和 P8 的互动最像同组。"),
            ],
            votes={"P2": "P3", "P3": "P2", "P4": "P2", "P6": "P2", "P9": "P2"},
            exile={"player": "P2", "death_type": "day_exile", "phase_id": "D3"},
            last_words=[{"player": "P2", "content": "P2 遗言说 P4 的票型也要回头看。"}],
        ),
        make_phase(
            "END",
            "game_end",
            ["P3", "P4", "P6", "P9"],
            game_result={
                "winner": "good",
                "winner_label": "好人阵营",
                "win_reason": "wolves_exiled",
                "win_reason_label": "三名狼人均被放逐",
                "final_alive_players": ["P3", "P4", "P6", "P9"],
                "final_dead_players": ["P1", "P2", "P5", "P7", "P8"],
            },
        ),
    ]
    game2 = record(
        "full_002_9p_sheriff_good_win",
        "9人预女猎完整局：警长继任后好人胜利",
        "real_inspired_rewrite",
        "https://movie.douban.com/review/13043588/",
        "PandaKill 全剧透复盘索引",
        "douban",
        "A1",
        "9人标准局：预言家、女巫、猎人、3狼人、3平民；屠边；有警长",
        "kill_side",
        True,
        players9,
        phases2,
        {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "平民", "P5": "女巫", "P6": "平民", "P7": "狼人", "P8": "狼人", "P9": "猎人"},
        [{"phase_id": "N1", "wolves_kill": "P1"}, {"phase_id": "N2", "wolves_kill": "P5"}],
        phases2[-1]["game_result"],
        ["D2.speeches", "D3.speeches"],
    )

    # Remaining games use compact helper definitions for readability.
    game3 = _game_12_standard()
    game4 = _game_white_wolf_king()
    game5 = _game_8p_kill_all()
    return [game1, game2, game3, game4, game5]


def _game_12_standard() -> dict[str, Any]:
    players = p(12)
    phases = [
        make_phase("N0", "night", players, public_events=[event("night_result", content="第零夜平安夜。")]),
        make_phase(
            "D1", "day", players, sheriff_player="P2", speech_order_rule="sheriff_decides_direction_sheriff_last", speech_start_player="P3", speech_direction="clockwise", sheriff_last_speech=True, public_events=[event("sheriff_election", content="警上 P2 跳预言家给 P9 金水，警徽流留 P6、P11；P5 对跳预言家查杀 P2，警徽流留 P8、P12；随后 P2 当选警长。")],
            speeches=[speech("P3", "P3 认为 P5 查杀太直接但理由少。"), speech("P4", "P4 站 P5，认为查杀力度更强。"), speech("P5", "P5 对跳预言家查杀 P2，警徽流留 P8、P12。"), speech("P6", "P6 认 P2，觉得 P2 的警徽流更连贯。"), speech("P7", "P7 说 P5 狼坑报得少，先不站死。"), speech("P8", "P8 站 P5，认为 P2 拿警长后容易强归票。"), speech("P9", "P9 接 P2 金水后站 P2，要求站 P5 的人解释狼坑。"), speech("P10", "P10 追问 P5 为什么只打 P2。"), speech("P11", "P11 认为 P2 发言链完整。"), speech("P12", "P12 站 P5，但承认 P5 要补下一验。"), speech("P1", "P1 说先听完两边，不急着吃查杀。"), speech("P2", "P2 跳预言家给 P9 金水，警徽流留 P6、P11，归票 P5。")],
            votes={"P1": "P5", "P2": "P5", "P3": "P5", "P4": "P2", "P5": "P2", "P6": "P5", "P7": "P2", "P8": "P2", "P9": "P5", "P10": "P5", "P11": "P5", "P12": "P2"},
            exile={"player": "P5", "death_type": "day_exile", "phase_id": "D1"}, last_words=[{"player": "P5", "content": "P5 遗言坚持 P2 是狼，要求回头看 P8、P12。"}]),
        make_phase("N1", "night", ["P1", "P2", "P3", "P4", "P6", "P7", "P8", "P9", "P10", "P11", "P12"], public_deaths=[{"player": "P7", "death_type": "night_kill", "phase_id": "N1", "content": "夜里 P7 死亡。"}]),
        make_phase("D2", "day", ["P1", "P2", "P3", "P4", "P6", "P8", "P9", "P10", "P11", "P12"], sheriff_player="P2", speech_order_rule="sheriff_decides_direction_sheriff_last", speech_start_player="P3", speech_direction="clockwise", sheriff_last_speech=True, speeches=[speech("P3", "P3 认为夜死 P7 后 P8 的站边要重点看。"), speech("P4", "P4 表水说自己只是吃查杀力度，不是保 P5。"), speech("P6", "P6 追问 P8 为什么投 P2。"), speech("P8", "P8 说自己不信 P2 的警长位，但承认 P5 狼坑少。"), speech("P9", "P9 认为 P8 的改口太晚。"), speech("P10", "P10 说 P4、P8 里 P8 更像同伴。"), speech("P11", "P11 要求 P12 解释为什么接着站 P5。"), speech("P12", "P12 表水说自己只是觉得 P5 查杀有力度。"), speech("P1", "P1 认为 P8 的站边和改口最可疑。"), speech("P2", "P2 警长末置位归票 P8。")], votes={"P1": "P8", "P2": "P8", "P3": "P8", "P4": "P1", "P6": "P8", "P8": "P1", "P9": "P8", "P10": "P8", "P11": "P8", "P12": "P1"}, exile={"player": "P8", "death_type": "day_exile", "phase_id": "D2"}, last_words=[{"player": "P8", "content": "P8 遗言说 P4 的站边也不干净。"}]),
        make_phase("N2", "night", ["P1", "P2", "P3", "P4", "P6", "P9", "P10", "P11", "P12"], public_deaths=[{"player": "P3", "death_type": "night_kill", "phase_id": "N2", "content": "夜里 P3 死亡。"}]),
        make_phase("D3", "day", ["P1", "P2", "P4", "P6", "P9", "P10", "P11", "P12"], sheriff_player="P2", speech_order_rule="sheriff_decides_direction_sheriff_last", speech_start_player="P4", speech_direction="clockwise", sheriff_last_speech=True, speeches=[speech("P4", "P4 表水说自己和 P8 没同组关系。"), speech("P6", "P6 认为 P4 的解释一直绕开 P5。"), speech("P9", "P9 说 P12 比 P4 更像倒钩失败。"), speech("P10", "P10 认为先出 P4 可以核对第一天站边。"), speech("P11", "P11 要 P12 说明为什么连续站错。"), speech("P12", "P12 说自己只是误判 P5，不该被当狼。"), speech("P1", "P1 站 P2 归票 P4。"), speech("P2", "P2 末置位归票 P4，安排下一轮看 P12。")], votes={"P1": "P4", "P2": "P4", "P4": "P12", "P6": "P4", "P9": "P12", "P10": "P4", "P11": "P4", "P12": "P4"}, exile={"player": "P4", "death_type": "day_exile", "phase_id": "D3"}, last_words=[{"player": "P4", "content": "P4 遗言说 P12 更像狼。"}]),
        make_phase("N3", "night", ["P1", "P2", "P6", "P9", "P10", "P11", "P12"], public_deaths=[{"player": "P9", "death_type": "night_kill", "phase_id": "N3", "content": "夜里 P9 死亡。"}]),
        make_phase("D4", "day", ["P1", "P2", "P6", "P10", "P11", "P12"], sheriff_player="P2", speech_order_rule="sheriff_decides_direction_sheriff_last", speech_start_player="P6", speech_direction="clockwise", sheriff_last_speech=True, speeches=[speech("P6", "P6 认为 P12 连续站错且没有新理由。"), speech("P10", "P10 同意出 P12，认为票型已经成链。"), speech("P11", "P11 说 P12 的表水只剩误判，缺少反打。"), speech("P12", "P12 表水说自己是好人，但承认前两轮判断都错。"), speech("P1", "P1 认为 P12 已经无法解释 P5、P8。"), speech("P2", "P2 归票 P12。")], votes={"P1": "P12", "P2": "P12", "P6": "P12", "P10": "P12", "P11": "P12", "P12": "P6"}, exile={"player": "P12", "death_type": "day_exile", "phase_id": "D4"}, last_words=[{"player": "P12", "content": "P12 遗言说好人已经赢了，自己聊不动。"}]),
        make_phase("END", "game_end", ["P1", "P2", "P6", "P10", "P11"], game_result={"winner": "good", "winner_label": "好人阵营", "win_reason": "wolves_exiled", "win_reason_label": "四名狼人均被放逐", "final_alive_players": ["P1", "P2", "P6", "P10", "P11"], "final_dead_players": ["P3", "P4", "P5", "P7", "P8", "P9", "P12"]}),
    ]
    return record("full_003_12p_standard_good_win", "12人标准局完整局：警徽流与连续站边回看", "real_inspired_rewrite", "https://movie.douban.com/review/13043800/", "PandaKill 全剧透复盘索引", "douban", "A1", "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长", "kill_side", True, players, phases, {"P1": "平民", "P2": "预言家", "P3": "女巫", "P4": "狼人", "P5": "狼人", "P6": "平民", "P7": "守卫", "P8": "狼人", "P9": "猎人", "P10": "平民", "P11": "平民", "P12": "狼人"}, [{"phase_id": "N1", "wolves_kill": "P7"}, {"phase_id": "N2", "wolves_kill": "P3"}, {"phase_id": "N3", "wolves_kill": "P9"}], phases[-1]["game_result"], ["D2.speeches", "D3.speeches", "D4.speeches"])


def _game_white_wolf_king() -> dict[str, Any]:
    players = p(12)
    phases = [
        make_phase("N0", "night", players, public_events=[event("night_result", content="第零夜平安夜。")]),
        make_phase("D1", "day", players, sheriff_player="P3", speech_order_rule="sheriff_decides_direction_sheriff_last", speech_start_player="P4", speech_direction="clockwise", sheriff_last_speech=True, public_events=[event("sheriff_election", content="警上 P3 跳预言家给 P8 金水，警徽流留 P4、P9；P6 对跳预言家给 P11 金水，反打 P3 抢警长；随后 P3 当选警长。")], speeches=[speech("P4", "P4 质疑 P6 只报金水，没有验人心路。"), speech("P5", "P5 要 P6 补下一验，否则不能只靠 P11 金水。"), speech("P6", "P6 继续坚持 P3 是悍跳，认为自己的 P11 金水能撑起视角。"), speech("P7", "P7 说自己先听完白天发言，不把 P6 直接打死。"), speech("P8", "P8 接 P3 金水后站 P3。"), speech("P9", "P9 要两边都报验人计划。"), speech("P10", "P10 觉得 P4 质疑太早，但 P6 也要补理由。"), speech("P11", "P11 接 P6 金水后站 P6。"), speech("P12", "P12 站 P3，认为 P11 反打太快。"), speech("P1", "P1 站 P3，认为 P6 发言像临时补。"), speech("P2", "P2 说 P6 如果是真预应该解释为什么验 P11。"), speech("P3", "P3 警长末置位归票 P6。")], votes={"P1": "P6", "P2": "P6", "P3": "P6", "P4": "P6", "P5": "P3", "P6": "P3", "P7": "P6", "P8": "P6", "P9": "P6", "P10": "P3", "P11": "P3", "P12": "P6"}, exile={"player": "P6", "death_type": "day_exile", "phase_id": "D1"}, last_words=[{"player": "P6", "content": "P6 遗言说 P3 是悍跳。"}], public_deaths=[{"player": "P4", "death_type": "wolf_king_take", "phase_id": "D1", "content": "P6 发动白狼王技能带走 P4。"}]),
        make_phase("N1", "night", ["P1", "P2", "P3", "P5", "P7", "P8", "P9", "P10", "P11", "P12"], public_deaths=[{"player": "P10", "death_type": "night_kill", "phase_id": "N1", "content": "夜里 P10 死亡。"}]),
        make_phase("D2", "day", ["P1", "P2", "P3", "P5", "P7", "P8", "P9", "P11", "P12"], sheriff_player="P3", speech_order_rule="sheriff_decides_direction_sheriff_last", speech_start_player="P5", speech_direction="clockwise", sheriff_last_speech=True, speeches=[speech("P5", "P5 认为 P11 接金水后的站边最需要解释。"), speech("P7", "P7 说自己昨天没保 P6，只是想看票型。"), speech("P8", "P8 认为 P7 的保留态度像狼队缓冲。"), speech("P9", "P9 要 P11 解释为什么投 P3。"), speech("P11", "P11 表水说自己只是接金水站边。"), speech("P12", "P12 说 P11 的解释太像补话。"), speech("P1", "P1 认为先出 P11 能核对 P6。"), speech("P2", "P2 同意 P11 是第一焦点。"), speech("P3", "P3 末置位归票 P11。")], votes={"P1": "P11", "P2": "P11", "P3": "P11", "P5": "P11", "P7": "P5", "P8": "P11", "P9": "P11", "P11": "P5", "P12": "P11"}, exile={"player": "P11", "death_type": "day_exile", "phase_id": "D2"}, last_words=[{"player": "P11", "content": "P11 遗言说 P7 才是狼。"}]),
        make_phase("N2", "night", ["P1", "P2", "P3", "P5", "P7", "P8", "P9", "P12"], public_deaths=[{"player": "P2", "death_type": "night_kill", "phase_id": "N2", "content": "夜里 P2 死亡。"}]),
        make_phase("D3", "day", ["P1", "P3", "P5", "P7", "P8", "P9", "P12"], sheriff_player="P3", speech_order_rule="sheriff_decides_direction_sheriff_last", speech_start_player="P5", speech_direction="clockwise", sheriff_last_speech=True, speeches=[speech("P5", "P5 觉得 P7 的遗言关系要回头看。"), speech("P7", "P7 表水说自己一直没有硬保 P6。"), speech("P8", "P8 认为 P7 的两天发言都在拖延。"), speech("P9", "P9 站 P8，认为 P7、P11 更像同组。"), speech("P12", "P12 说 P7 前两天的站边解释比 P8 更薄。"), speech("P1", "P1 同意今天出 P7。"), speech("P3", "P3 归票 P7。")], votes={"P1": "P7", "P3": "P7", "P5": "P7", "P7": "P8", "P8": "P7", "P9": "P7", "P12": "P7"}, exile={"player": "P7", "death_type": "day_exile", "phase_id": "D3"}, last_words=[{"player": "P7", "content": "P7 遗言说 P12 也有狼面。"}]),
        make_phase("N3", "night", ["P1", "P3", "P5", "P8", "P9", "P12"], public_deaths=[{"player": "P9", "death_type": "night_kill", "phase_id": "N3", "content": "夜里 P9 死亡。"}]),
        make_phase("D4", "day", ["P1", "P3", "P5", "P8", "P12"], sheriff_player="P3", speech_order_rule="sheriff_decides_direction_sheriff_last", speech_start_player="P5", speech_direction="clockwise", sheriff_last_speech=True, speeches=[speech("P5", "P5 认为 P12 一直顺势站边。"), speech("P8", "P8 说 P12 两天都在补别人观点。"), speech("P12", "P12 表水说自己只是跟着场上观点更新。"), speech("P1", "P1 认为 P12 无法解释 P6、P11。"), speech("P3", "P3 归票 P12。")], votes={"P1": "P12", "P3": "P12", "P5": "P12", "P8": "P12", "P12": "P8"}, exile={"player": "P12", "death_type": "day_exile", "phase_id": "D4"}, last_words=[{"player": "P12", "content": "P12 遗言说自己聊不过。"}]),
        make_phase("END", "game_end", ["P1", "P3", "P5", "P8"], game_result={"winner": "good", "winner_label": "好人阵营", "win_reason": "wolves_exiled", "win_reason_label": "白狼王与三名狼人均被放逐", "final_alive_players": ["P1", "P3", "P5", "P8"], "final_dead_players": ["P2", "P4", "P6", "P7", "P9", "P10", "P11", "P12"]}),
    ]
    return record("full_004_12p_white_wolf_king_good_win", "12人白狼王守卫完整局：白狼王带走后好人胜利", "manual_test_case", "", "人工完整测试局", "local_manual", "A1", "12人白狼王守卫局：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长", "kill_side", True, players, phases, {"P1": "平民", "P2": "女巫", "P3": "预言家", "P4": "猎人", "P5": "平民", "P6": "白狼王", "P7": "狼人", "P8": "平民", "P9": "守卫", "P10": "平民", "P11": "狼人", "P12": "狼人"}, [{"phase_id": "N1", "wolves_kill": "P10"}, {"phase_id": "N2", "wolves_kill": "P2"}, {"phase_id": "N3", "wolves_kill": "P9"}], phases[-1]["game_result"])


def _game_8p_kill_all() -> dict[str, Any]:
    players = p(8)
    phases = [
        make_phase("N0", "night", players, public_events=[event("night_result", content="第零夜平安夜。")]),
        make_phase("D1", "day", players, speech_order_rule="no_sheriff_peace_random_clockwise", speech_start_player="P1", speech_direction="clockwise", speeches=[speech("P1", "P1 轻踩 P6，认为 P6 只在重复别人观点。"), speech("P2", "P2 说屠城局不能随便推出信息少的人。"), speech("P3", "P3 打 P4 一直旁观，要求 P4 给怀疑位。"), speech("P4", "P4 回应自己在等票型，更怀疑 P3 抢节奏。"), speech("P5", "P5 认为 P1 的打点不足以直接出 P6。"), speech("P6", "P6 表水说自己不是跟票，只是觉得 P3、P4 互打更有信息。"), speech("P7", "P7 认为 P2 的提醒有价值，但 P2 也要给狼坑。"), speech("P8", "P8 说 P3 把 P4 做成焦点太早。")], votes={"P1": "P6", "P2": "P3", "P3": "P4", "P4": "P3", "P5": "P6", "P6": "P3", "P7": "P3", "P8": "P3"}, exile={"player": "P3", "death_type": "day_exile", "phase_id": "D1"}, last_words=[{"player": "P3", "content": "P3 遗言说 P4 的旁观没有解释清楚，P8 像顺势打自己。"}]),
        make_phase("N1", "night", ["P1", "P2", "P4", "P5", "P6", "P7", "P8"], public_deaths=[{"player": "P2", "death_type": "night_kill", "phase_id": "N1", "content": "夜里 P2 死亡。"}]),
        make_phase("D2", "day", ["P1", "P4", "P5", "P6", "P7", "P8"], speech_order_rule="no_sheriff_after_death_next_clockwise", speech_start_player="P4", speech_direction="clockwise", speeches=[speech("P4", "P4 说 P2 死后要回看 P1、P7 谁在推动 P3。"), speech("P5", "P5 认为 P1 第一天轻踩 P6 像找抗推。"), speech("P6", "P6 说 P1 打自己但最后没投 P3，行为割裂。"), speech("P7", "P7 表水说自己只是认可 P2 的提醒。"), speech("P8", "P8 认为 P7 借 P2 的话藏票。"), speech("P1", "P1 反打 P6 一直把压力推回自己。")], votes={"P1": "P6", "P4": "P1", "P5": "P1", "P6": "P1", "P7": "P6", "P8": "P1"}, exile={"player": "P1", "death_type": "day_exile", "phase_id": "D2"}, last_words=[{"player": "P1", "content": "P1 遗言说 P7 才是跟着 P2 藏身份的人。"}]),
        make_phase("N2", "night", ["P4", "P5", "P6", "P7", "P8"], public_deaths=[{"player": "P5", "death_type": "night_kill", "phase_id": "N2", "content": "夜里 P5 死亡。"}]),
        make_phase("D3", "day", ["P4", "P6", "P7", "P8"], speech_order_rule="no_sheriff_after_death_next_clockwise", speech_start_player="P6", speech_direction="clockwise", speeches=[speech("P6", "P6 认为 P7 两天都在借别人观点站边。"), speech("P7", "P7 表水说自己一直在看抗推节奏，不是狼。"), speech("P8", "P8 说 P7 从 P2 到 P1 都在接别人话。"), speech("P4", "P4 认为 P7 的站边最像顺势藏身。")], votes={"P4": "P7", "P6": "P7", "P7": "P6", "P8": "P7"}, exile={"player": "P7", "death_type": "day_exile", "phase_id": "D3"}, last_words=[{"player": "P7", "content": "P7 遗言说自己被票型带走。"}]),
        make_phase("END", "game_end", ["P4", "P6", "P8"], game_result={"winner": "good", "winner_label": "好人阵营", "win_reason": "wolves_exiled", "win_reason_label": "两名狼人均被放逐", "final_alive_players": ["P4", "P6", "P8"], "final_dead_players": ["P1", "P2", "P3", "P5", "P7"]}),
    ]
    return record("full_005_8p_kill_all_good_win", "8人屠城无警长完整局：抗推节奏后好人胜利", "manual_test_case", "", "人工完整测试局", "local_manual", "A1", "8人自定义局：预言家、女巫、猎人、2狼人、3平民；屠城；无警长", "kill_all", False, players, phases, {"P1": "狼人", "P2": "预言家", "P3": "平民", "P4": "平民", "P5": "女巫", "P6": "猎人", "P7": "狼人", "P8": "平民"}, [{"phase_id": "N1", "wolves_kill": "P2"}, {"phase_id": "N2", "wolves_kill": "P5"}], phases[-1]["game_result"])


def main() -> None:
    for game in build_games():
        write_json(GAMES_FULL_DIR / f"{game['game_id']}.json", game)
        write_json(EXAMPLES_FULL_DIR / f"{game['game_id']}.json", example_from_game(game))
    print(f"generated 5 full GameRecord(s) -> {GAMES_FULL_DIR}")
    print(f"generated 5 full ExampleInput(s) -> {EXAMPLES_FULL_DIR}")


if __name__ == "__main__":
    main()
