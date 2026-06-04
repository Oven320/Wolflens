from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

GAMES_FULL_DIR = ROOT / "data" / "games_full"
EXAMPLES_FULL_DIR = ROOT / "data" / "examples_full"
GAMES_FULL_V2_DIR = ROOT / "data" / "games_full_v2"
EXAMPLES_FULL_V2_DIR = ROOT / "data" / "examples_full_v2"
GAMES_GOLD_V1_DIR = ROOT / "data" / "games_gold_v1"
EXAMPLES_GOLD_V1_DIR = ROOT / "data" / "examples_gold_v1"
GAMES_SIMULATED_V1_DIR = ROOT / "data" / "games_simulated_v1"
EXAMPLES_SIMULATED_V1_DIR = ROOT / "data" / "examples_simulated_v1"
HIDDEN_PATTERNS = (
    r"狼人(?:选择)?刀\s*P\d+",
    r"狼刀\s*P\d+",
    r"守卫(?:守|守护)\s*P\d+",
    r"女巫(?:救|毒)\s*P\d+",
    r"真实身份",
    r"底牌(?:是|为)",
)
EXAMPLE_FORBIDDEN_KEYS = {"messages", "assistant", "assistant_answer", "hidden_truth", "hidden_truth_for_dataset_construction"}
SEER_CLAIM_PATTERN = re.compile(r"(P\d+)\s*(?:跳预言家|起跳预言家|对跳预言家)")
PLAYER_INFO_PATTERN = re.compile(r"(P\d+)\s*(跳预言家|起跳预言家|查杀|给\s*P\d+\s*金水|发\s*P\d+\s*金水)")
COUNTERCLAIM_TERMS = ("对跳", "两边预言家", "双预", "另一边预言家")
PRE_VOTE_TERMS = ("投票", "票型", "出局", "遗言")
GENERIC_VOTE_PHRASES = (
    "之后看票型",
    "后面看票型",
    "再看票型",
    "等票型",
    "看票型",
    "回头看",
    "昨天",
    "上一轮",
    "第一天",
    "两天",
    "已经",
    "借票型",
)
HIDDEN_SPEECH_TERMS = ("狼人身份", "狼刀", "狼人刀", "守卫守", "女巫救", "女巫毒", "真实身份", "底牌")
VALID_DEATH_TYPES = {"day_exile", "voted_out", "night_kill", "wolf_king_take", "hunter_shot", "poison", "other"}
TEMPLATE_SPEECHES = (
    "保留站边，看票型",
    "先听后面发言",
    "信息量不够",
    "前面几个人的打点里",
    "提醒大家别急着裸推",
    "更关注谁在顺着场上压力走",
    "对关键追问没有给出可验证的回答",
)


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def player_number(player: str) -> int:
    match = re.fullmatch(r"P(\d+)", player)
    if not match:
        raise ValueError(f"invalid player id: {player}")
    return int(match.group(1))


def ordered_players(players: list[str]) -> list[str]:
    return sorted(players, key=player_number)


def ring_order(players: list[str], start: str, direction: str, *, skip: set[str] | None = None) -> list[str]:
    skip = skip or set()
    seats = ordered_players(players)
    if start not in seats:
        raise ValueError(f"speech_start_player {start} not in players")
    step = 1 if direction == "clockwise" else -1
    index = seats.index(start)
    result: list[str] = []
    seen = 0
    while seen < len(seats):
        player = seats[index]
        if player in players and player not in skip:
            result.append(player)
        index = (index + step) % len(seats)
        seen += 1
    return result


def next_clockwise_alive(players: list[str], after_player: str, alive: set[str]) -> str:
    seats = ordered_players(players)
    index = seats.index(after_player)
    for offset in range(1, len(seats) + 1):
        candidate = seats[(index + offset) % len(seats)]
        if candidate in alive:
            return candidate
    raise ValueError("no alive player found")


def previous_night_deaths(phases: list[dict[str, Any]], phase_index: int) -> list[str]:
    for index in range(phase_index - 1, -1, -1):
        phase = phases[index]
        if phase.get("phase_type") == "night":
            return [str(item["player"]) for item in phase.get("public_deaths", [])]
        if phase.get("phase_type") == "day":
            break
    return []


