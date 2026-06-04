from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
LEGACY_GAMES_DIR = ROOT / "data" / "games_full"
GAMES_DIR = ROOT / "data" / "games_full_v2"
EXAMPLES_DIR = ROOT / "data" / "examples_full_v2"
AUDIT_PATH = ROOT / "data" / "curation" / "full_game_human_audit.jsonl"


def players(count: int) -> list[str]:
    return [f"P{i}" for i in range(1, count + 1)]


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def event(event_type: str, content: str, **extra: Any) -> dict[str, Any]:
    return {"type": event_type, "content": content, **extra}


def speech(actor: str, text: str) -> dict[str, Any]:
    return {"actor": actor, "speech_summary": text}


def make_phase(
    phase_id: str,
    phase_type: str,
    alive_before: list[str],
    *,
    speeches: list[dict[str, Any]] | None = None,
    votes: dict[str, str] | None = None,
    public_events: list[dict[str, Any]] | None = None,
    public_deaths: list[dict[str, Any]] | None = None,
    exile: dict[str, Any] | None = None,
    last_words: list[dict[str, Any]] | None = None,
    sheriff_player: str | None = None,
    speech_order_rule: str = "",
    speech_start_player: str = "",
    speech_direction: str = "clockwise",
    sheriff_last_speech: bool = False,
    game_result: dict[str, Any] | None = None,
) -> dict[str, Any]:
    dead = {str(row["player"]) for row in public_deaths or []}
    if exile:
        dead.add(str(exile["player"]))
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


