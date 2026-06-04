from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_OUTPUT_SCHEMA = {
    "record_type": "AnalysisRecord",
    "analysis_id": "analysis_<task_id>",
    "task_id": "<task_id>",
    "game_id": "<game_id>",
    "selected_player": "<P?>",
    "schema_version": "wolflens_analysis_v1",
    "evidence_refs": ["<refs from task evidence_refs only>"],
    "selected_player_advice": {"phenomenon": "", "analysis": "", "advice": ""},
    "good_faction_advice": {"phenomenon": "", "analysis": "", "advice": ""},
    "wolf_faction_advice": {"phenomenon": "", "analysis": "", "advice": ""},
    "review_summary": {"phenomenon": "", "analysis": "", "advice": ""},
    "quality": {
        "evidence_grounded": True,
        "manual_labeled": True,
        "chatgpt_web_labeled": True,
        "human_reviewed": False,
        "critic_passed": False,
        "bootstrap_usable_for_sft": False,
    },
}


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def compact_text(text: str, limit: int = 1800) -> str:
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "..."


def vote_refs(phase_id: str, votes: dict[str, str], player: str) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    by_player: list[dict[str, str]] = []
    against_player: list[dict[str, str]] = []
    for voter, target in votes.items():
        row = {"phase_id": phase_id, "voter": voter, "target": target, "evidence_ref": f"{phase_id}:vote:{voter}->{target}"}
        if voter == player:
            by_player.append(row)
        if target == player:
            against_player.append(row)
    return by_player, against_player


def phase_summary(phase: dict[str, Any]) -> dict[str, Any]:
    phase_id = str(phase.get("phase_id", ""))
    events = [event.get("content", "") for event in phase.get("public_events", []) if event.get("content")]
    deaths = [
        {
            "player": item.get("player"),
            "death_type": item.get("death_type"),
            "content": item.get("content", ""),
        }
        for item in phase.get("public_deaths", [])
    ]
    exile = phase.get("exile")
    return {
        "phase_id": phase_id,
        "phase_type": phase.get("phase_type", ""),
        "alive_players_before": phase.get("alive_players_before", []),
        "speech_order": [speech.get("actor") for speech in phase.get("speeches", [])],
        "public_events": events,
        "public_deaths": deaths,
        "exile": exile,
        "votes": phase.get("votes", {}),
        "last_words": phase.get("last_words", []),
        "alive_players_after": phase.get("alive_players_after", []),
    }


def extract_task_context(task: dict[str, Any], game: dict[str, Any]) -> dict[str, Any]:
    player = str(task["selected_player"])
    selected_speeches: list[dict[str, str]] = []
    selected_votes: list[dict[str, str]] = []
    votes_against: list[dict[str, str]] = []
    identity_claims: list[dict[str, str]] = []
    deaths_or_exiles: list[dict[str, str]] = []
    key_events: list[dict[str, str]] = []
    summaries: list[dict[str, Any]] = []
    claim_terms = ("跳", "预言家", "金水", "查杀", "身份", "站边", "警徽", "对跳", "表水")

    for phase in game.get("phases", []):
        phase_id = str(phase.get("phase_id", ""))
        summaries.append(phase_summary(phase))
        for event in phase.get("public_events", []):
            content = str(event.get("content", ""))
            if content:
                key_events.append({"phase_id": phase_id, "content": content, "evidence_ref": f"{phase_id}:public_event"})
                if player in content:
                    identity_claims.append({"phase_id": phase_id, "content": content, "evidence_ref": f"{phase_id}:public_event"})
        for speech in phase.get("speeches", []):
            actor = str(speech.get("actor", ""))
            text = str(speech.get("speech_summary", ""))
            ref = f"{phase_id}:speech:{actor}"
            if actor == player:
                selected_speeches.append({"phase_id": phase_id, "actor": actor, "speech_summary": text, "evidence_ref": ref})
            if player in text and any(term in text for term in claim_terms):
                identity_claims.append({"phase_id": phase_id, "actor": actor, "speech_summary": text, "evidence_ref": ref})
        by_player, against_player = vote_refs(phase_id, phase.get("votes", {}), player)
        selected_votes.extend(by_player)
        votes_against.extend(against_player)
        exile = phase.get("exile") or {}
        if exile.get("player") == player:
            deaths_or_exiles.append(
                {
                    "phase_id": phase_id,
                    "type": "exile",
                    "death_type": str(exile.get("death_type", "")),
                    "evidence_ref": f"{phase_id}:exile:{player}",
                }
            )
        for death in phase.get("public_deaths", []):
            if death.get("player") == player:
                deaths_or_exiles.append(
                    {
                        "phase_id": phase_id,
                        "type": "public_death",
                        "death_type": str(death.get("death_type", "")),
                        "content": str(death.get("content", "")),
                        "evidence_ref": f"{phase_id}:death:{player}",
                    }
                )

    return {
        "task_id": task["task_id"],
        "game_id": game["game_id"],
        "selected_player": player,
        "board_config": game.get("board_config", ""),
        "win_condition": game.get("win_condition", ""),
        "has_sheriff": bool(game.get("has_sheriff")),
        "visible_until_phase": task.get("visible_until_phase", "END"),
        "players": game.get("players", []),
        "selected_player_speeches": selected_speeches,
        "selected_player_votes": selected_votes,
        "votes_against_selected_player": votes_against,
        "identity_claims_involving_selected_player": identity_claims,
        "deaths_or_exiles_involving_selected_player": deaths_or_exiles,
        "phase_summary": summaries,
        "key_public_events": key_events[:30],
        "evidence_refs": task.get("evidence_refs", []),
        "public_text_summary": compact_text(game.get("public_text", "")),
        "hidden_truth_warning": "不要读取、猜测或引用 hidden_truth；只允许使用本任务给出的公开信息和 evidence_refs。",
        "quality_defaults": REQUIRED_OUTPUT_SCHEMA["quality"],
    }