def expected_speech_order(game: dict[str, Any], phase: dict[str, Any], phase_index: int) -> list[str]:
    alive = [str(player) for player in phase["alive_players_before"]]
    direction = str(phase.get("speech_direction") or "clockwise")
    start = str(phase.get("speech_start_player") or "")
    if game.get("has_sheriff"):
        sheriff = str(phase.get("sheriff_player") or "")
        if not sheriff:
            raise ValueError("sheriff_player is required when has_sheriff=true")
        if phase.get("sheriff_last_speech") is not True:
            raise ValueError("sheriff_last_speech must be true when has_sheriff=true")
        return ring_order(alive, start, direction, skip={sheriff}) + [sheriff]
    deaths = previous_night_deaths(game.get("phases", []), phase_index)
    if deaths:
        highest = max(deaths, key=player_number)
        required_start = next_clockwise_alive(game["players"], highest, set(alive))
        if start != required_start:
            raise ValueError(f"speech_start_player must be {required_start} after night death {highest}")
    return ring_order(alive, start, "clockwise")


def public_text_leaks_hidden(text: str) -> list[str]:
    return [pattern for pattern in HIDDEN_PATTERNS if re.search(pattern, text)]


def known_claims_from_text(text: str) -> set[str]:
    return {match.group(1) for match in SEER_CLAIM_PATTERN.finditer(text)}


def speech_causality_issues(game_id: str, phase: dict[str, Any], known_claims_before_phase: set[str]) -> list[dict[str, Any]]:
    phase_id = str(phase.get("phase_id", ""))
    issues: list[dict[str, Any]] = []
    known_claims: set[str] = set(known_claims_before_phase)
    known_public: list[str] = []
    for item in phase.get("public_events", []):
        content = str(item.get("content", ""))
        known_public.append(content)
        known_claims.update(known_claims_from_text(content))
    for item in phase.get("speeches", []):
        actor = str(item.get("actor", ""))
        text = str(item.get("speech_summary", ""))
        known_before = sorted(known_claims)
        if any(term in text for term in HIDDEN_SPEECH_TERMS):
            issues.append(
                {
                    "game_id": game_id,
                    "phase_id": phase_id,
                    "actor": actor,
                    "issue": "references_hidden_information",
                    "text": text,
                    "known_before_speech": known_before,
                }
            )
        mentioned_info = [(match.group(1), match.group(2)) for match in PLAYER_INFO_PATTERN.finditer(text)]
        for player, claim_type in mentioned_info:
            if player != actor and player not in known_claims:
                issues.append(
                    {
                        "game_id": game_id,
                        "phase_id": phase_id,
                        "actor": actor,
                        "issue": "references_unrevealed_player_claim",
                        "text": text,
                        "known_before_speech": known_before,
                        "referenced_player": player,
                        "claim_type": claim_type,
                    }
                )
        if any(term in text for term in COUNTERCLAIM_TERMS):
            actor_claims_now = bool(SEER_CLAIM_PATTERN.search(text) and actor in known_claims_from_text(text))
            if len(known_claims) < 2 and not (len(known_claims) == 1 and actor_claims_now):
                issues.append(
                    {
                        "game_id": game_id,
                        "phase_id": phase_id,
                        "actor": actor,
                        "issue": "references_unrevealed_counterclaim",
                        "text": text,
                        "known_before_speech": known_before,
                    }
                )
        if any(term in text for term in PRE_VOTE_TERMS) and not any(phrase in text for phrase in GENERIC_VOTE_PHRASES):
            issues.append(
                {
                    "game_id": game_id,
                    "phase_id": phase_id,
                    "actor": actor,
                    "issue": "references_future_vote_or_result",
                    "text": text,
                    "known_before_speech": known_before,
                }
            )
        for match in re.finditer(r"站\s*(P\d+)|站边\s*(P\d+)|认\s*(P\d+)", text):
            target = next(group for group in match.groups() if group)
            if target != actor and target not in known_claims and not any(target in known for known in known_public):
                issues.append(
                    {
                        "game_id": game_id,
                        "phase_id": phase_id,
                        "actor": actor,
                        "issue": "references_unrevealed_stand_target",
                        "text": text,
                        "known_before_speech": known_before,
                        "referenced_player": target,
                    }
                )
        known_claims.update(known_claims_from_text(text))
        known_public.append(text)
    return issues


def wolf_players(game: dict[str, Any]) -> set[str]:
    identities = game.get("hidden_truth", {}).get("identities", {})
    return {player for player, role in identities.items() if "狼" in str(role)}