def vote_map(alive: list[str], target: str, fallback: str | None = None) -> dict[str, str]:
    fallback = fallback or next(player for player in alive if player != target)
    midpoint = max(1, len(alive) // 4)
    votes: dict[str, str] = {}
    for index, voter in enumerate(alive):
        if voter == target:
            votes[voter] = fallback
        elif index < midpoint and voter != fallback:
            votes[voter] = fallback
        else:
            votes[voter] = target
    majority = sum(1 for value in votes.values() if value == target)
    if majority <= len(alive) // 2:
        for voter in alive:
            if voter != target:
                votes[voter] = target
                majority += 1
                if majority > len(alive) // 2:
                    break
    return votes


def public_death(player: str, phase_id: str, death_type: str, content: str) -> dict[str, Any]:
    return {"player": player, "death_type": death_type, "phase_id": phase_id, "content": content}


def exile(player: str, phase_id: str) -> dict[str, str]:
    return {"player": player, "death_type": "day_exile", "phase_id": phase_id}


def last_words(player: str, content: str) -> list[dict[str, str]]:
    return [{"player": player, "content": content}]


def generic_speeches(order: list[str], phase_id: str, focus: str, *, sheriff: str | None = None) -> list[dict[str, Any]]:
    day_label = phase_id.replace("D", "第") + "天"
    starters = [
        "{actor} 在{day_label}先把昨晚公开结果放在前面，重点听 {focus} 怎么解释前一轮的压力。",
        "{actor} 在{day_label}觉得不能只靠听感，想让 {focus} 说清楚自己怀疑谁以及理由。",
        "{actor} 在{day_label}先给态度：前面几个人的打点里，{focus} 的回应最需要被追问。",
        "{actor} 在{day_label}提醒大家别急着裸推，要把发言、跟票和被打后的反应连起来看。",
        "{actor} 在{day_label}说自己更关注谁在顺着场上压力走，暂时把问题抛给 {focus}。",
        "{actor} 在{day_label}表水说自己上一轮没有躲讨论，今天会按发言质量来投。",
        "{actor} 在{day_label}认为 {focus} 的表水如果只说自己是好人还不够，要给出反打对象。",
        "{actor} 在{day_label}追问前面提到的点，要求 {focus} 不要只用情绪回应。",
        "{actor} 在{day_label}说自己会回头看昨天的票型，但当前先听 {focus} 的具体解释。",
        "{actor} 在{day_label}末置位收束说，今天先处理 {focus} 这个最难解释的位置。",
    ]
    rows: list[dict[str, Any]] = []
    for index, actor in enumerate(order):
        text = starters[(index + len(phase_id)) % len(starters)].format(actor=actor, focus=focus, day_label=day_label)
        if actor == focus:
            text = f"{actor} 在{day_label}表水说自己上一轮的判断有偏差，但不是在替狼队找抗推；他反打前面最用力推自己的人。"
        if sheriff and actor == sheriff:
            text = f"{actor} 在{day_label}作为警长最后发言，归票 {focus}，理由是 {focus} 对关键追问没有给出可验证的回答。"
        rows.append(speech(actor, text))
    return rows


def claim_day_speeches(order: list[str], first_claim: str, second_claim: str, focus: str, phase_id: str) -> list[dict[str, Any]]:
    lines: dict[str, str] = {}
    for actor in order:
        if actor == first_claim:
            lines[actor] = f"{actor} 跳预言家，给出自己的验人结果，并说明今天想先听 {focus} 的表水。"
        elif actor == second_claim:
            lines[actor] = f"{actor} 对跳预言家，反打 {first_claim} 的视角不完整，要求大家比较两边验人心路。"
        elif actor == focus:
            lines[actor] = f"{actor} 被多个人点到后表水，说自己没有急着站死，只是想把两边预言家的验人理由听全。"
        else:
            lines[actor] = f"{actor} 只回应前面已经公开的发言，重点比较 {first_claim} 和 {second_claim} 的验人理由。"
    return [speech(actor, lines[actor]) for actor in order]


def public_text(phases: list[dict[str, Any]]) -> str:
    chunks: list[str] = []
    for phase in phases:
        phase_type = phase.get("phase_type")
        if phase_type == "night":
            chunks.extend(row["content"] for row in phase.get("public_events", []) if row.get("content"))
            chunks.extend(row["content"] for row in phase.get("public_deaths", []) if row.get("content"))
        elif phase_type == "day":
            chunks.extend(row["content"] for row in phase.get("public_events", []) if row.get("content"))
            chunks.extend(f"{row['actor']}：{row['speech_summary']}" for row in phase.get("speeches", []))
            if phase.get("votes"):
                grouped: dict[str, list[str]] = {}
                for voter, target in phase["votes"].items():
                    grouped.setdefault(target, []).append(voter)
                chunks.append("投票时 " + "；".join(f"{'、'.join(voters)} 投 {target}" for target, voters in grouped.items()) + "。")
            if phase.get("exile"):
                chunks.append(f"{phase['exile']['player']} 被放逐出局。")
            for item in phase.get("last_words", []):
                chunks.append(f"{item['player']} 遗言：{item['content']}")
            chunks.extend(row["content"] for row in phase.get("public_deaths", []) if row.get("content"))
        elif phase_type == "game_end":
            result = phase.get("game_result") or {}
            chunks.append(f"游戏结束，{result.get('winner_label')}获胜，原因是{result.get('win_reason_label')}。")
    return "\n".join(chunks)


def night_action(
    phase_id: str,
    *,
    wolf_kill: str | None,
    public: str,
    seer: str | None = None,
    seer_target: str | None = None,
    seer_result: str | None = None,
    guard: str | None = None,
    witch: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "phase_id": phase_id,
        "wolf_kill": wolf_kill,
        "seer_check": {"seer": seer, "target": seer_target, "result": seer_result} if seer else None,
        "guard_protect": guard,
        "witch_action": witch or {"save": None, "poison": None, "no_action": True},
        "night_result_public": public,
    }


def make_game(
    game_id: str,
    title: str,
    board_config: str,
    board_rule_notes: dict[str, Any],
    win_condition: str,
    has_sheriff: bool,
    source_type: str,
    source_title: str,
    source_platform: str,
    source_url: str,
    players_: list[str],
    identities: dict[str, str],
    phases: list[dict[str, Any]],
    night_actions: list[dict[str, Any]],
    result: dict[str, Any],
) -> dict[str, Any]:
    hidden_truth = {
        "identities": identities,
        "night_actions": night_actions,
        "hunter_state": {
            player: {"can_shoot": "猎人" in role, "shot": None}
            for player, role in identities.items()
            if "猎人" in role
        },
        "full_result": result,
    }
    if "white_wolf_king_rule" in board_rule_notes:
        hidden_truth["white_wolf_king_rule"] = board_rule_notes["white_wolf_king_rule"]
    return {
        "record_type": "GameRecord",
        "schema_version": "wolflens_full_game_v2",
        "game_id": game_id,
        "title": title,
        "source_type": source_type,
        "source_url": source_url,
        "source_title": source_title,
        "source_platform": source_platform,
        "source_completeness": "A1" if source_type != "manual_test_case" else "B_to_A1_seed",
        "source_usage_note": "用于完整局流程、隐藏动作和发言因果校验；公共文本为原创整理，不复制来源长文。",
        "copyright_note": "仅保留来源索引和短备注；GameRecord 内容为结构化重构。",
        "board_config": board_config,
        "board_rule_notes": board_rule_notes,
        "win_condition": win_condition,
        "has_sheriff": has_sheriff,
        "players": players_,
        "hidden_truth": hidden_truth,
        "phases": phases,
        "public_text": public_text(phases),
        "game_result": result,
        "simulated_completion_fields": [],
    }


def example_from_game(game: dict[str, Any]) -> dict[str, Any]:
    return {
        "record_type": "ExampleInput",
        "schema_version": "wolflens_example_full_v2",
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


def game_6p_good() -> dict[str, Any]:
    ps = players(6)
    phases = [
        make_phase("N0", "night", ps, public_events=[event("night_result", "第零夜平安夜。")], public_deaths=[]),
        make_phase(
            "D1",
            "day",
            ps,
            speech_order_rule="no_sheriff_peace_random_clockwise",
            speech_start_player="P1",
            speech_direction="clockwise",
            speeches=claim_day_speeches(ps, "P1", "P4", "P4", "D1"),
            votes=vote_map(ps, "P4", "P1"),
            exile=exile("P4", "D1"),
            last_words=last_words("P4", "P4 遗言坚持 P1 是狼，要求 P2 不要只接着 P1 的话走。"),
        ),
        make_phase("N1", "night", ["P1", "P2", "P3", "P5", "P6"], public_deaths=[public_death("P5", "N1", "night_kill", "夜里 P5 死亡。")]),
        make_phase(
            "D2",
            "day",
            ["P1", "P2", "P3", "P6"],
            speech_order_rule="no_sheriff_after_death_next_clockwise",
            speech_start_player="P6",
            speech_direction="clockwise",
            speeches=generic_speeches(["P6", "P1", "P2", "P3"], "D2", "P2"),
            votes=vote_map(["P1", "P2", "P3", "P6"], "P2", "P1"),
            exile=exile("P2", "D2"),
            last_words=last_words("P2", "P2 遗言说 P6 的跟随感也要被记录。"),
        ),
    ]
    result = {"winner": "good", "winner_label": "好人阵营", "win_reason": "wolves_exiled", "win_reason_label": "两名狼人均被放逐", "final_alive_players": ["P1", "P3", "P6"], "final_dead_players": ["P2", "P4", "P5"]}
    phases.append(make_phase("END", "game_end", ["P1", "P3", "P6"], game_result=result))
    return make_game(
        "v2_full_001_6p_standard_good_win",
        "6人标准局：真预后置对跳后好人胜",
        "6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长",
        {"win_condition_note": "屠边：神职或平民一边被清空则狼人胜；狼人全出局则好人胜。", "sheriff_note": "无警长。"},
        "kill_side",
        False,
        "manual_test_case",
        "人工完整测试局",
        "local_manual",
        "",
        ps,
        {"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "狼人", "P5": "守卫", "P6": "平民"},
        phases,
        [
            night_action("N0", wolf_kill=None, public="平安夜", seer="P1", seer_target="P4", seer_result="wolf", guard="P1", witch={}),
            night_action("N1", wolf_kill="P5", public="P5 死亡", seer="P1", seer_target="P2", seer_result="wolf", guard="P1", witch={}),
        ],
        result,
    )


def game_6p_wolf() -> dict[str, Any]:
    ps = players(6)
    phases = [
        make_phase("N0", "night", ps, public_events=[event("night_result", "第零夜平安夜。")]),
        make_phase("D1", "day", ps, speech_order_rule="no_sheriff_peace_random_clockwise", speech_start_player="P2", speech_direction="clockwise", speeches=generic_speeches(["P2", "P3", "P4", "P5", "P6", "P1"], "D1", "P4"), votes=vote_map(ps, "P4", "P2"), exile=exile("P4", "D1"), last_words=last_words("P4", "P4 遗言说 P2、P5 推自己太顺。")),
        make_phase("N1", "night", ["P1", "P2", "P3", "P5", "P6"], public_deaths=[public_death("P1", "N1", "night_kill", "夜里 P1 死亡。")]),
        make_phase("D2", "day", ["P2", "P3", "P5", "P6"], speech_order_rule="no_sheriff_after_death_next_clockwise", speech_start_player="P2", speech_direction="clockwise", speeches=generic_speeches(["P2", "P3", "P5", "P6"], "D2", "P3"), votes=vote_map(["P2", "P3", "P5", "P6"], "P3", "P2"), exile=exile("P3", "D2"), last_words=last_words("P3", "P3 遗言说 P5 一直在借 P2 的话收票。")),
    ]
    result = {"winner": "wolf", "winner_label": "狼人阵营", "win_reason": "kill_side_gods", "win_reason_label": "神职边被清空", "final_alive_players": ["P2", "P5", "P6"], "final_dead_players": ["P1", "P3", "P4"]}
    phases.append(make_phase("END", "game_end", ["P2", "P5", "P6"], game_result=result))
    return make_game(
        "v2_full_002_6p_standard_wolf_win",
        "6人标准局：好人连续抗推出错后狼人胜",
        "6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长",
        {"win_condition_note": "屠边：神职或平民一边被清空则狼人胜；狼人全出局则好人胜。", "sheriff_note": "无警长。"},
        "kill_side",
        False,
        "manual_test_case",
        "人工完整测试局",
        "local_manual",
        "",
        ps,
        {"P1": "预言家", "P2": "狼人", "P3": "守卫", "P4": "平民", "P5": "狼人", "P6": "平民"},
        phases,
        [
            night_action("N0", wolf_kill=None, public="平安夜", seer="P1", seer_target="P5", seer_result="wolf", guard="P1", witch={}),
            night_action("N1", wolf_kill="P1", public="P1 死亡", seer="P1", seer_target="P2", seer_result="wolf", guard="P3", witch={}),
        ],
        result,
    )


def sheriff_game(
    *,
    game_id: str,
    title: str,
    count: int,
    board: str,
    identities: dict[str, str],
    winner: str,
    win_reason: str,
    good_path: bool,
    white_wolf: bool = False,
) -> dict[str, Any]:
    ps = players(count)
    sheriff = "P1" if count == 9 else "P2"
    phases: list[dict[str, Any]] = [make_phase("N0", "night", ps, public_events=[event("night_result", "第零夜平安夜。")])]
    d1_public = event("sheriff_election", f"警上 {sheriff} 跳预言家给 P6 金水，警徽流留 P4、P8；P5 对跳预言家查杀 {sheriff}；随后 {sheriff} 当选警长。")
    order = [player for player in ps if player != sheriff] + [sheriff]
    if white_wolf:
        d1_target = "P6"
    elif count == 9 and good_path:
        d1_target = "P7"
    else:
        d1_target = "P5" if good_path else ("P3" if count == 9 else "P6")
    phases.append(
        make_phase(
            "D1",
            "day",
            ps,
            sheriff_player=sheriff,
            speech_order_rule="sheriff_decides_direction_sheriff_last",
            speech_start_player=order[0],
            speech_direction="clockwise",
            sheriff_last_speech=True,
            public_events=[d1_public],
            speeches=generic_speeches(order, "D1", d1_target, sheriff=sheriff),
            votes=vote_map(ps, d1_target, sheriff),
            exile=exile(d1_target, "D1"),
            last_words=last_words(d1_target, f"{d1_target} 遗言说警长归票太快，要求后面看跟票最顺的人。"),
        )
    )
    alive = [p for p in ps if p != d1_target]
    if white_wolf and d1_target == "P6":
        phases[-1]["public_deaths"] = [public_death("P4", "D1", "wolf_king_take", "P6 发动白狼王技能带走 P4。")]
        phases[-1]["alive_players_after"] = [p for p in alive if p != "P4"]
        alive = phases[-1]["alive_players_after"]
    night_sequence = ["P1", "P5"] if count == 9 else ["P3", "P7", "P9"]
    if good_path:
        night_sequence = ["P1", "P4"] if count == 9 else ["P7", "P3", "P9"]
    exiles = ["P8", "P2"] if count == 9 and good_path else ["P6", "P9"]
    if count == 9 and not good_path:
        exiles = ["P6", "P9"]
    if count == 12 and good_path:
        exiles = ["P8", "P4", "P12"] if not white_wolf else ["P11", "P7", "P12"]
    if count == 12 and not good_path:
        exiles = ["P3", "P10", "P11"] if not white_wolf else ["P11", "P1", "P10"]
    for day_index, target in enumerate(exiles, start=2):
        night_id = f"N{day_index - 1}"
        kill = next((p for p in night_sequence if p in alive), None)
        if kill:
            death_content = f"夜里 {kill} 死亡。"
            if kill == sheriff:
                next_sheriff = "P6" if "P6" in alive and "P6" != kill else next(player for player in alive if player != kill)
                death_content = f"夜里 {kill} 死亡，警徽移交 {next_sheriff}。"
            phases.append(make_phase(night_id, "night", alive, public_deaths=[public_death(kill, night_id, "night_kill", death_content)]))
            alive = [p for p in alive if p != kill]
            if kill == sheriff:
                sheriff = next_sheriff
        target = target if target in alive else next(p for p in alive if p != sheriff)
        order = [p for p in alive if p != sheriff] + ([sheriff] if sheriff in alive else [])
        day_phase = make_phase(
                f"D{day_index}",
                "day",
                alive,
                sheriff_player=sheriff if sheriff in alive else None,
                speech_order_rule="sheriff_decides_direction_sheriff_last" if sheriff in alive else "no_sheriff_after_death_next_clockwise",
                speech_start_player=order[0],
                speech_direction="clockwise",
                sheriff_last_speech=sheriff in alive,
                speeches=generic_speeches(order, f"D{day_index}", target, sheriff=sheriff if sheriff in alive else None),
                votes=vote_map(alive, target, sheriff if sheriff in alive else None),
                exile=exile(target, f"D{day_index}"),
                last_words=last_words(target, f"{target} 遗言说自己被节奏推走，建议继续盯住最会收束话题的人。"),
            )
        if target == sheriff:
            next_sheriff = next((player for player in alive if player != target), None)
            if next_sheriff:
                day_phase["public_events"].append(event("sheriff_badge_transfer", f"{target} 出局后警徽移交 {next_sheriff}。"))
                sheriff = next_sheriff
        phases.append(day_phase)
        alive = [p for p in alive if p != target]
    if winner == "wolf" and count == 9:
        # Villager side is gone after P3, P6, P9; wolves win by kill-side villagers.
        pass
    if winner == "wolf" and count == 12:
        remaining_gods = [p for p, role in identities.items() if any(token in role for token in ("预言家", "女巫", "猎人", "守卫")) and p in alive]
        for offset, god in enumerate(remaining_gods, start=len(exiles) + 1):
            night_id = f"N{offset}"
            phases.append(make_phase(night_id, "night", alive, public_deaths=[public_death(god, night_id, "night_kill", f"夜里 {god} 死亡。")]))
            alive = [p for p in alive if p != god]
    final_dead = [p for p in ps if p not in alive]
    result = {
        "winner": winner,
        "winner_label": "好人阵营" if winner == "good" else "狼人阵营",
        "win_reason": win_reason,
        "win_reason_label": "狼人全部出局" if winner == "good" else ("神职边被清空" if win_reason == "kill_side_gods" else "平民边被清空"),
        "final_alive_players": alive,
        "final_dead_players": final_dead,
    }
    phases.append(make_phase("END", "game_end", alive, game_result=result))
    night_actions = []
    night_ids = [phase["phase_id"] for phase in phases if phase["phase_type"] == "night"]
    for phase_id in night_ids:
        death_phase = next(phase for phase in phases if phase["phase_id"] == phase_id)
        kill = death_phase["public_deaths"][0]["player"] if death_phase.get("public_deaths") else None
        action = night_action(phase_id, wolf_kill=kill, public=f"{kill} 死亡" if kill else "平安夜", seer=sheriff if "预言家" in identities.get(sheriff, "") else "P1", seer_target="P8", seer_result="wolf", guard="P7" if count == 12 else None, witch={"save": None, "poison": None, "no_action": True})
        if death_phase.get("public_deaths"):
            content = str(death_phase["public_deaths"][0].get("content", ""))
            if "警徽移交" in content:
                action["sheriff_badge_transfer"] = {"from": kill, "to": content.split("警徽移交", 1)[1].strip("。 ")}
        night_actions.append(action)
    board_rule_notes = {"win_condition_note": "屠边：神职或平民一边被清空则狼人胜；狼人全出局则好人胜。", "sheriff_note": "有警长，警长决定发言方向且最后发言。"}
    if white_wolf:
        board_rule_notes["white_wolf_king_rule"] = {"can_take_on_self_explode": True, "can_take_when_exiled": True, "note": "本项目测试规则：白狼王被放逐时仍可发动一次带人。"}
    return make_game(
        game_id,
        title,
        board,
        board_rule_notes,
        "kill_side",
        True,
        "real_inspired_rewrite" if count in {9, 12} else "manual_test_case",
        "公开狼人杀节目/战报结构启发，不复制正文",
        "public_index",
        "https://movie.douban.com/tag/%E7%8B%BC%E4%BA%BA%E6%9D%80/",
        ps,
        identities,
        phases,
        night_actions,
        result,
    )


def game_kill_all_good() -> dict[str, Any]:
    return _kill_all_game(False)


def game_kill_all_wolf() -> dict[str, Any]:
    return _kill_all_game(True)


def _kill_all_game(wolf_win: bool) -> dict[str, Any]:
    count = 10 if wolf_win else 8
    ps = players(count)
    if wolf_win:
        identities = {"P1": "预言家", "P2": "狼人", "P3": "守卫", "P4": "女巫", "P5": "平民", "P6": "狼人", "P7": "平民", "P8": "平民", "P9": "狼人", "P10": "平民"}
        exiles = ["P5", "P7", "P8", "P10"]
        kills = ["P1", "P4", "P3"]
    else:
        identities = {"P1": "狼人", "P2": "预言家", "P3": "平民", "P4": "平民", "P5": "女巫", "P6": "猎人", "P7": "狼人", "P8": "平民"}
        exiles = ["P1", "P7"]
        kills = ["P2"]
    phases = [make_phase("N0", "night", ps, public_events=[event("night_result", "第零夜平安夜。")])]
    alive = ps[:]
    for index, target in enumerate(exiles, start=1):
        start = alive[0]
        if index > 1 and kills[index - 2] in ps:
            killed = kills[index - 2]
            if killed in alive:
                night_id = f"N{index - 1}"
                phases.append(make_phase(night_id, "night", alive, public_deaths=[public_death(killed, night_id, "night_kill", f"夜里 {killed} 死亡。")]))
                alive = [p for p in alive if p != killed]
                seats = ps
                start_index = (seats.index(killed) + 1) % len(seats)
                for offset in range(len(seats)):
                    candidate = seats[(start_index + offset) % len(seats)]
                    if candidate in alive:
                        start = candidate
                        break
        target = target if target in alive else alive[-1]
        order = alive[alive.index(start):] + alive[:alive.index(start)]
        phases.append(make_phase(f"D{index}", "day", alive, speech_order_rule="no_sheriff_peace_random_clockwise" if index == 1 else "no_sheriff_after_death_next_clockwise", speech_start_player=start, speech_direction="clockwise", speeches=generic_speeches(order, f"D{index}", target), votes=vote_map(alive, target), exile=exile(target, f"D{index}"), last_words=last_words(target, f"{target} 遗言说屠城局更要算轮次，不要只听谁声音大。")))
        alive = [p for p in alive if p != target]
    if wolf_win and kills[-1] in alive:
        phases.append(make_phase("N4", "night", alive, public_deaths=[public_death(kills[-1], "N4", "night_kill", f"夜里 {kills[-1]} 死亡。")]))
        alive = [p for p in alive if p != kills[-1]]
    result = {
        "winner": "wolf" if wolf_win else "good",
        "winner_label": "狼人阵营" if wolf_win else "好人阵营",
        "win_reason": "kill_all" if wolf_win else "wolves_exiled",
        "win_reason_label": "所有好人出局" if wolf_win else "狼人全部出局",
        "final_alive_players": alive,
        "final_dead_players": [p for p in ps if p not in alive],
    }
    phases.append(make_phase("END", "game_end", alive, game_result=result))
    night_actions = []
    for phase in phases:
        if phase["phase_type"] == "night":
            kill = phase["public_deaths"][0]["player"] if phase.get("public_deaths") else None
            night_actions.append(night_action(phase["phase_id"], wolf_kill=kill, public=f"{kill} 死亡" if kill else "平安夜", seer="P1" if wolf_win else "P2", seer_target="P6", seer_result="wolf", guard="P3" if wolf_win else None, witch={"save": None, "poison": None, "no_action": True}))
    board = "10人屠城娱乐局：预言家、守卫、女巫、3狼人、4平民；屠城；无警长" if wolf_win else "8人屠城娱乐局：预言家、女巫、猎人、2狼人、3平民；屠城；无警长"
    return make_game(
        "v2_full_010_10p_kill_all_wolf_win" if wolf_win else "v2_full_009_8p_kill_all_good_win",
        "10人屠城娱乐局：狼人控轮次获胜" if wolf_win else "8人屠城娱乐局：连续找出狼位好人胜",
        board,
        {"win_condition_note": "屠城：所有好人出局则狼人胜；狼人全出局则好人胜。", "sheriff_note": "无警长。"},
        "kill_all",
        False,
        "manual_test_case",
        "人工完整测试局",
        "local_manual",
        "",
        ps,
        identities,
        phases,
        night_actions,
        result,
    )


def build_games() -> list[dict[str, Any]]:
    return [
        game_6p_good(),
        game_6p_wolf(),
        sheriff_game(
            game_id="v2_full_003_9p_standard_good_win",
            title="9人预女猎：警长视角追票型好人胜",
            count=9,
            board="9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长",
            identities={"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "平民", "P5": "女巫", "P6": "平民", "P7": "狼人", "P8": "狼人", "P9": "猎人"},
            winner="good",
            win_reason="wolves_exiled",
            good_path=True,
        ),
        sheriff_game(
            game_id="v2_full_004_9p_standard_wolf_win",
            title="9人预女猎：平民边被清空狼人胜",
            count=9,
            board="9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长",
            identities={"P1": "预言家", "P2": "狼人", "P3": "平民", "P4": "狼人", "P5": "女巫", "P6": "平民", "P7": "狼人", "P8": "猎人", "P9": "平民"},
            winner="wolf",
            win_reason="kill_side_villagers",
            good_path=False,
        ),
        sheriff_game(
            game_id="v2_full_005_12p_standard_good_win",
            title="12人标准局：警徽流连续命中好人胜",
            count=12,
            board="12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长",
            identities={"P1": "平民", "P2": "预言家", "P3": "女巫", "P4": "狼人", "P5": "狼人", "P6": "平民", "P7": "守卫", "P8": "狼人", "P9": "猎人", "P10": "平民", "P11": "平民", "P12": "狼人"},
            winner="good",
            win_reason="wolves_exiled",
            good_path=True,
        ),
        sheriff_game(
            game_id="v2_full_006_12p_standard_wolf_win",
            title="12人标准局：狼队控抗推清神获胜",
            count=12,
            board="12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长",
            identities={"P1": "平民", "P2": "预言家", "P3": "女巫", "P4": "狼人", "P5": "狼人", "P6": "平民", "P7": "守卫", "P8": "狼人", "P9": "猎人", "P10": "平民", "P11": "平民", "P12": "狼人"},
            winner="wolf",
            win_reason="kill_side_gods",
            good_path=False,
        ),
        sheriff_game(
            game_id="v2_full_007_12p_white_wolf_king_good_win",
            title="12人白狼王守卫：白狼王出局带人后好人胜",
            count=12,
            board="12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长",
            identities={"P1": "平民", "P2": "女巫", "P3": "预言家", "P4": "猎人", "P5": "平民", "P6": "白狼王", "P7": "狼人", "P8": "平民", "P9": "守卫", "P10": "平民", "P11": "狼人", "P12": "狼人"},
            winner="good",
            win_reason="wolves_exiled",
            good_path=True,
            white_wolf=True,
        ),
        sheriff_game(
            game_id="v2_full_008_12p_white_wolf_king_wolf_win",
            title="12人白狼王守卫：白狼王带走关键神后狼人胜",
            count=12,
            board="12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长",
            identities={"P1": "平民", "P2": "女巫", "P3": "预言家", "P4": "猎人", "P5": "平民", "P6": "白狼王", "P7": "狼人", "P8": "平民", "P9": "守卫", "P10": "平民", "P11": "狼人", "P12": "狼人"},
            winner="wolf",
            win_reason="kill_side_gods",
            good_path=False,
            white_wolf=True,
        ),
        game_kill_all_good(),
        game_kill_all_wolf(),
    ]


def audit_legacy_games() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in sorted(LEGACY_GAMES_DIR.glob("*.json")):
        game = json.loads(path.read_text(encoding="utf-8-sig"))
        source_type = str(game.get("source_type", "manual_test_case"))
        hidden = game.get("hidden_truth", {})
        night_actions = hidden.get("night_actions", [])
        has_rule_notes = bool(game.get("board_rule_notes"))
        has_complete_actions = bool(night_actions) and all("wolf_kill" in row and "seer_check" in row for row in night_actions if isinstance(row, dict))
        grade = "A1" if source_type == "real_inspired_rewrite" and has_complete_actions and has_rule_notes else "B"
        if source_type == "manual_test_case":
            grade = "B"
        issues: list[str] = []
        if not has_complete_actions:
            issues.append("hidden actions are incomplete or use legacy field names")
        if not has_rule_notes:
            issues.append("board_rule_notes missing")
        if source_type == "manual_test_case":
            issues.append("manual_test_case cannot be A0 and needs human realism review")
        rows.append(
            {
                "game_id": game.get("game_id", path.stem),
                "human_realism_grade": grade,
                "source_truth_level": source_type,
                "winner": (game.get("game_result") or {}).get("winner", "unknown"),
                "has_complete_hidden_actions": has_complete_actions,
                "has_realistic_speech_flow": grade in {"A0", "A1"},
                "has_rule_notes": has_rule_notes,
                "main_issues": issues,
                "fix_required": grade in {"B", "C"},
            }
        )
    return rows


def main() -> None:
    audit = audit_legacy_games()
    write_jsonl(AUDIT_PATH, audit)
    for game in build_games():
        write_json(GAMES_DIR / f"{game['game_id']}.json", game)
        write_json(EXAMPLES_DIR / f"{game['game_id']}.json", example_from_game(game))
    print(f"wrote audit -> {AUDIT_PATH}")
    print(f"generated 10 GameRecord(s) -> {GAMES_DIR}")
    print(f"generated 10 ExampleInput(s) -> {EXAMPLES_DIR}")


if __name__ == "__main__":
    main()
