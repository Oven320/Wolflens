from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
GAMES_DIR = ROOT / "data" / "games_bootstrap_v2"
OUT_DIR = ROOT / "data" / "examples_human_style_v1"
TXT_PATH = OUT_DIR / "example_6p_standard_full_game.txt"


_PLAYER_RE = re.compile(r"P\d+")


SPECIFIC_REWRITES: dict[str, dict[str, str]] = {
    "boot_v2_001_6p_standard_good_win": {
        "D1:P1": "P1：平安夜没死人，先别急着跟票。今天我先看两种人：一个是敢把第一怀疑位放出来的，一个是只顺着别人话头接的。",
        "D1:P2": "P2：我先点 P4。不是说他一定狼，是他被问到以后还没把怀疑顺序排出来，这种位置后面必须补。",
        "D1:P3": "P3：P2 这个点我能听懂，但我不想只跟着他打。每个人至少得说清楚自己第一怀疑是谁，不然全是安全话。",
        "D1:P4": "P4：我表水一下。我前面不是没态度，是信息太少没想裸打。现在我排 P1、P2 进焦点，P2 像是在借我做压力点。",
        "D1:P5": "P5：我听下来 P4 有点打太极，谁都沾一点，但主怀疑没讲死。P1 前置位至少给了标准，我暂时不打。",
        "D1:P6": "P6：我末置位收一下，今天更倾向先走 P4。P4 要是好人，明天就重点看谁跟这票跟得最轻松。",
        "D2:P6": "P6：昨晚 P5 倒牌，这刀不能直接说明谁对，但 P5 昨天打过 P4。今天先别乱飞，先让昨天跟票的人补第一理由。",
        "D2:P1": "P1：我昨天投 P4 是因为他表水没落到人，今天我继续看 P2。P2 昨天先点 P4，但投完以后没有补自己为什么那么稳。",
        "D2:P2": "P2：我回应一下，我昨天点 P4 不是躲票，是他当时真的没给顺序。现在 P1 反过来打我，我觉得像拿结果压人。",
        "D2:P3": "P3：我末置位说清楚，我今天票更想压 P2。P2 的解释有，但没回答为什么他昨天那么早把 P4 推成焦点。",
    }
}


GENERIC_OPENERS = [
    "{actor}：我先不把话说死，前面这轮信息还薄，先听谁能把第一怀疑位说出来。",
    "{actor}：这轮我先给一个轻判断，别急着跟票，后面看谁补得上理由。",
    "{actor}：我现在不想站死，先看发言和票能不能对上。",
]

GENERIC_PRESSURE = [
    "{actor}：我更想问 {focus}，你别只说像，先说是哪一句让你这么打。",
    "{actor}：{focus} 这个位置得补一下，前面听着有态度，但没有真正落到人。",
    "{actor}：我先把 {focus} 放进焦点，不是直接打死，是要他把票和发言接上。",
]

GENERIC_END = [
    "{actor}：我后置位收一下，今天别散票，先压解释最卡的位置。",
    "{actor}：我末置位给个方向，谁投得最轻松，明天一定要回头看。",
    "{actor}：我最后补一句，别只看谁声音大，重点看谁敢对自己的票负责。",
]

GENERIC_LAST_WORDS = [
    "{player} 遗言：我这轮出局可以认，但别把票型放过去，明天看谁跟得最舒服。",
    "{player} 遗言：别只盘我是不是出错了，先看谁从我出局里获利。",
    "{player} 遗言：我走以后先盯补票位，不要让那张票混过去。",
]


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _focus_from_speech(text: str, actor: str, players: list[str]) -> str:
    for player in _PLAYER_RE.findall(text):
        player = player.upper()
        if player != actor:
            return player
    for player in players:
        if player != actor:
            return player
    return "焦点位"


def _rewrite_speech(game: dict[str, Any], phase: dict[str, Any], speech: dict[str, Any], index: int) -> str:
    actor = str(speech.get("actor") or "")
    phase_id = str(phase.get("phase_id") or "")
    key = f"{phase_id}:{actor}"
    specific = SPECIFIC_REWRITES.get(str(game.get("game_id") or ""), {})
    if key in specific:
        return specific[key]

    original = str(speech.get("speech_summary") or "")
    players = [str(player) for player in game.get("players", [])]
    focus = _focus_from_speech(original, actor, players)
    if index == 0:
        template = GENERIC_OPENERS[index % len(GENERIC_OPENERS)]
    elif index >= max(0, len(phase.get("speeches") or []) - 1):
        template = GENERIC_END[index % len(GENERIC_END)]
    elif any(token in original for token in ("问", "追问", "点", "怀疑", "压力", "抗推")):
        template = GENERIC_PRESSURE[index % len(GENERIC_PRESSURE)]
    elif any(token in original for token in ("表水", "回应", "解释")):
        template = "{actor}：我表个水。前面打我的点我听到了，但 {focus} 这张牌也得回答为什么一直把压力往我身上放。"
    elif any(token in original for token in ("归票", "压", "投", "收")):
        template = "{actor}：我现在更想先压 {focus}，不是说铁狼，是他这轮最解释不动。"
    else:
        template = "{actor}：我听下来 {focus} 有点偏安全，话说了不少，但主怀疑还没落死。"
    return template.format(actor=actor, focus=focus)