def god_players(game: dict[str, Any]) -> set[str]:
    roles = ("预言家", "女巫", "猎人", "守卫", "骑士", "熊", "守墓人")
    identities = game.get("hidden_truth", {}).get("identities", {})
    return {player for player, role in identities.items() if any(token in str(role) for token in roles)}


def villager_players(game: dict[str, Any]) -> set[str]:
    identities = game.get("hidden_truth", {}).get("identities", {})
    return {player for player, role in identities.items() if str(role) == "平民"}


def has_role(game: dict[str, Any], token: str) -> bool:
    identities = game.get("hidden_truth", {}).get("identities", {})
    return any(token in str(role) for role in identities.values())


def hidden_truth_issues(game: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    game_id = str(game.get("game_id", ""))
    players = [str(player) for player in game.get("players", [])]
    identities = game.get("hidden_truth", {}).get("identities", {})
    if set(identities) != set(players):
        issues.append(
            {
                "game_id": game_id,
                "phase_id": "",
                "issue": "hidden_truth_identities_incomplete",
                "expected_order": sorted(players),
                "actual_order": sorted(identities),
            }
        )
    night_actions = game.get("hidden_truth", {}).get("night_actions", [])
    action_by_phase = {str(item.get("phase_id")): item for item in night_actions if isinstance(item, dict)}
    night_phase_ids = [str(phase.get("phase_id")) for phase in game.get("phases", []) if phase.get("phase_type") == "night"]
    for phase_id in night_phase_ids:
        action = action_by_phase.get(phase_id)
        if not action:
            issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "missing_night_action"})
            continue
        for key in ("wolf_kill", "night_result_public"):
            if key not in action:
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": f"missing_night_action_field:{key}"})
        if has_role(game, "预言家") and "seer_check" not in action:
            issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "missing_seer_check"})
        if has_role(game, "守卫") and "guard_protect" not in action:
            issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "missing_guard_protect"})
        if has_role(game, "女巫") and not any(key in action for key in ("witch_action", "witch_save", "witch_poison", "witch_no_action")):
            issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "missing_witch_action"})
    if has_role(game, "猎人") and "hunter_state" not in game.get("hidden_truth", {}):
        issues.append({"game_id": game_id, "phase_id": "", "issue": "missing_hunter_state"})
    if "白狼王" in "".join(str(role) for role in identities.values()):
        rule = (
            game.get("board_rule_notes", {}).get("white_wolf_king")
            or game.get("board_rule_notes", {}).get("white_wolf_king_rule", {})
        )
        if not isinstance(rule, dict) or not {"can_take_on_self_explode", "can_take_when_exiled"}.issubset(rule):
            issues.append({"game_id": game_id, "phase_id": "", "issue": "missing_white_wolf_king_rule"})
    return issues


