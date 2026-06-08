from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from wolflens.memory_store import (
    delete_game_memory,
    list_player_profiles,
    list_saved_games,
    load_game_memory,
    save_current_game_memory,
)
from wolflens.pipeline import WolfLensPipeline


INPUT_PATH = ROOT / "data" / "eval_cases_human_style_v1" / "case_9p_standard" / "input.txt"
OUT_DIR = ROOT / "runs" / "memory_store_smoke"
MEMORY_DIR = OUT_DIR / "local_memory"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if MEMORY_DIR.exists():
        shutil.rmtree(MEMORY_DIR)

    text = INPUT_PATH.read_text(encoding="utf-8")
    pipeline = WolfLensPipeline()
    parsed = pipeline.parse_only(text, input_format="text", language="zh")
    selected_player = parsed["config"].players[0] if parsed["config"].players else ""
    result = pipeline.run_from_events(
        config=parsed["config"],
        events=parsed["events"],
        language="zh",
        focus_player=selected_player,
    )

    saved = save_current_game_memory(
        raw_input_text=text,
        config=result.config,
        events=result.events,
        result=result,
        selected_player=selected_player,
        title=result.compact_report.headline if result.compact_report else "memory smoke",
        board_config="9 人标准局",
        memory_dir=MEMORY_DIR,
    )
    game_id = saved["game"]["game_id"]
    games_after_save = list_saved_games(MEMORY_DIR)
    profiles_after_save = list_player_profiles(MEMORY_DIR)
    profiles_by_name = {profile.get("player_name"): profile for profile in profiles_after_save}
    loaded_game = load_game_memory(game_id, MEMORY_DIR)
    history_card = _history_card_text(games_after_save[0]) if games_after_save else ""
    profile_summaries = {
        name: _profile_default_text(profiles_by_name.get(name, {}))
        for name in ("P1", "P7", "P9")
    }
    default_ui_text = "\n".join([history_card, *profile_summaries.values()])

    delete_game_memory(game_id, MEMORY_DIR)
    games_after_delete = list_saved_games(MEMORY_DIR)
    profiles_after_delete = list_player_profiles(MEMORY_DIR)

    checks = {
        "input_exists": INPUT_PATH.exists(),
        "save_created_game": bool(games_after_save and games_after_save[0]["game_id"] == game_id),
        "load_game_detail": bool(loaded_game and loaded_game.get("game_id") == game_id),
        "player_profiles_created": bool(profiles_after_save),
        "delete_removed_game": games_after_delete == [],
        "delete_rebuilt_profiles": profiles_after_delete == [],
        "selected_player_advice_saved": bool(saved["game"].get("selected_player_advice")),
        "good_faction_advice_saved": bool(saved["game"].get("good_faction_advice")),
        "wolf_faction_advice_saved": bool(saved["game"].get("wolf_faction_advice")),
        "review_summary_saved": bool(saved["game"].get("review_summary")),
        "boundary_note_present": "不直接参与本局身份判断" in saved["game"].get("memory_boundary_note", ""),
        "default_ui_has_no_evidence_id": "evidence_id" not in default_ui_text and "E-" not in default_ui_text,
        "default_ui_has_no_json_behavior_overview": "{" not in default_ui_text and "}" not in default_ui_text and "行为概览" not in default_ui_text,
        "p1_not_marked_seer_claim": "跳预言家" not in profiles_by_name.get("P1", {}).get("common_actions", []),
        "summary_does_not_put_p1_or_p9_in_counterclaim": not _summary_false_counterclaim(saved["game"].get("one_line_summary", "")),
    }
    passed = all(checks.values())
    report = {
        "status": "passed" if passed else "failed",
        "input_path": str(INPUT_PATH),
        "memory_dir": str(MEMORY_DIR),
        "game_id": game_id,
        "saved_game_count": len(games_after_save),
        "profile_count_after_save": len(profiles_after_save),
        "games_after_delete": len(games_after_delete),
        "profiles_after_delete": len(profiles_after_delete),
        "history_card": history_card,
        "profile_summaries": profile_summaries,
        "checks": checks,
    }

    report_json = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    (OUT_DIR / "memory_smoke_report.json").write_text(report_json, encoding="utf-8")
    (OUT_DIR / "memory_ui_simplify_report.json").write_text(report_json, encoding="utf-8")
    md_lines = [
        "# WolfLens Memory Store Smoke",
        "",
        f"- Status: `{report['status']}`",
        f"- Input: `{INPUT_PATH}`",
        f"- Local memory dir: `{MEMORY_DIR}`",
        f"- Saved game id: `{game_id}`",
        f"- Profiles after save: `{len(profiles_after_save)}`",
        f"- Games after delete: `{len(games_after_delete)}`",
        f"- Profiles after delete: `{len(profiles_after_delete)}`",
        "",
        "## Simplified UI Preview",
        "",
        "### Saved Game Card",
        "",
        history_card,
        "",
        "### Player Summaries",
        "",
        *[f"- **{name}**: {text}" for name, text in profile_summaries.items()],
        "",
        "## Checks",
    ]
    md_lines.extend(f"- `{key}`: `{value}`" for key, value in checks.items())
    report_md = "\n".join(md_lines) + "\n"
    (OUT_DIR / "memory_smoke_report.md").write_text(report_md, encoding="utf-8")
    (OUT_DIR / "memory_ui_simplify_report.md").write_text(report_md, encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not passed:
        raise SystemExit(1)


def _history_card_text(game: dict) -> str:
    players = [str(player.get("player_name", "")) for player in game.get("players", []) if isinstance(player, dict)]
    return "\n".join(
        [
            f"标题 / game_id：{game.get('title') or game.get('game_id')}",
            f"保存时间：{game.get('saved_at')}",
            f"板子：{game.get('board_config')}",
            f"胜利规则：{ {'kill_side': '屠边', 'kill_all': '屠城'}.get(game.get('win_condition'), '未知') }",
            f"警长：{'有' if game.get('has_sheriff') else '无'}",
            f"最终胜方：{game.get('final_winner') or '未识别'}",
            f"玩家：{'、'.join(players)}",
            f"一句话主线摘要：{game.get('one_line_summary')}",
            "按钮：查看详情 / 删除对局",
        ]
    )


def _profile_default_text(profile: dict) -> str:
    if not profile:
        return "未生成画像。"
    tags = (
        list(profile.get("common_actions", []))
        + list(profile.get("speech_style", []))
        + list(profile.get("voting_style", []))
        + list(profile.get("common_risks", []))
    )[:6]
    return (
        f"已记录对局：{profile.get('appearance_count', 0)}。"
        f"{profile.get('sample_warning') or ''}"
        f" 特点总结：{profile.get('style_summary', '')}"
        f" 常见倾向：{'、'.join(tags) or '暂无稳定倾向'}。"
        f" 可改进建议：{profile.get('recommended_advice', '')}"
    )


def _summary_false_counterclaim(summary: str) -> bool:
    if "对跳预言家" not in summary:
        return False
    before = summary.split("对跳预言家")[0]
    return "P1" in before or "P9" in before


if __name__ == "__main__":
    main()