def _rewrite_last_word(last_word: dict[str, Any], index: int) -> str:
    player = str(last_word.get("player") or "")
    return GENERIC_LAST_WORDS[index % len(GENERIC_LAST_WORDS)].format(player=player)


def _vote_line(votes: dict[str, str]) -> str:
    groups: dict[str, list[str]] = {}
    for voter, target in votes.items():
        groups.setdefault(str(target), []).append(str(voter))
    chunks = ["、".join(voters) + f" 投 {target}" for target, voters in groups.items()]
    return "投票时 " + "；".join(chunks) + "。"


def render_public_text_human(game: dict[str, Any]) -> str:
    lines: list[str] = []
    last_word_counter = 0
    for phase in game.get("phases", []):
        phase_type = str(phase.get("phase_type") or "")
        for event in phase.get("public_events") or []:
            content = str(event.get("content") or "").strip()
            if content:
                lines.append(content)
        for death in phase.get("public_deaths") or []:
            player = death.get("player")
            if player:
                lines.append(f"夜里 {player} 死亡。")
        if phase_type == "day":
            for index, speech in enumerate(phase.get("speeches") or []):
                lines.append(_rewrite_speech(game, phase, speech, index))
            votes = phase.get("votes") or {}
            if votes:
                lines.append(_vote_line(votes))
            exile = phase.get("exile")
            if exile and exile.get("player"):
                lines.append(f"{exile['player']} 被放逐出局。")
            for last_word in phase.get("last_words") or []:
                lines.append(_rewrite_last_word(last_word, last_word_counter))
                last_word_counter += 1
        if phase_type == "game_end":
            result = phase.get("game_result") or game.get("game_result") or {}
            winner_label = result.get("winner_label") or ("好人阵营" if result.get("winner") == "good" else "狼人阵营")
            reason = result.get("win_reason_label") or result.get("win_reason") or "达到胜利条件"
            lines.append(f"游戏结束，{winner_label}获胜，原因是{reason}。")
    return "\n".join(line for line in lines if line.strip())


def _example_from_game(game: dict[str, Any]) -> dict[str, Any]:
    public_text = render_public_text_human(game)
    return {
        "record_type": "ExampleInput",
        "schema_version": "wolflens_example_human_style_v1",
        "example_id": "human_style_" + str(game.get("game_id", "")),
        "game_id": str(game.get("game_id", "")),
        "title": "人类话感改写 · " + str(game.get("title", "")),
        "board_config": str(game.get("board_config", "")),
        "win_condition": str(game.get("win_condition", "kill_side")),
        "has_sheriff": bool(game.get("has_sheriff", False)),
        "players": list(game.get("players", [])),
        "selected_player": (game.get("players") or ["P1"])[0],
        "public_text": public_text,
        "source_type": str(game.get("source_type", "rule_simulated_full_game")),
        "source_url": str(game.get("source_url", "")),
        "source_title": str(game.get("source_title", "")),
        "source_platform": str(game.get("source_platform", "local_manual")),
        "source_completeness": str(game.get("source_completeness", "")),
        "source_usage_note": "从 GameRecord 正向导出的 public-only human style v1 示例；只改发言表达，不改身份、投票、死亡、阶段或胜负。",
        "copyright_note": "公开文本为原创改写；不包含 hidden_truth、assistant_answer 或 SFT messages。",
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    first_6p_text = ""
    for path in sorted(GAMES_DIR.glob("*.json")):
        game = _load_json(path)
        example = _example_from_game(copy.deepcopy(game))
        out_path = OUT_DIR / path.name
        out_path.write_text(json.dumps(example, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written.append(str(out_path))
        if not first_6p_text and len(example.get("players", [])) == 6:
            first_6p_text = str(example["public_text"])
    if first_6p_text:
        TXT_PATH.write_text(first_6p_text + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "examples": len(written), "out_dir": str(OUT_DIR), "txt": str(TXT_PATH)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