def player_sort_key(player: str) -> int:
    try:
        return int(str(player).removeprefix("P"))
    except ValueError:
        return 999


def evidence_refs_for_player(game: dict[str, Any], player: str, limit: int = 10) -> list[str]:
    refs: list[str] = []
    for phase in game.get("phases", []):
        phase_id = str(phase.get("phase_id", ""))
        for speech in phase.get("speeches", []):
            actor = str(speech.get("actor", ""))
            text = str(speech.get("speech_summary", ""))
            if actor == player or player in text:
                refs.append(f"{phase_id}:speech:{actor}")
        for voter, target in (phase.get("votes") or {}).items():
            if str(voter) == player or str(target) == player:
                refs.append(f"{phase_id}:vote:{voter}->{target}")
        exile = phase.get("exile") or {}
        if str(exile.get("player", "")) == player:
            refs.append(f"{phase_id}:exile:{player}")
        for death in phase.get("public_deaths", []):
            if str(death.get("player", "")) == player:
                refs.append(f"{phase_id}:death:{player}")
    result: list[str] = []
    for ref in refs:
        if ref not in result:
            result.append(ref)
        if len(result) >= limit:
            break
    return result


def selected_players_for_game(game: dict[str, Any], count: int = 3) -> list[str]:
    identities = game.get("hidden_truth", {}).get("identities", {})
    players = [str(player) for player in game.get("players", [])]
    chosen: list[str] = []

    def add(player: str | None) -> None:
        if player and player in players and player not in chosen:
            chosen.append(player)

    wolves = sorted([p for p, role in identities.items() if "狼" in str(role)], key=player_sort_key)
    gods = sorted(
        [
            p
            for p, role in identities.items()
            if any(token in str(role) for token in ("预言家", "女巫", "猎人", "守卫", "骑士", "熊", "守墓人")) and "狼" not in str(role)
        ],
        key=player_sort_key,
    )
    villagers = sorted([p for p, role in identities.items() if str(role) == "平民"], key=player_sort_key)
    pressured: list[str] = []
    for phase in game.get("phases", []):
        if phase.get("exile"):
            pressured.append(str(phase["exile"].get("player", "")))
        for death in phase.get("public_deaths", []):
            pressured.append(str(death.get("player", "")))
    tail_players = list(reversed(sorted(players, key=player_sort_key)))

    add(wolves[-1] if wolves else None)
    add(gods[len(gods) // 2] if gods else None)
    add(next((p for p in pressured if p not in chosen), None))
    add(villagers[-1] if villagers else None)
    for player in tail_players:
        add(player)
        if len(chosen) >= count:
            break
    return chosen[:count]


def tasks_from_games(games: list[dict[str, Any]], players_per_game: int = 3) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    for game in games:
        for player in selected_players_for_game(game, players_per_game):
            refs = evidence_refs_for_player(game, player)
            tasks.append(
                {
                    "task_id": f"pending_analysis_{game['game_id']}_{player}",
                    "game_id": game["game_id"],
                    "selected_player": player,
                    "visible_until_phase": "END",
                    "evidence_refs": refs,
                }
            )
    return tasks


def markdown_header(pack_id: int, count: int) -> str:
    schema = json.dumps(REQUIRED_OUTPUT_SCHEMA, ensure_ascii=False, indent=2)
    return (
        f"# WolfLens Bootstrap 标注包 {pack_id:03d}\n\n"
        f"本包包含 {count} 个任务。请按任务逐条输出 JSONL：一行一个完整 AnalysisRecord JSON 对象。\n\n"
        "## 标注规则\n\n"
        "- 只能基于任务中的公开信息和 evidence_refs，禁止使用 hidden_truth 或现实人格推断。\n"
        "- selected_player_advice 必须写到 selected_player 编号，且要引用该玩家自己的发言、投票、被投、被打、出局或死亡证据。\n"
        "- 如果该玩家信息不足，明确写“发言/行动信息不足”，不要套通用建议。\n"
        "- good_faction_advice 和 wolf_faction_advice 必须视角不同，不能互相改几个词。\n"
        "- 字段只允许 phenomenon / analysis / advice；禁止 cause 字段。\n"
        "- 无警长局禁止出现“上警、警下、警徽流、警长归票”。\n"
        "- 不要写“某某一定是狼”这类绝对身份定论。\n\n"
        "## 输出 JSON Schema 示例\n\n"
        "```json\n"
        f"{schema}\n"
        "```\n\n"
        "## 任务\n\n"
    )


def render_task_markdown(context: dict[str, Any]) -> str:
    payload = json.dumps(context, ensure_ascii=False, indent=2)
    return (
        f"### {context['task_id']} · {context['selected_player']}\n\n"
        "```json\n"
        f"{payload}\n"
        "```\n\n"
    )


def write_packs(contexts: list[dict[str, Any]], out_dir: Path, pack_size: int, start_index: int = 1, num_packs: int | None = None) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    max_items = pack_size * num_packs if num_packs else len(contexts)
    contexts = contexts[:max_items]
    packs = [contexts[i : i + pack_size] for i in range(0, len(contexts), pack_size)]
    if num_packs is not None and len(packs) != num_packs:
        raise ValueError(f"expected {num_packs} packs, got {len(packs)} from {len(contexts)} tasks")
    for offset, pack in enumerate(packs):
        index = start_index + offset
        stem = f"annotation_pack_{index:03d}"
        (out_dir / f"{stem}.md").write_text(
            markdown_header(index, len(pack)) + "".join(render_task_markdown(item) for item in pack),
            encoding="utf-8",
        )
        write_jsonl(out_dir / f"{stem}.jsonl", pack)
    return {"tasks": len(contexts), "packs": len(packs), "out": str(out_dir)}


def run(input_path: Path, games_dir: Path, out_dir: Path, pack_size: int, start_index: int = 1, num_packs: int | None = None) -> dict[str, Any]:
    tasks = read_jsonl(input_path)
    games = {read_json(path)["game_id"]: read_json(path) for path in games_dir.glob("*.json")}
    contexts: list[dict[str, Any]] = []
    missing: list[str] = []
    for task in tasks:
        game = games.get(task.get("game_id"))
        if not game:
            missing.append(str(task.get("task_id")))
            continue
        contexts.append(extract_task_context(task, game))
    result = write_packs(contexts, out_dir, pack_size, start_index, num_packs)
    return {"status": "ok", **result, "missing_games": missing}


def run_from_games(games_dir: Path, out_dir: Path, pack_size: int, start_index: int, num_packs: int) -> dict[str, Any]:
    games = [read_json(path) for path in sorted(games_dir.glob("*.json"))]
    tasks = tasks_from_games(games, players_per_game=3)
    contexts = [extract_task_context(task, game) for game in games for task in tasks if task["game_id"] == game["game_id"]]
    result = write_packs(contexts, out_dir, pack_size, start_index, num_packs)
    selected_players = sorted({context["selected_player"] for context in contexts}, key=player_sort_key)
    return {"status": "ok", **result, "games": len(games), "selected_players": selected_players}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=None)
    parser.add_argument("--games-dir", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--pack-size", type=int, default=5)
    parser.add_argument("--start-index", type=int, default=1)
    parser.add_argument("--num-packs", type=int, default=None)
    args = parser.parse_args()
    if args.pack_size < 1:
        raise ValueError("--pack-size must be >= 1")
    games_dir = ROOT / args.games_dir
    out_dir = ROOT / args.out
    if args.input:
        result = run(ROOT / args.input, games_dir, out_dir, args.pack_size, args.start_index, args.num_packs)
    else:
        if args.num_packs is None:
            raise ValueError("--num-packs is required when --input is omitted")
        result = run_from_games(games_dir, out_dir, args.pack_size, args.start_index, args.num_packs)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