def repeated_speech_issues(game: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    game_id = str(game.get("game_id", ""))
    seen: dict[str, list[str]] = {}
    total = 0
    repeated = 0
    for phase in game.get("phases", []):
        for item in phase.get("speeches", []):
            total += 1
            text = str(item.get("speech_summary", "")).strip()
            normalized = re.sub(r"\s+", "", text)
            if any(template in str(item.get("speech_summary", "")) for template in TEMPLATE_SPEECHES):
                issues.append({"game_id": game_id, "phase_id": phase.get("phase_id", ""), "issue": "template_speech", "text": item.get("speech_summary", "")})
            seen.setdefault(normalized, []).append(str(phase.get("phase_id", "")))
    for text, phases in seen.items():
        if len(phases) > 1 and len(text) > 8:
            repeated += len(phases)
    if total and repeated / total > 0.12:
        issues.append({"game_id": game_id, "phase_id": "", "issue": f"repeated_speech_ratio_high:{repeated / total:.2f}"})
    return issues


def win_condition_issues(game: dict[str, Any], final_alive: set[str], final_dead: set[str]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    game_id = str(game.get("game_id", ""))
    result = game.get("game_result") or {}
    winner = result.get("winner")
    win_reason = result.get("win_reason")
    wolves = wolf_players(game)
    good_players = set(game.get("players", [])) - wolves
    if winner == "good" and wolves - final_dead:
        issues.append({"game_id": game_id, "phase_id": "END", "issue": "good_win_but_wolves_not_all_dead"})
    if winner == "wolf":
        if win_reason == "kill_side_gods" and god_players(game) - final_dead:
            issues.append({"game_id": game_id, "phase_id": "END", "issue": "wolf_win_kill_side_gods_but_gods_alive"})
        elif win_reason == "kill_side_villagers" and villager_players(game) - final_dead:
            issues.append({"game_id": game_id, "phase_id": "END", "issue": "wolf_win_kill_side_villagers_but_villagers_alive"})
        elif game.get("win_condition") == "kill_all" and good_players - final_dead:
            issues.append({"game_id": game_id, "phase_id": "END", "issue": "wolf_win_kill_all_but_good_alive"})
        elif game.get("win_condition") == "kill_side" and win_reason not in {"kill_side_gods", "kill_side_villagers"}:
            issues.append({"game_id": game_id, "phase_id": "END", "issue": "wolf_win_invalid_kill_side_reason"})
    return issues


def verify_game(game: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    game_id = str(game.get("game_id", ""))
    if game.get("record_type") != "GameRecord":
        issues.append({"game_id": game_id, "phase_id": "", "issue": "record_type_not_GameRecord"})
    if game.get("source_truth_level") == "rule_simulated_full_game":
        if game.get("is_rule_simulated") is not True:
            issues.append({"game_id": game_id, "phase_id": "", "issue": "s0_missing_is_rule_simulated_true"})
        if game.get("is_real_game") is not False:
            issues.append({"game_id": game_id, "phase_id": "", "issue": "s0_must_not_claim_real_game"})
        if not game.get("simulation_policy"):
            issues.append({"game_id": game_id, "phase_id": "", "issue": "s0_missing_simulation_policy"})
    players = [str(player) for player in game.get("players", [])]
    player_set = set(players)
    phases = game.get("phases", [])
    if not phases or phases[-1].get("phase_type") != "game_end":
        issues.append({"game_id": game_id, "phase_id": "", "issue": "missing_game_end"})
    if not game.get("board_rule_notes"):
        issues.append({"game_id": game_id, "phase_id": "", "issue": "missing_board_rule_notes"})
    issues.extend(hidden_truth_issues(game))
    issues.extend(repeated_speech_issues(game))
    for pattern in public_text_leaks_hidden(str(game.get("public_text", ""))):
        issues.append({"game_id": game_id, "phase_id": "", "issue": f"public_text_hidden_leak:{pattern}"})
    board_count_match = re.search(r"(\d+)人", str(game.get("board_config", "")))
    if board_count_match and int(board_count_match.group(1)) != len(players):
        issues.append({"game_id": game_id, "phase_id": "", "issue": "player_count_mismatch"})
    alive = set(players)
    dead: set[str] = set()
    all_dead_events: dict[str, str] = {}
    known_claims: set[str] = set()
    for index, phase in enumerate(phases):
        phase_id = str(phase.get("phase_id", ""))
        before = set(str(player) for player in phase.get("alive_players_before", []))
        if phase.get("phase_type") != "game_end" and before != alive:
            issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "alive_players_before_mismatch", "expected_order": sorted(alive), "actual_order": sorted(before)})
        if phase.get("phase_type") == "day":
            issues.extend(speech_causality_issues(game_id, phase, known_claims))
            actual = [str(item.get("actor")) for item in phase.get("speeches", [])]
            try:
                expected = expected_speech_order(game, phase, index)
                if actual != expected:
                    issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "speech_order_mismatch", "expected_order": expected, "actual_order": actual})
            except ValueError as exc:
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": str(exc), "expected_order": [], "actual_order": actual})
            if set(actual) != alive:
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "speech_coverage_mismatch", "expected_order": sorted(alive), "actual_order": sorted(actual)})
            votes = {str(voter): str(target) for voter, target in (phase.get("votes") or {}).items()}
            if set(votes) != alive:
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "vote_coverage_mismatch", "expected_order": sorted(alive), "actual_order": sorted(votes)})
            if any(target not in alive for target in votes.values()):
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "vote_target_not_alive"})
            exile = phase.get("exile")
            if exile:
                if exile.get("death_type") != "day_exile":
                    issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "invalid_exile_death_type"})
                target = str(exile.get("player"))
                if target not in alive:
                    issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "exile_target_not_alive"})
                if target in all_dead_events:
                    issues.append({"game_id": game_id, "phase_id": phase_id, "issue": f"duplicate_death:{target}"})
                alive.discard(target)
                dead.add(target)
                all_dead_events[target] = phase_id
                if not any(item.get("player") == target for item in phase.get("last_words", [])):
                    issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "missing_exile_last_words"})
        for death in phase.get("public_deaths", []):
            target = str(death.get("player"))
            death_type = str(death.get("death_type", ""))
            if target not in player_set:
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": f"death_unknown_player:{target}"})
            if target not in alive:
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": f"death_target_not_alive:{target}"})
            if phase.get("phase_type") == "night" and death_type != "night_kill":
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "invalid_night_death_type"})
            if death_type not in VALID_DEATH_TYPES:
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": f"invalid_death_type:{death_type}"})
            if death_type == "wolf_king_take" and phase.get("phase_type") != "day":
                issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "wolf_king_take_not_day"})
            if death_type == "wolf_king_take":
                rule = (
                    game.get("board_rule_notes", {}).get("white_wolf_king")
                    or game.get("board_rule_notes", {}).get("white_wolf_king_rule", {})
                    or {}
                )
                exile_player = str((phase.get("exile") or {}).get("player", ""))
                if exile_player and rule.get("can_take_when_exiled") is False:
                    issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "white_wolf_take_after_exile_forbidden"})
                if not exile_player and rule.get("can_take_on_self_explode") is False:
                    issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "white_wolf_take_on_self_explode_forbidden"})
            alive.discard(target)
            dead.add(target)
            all_dead_events[target] = phase_id
        after = set(str(player) for player in phase.get("alive_players_after", []))
        if phase.get("phase_type") != "game_end" and after != alive:
            issues.append({"game_id": game_id, "phase_id": phase_id, "issue": "alive_players_after_mismatch", "expected_order": sorted(alive), "actual_order": sorted(after)})
        for event in phase.get("public_events", []):
            known_claims.update(known_claims_from_text(str(event.get("content", ""))))
        for speech_item in phase.get("speeches", []):
            known_claims.update(known_claims_from_text(str(speech_item.get("speech_summary", ""))))
    result = game.get("game_result") or {}
    final_alive = set(result.get("final_alive_players", []))
    final_dead = set(result.get("final_dead_players", []))
    if final_alive != alive or final_dead != dead:
        issues.append({"game_id": game_id, "phase_id": "END", "issue": "final_alive_dead_mismatch", "expected_order": sorted(alive), "actual_order": sorted(final_alive)})
    issues.extend(win_condition_issues(game, final_alive, final_dead))
    wolves_alive = wolf_players(game) & final_alive
    if result.get("win_reason") == "wolves_exiled" and wolves_alive:
        issues.append({"game_id": game_id, "phase_id": "END", "issue": "wolves_exiled_but_wolves_alive"})
    if game.get("win_condition") == "kill_side" and result.get("winner") == "wolf":
        gods_alive = god_players(game) & final_alive
        villagers_alive = villager_players(game) & final_alive
        if result.get("win_reason") == "kill_side_gods" and gods_alive:
            issues.append({"game_id": game_id, "phase_id": "END", "issue": "kill_side_gods_but_gods_alive"})
        if result.get("win_reason") == "kill_side_villagers" and villagers_alive:
            issues.append({"game_id": game_id, "phase_id": "END", "issue": "kill_side_villagers_but_villagers_alive"})
    simulated = 0
    speech_count = 0
    for phase in phases:
        for item in phase.get("speeches", []):
            speech_count += 1
            simulated += 1 if item.get("is_simulated") else 0
    ratio = simulated / speech_count if speech_count else 0.0
    if ratio > 0.4:
        issues.append({"game_id": game_id, "phase_id": "", "issue": f"simulated_speech_ratio_high:{ratio:.2f}"})
    return issues


def verify_examples(examples_dir: Path = EXAMPLES_FULL_DIR) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    for path in sorted(examples_dir.glob("*.json")):
        if path.name == "example_cursor.json":
            continue
        row = read_json(path)
        keys = EXAMPLE_FORBIDDEN_KEYS.intersection(row)
        if keys:
            issues.append({"game_id": row.get("game_id", path.stem), "phase_id": "", "issue": f"example_forbidden_keys:{sorted(keys)}"})
        if row.get("record_type") != "ExampleInput":
            issues.append({"game_id": row.get("game_id", path.stem), "phase_id": "", "issue": "example_record_type_invalid"})
        for pattern in public_text_leaks_hidden(str(row.get("public_text", ""))):
            issues.append({"game_id": row.get("game_id", path.stem), "phase_id": "", "issue": f"example_hidden_leak:{pattern}"})
    return issues


def default_games_dir() -> Path:
    if GAMES_SIMULATED_V1_DIR.exists():
        return GAMES_SIMULATED_V1_DIR
    if GAMES_GOLD_V1_DIR.exists():
        return GAMES_GOLD_V1_DIR
    return GAMES_FULL_V2_DIR if GAMES_FULL_V2_DIR.exists() else GAMES_FULL_DIR


def default_examples_dir() -> Path:
    if EXAMPLES_SIMULATED_V1_DIR.exists():
        return EXAMPLES_SIMULATED_V1_DIR
    if EXAMPLES_GOLD_V1_DIR.exists():
        return EXAMPLES_GOLD_V1_DIR
    return EXAMPLES_FULL_V2_DIR if EXAMPLES_FULL_V2_DIR.exists() else EXAMPLES_FULL_DIR


def run(
    games_dir: str | Path | None = None,
    examples_dir: str | Path | None = None,
    *,
    require_balanced_winners: bool = False,
) -> dict[str, Any]:
    games_path = Path(games_dir) if games_dir is not None else default_games_dir()
    examples_path = Path(examples_dir) if examples_dir is not None else default_examples_dir()
    if not games_path.is_absolute():
        games_path = ROOT / games_path
    if not examples_path.is_absolute():
        examples_path = ROOT / examples_path
    paths = sorted(games_path.glob("*.json"))
    all_issues: list[dict[str, Any]] = []
    stats: list[dict[str, Any]] = []
    winner_counts = {"good": 0, "wolf": 0, "third_party": 0, "unknown": 0}
    for path in paths:
        game = read_json(path)
        issues = verify_game(game)
        all_issues.extend(issues)
        winner = str((game.get("game_result") or {}).get("winner", "unknown"))
        winner_counts[winner if winner in winner_counts else "unknown"] += 1
        speech_count = sum(len(phase.get("speeches", [])) for phase in game.get("phases", []))
        simulated = sum(1 for phase in game.get("phases", []) for item in phase.get("speeches", []) if item.get("is_simulated"))
        stats.append(
            {
                "game_id": game.get("game_id"),
                "winner": winner,
                "reached_game_end": bool(game.get("phases") and game["phases"][-1].get("phase_type") == "game_end"),
                "simulated_speech_ratio": round(simulated / speech_count, 4) if speech_count else 0,
                "hidden_truth_complete": not any(issue for issue in issues if "hidden_truth" in issue["issue"] or issue["issue"].startswith("missing_")),
                "win_condition_valid": not any(issue for issue in issues if "win_" in issue["issue"] or "kill_side" in issue["issue"] or "kill_all" in issue["issue"]),
                "speech_order_valid": not any(issue for issue in issues if "speech_order" in issue["issue"]),
                "speech_causality_valid": not any(issue for issue in issues if issue.get("issue", "").startswith("references_")),
            }
        )
    all_issues.extend(verify_examples(examples_path))
    minimum = 10 if require_balanced_winners else 5
    if len(paths) < minimum:
        all_issues.append({"game_id": "", "phase_id": "", "issue": f"expected_{minimum}_full_games_found_{len(paths)}"})
    if require_balanced_winners:
        if winner_counts["good"] < 5:
            all_issues.append({"game_id": "", "phase_id": "", "issue": f"expected_at_least_5_good_wins_found_{winner_counts['good']}"})
        if winner_counts["wolf"] < 5:
            all_issues.append({"game_id": "", "phase_id": "", "issue": f"expected_at_least_5_wolf_wins_found_{winner_counts['wolf']}"})
    if all_issues:
        raise ValueError(json.dumps(all_issues, ensure_ascii=False, indent=2))
    return {
        "status": "ok",
        "games_dir": str(games_path),
        "examples_dir": str(examples_path),
        "games": len(paths),
        "winner_counts": winner_counts,
        "stats": stats,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify full WolfLens GameRecord files.")
    parser.add_argument("--games-dir", default=None)
    parser.add_argument("--examples-dir", default=None)
    parser.add_argument("--require-balanced-winners", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            run(args.games_dir, args.examples_dir, require_balanced_winners=args.require_balanced_winners),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
