from __future__ import annotations

import re
from io import StringIO
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
import yaml

from wolflens.llm_client import LLMClient
from wolflens.memory_store import list_player_memories, load_game_records
from wolflens.pipeline import WolfLensPipeline
from wolflens.schema import GameConfig, GameEvent, Language, UserPerspective
from wolflens.example_inputs import get_next_example_index, load_example_cursor, load_example_inputs, save_example_cursor
from wolflens.phase_normalizer import sort_phase_key
from wolflens.player_registry import get_authoritative_players
from wolflens.sft_review_adapter import generate_review_preview
from wolflens.ui_components import (
    inject_light_theme,
    render_brand_header,
    render_step_indicator,
    get_wolf_mascot_svg,
    svg_to_data_img,
    generate_werewolf_circle_svg,
    render_arrow_toggles,
    render_legend_row,
    render_left_info_panel,
    render_left_info_panel_phase,
    render_right_correction_panel,
    render_quick_fix_buttons,
    render_logic_chain_personal,
    render_logic_chain_faction,
    render_logic_chain_review,
    render_event_edit_form,
    render_event_table_editor,
    render_add_event_form,
    render_diagnostics,
    render_phase_tabs,
    _get_phase_events,
    get_correction_phase_events,
    _compute_alive_dead_for_phase,
    build_board_players,
    rename_player_references,
    render_player_edit_form,
    split_phase_events,
    render_speech_stream,
    render_vote_cards,
    render_relation_cards,
    render_public_phase_summary,
    get_board_player_count,
    get_board_label,
    get_board_default_roles,
    _frame_label,
    _all_players,
    _render_event_card_with_edit,
    get_csv_template,
    get_avatar_by_player,
)

ROOT = Path(__file__).parent
SAMPLE_CN = ROOT / "examples" / "sample_game_6p_cn.txt"
SAMPLE_EN = ROOT / "examples" / "sample_game_6p_en.txt"
SAMPLE_YAML = ROOT / "examples" / "sample_game_6p.yaml"


# ═════════════════════════════════════════════════════════════════════════════
# Session state
# ═════════════════════════════════════════════════════════════════════════════

def init_state() -> None:
    defaults = {
        "step": 1,
        "language": "zh",
        "game_text": "",
        "input_format": "text",
        "parse_data": None,
        "corrected_events": None,
        "corrected_config": None,
        "current_frame_idx": 0,
        "editing_event_id": None,
        "editing_player_name": None,
        "selected_player": None,
        "analysis_result": None,
        "user_perspective": None,
        "focus_player": None,
        "tom_overrides": {},
        "board_preset": "6",
        "board_preset_selector": "6",
        "board_role_config": "",
        "board_custom_player_count": 6,
        "win_condition": "kill_side",
        "has_sheriff": False,
        "view_perspective": "player",  # "player" or "reviewer"
        "show_add_form": False,
        "current_phase_idx": 0,
        "selected_element": None,
        "scroll_anchor": "correction-canvas",
        "app_view": "workflow",
        "selected_memory_game_id": None,
        "selected_memory_player_name": None,
        "example_cursor": load_example_cursor(),
        "loaded_example_label": "",
        "loaded_example_source": "",
        "example_board_config": "",
        "example_players": [],
        "authoritative_players": [],
        "authoritative_player_count": 6,
        "sft_review_preview": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if st.session_state.board_preset_selector not in {"6", "9", "12", "custom"}:
        _sync_board_settings()
    if not st.session_state.board_role_config:
        st.session_state.board_role_config = _format_role_config(get_board_default_roles("6"))


def reset_to_step(step: int) -> None:
    st.session_state.step = step
    if step <= 1:
        st.session_state.parse_data = None
        st.session_state.corrected_events = None
        st.session_state.corrected_config = None
        st.session_state.current_frame_idx = 0
        st.session_state.editing_event_id = None
        st.session_state.editing_player_name = None
        st.session_state.selected_player = None
        st.session_state.selected_element = None
        st.session_state.show_add_form = False
        st.session_state.authoritative_players = []
        st.session_state.authoritative_player_count = _selected_board_player_count()
    if step <= 2:
        st.session_state.analysis_result = None
        st.session_state.sft_review_preview = None


# ═════════════════════════════════════════════════════════════════════════════
# Helpers
# ═════════════════════════════════════════════════════════════════════════════

def _detect_input_format(text: str) -> str:
    t = text.strip()
    if t.startswith(("config:", "{")):
        return "yaml"
    if t.startswith("round,phase,actor"):
        return "csv"
    return "text"


def _parse_players_from_text(text: str) -> list[str]:
    if not text:
        return [f"P{i}" for i in range(1, 7)]
    players = sorted(
        set(re.findall(r"\bP\d+\b", text, flags=re.I)),
        key=lambda p: int(p[1:]),
    )
    return players or [f"P{i}" for i in range(1, 7)]


_ROLE_ALIASES = {
    "狼人": "werewolf",
    "狼": "werewolf",
    "werewolf": "werewolf",
    "预言家": "seer",
    "seer": "seer",
    "女巫": "witch",
    "witch": "witch",
    "猎人": "hunter",
    "hunter": "hunter",
    "守卫": "guard",
    "guard": "guard",
    "白狼王": "white_wolf_king",
    "普通狼人": "werewolf",
    "狼美人": "wolf_beauty",
    "骑士": "knight",
    "石像鬼": "gargoyle",
    "守墓人": "gravekeeper",
    "熊": "bear",
    "野孩子": "wild_child",
    "村民": "villager",
    "平民": "villager",
    "villager": "villager",
}


def _format_role_config(roles: dict[str, int]) -> str:
    labels = {
        "werewolf": "狼人",
        "seer": "预言家",
        "witch": "女巫",
        "hunter": "猎人",
        "guard": "守卫",
        "white_wolf_king": "白狼王",
        "wolf_beauty": "狼美人",
        "knight": "骑士",
        "gargoyle": "石像鬼",
        "gravekeeper": "守墓人",
        "bear": "熊",
        "wild_child": "野孩子",
        "villager": "村民",
    }
    return "\n".join(f"{labels.get(role, role)}: {count}" for role, count in roles.items())


def _parse_role_config(text: str) -> dict[str, int]:
    """Parse a small YAML or natural-language role map for UI board settings."""
    raw = text.strip()
    if not raw:
        return {}
    roles: dict[str, int] = {}
    try:
        loaded = yaml.safe_load(raw)
    except yaml.YAMLError:
        loaded = None
    if isinstance(loaded, dict):
        for key, value in loaded.items():
            role = _ROLE_ALIASES.get(str(key).strip().lower(), _ROLE_ALIASES.get(str(key).strip()))
            if role and isinstance(value, int) and value >= 0:
                roles[role] = value
    if roles:
        return roles
    role_pattern = (
        r"(?:(\d+)\s*)?"
        r"(普通狼人|白狼王|狼美人|石像鬼|守墓人|野孩子|狼人|预言家|女巫|猎人|守卫|骑士|熊|村民|平民|"
        r"werewolf|seer|witch|hunter|guard|villager)"
    )
    for count, label in re.findall(role_pattern, raw, flags=re.I):
        role = _ROLE_ALIASES.get(label.lower(), _ROLE_ALIASES.get(label))
        if role:
            roles[role] = roles.get(role, 0) + int(count or 1)
    return roles


def _is_standard_role_config_text(text: str) -> bool:
    return text in {
        _format_role_config(get_board_default_roles(key))
        for key in ("6", "9", "12")
    }


def _sync_board_settings() -> None:
    preset = st.session_state.get("board_preset_selector", "6")
    legacy_presets = {
        "标准版 · 6人局": "6",
        "标准版 · 9人局": "9",
        "标准版 · 12人局": "12",
    }
    preset = legacy_presets.get(preset, preset)
    st.session_state.board_preset_selector = preset
    st.session_state.board_preset = preset
    if preset != "custom":
        roles = get_board_default_roles(preset)
        st.session_state.board_role_config = _format_role_config(roles)
        st.session_state.board_custom_player_count = get_board_player_count(preset)
    else:
        if _is_standard_role_config_text(st.session_state.get("board_role_config", "")):
            st.session_state.board_role_config = ""


def _selected_board_roles() -> dict[str, int]:
    preset = st.session_state.get("board_preset", "6")
    if preset == "custom":
        return _parse_role_config(st.session_state.get("board_role_config", ""))
    return get_board_default_roles(preset)


def _selected_board_player_count() -> int:
    preset = st.session_state.get("board_preset", "6")
    if preset != "custom":
        return get_board_player_count(preset)
    return int(st.session_state.get("board_custom_player_count", 6))


def _apply_dataset_example(example: dict, index: int, total: int, source: str) -> None:
    players = [str(player) for player in example.get("players", [])]
    count = len(players) or len(_parse_players_from_text(str(example.get("game_text", ""))))
    board_config = str(example.get("board_config", ""))
    if count in {6, 9, 12} and f"{count}人标准" in board_config:
        preset = str(count)
        roles_text = _format_role_config(get_board_default_roles(preset))
    else:
        preset = "custom"
        roles_text = board_config
    st.session_state.game_text = str(example.get("game_text", ""))
    st.session_state.input_format = "text"
    st.session_state.board_preset_selector = preset
    st.session_state.board_preset = preset
    st.session_state.board_custom_player_count = count or 6
    st.session_state.board_role_config = roles_text
    st.session_state.win_condition = str(example.get("win_condition", "kill_side"))
    st.session_state.has_sheriff = bool(example.get("has_sheriff", False))
    st.session_state.selected_player = str(example.get("selected_player", "")) or None
    st.session_state.focus_player = st.session_state.selected_player
    st.session_state.example_board_config = board_config
    st.session_state.example_players = players
    st.session_state.authoritative_players = players or [f"P{i}" for i in range(1, count + 1)]
    st.session_state.authoritative_player_count = count or 6
    st.session_state.loaded_example_source = source
    st.session_state.loaded_example_label = (
        f"样例 {index + 1} / {total} · {board_config or '板子未标注'}"
    )
    st.session_state.parse_data = None
    st.session_state.corrected_events = None
    st.session_state.corrected_config = None
    st.session_state.analysis_result = None


def _load_next_dataset_example() -> None:
    examples, source = load_example_inputs()
    if not examples:
        st.session_state.game_text = SAMPLE_CN.read_text(encoding="utf-8")
        st.session_state.input_format = "text"
        st.session_state.loaded_example_label = "内置样例 · data/examples 暂不可用"
        st.session_state.loaded_example_source = str(SAMPLE_CN)
        return
    index, next_index = get_next_example_index(len(examples), st.session_state.get("example_cursor"))
    _apply_dataset_example(examples[index], index, len(examples), source)
    st.session_state.example_cursor = next_index
    save_example_cursor(next_index)


def _phase_identity(phase: dict) -> tuple[int, str]:
    return int(phase.get("round", 0) or 0), str(phase.get("phase", ""))


def build_full_timeline_phases(
    game_text: str,
    events: list[GameEvent],
    previous: list[dict] | None = None,
) -> list[dict]:
    """Return the stable correction-page phase source of truth.

    The correction canvas may filter visible events by phase, but the phase
    navigation itself should not be rebuilt from that filtered slice. Existing
    phases are preserved and newly introduced phases are appended in timeline
    order, so clicking a phase cannot shrink the tab list.
    """
    pipeline = WolfLensPipeline()
    text_phases = pipeline.parser.detect_text_phases(game_text)
    event_phases = pipeline.parser.detect_phases_from_events(events)
    detected = pipeline.parser.merge_phases(text_phases, event_phases)

    merged: dict[tuple[int, str], dict] = {}
    for phase in previous or []:
        merged[_phase_identity(phase)] = dict(phase)
    for phase in detected:
        key = _phase_identity(phase)
        if key in merged:
            merged[key].update({k: v for k, v in phase.items() if k != "event_count"})
        else:
            merged[key] = dict(phase)
    return sorted(merged.values(), key=sort_phase_key)


def get_full_timeline_phases(parse_data: dict, game_text: str, events: list[GameEvent]) -> list[dict]:
    phases = build_full_timeline_phases(
        game_text,
        events,
        previous=parse_data.get("full_timeline_phases") or [],
    )
    parse_data["full_timeline_phases"] = phases
    return [dict(phase) for phase in phases]


def _rebuild_frames() -> None:
    """Rebuild timeline frames from corrected events after user edits."""
    events = st.session_state.corrected_events
    corrected_config = st.session_state.get("corrected_config")
    players_list, _ = build_board_players(
        events,
        st.session_state.get("board_preset", "6"),
        configured_players=corrected_config.players if corrected_config else None,
        player_count=_selected_board_player_count(),
    )
    pipeline = WolfLensPipeline()
    st.session_state.parse_data["timeline_frames"] = pipeline.parser.build_timeline_frames(events, players_list)
    st.session_state.parse_data["full_timeline_phases"] = build_full_timeline_phases(
        st.session_state.get("game_text", ""),
        events,
        previous=st.session_state.parse_data.get("full_timeline_phases") or [],
    )
    st.session_state.analysis_result = None


def _next_event_id(events: list[GameEvent]) -> str:
    used = {event.event_id for event in events}
    index = len(events) + 1
    while f"E{index}" in used:
        index += 1
    return f"E{index}"


def _apply_player_status_correction(player_name: str, status: str, phase: dict) -> None:
    """Apply an explicit UI status correction without rewriting evidence text."""
    events = st.session_state.corrected_events
    normalized = {"alive": "存活", "eliminated": "出局", "unknown": "未知"}.get(status, status)
    public_deaths = [
        event for event in events
        if event.phase == "death" and event.public and (event.target or event.actor) == player_name
    ]
    if normalized == "出局" and not public_deaths:
        events.append(
            GameEvent(
                event_id=_next_event_id(events),
                round_id=int(phase.get("round", 0)),
                phase="death",
                target=player_name,
                content=f"{player_name} 出局",
                public=True,
                metadata={
                    "source_text": "用户在可视化修正页标记为出局",
                    "ui_correction": True,
                },
            )
        )
    elif normalized in {"存活", "未知"}:
        for event in public_deaths:
            event.public = False
            event.metadata = {
                **event.metadata,
                "ui_correction": True,
                "visibility_note": "用户在可视化修正页取消公开出局状态",
            }


# ═════════════════════════════════════════════════════════════════════════════
# Main
# ═════════════════════════════════════════════════════════════════════════════

def main() -> None:
    init_state()
    lang: Language = st.session_state.language

    st.set_page_config(page_title="WolfLens", page_icon="🐺", layout="wide")
    inject_light_theme()

    st.markdown(
        """
        <style>
        .block-container {
            width: 96vw;
            max-width: 1680px;
            padding-top: 2.15rem;
            padding-left: 1.5rem;
            padding-right: 1.5rem;
            overflow: visible;
        }
        div[data-testid="stHorizontalBlock"],
        div[data-testid="column"] {
            overflow: visible;
        }
        section[data-testid="stSidebar"] { display: none; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Header
    top_left, top_right = st.columns([2.2, 1])
    with top_left:
        render_brand_header(lang)
    with top_right:
        nav_a, nav_b = st.columns(2)
        with nav_a:
            memory_open = st.session_state.app_view == "memory"
            if st.button(
                "返回复盘" if memory_open and lang == "zh" else (
                    "Back" if memory_open else ("记忆库" if lang == "zh" else "Memory")
                ),
                key="memory_nav_toggle",
                use_container_width=True,
            ):
                st.session_state.app_view = "workflow" if memory_open else "memory"
                st.rerun()
        with nav_b:
            if st.button("EN" if lang == "zh" else "中文", key="lang_toggle", use_container_width=True):
                st.session_state.language = "en" if lang == "zh" else "zh"
                st.rerun()

    if st.session_state.app_view == "memory":
        _render_memory_library(lang)
        return

    render_step_indicator(st.session_state.step, lang)

    step = st.session_state.step
    if step == 1:
        _render_step_input(lang)
    elif step == 2:
        _render_step_correction(lang)
    elif step == 3:
        _render_step_output(lang)


# ═════════════════════════════════════════════════════════════════════════════
# Memory Library: explicit local summaries only
# ═════════════════════════════════════════════════════════════════════════════

def _render_memory_library(lang: Language) -> None:
    zh = lang == "zh"
    try:
        games = load_game_records()
        player_memories = list_player_memories()
    except ValueError as exc:
        st.error(("本地记忆文件暂时无法读取：" if zh else "Local memory store could not be read: ") + str(exc))
        return

    st.markdown(
        f"""<div class="wl-card-soft" style="margin:8px 0 18px;">
        <div style="font-size:1.34rem;font-weight:900;color:#24345f;">{"记忆库" if zh else "Memory Library"}</div>
        <div style="margin-top:6px;color:#7b87a7;font-size:.88rem;line-height:1.7;">
        {"这里只展示用户主动保存到本地的对局摘要和游戏风格 / 策略画像。历史画像不会直接改变本局身份判断。"
        if zh else
        "This page only shows replay summaries and in-game style profiles explicitly saved locally. Historical profiles do not directly change role reads."}
        </div>
        </div>""",
        unsafe_allow_html=True,
    )

    if not games and not player_memories:
        _render_memory_empty_state(lang)
        return

    game_col, player_col, detail_col = st.columns([1, 1, 1.65])
    with game_col:
        st.markdown("### 历史对局" if zh else "### Saved Games")
        if not games:
            st.caption("暂无已保存对局。" if zh else "No saved games yet.")
        for game in reversed(games):
            game_id = str(game.get("game_id", ""))
            summary = str(game.get("raw_text_summary", "")).strip()
            label = summary[:20] + ("..." if len(summary) > 20 else "")
            if not label:
                label = game_id
            if st.button(
                label,
                key=f"memory-game-{game_id}",
                help=game_id,
                use_container_width=True,
                type="primary" if st.session_state.selected_memory_game_id == game_id else "secondary",
            ):
                st.session_state.selected_memory_game_id = game_id
                st.session_state.selected_memory_player_name = None
                st.rerun()

    with player_col:
        st.markdown("### 玩家名字" if zh else "### Players")
        if not player_memories:
            st.caption("暂无跨局游戏风格 / 策略画像。" if zh else "No cross-game style profiles yet.")
        for memory in player_memories:
            player_name = str(memory.get("player_name", ""))
            if st.button(
                player_name,
                key=f"memory-player-{player_name}",
                use_container_width=True,
                type="primary" if st.session_state.selected_memory_player_name == player_name else "secondary",
            ):
                st.session_state.selected_memory_player_name = player_name
                st.session_state.selected_memory_game_id = None
                st.rerun()

    with detail_col:
        selected_player = st.session_state.selected_memory_player_name
        selected_game_id = st.session_state.selected_memory_game_id
        if selected_player:
            memory = next((item for item in player_memories if item.get("player_name") == selected_player), None)
            _render_player_memory_detail(memory, lang)
        elif selected_game_id:
            game = next((item for item in games if item.get("game_id") == selected_game_id), None)
            _render_game_memory_detail(game, lang)
        else:
            st.markdown("### 查看详情" if zh else "### Details")
            st.info("从左侧选择一局或一名玩家。" if zh else "Choose a saved game or player from the left.")


def _render_memory_empty_state(lang: Language) -> None:
    zh = lang == "zh"
    st.markdown(
        f"""<div class="wl-card-soft" style="padding:34px;text-align:center;">
        <div style="font-size:2rem;margin-bottom:8px;">📚</div>
        <div style="font-size:1.12rem;font-weight:850;color:#24345f;">
        {"记忆库还是空的" if zh else "Your memory library is empty"}
        </div>
        <div style="margin-top:8px;color:#7b87a7;font-size:.88rem;line-height:1.7;">
        {"只有在你主动保存本地复盘后，这里才会出现历史对局和玩家的游戏风格 / 策略画像。"
        if zh else
        "Saved games and in-game style profiles appear here only after you explicitly save a local replay."}
        </div>
        </div>""",
        unsafe_allow_html=True,
    )


def _render_game_memory_detail(game: dict | None, lang: Language) -> None:
    zh = lang == "zh"
    if not game:
        st.info("未找到该局记录。" if zh else "Saved game not found.")
        return

    st.markdown("### 对局摘要" if zh else "### Game Summary")
    st.caption(str(game.get("created_at", "")))
    st.write(game.get("raw_text_summary") or ("暂无摘要。" if zh else "No summary saved."))
    st.caption(("对局编号：" if zh else "Game ID: ") + str(game.get("game_id", "")))

    st.markdown("#### 玩家" if zh else "#### Players")
    names = [str(player.get("player_name", "")) for player in game.get("players", []) if player.get("player_name")]
    st.write("、".join(names) if zh else ", ".join(names))

    st.markdown("#### 阶段摘要" if zh else "#### Phase Summaries")
    phases = game.get("phases", [])
    if phases:
        for phase in phases:
            phase_id = str(phase.get("phase_id") or phase.get("label") or "-")
            summary = str(phase.get("summary", "")).strip()
            st.caption(f"· {phase_id}" + (f"：{summary}" if summary else ""))
    else:
        st.caption("暂无阶段摘要。" if zh else "No phase summaries saved.")

    st.markdown("#### 证据来源" if zh else "#### Evidence Sources")
    claims = game.get("key_claims", [])
    if not claims:
        st.caption("暂无已保存的关键判断。" if zh else "No saved key claims.")
        return
    for claim in claims:
        with st.container(border=True):
            st.write(claim.get("claim", ""))
            _render_memory_evidence_ref(claim, lang)


def _render_player_memory_detail(memory: dict | None, lang: Language) -> None:
    zh = lang == "zh"
    if not memory:
        st.info("未找到该玩家画像。" if zh else "Player profile not found.")
        return

    player_name = str(memory.get("player_name", ""))
    appearances = int(memory.get("appearances", 0) or 0)
    st.markdown(f"### {player_name} 的游戏风格 / 策略画像" if zh else f"### {player_name}: In-game Style Profile")
    st.caption(
        "这是基于已记录狼人杀对局的游戏风格总结，不代表现实人格，也不用于直接判断身份。"
        if zh else
        "This summarizes observed in-game behavior from saved replays. It does not describe real-world personality or directly determine roles."
    )
    st.write(("已记录对局：" if zh else "Saved games: ") + str(appearances))

    if appearances < 3:
        st.info("样本不足，暂不形成稳定画像。" if zh else "Not enough samples to form a stable profile yet.")

    summary = str(memory.get("style_summary", "")).strip()
    st.markdown("#### 当前摘要" if zh else "#### Current Summary")
    st.write(summary or ("暂无可展示的跨局摘要。" if zh else "No cross-game summary available yet."))

    st.markdown("#### 已观察到的模式" if zh else "#### Observed Patterns")
    patterns = memory.get("observed_patterns", [])
    if not patterns:
        st.caption("暂无带证据的稳定观察。" if zh else "No evidence-backed observations yet.")
    for pattern in patterns:
        with st.container(border=True):
            st.write(pattern.get("pattern", ""))
            refs = pattern.get("evidence_refs", [])
            if refs:
                for evidence_ref in refs:
                    _render_memory_evidence_ref(evidence_ref, lang)
            else:
                _render_memory_evidence_ref(pattern, lang)

    st.markdown("#### 来源对局" if zh else "#### Source Games")
    st.caption("、".join(memory.get("game_ids", [])) if zh else ", ".join(memory.get("game_ids", [])))


def _render_memory_evidence_ref(ref: dict, lang: Language) -> None:
    zh = lang == "zh"
    evidence_ids = [str(item) for item in ref.get("evidence_ids", [])]
    scope = ref.get("visibility_scope", "visible_events")
    scope_label = (
        "仅使用当时可见信息" if scope == "visible_events" else "事后完整复盘信息"
    ) if zh else (
        "Visible information at the time" if scope == "visible_events" else "Full hindsight replay information"
    )
    phase = str(ref.get("visible_through_phase") or "-")
    game_id = str(ref.get("game_id") or "-")
    st.caption(
        f"{'来源对局' if zh else 'Game'}：{game_id} · "
        f"{'证据' if zh else 'Evidence'}：{', '.join(evidence_ids) or '-'} · "
        f"{scope_label} · {'可见至' if zh else 'Visible through'}：{phase}"
    )


# ═════════════════════════════════════════════════════════════════════════════
# Step 1: Input
# ═════════════════════════════════════════════════════════════════════════════

def _render_step_input(lang: Language) -> None:
    zh = lang == "zh"

    st.caption("先导入聊天记录，下一步会用流程图帮你检查解析是否正确。" if zh else "Import a game log first. The next step lets you verify the parsed flow visually.")

    # Main content: left (upload + text) and right (ready check)
    left, right = st.columns([2.5, 1])

    with left:
        st.markdown(
            f"""
            <div class="wl-upload-card" style="margin-bottom:10px;">
              <div style="display:flex;align-items:center;gap:24px;">
                <div style="width:128px;flex:0 0 auto;">{get_wolf_mascot_svg(118)}</div>
                <div>
                  <div style="font-size:1.38rem;font-weight:900;color:#21315f;">{"拖拽聊天记录到这里" if zh else "Drop chat logs here"}</div>
                  <div style="margin-top:8px;color:#7180a6;font-weight:650;">{"也可直接粘贴文本开始" if zh else "Or paste text directly below"}</div>
                  <div style="margin-top:10px;color:#8a96b8;font-size:.86rem;">{"支持文本、CSV、JSON、YAML" if zh else "Text, CSV, JSON, and YAML are supported"}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Action buttons row ──
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("📋 粘贴文本" if zh else "📋 Paste Text", use_container_width=True, key="btn_paste_mode"):
                pass  # just scrolls to text area
        with c2:
            st.button("☁️ 上传文件", use_container_width=True, key="btn_upload_hint")
        with c3:
            if st.button("📦 换一个输入样例" if zh else "📦 Next sample", use_container_width=True, key="btn_sample"):
                _load_next_dataset_example()
                st.rerun()

        with st.expander("上传文件（可选）", expanded=False):
            st.caption("主流程推荐直接粘贴文本；如需上传，可在这里选择 txt / csv / json / yaml 文件。")
            uploaded = st.file_uploader(
                "选择文件",
                type=["txt", "csv", "json", "yaml", "yml"],
                key="file_uploader_input",
                label_visibility="collapsed",
            )
            if uploaded is not None:
                content = StringIO(uploaded.getvalue().decode("utf-8")).read()
                st.session_state.game_text = content
                ext = Path(uploaded.name).suffix
                if ext == ".csv":
                    st.session_state.input_format = "csv"
                elif ext in (".yaml", ".yml", ".json"):
                    st.session_state.input_format = "yaml"
                else:
                    st.session_state.input_format = "text"
                st.rerun()

        # ── Text area ──
        text = st.text_area(
            "对局记录" if zh else "Game Log",
            key="game_text",
            placeholder=(
                "粘贴狼人杀对局记录...\n例如：6人局，2狼1预言家1女巫2村民。\nP1跳预言家说查验P2是好人..."
                if zh
                else "Paste Werewolf game log..."
            ),
            height=200,
            label_visibility="collapsed",
        )
        if st.session_state.get("loaded_example_label"):
            st.caption(st.session_state.loaded_example_label)

        st.markdown(f"### {'板子设置' if zh else 'Board Config'}")
        preset_labels = {
            "6": "标准版 · 6人局" if zh else "Standard · 6 players",
            "9": "标准版 · 9人局" if zh else "Standard · 9 players",
            "12": "标准版 · 12人局" if zh else "Standard · 12 players",
            "custom": "自定义" if zh else "Custom",
        }
        st.selectbox(
            "选择板子" if zh else "Choose board",
            list(preset_labels),
            format_func=lambda key: preset_labels[key],
            key="board_preset_selector",
            on_change=_sync_board_settings,
        )
        st.session_state.board_preset = st.session_state.board_preset_selector
        custom_board = st.session_state.board_preset == "custom"
        if custom_board and _is_standard_role_config_text(st.session_state.get("board_role_config", "")):
            st.session_state.board_role_config = ""
        if custom_board:
            st.number_input(
                "玩家数量" if zh else "Player count",
                min_value=1,
                max_value=30,
                step=1,
                key="board_custom_player_count",
            )
        roles_text = st.text_area(
            "自定义角色配置" if zh else "Role configuration",
            key="board_role_config",
            height=130,
            disabled=not custom_board,
            help=(
                "标准板子会自动填入角色配置。选择“自定义”后才可编辑。"
                if zh else
                "Standard presets fill role counts automatically. Choose Custom to edit."
            ),
        )
        parsed_roles = _parse_role_config(roles_text)
        role_count = sum(parsed_roles.values())
        board_count = _selected_board_player_count()
        if custom_board and not role_count:
            role_status = "角色配置待识别/未完整识别" if zh else "role config not fully recognized"
        else:
            role_status = str(role_count)
        st.caption(
            f"当前板子人数：{board_count}。角色配置合计：{role_status}。"
            if zh else
            f"Board players: {board_count}. Roles configured: {role_status}."
        )
        st.markdown(f"### {'前置规则' if zh else 'Game Rules'}")
        rule_left, rule_right = st.columns(2)
        with rule_left:
            st.radio(
                "胜利规则" if zh else "Win condition",
                ["kill_side", "kill_all"],
                format_func=lambda value: {"kill_side": "屠边", "kill_all": "屠城"}[value],
                horizontal=True,
                key="win_condition",
            )
        with rule_right:
            st.radio(
                "警长环节" if zh else "Sheriff phase",
                [True, False],
                format_func=lambda value: ("有警长" if value else "无警长") if zh else ("Sheriff" if value else "No sheriff"),
                horizontal=True,
                key="has_sheriff",
            )

        # ── Parse preview ──
        if st.session_state.game_text.strip():
            _show_parse_preview(st.session_state.game_text, lang)

    with right:
        # ── Ready check sidebar ──
        _render_ready_check(lang)

    # ── Bottom action buttons ──
    st.divider()
    bc = st.columns([1, 1, 3])
    with bc[0]:
        if st.button("开始解析", type="primary", use_container_width=True, key="btn_start_parse"):
            if not st.session_state.game_text.strip():
                st.warning("请先粘贴对局记录。" if zh else "Paste a game log first.")
                st.stop()
            st.session_state.input_format = _detect_input_format(st.session_state.game_text)
            st.session_state.step = 2
            st.rerun()
    with bc[1]:
        if st.button("下一条样例" if zh else "Next sample", use_container_width=True, key="btn_use_sample"):
            _load_next_dataset_example()
            st.rerun()


def _show_parse_preview(text: str, lang: Language) -> None:
    """Show a quick preview of parsed speech snippets."""
    zh = lang == "zh"
    st.markdown(f"### {'解析预览' if zh else 'Parse Preview'}")

    # Quick regex to find player speech patterns
    lines = text.strip().split("\n")[:8]
    preview_items = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Try to find P# patterns
        match = re.search(r'(P\d+).*?[:：](.+)', line)
        if match:
            preview_items.append(f"{match.group(1)}: {match.group(2)[:50]}")
        elif len(line) > 10:
            preview_items.append(line[:60] + ("..." if len(line) > 60 else ""))

    if preview_items:
        with st.container(border=True):
            for item in preview_items[:4]:
                st.caption(f"· {item}")
    else:
        st.caption("请输入对局记录以预览解析结果。" if zh else "Enter a game log to preview parse results.")


def _render_ready_check(lang: Language) -> None:
    """Render the ready check sidebar card."""
    zh = lang == "zh"
    has_text = bool(st.session_state.game_text.strip())
    players = _parse_players_from_text(st.session_state.game_text) if has_text else []
    has_players = len(players) >= 4
    is_ready = has_text and has_players

    checks = [
        ("记录已加载" if zh else "Record loaded", has_text),
        ("玩家已识别" if zh else "Players identified", has_players),
        ("准备解析" if zh else "Ready to parse", is_ready),
    ]

    rows = "".join(
        f"""<div style="display:flex;align-items:center;gap:10px;padding:10px 12px;margin:8px 0;border-radius:16px;background:#fbfdff;border:1px solid #e7eeff;">
        <span style="width:28px;height:28px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;background:{'#51cc83' if ok else '#edf2ff'};color:{'white' if ok else '#8aa0d6'};font-weight:900;">{'✓' if ok else '○'}</span>
        <span style="font-weight:800;color:#324067;">{label}</span>
        </div>"""
        for label, ok in checks
    )
    player_line = ""
    if has_players:
        player_line = f"""<div style="margin-top:10px;color:#7b87a7;font-size:.8rem;">{" · ".join(players[:12])}{f" +{len(players) - 12}" if len(players) > 12 else ""}</div>"""
    st.markdown(
        f"""<div class="wl-card-soft">
        <div style="font-size:1.06rem;font-weight:900;color:#24345f;margin-bottom:8px;">{"就绪检查" if zh else "Ready Check"}</div>
        {rows}
        {player_line}
        </div>""",
        unsafe_allow_html=True,
    )


def _current_arrow_toggles(key_prefix: str = "corr_main") -> dict[str, bool]:
    return {
        "vote": st.session_state.get(f"{key_prefix}_tog_vote", True),
        "protect": st.session_state.get(f"{key_prefix}_tog_protect", True),
        "check": st.session_state.get(f"{key_prefix}_tog_check", True),
        "death": st.session_state.get(f"{key_prefix}_tog_death", True),
    }


# ═════════════════════════════════════════════════════════════════════════════
# Step 2: Correction (visualize + correct)
# ═════════════════════════════════════════════════════════════════════════════

def _render_step_correction(lang: Language) -> None:
    zh = lang == "zh"

    # Run parse if not cached
    if st.session_state.parse_data is None:
        pipeline = WolfLensPipeline()
        with st.spinner("解析中..." if zh else "Parsing..."):
            try:
                parse_data = pipeline.parse_only(
                    st.session_state.game_text,
                    input_format=st.session_state.input_format,
                    language=lang,
                )
                configured_roles = _selected_board_roles() or parse_data["config"].roles
                configured_count = _selected_board_player_count()
                configured_players, _ = build_board_players(
                    parse_data["events"],
                    st.session_state.get("board_preset", "6"),
                    configured_players=parse_data["config"].players,
                    player_count=configured_count,
                )
                configured_config = parse_data["config"].model_copy(
                    update={
                        "players": configured_players,
                        "roles": configured_roles,
                        "win_condition": st.session_state.win_condition,
                        "has_sheriff": st.session_state.has_sheriff,
                    },
                )
                parse_data["config"] = configured_config
                st.session_state.authoritative_players = configured_players
                st.session_state.authoritative_player_count = configured_count
                parse_data["full_timeline_phases"] = build_full_timeline_phases(
                    st.session_state.game_text,
                    parse_data["events"],
                )
                st.session_state.parse_data = parse_data
                st.session_state.corrected_events = [
                    ev.model_copy() for ev in parse_data["events"]
                ]
                st.session_state.corrected_config = configured_config
            except Exception as exc:
                st.error(f"解析失败: {exc}")
                st.stop()

    parse_data = st.session_state.parse_data
    if not parse_data["events"]:
        st.info("未能解析到事件。" if zh else "No events parsed.")
        if st.button("← 返回输入"):
            reset_to_step(1)
            st.rerun()
        return

    board_preset = st.session_state.get("board_preset", "6")
    corrected_config = st.session_state.corrected_config or parse_data["config"]
    if st.session_state.get("authoritative_players"):
        display_players = list(st.session_state.authoritative_players)
    else:
        display_players, _ = build_board_players(
            st.session_state.corrected_events,
            board_preset,
            configured_players=corrected_config.players,
            player_count=_selected_board_player_count(),
        )
    phases = get_full_timeline_phases(parse_data, st.session_state.game_text, st.session_state.corrected_events)
    for ph in phases:
        ph["event_count"] = len(get_correction_phase_events(ph, st.session_state.corrected_events))

    total_phases = len(phases)
    phase_idx = max(0, min(st.session_state.current_phase_idx, total_phases - 1))
    current_phase = phases[phase_idx]
    dead_set = _compute_alive_dead_for_phase(phase_idx, phases, st.session_state.corrected_events, display_players)
    phase_alive = [p for p in display_players if p not in dead_set]
    phase_dead = [p for p in display_players if p in dead_set]
    phase_events = get_correction_phase_events(current_phase, st.session_state.corrected_events)
    speeches, votes, relations = split_phase_events(phase_events)

    st.caption(
        "按阶段检查解析结果。圆环只显示当前阶段公开可见信息，点击玩家、发言、票卡或关系记录即可修改。"
        if zh else
        "Review parsed events by phase. The ring only shows public events in the selected phase. Click a player or event to edit."
    )
    new_pi = render_phase_tabs(phases, phase_idx, lang, key_prefix="corr_phase")
    if new_pi is not None:
        st.session_state.current_phase_idx = new_pi
        st.session_state.editing_event_id = None
        st.session_state.editing_player_name = None
        st.rerun()

    left, center, right = st.columns([1.05, 2.8, 1.05])
    with left:
        render_left_info_panel_phase(
            phases, phase_idx, current_phase, display_players,
            st.session_state.corrected_events, lang,
        )

    with center:
        toggles = _current_arrow_toggles("corr_main")
        svg = generate_werewolf_circle_svg(
            players=display_players,
            alive=phase_alive,
            dead=phase_dead,
            frame_events=phase_events,
            phase=current_phase["phase"],
            toggles=toggles,
        )
        if svg:
            components.html(
                f"""<div style="width:100%;height:760px;display:flex;justify-content:center;overflow:hidden;">{svg}</div>""",
                height=790,
                scrolling=False,
            )
        render_public_phase_summary(current_phase, phase_events, lang)

        st.markdown(f"### {'玩家改名入口' if zh else 'Rename players'}")
        st.caption("头像、名字和状态都显示在圆环节点内。这里提供稳定的改名入口。" if zh else "Avatars, names, and status are rendered inside the ring. Use these stable rename shortcuts.")
        chip_cols = st.columns(min(len(display_players), 6))
        for i, p in enumerate(display_players):
            with chip_cols[i % len(chip_cols)]:
                if st.button(
                    f"改名 · {p}" if zh else f"Rename · {p}", key=f"corr_chip_{i}_{p}",
                    help=f"修改 {p} 名字" if zh else f"Rename {p}",
                    use_container_width=True,
                ):
                    st.session_state.selected_player = p
                    st.session_state.editing_player_name = p
                    st.session_state.editing_event_id = None
                    st.session_state.selected_element = f"player:{p}"

        if current_phase["phase"] == "day":
            selected_event_id = render_speech_stream(speeches, current_phase, lang, key_prefix="corr_speech")
            selected_event_id = render_vote_cards(votes, current_phase, lang, key_prefix="corr_vote") or selected_event_id
            selected_event_id = render_relation_cards(relations, current_phase, lang, key_prefix="corr_relation") or selected_event_id
        else:
            st.info("夜晚画布只展示公开死亡、出局和公开结果，不展示未公开夜间行动。" if zh else "Night canvas shows public results only.")
            selected_event_id = render_relation_cards(relations, current_phase, lang, key_prefix="corr_night_relation")
        if selected_event_id:
            st.session_state.editing_event_id = selected_event_id
            st.session_state.editing_player_name = None
            st.session_state.selected_element = f"event:{selected_event_id}"

    with right:
        try:
            right_panel = st.container(border=True)
        except TypeError:
            right_panel = st.container()
        editing_id = st.session_state.get("editing_event_id")
        editing_player = st.session_state.get("editing_player_name")
        selected_ev = None
        if editing_id:
            for ev in st.session_state.corrected_events:
                if ev.event_id == editing_id:
                    selected_ev = ev
                    break

        with right_panel:
            if editing_player:
                player_status = "存活" if editing_player in phase_alive else "出局"
                player_result = render_player_edit_form(editing_player, player_status, lang, key_prefix="corr_player")
                if player_result:
                    if player_result.get("__cancel__"):
                        st.session_state.editing_player_name = None
                        st.session_state.selected_element = None
                    else:
                        try:
                            renamed_config, renamed_events = rename_player_references(
                                st.session_state.corrected_config,
                                st.session_state.corrected_events,
                                editing_player,
                                player_result["new_name"],
                            )
                        except ValueError as exc:
                            st.error(str(exc))
                        else:
                            st.session_state.corrected_config = renamed_config
                            st.session_state.corrected_events = renamed_events
                            st.session_state.parse_data["config"] = renamed_config
                            renamed_player = player_result["new_name"].strip()
                            _apply_player_status_correction(
                                renamed_player,
                                player_result["alive_status"],
                                current_phase,
                            )
                            st.session_state.selected_player = renamed_player
                            st.session_state.editing_player_name = None
                            st.session_state.selected_element = f"player:{renamed_player}"
                            _rebuild_frames()
                            st.success("玩家名字已同步更新。" if zh else "Player name updated.")
                            st.rerun()
            elif selected_ev:
                edit_result = render_right_correction_panel(
                    current_phase, selected_ev, lang, key_prefix="corr_right",
                )

                if edit_result:
                    if edit_result.get("__cancel__"):
                        st.session_state.editing_event_id = None
                        st.session_state.selected_element = None
                        st.rerun()
                    else:
                        selected_ev.round_id = edit_result["round_id"]
                        selected_ev.phase = edit_result["phase"]
                        selected_ev.actor = edit_result["actor"]
                        selected_ev.target = edit_result["target"]
                        selected_ev.content = edit_result["content"]
                        selected_ev.public = edit_result["public"]
                        selected_ev.metadata = edit_result["metadata"]
                        for i, ce in enumerate(st.session_state.corrected_events):
                            if ce.event_id == editing_id:
                                st.session_state.corrected_events[i] = selected_ev
                                break
                        _rebuild_frames()
                        st.session_state.editing_event_id = None
                        st.success("已保存" if zh else "Saved")
                        st.rerun()
            else:
                render_right_correction_panel(current_phase, None, lang, key_prefix="corr_right")

            st.divider()
            quick_action = render_quick_fix_buttons(lang, key_prefix="corr_right")
            if quick_action == "add":
                st.session_state.show_add_form = True
                st.rerun()
            elif quick_action == "delete" and editing_id:
                st.session_state.corrected_events = [
                    ev for ev in st.session_state.corrected_events if ev.event_id != editing_id
                ]
                _rebuild_frames()
                st.session_state.editing_event_id = None
                st.success("已删除" if zh else "Deleted")
                st.rerun()
            elif quick_action == "reconnect":
                st.info("点击两个玩家来重新连接箭头。先点击来源，再点击目标。" if zh else "Click source then target player to reconnect.")
            elif quick_action == "clear":
                st.session_state.editing_event_id = None
                st.session_state.editing_player_name = None
                st.session_state.selected_player = None
                st.session_state.selected_element = None
                st.rerun()

            render_arrow_toggles(lang, key_prefix="corr_main")

        # Add event form
        if st.session_state.get("show_add_form"):
            with st.expander("+ 添加事件" if zh else "+ Add event", expanded=True):
                add_result = render_add_event_form(current_phase, lang, key_prefix="corr_add")
                if add_result:
                    new_id = _next_event_id(st.session_state.corrected_events)
                    new_ev = GameEvent(
                        event_id=new_id,
                        round_id=add_result["round_id"],
                        phase=add_result["phase"],
                        actor=add_result["actor"],
                        target=add_result["target"],
                        content=add_result["content"],
                        public=add_result["public"],
                        metadata=add_result["metadata"],
                    )
                    st.session_state.corrected_events.append(new_ev)
                    _rebuild_frames()
                    st.session_state.show_add_form = False
                    st.rerun()

        # Deselect button
        if editing_id or editing_player:
            if st.button("✕ 取消选中", key="corr_deselect", use_container_width=True):
                st.session_state.editing_event_id = None
                st.session_state.editing_player_name = None
                st.session_state.selected_player = None
                st.session_state.selected_element = None
                st.rerun()

    # ── Advanced table editor (collapsed) ──
    with st.expander("高级表格编辑" if zh else "Advanced table editor", expanded=False):
        edited_rows = render_event_table_editor(st.session_state.corrected_events, lang)
        if st.button("从表格保存", key="save_table_main", use_container_width=True):
            new_events = []
            for i, row in enumerate(edited_rows):
                new_events.append(GameEvent(
                    event_id=row.get("event_id", f"E{i + 1}"),
                    round_id=row.get("round_id", 0),
                    phase=row.get("phase", "system"),
                    actor=row.get("actor") or None,
                    target=row.get("target") or None,
                    content=row.get("content", ""),
                    public=bool(row.get("public", True)),
                    metadata={"source_text": row.get("source_text", row.get("content", ""))},
                ))
            st.session_state.corrected_events = new_events
            _rebuild_frames()
            st.rerun()

    # ── Bottom navigation ──
    st.divider()
    nc = st.columns([0.8, 1.25, 1.35])
    with nc[0]:
        if st.button("← 返回输入", key="corr_back", use_container_width=True):
            st.session_state.editing_event_id = None
            st.session_state.editing_player_name = None
            st.session_state.selected_player = None
            st.session_state.show_add_form = False
            reset_to_step(1)
            st.rerun()
    with nc[1]:
        if st.button("编辑流程 / 调整并修正", key="corr_edit_hint", use_container_width=True):
            st.session_state.show_add_form = True
            st.info("可以点击事件卡片编辑，或在右侧新增事件。" if zh else "Click an event card to edit, or add one on the right.")
    with nc[2]:
        if st.button("看起来没问题 / 确认流程", type="primary", key="corr_confirm", use_container_width=True):
            st.session_state.editing_event_id = None
            st.session_state.editing_player_name = None
            st.session_state.selected_player = None
            st.session_state.show_add_form = False
            authoritative = get_authoritative_players(
                st.session_state.corrected_config,
                st.session_state.corrected_events,
                player_count=_selected_board_player_count(),
            )
            st.session_state.authoritative_players = authoritative["players"]
            st.session_state.authoritative_player_count = authoritative["player_count"]
            st.session_state.corrected_config = st.session_state.corrected_config.model_copy(
                update={"players": authoritative["players"]},
            )
            st.session_state.step = 3
            st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
# Step 3: Output
# ═════════════════════════════════════════════════════════════════════════════

def _render_step_output(lang: Language) -> None:
    zh = lang == "zh"

    # Run analysis if not cached
    if st.session_state.analysis_result is None:
        corrected_events = st.session_state.corrected_events
        corrected_config = st.session_state.corrected_config

        if corrected_config is None or not corrected_events:
            st.error("没有可分析的数据。" if zh else "No data to analyze.")
            if st.button("← 返回输入"):
                reset_to_step(1)
                st.rerun()
            return

        pipeline = WolfLensPipeline()
        with st.spinner("分析中..." if zh else "Analyzing..."):
            try:
                result = pipeline.run_from_events(
                    config=corrected_config,
                    events=corrected_events,
                    language=lang,
                    focus_player=st.session_state.get("focus_player"),
                    tom_level_overrides=st.session_state.get("tom_overrides"),
                    user_perspective=st.session_state.get("user_perspective"),
                )
                st.session_state.analysis_result = result
            except Exception as exc:
                st.error(f"分析失败: {exc}")
                st.stop()

    result = st.session_state.analysis_result
    if not result or not result.compact_report:
        st.error("报告生成失败。" if zh else "Report generation failed.")
        st.stop()

    players = result.config.players
    view_persp = st.session_state.get("view_perspective", "player")

    # ── Page subtitle + perspective switch ──
    top_left, top_right = st.columns([2, 1])
    with top_left:
        st.markdown(
            f'<p style="color:#888;font-size:0.82rem;margin-bottom:12px;">'
            f'{"基于当前对局数据的复盘分析。" if zh else "Review analysis based on current game data."}'
            f'</p>',
            unsafe_allow_html=True,
        )
    with top_right:
        if view_persp == "player":
            if st.button("切换为复盘视角" if zh else "Switch to Reviewer View", key="switch_to_reviewer", use_container_width=True):
                st.session_state.view_perspective = "reviewer"
                st.rerun()
        else:
            if st.button("切换为玩家视角" if zh else "Switch to Player View", key="switch_to_player", use_container_width=True):
                st.session_state.view_perspective = "player"
                st.rerun()

    st.divider()

    # ── Three output modules + right detail panel ──
    if view_persp == "player":
        # Player selector
        selected = st.selectbox(
            "选择玩家" if zh else "Select player",
            players,
            key="output_player_selector",
        )
        st.session_state.selected_player = selected
        main_col, detail_col = st.columns([2.15, 1])
        with main_col:
            _render_module_personal(result, selected, lang)
            _render_module_faction(result, lang)
            _render_module_review(result, lang)
        with detail_col:
            _render_output_detail_panel(result, selected, lang, view_persp)
    else:
        # Reviewer view: full faction + review, no player selector
        st.markdown(
            f'<div style="color:#6b4dbf;font-weight:700;font-size:0.85rem;margin-bottom:12px;">'
            f'{"复盘视角 · 整体分析" if zh else "Reviewer View · Full Analysis"}'
            f'</div>',
            unsafe_allow_html=True,
        )
        main_col, detail_col = st.columns([2.15, 1])
        with main_col:
            _render_module_faction(result, lang)
            _render_module_review(result, lang)
        with detail_col:
            _render_output_detail_panel(result, players[0] if players else "P1", lang, view_persp)

    # ── Export / Share placeholders ──
    st.divider()
    ec = st.columns([1, 1, 3])
    with ec[0]:
        if st.button("导出报告", use_container_width=True, key="btn_export"):
            st.info("导出功能即将上线。目前可以截图保存。" if zh else "Export coming soon. Screenshot for now.")
    with ec[1]:
        if st.button("分享", use_container_width=True, key="btn_share"):
            st.info("分享功能即将上线。可以复制链接发送给队友。" if zh else "Share coming soon.")

    # ── Diagnostics (collapsed inside component; keep top-level to avoid nested expanders) ──
    structured = {
        "config": result.config.model_dump(),
        "events": [ev.model_dump() for ev in result.events],
        "evidence_store": {k: v.model_dump() for k, v in result.evidence_store.items()},
        "missing_info": result.missing_info.model_dump() if result.missing_info else {},
        "llm_agent_usage": result.llm_agent_usage,
    }
    _render_flat_diagnostics(result, structured, lang, llm_status=LLMClient().status())

    # ── Navigation ──
    st.divider()
    nc = st.columns([1, 1, 3])
    with nc[0]:
        if st.button("← 返回修正", key="out_back", use_container_width=True):
            reset_to_step(2)
            st.rerun()
    with nc[1]:
        if st.button("↺ 重新开始", key="out_restart", use_container_width=True):
            reset_to_step(1)
            st.session_state.game_text = ""
            st.rerun()


def _render_output_detail_panel(result, player: str, lang: Language, mode: str) -> None:
    zh = lang == "zh"
    styled = _styled_player(result, player)
    if mode == "reviewer":
        styled = result.styled_outputs.get("factions", {}).get("reviewer", styled)
    steps = styled.get("detail_steps", [])
    fallback = [
        {"label": "现象", "text": "场上信息还没收束。"},
        {"label": "分析", "text": "白天票型、身份声明和刀口需要分开看。"},
        {"label": "建议", "text": "先问第一理由，别急着把话说死。"},
    ]
    steps = (steps or fallback)[:3]

    title = "详细展开" if zh else "Details"
    tip = "少一点噪音，判断会更稳。" if zh else "Less noise makes the read steadier."
    detail_html = "".join(
        f"""<div class="wl-detail-step"><div class="wl-detail-step-num">{idx}</div>
        <div><b>{step.get("label", "")}</b><br><span style="color:#59647e;">{step.get("text", "")}</span></div></div>"""
        for idx, step in enumerate(steps, start=1)
    )

    st.markdown(
        f"""<div class="wl-card-soft" style="position:sticky;top:14px;">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
          <div style="font-size:1.08rem;font-weight:850;color:#44358a;">📖 {title}</div>
          <div style="font-size:1.25rem;color:#9a8cf0;">×</div>
        </div>
        <div style="height:1px;background:#e6e9ff;margin:8px 0 12px;"></div>
        {detail_html}
        <div style="margin-top:16px;background:#fff7e6;border:1px solid #f2dfaa;border-radius:18px;padding:12px 14px;display:flex;gap:10px;align-items:center;">
          {get_wolf_mascot_svg(52)}
          <div><b>{"小提示" if zh else "Tip"}</b><br><span style="color:#7d6b43;">{tip}</span></div>
        </div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.text_area(
        "可直接复制的话术" if zh else "Copyable script",
        value=styled.get("copyable_script", ""),
        height=112,
        key=f"copy-script-{mode}-{player}",
    )


def _render_flat_diagnostics(result, structured: dict, lang: Language, llm_status: dict | None = None) -> None:
    zh = lang == "zh"
    with st.expander("开发者诊断 / 高级结构化数据" if zh else "Developer diagnostics / raw data", expanded=False):
        st.markdown("**Agent 状态**" if zh else "**Agent status**")
        if llm_status:
            st.write(f"LLM：{'启用' if llm_status.get('available') else '未配置，使用本地 fallback'}")
            st.write(f"Model：{llm_status.get('model') or '-'}")
            st.write(f"Mode：{llm_status.get('model_mode') or 'base'}")
            if llm_status.get("model_mode") == "agent_v1":
                agent_mode = llm_status.get("agent_mode") or "local_profile"
                st.info(f"Agent v1 实验模式。当前使用：{agent_mode}，本地结构化复盘，不依赖 LoRA。默认稳定报告仍保留 profile_rule_v1。")
                if agent_mode != "local_profile":
                    st.warning("当前非 local_profile 模式会优先回退本地结构化复盘；agent_v1_sft 尚未训练成功，不会接管主推理。")
            if llm_status.get("fallback_reason"):
                st.caption(f"Fallback：{llm_status['fallback_reason']}")
            if llm_status.get("model_mode") in {"sft_verified30", "bootstrap_v1_sft"}:
                st.caption("SFT adapter 仅用于整份复盘预览；主报告仍走现有 pipeline，schema 不合格时不会覆盖稳定输出。")
                if st.button("运行微调 adapter 预览", key="btn_sft_adapter_preview"):
                    selected = st.session_state.get("selected_player") or result.config.players[0]
                    st.session_state.sft_review_preview = generate_review_preview(result.config, result.events, selected)
                preview = st.session_state.get("sft_review_preview")
                if preview:
                    if preview.get("status") == "completed":
                        st.success("adapter 预览通过 schema 检查。")
                    else:
                        st.warning(f"adapter 预览未覆盖主报告：{preview.get('status')}")
                    if preview.get("issues"):
                        st.write({"issues": preview["issues"]})
                    if preview.get("output"):
                        st.json(preview["output"], expanded=False)
        st.json(result.llm_agent_usage, expanded=False)

        st.markdown("**分析路径说明**" if zh else "**Analysis route**")
        route = result.routing_decision
        if route:
            st.write(
                {
                    "situation_type": route.situation_type,
                    "confidence": round(route.confidence, 2),
                    "selected_analyzers": route.selected_analyzers,
                    "missing_info_flags": route.missing_info_flags,
                    "requires_tom": route.requires_tom,
                    "requires_counterfactual": route.requires_counterfactual,
                }
            )

        st.markdown("**缺失信息 / 反事实 / 原始结构**" if zh else "**Missing info / counterfactuals / raw data**")
        if result.detailed_report:
            st.caption("缺失信息" if zh else "Missing information")
            for item in result.detailed_report.missing_info[:8]:
                st.caption(f"· {item}")
            st.caption("反事实推演" if zh else "Counterfactuals")
            for item in result.detailed_report.counterfactuals[:5]:
                st.caption(f"· {item}")
        st.json(structured, expanded=False)


def _render_module_personal(result, player: str, lang: Language) -> None:
    """Personal advice module."""
    zh = lang == "zh"
    advice = result.player_advices.get(player) or result.player_advices.get(player.upper())
    styled = _styled_player(result, player)
    chain = styled.get("short_chain", ["信息还没收束", "白天逻辑和刀口混在一起", "先盯 1-2 个关键位"])
    avatar = svg_to_data_img(get_avatar_by_player(player, 112), size=112, alt=player)
    st.markdown(
        _logic_chain_card_html(
            "个人建议" if zh else "Personal Advice",
            avatar,
            [("现象" if zh else "Now", chain[0]), ("分析" if zh else "Analysis", chain[1]), ("建议" if zh else "Suggest", chain[2])],
            "#8f6bff",
            "#f4f0ff",
            "点击逻辑链查看详细依据" if zh else "Click the chain to view details",
        ),
        unsafe_allow_html=True,
    )
    with st.expander("点击逻辑链查看详细依据" if zh else "Click to view details", expanded=False):
        st.write(styled.get("natural_text", ""))
        st.code(styled.get("copyable_script", ""), language=None)
        if advice:
            st.markdown(f"**最不该说的话**：{advice.avoid_sentence}")
            for idx, strategy in enumerate(advice.strategies[:3], start=1):
                st.caption(f"{idx}. {strategy.action}｜收益：{strategy.benefit}｜风险：{strategy.risk}")
        else:
            st.caption("暂无更细建议。")


def _render_module_faction(result, lang: Language) -> None:
    """Faction advice module."""
    zh = lang == "zh"
    choice = st.radio(
        "阵营建议" if zh else "Faction advice",
        ["good", "wolf"],
        format_func=lambda value: {"good": "好人阵营", "wolf": "狼人阵营"}[value] if zh else {"good": "Good side", "wolf": "Wolf side"}[value],
        horizontal=True,
        key="faction_advice_choice",
    )
    styled = _faction_card_payload(result, choice)
    if not styled:
        st.info("暂无该阵营建议" if zh else "No advice for this faction yet.")
        return
    fallback = {
        "good": ["场上存在公开分歧", "好人需要先拆发言和票型", "先追问焦点位的第一理由"],
        "wolf": ["场上存在公开分歧", "狼人可以利用错位但要避免动作过齐", "顺着公开信息拆散票型"],
    }[choice]
    chain = styled.get("short_chain", fallback)
    title = "好人阵营建议" if choice == "good" and zh else (
        "狼人阵营建议" if zh else ("Good Faction Advice" if choice == "good" else "Werewolf Faction Advice")
    )
    st.markdown(
        _logic_chain_card_html(
            title,
            get_chibi_for_faction(),
            [("现象" if zh else "Now", chain[0]), ("分析" if zh else "Analysis", chain[1]), ("建议" if zh else "Suggest", chain[2])],
            "#44bd75",
            "#eefcf3",
            "点击逻辑链查看详细依据" if zh else "Click the chain to view details",
        ),
        unsafe_allow_html=True,
    )
    with st.expander("点击逻辑链查看详细依据" if zh else "Click to view details", expanded=False):
        st.write(styled.get("natural_text", ""))
        st.code(styled.get("copyable_script", ""), language=None)
        if choice == "wolf" and result.wolf_analysis:
            st.markdown("**狼人阵营可利用的局势**" if zh else "**Situations the wolf side can exploit**")
            for item in result.wolf_analysis.wolf_strategy_options[:3]:
                st.caption("· " + (item.get("action", str(item)) if isinstance(item, dict) else str(item)))
        elif choice == "good" and result.good_advice:
            st.markdown("**好人阵营下一步**" if zh else "**Good-side next steps**")
            for item in result.good_advice.information_gain_actions[:3]:
                st.caption("· " + (item.get("action", str(item)) if isinstance(item, dict) else str(item)))


def _render_module_review(result, lang: Language) -> None:
    """Review summary module."""
    zh = lang == "zh"
    compact = result.compact_report
    styled = result.styled_outputs.get("recap", {})
    chain = styled.get("short_chain", ["主线还没收束", "过程和结果混在一起", "先盘票型，再看刀口"])
    st.markdown(
        _logic_chain_card_html(
            "复盘总结" if zh else "Review Summary",
            get_wolf_mascot_svg(110),
            [("现象" if zh else "Now", chain[0]), ("分析" if zh else "Analysis", chain[1]), ("建议" if zh else "Next", chain[2])],
            "#4a82ff",
            "#f2f7ff",
            "点击逻辑链查看详细依据" if zh else "Click the chain to view details",
        ),
        unsafe_allow_html=True,
    )
    with st.expander("点击逻辑链查看详细依据" if zh else "Click to view details", expanded=False):
        st.write(styled.get("natural_text", ""))
        st.code(styled.get("copyable_script", ""), language=None)
        if compact and compact.top_evidence:
            for item in compact.top_evidence[:3]:
                st.caption(f"· {item.get('证据') or item.get('Evidence') or ''} — {item.get('影响') or item.get('Impact') or ''}")


def get_chibi_for_faction() -> str:
    return svg_to_data_img(get_avatar_by_player("P5", 110), size=110, alt="faction")


def _styled_player(result, player: str) -> dict:
    players = result.styled_outputs.get("players", {}) if result.styled_outputs else {}
    return players.get(player) or players.get(player.upper()) or players.get("我自己") or {}


def _faction_card_payload(result, faction: str) -> dict:
    factions = result.styled_outputs.get("factions", {}) if result.styled_outputs else {}
    return factions.get(faction) or {}


def _logic_chain_card_html(title: str, avatar_html: str, nodes: list[tuple[str, str]], accent: str, bg: str, detail_label: str) -> str:
    def esc(value: str) -> str:
        return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    node_html = []
    for idx, (label, body) in enumerate(nodes):
        node_html.append(
            f"""<div style="flex:1;background:#fff;border:1px solid {accent}44;border-radius:20px;padding:14px 16px;min-height:86px;">
            <div style="font-weight:850;color:{accent};font-size:.92rem;margin-bottom:6px;">{esc(label)}：</div>
            <div style="color:#263351;font-size:.92rem;line-height:1.45;">{esc(str(body)[:86])}</div>
            </div>"""
        )
        if idx < len(nodes) - 1:
            node_html.append(f'<div style="font-size:2rem;color:{accent};font-weight:900;padding:18px 4px 0;">→</div>')

    return f"""<div class="wl-output-card" style="background:{bg};">
    <div style="display:flex;gap:18px;align-items:center;">
      <div style="width:118px;flex:0 0 118px;display:flex;align-items:center;justify-content:center;">{avatar_html}</div>
      <div style="flex:1;">
        <div style="font-size:1.15rem;font-weight:900;color:#24345f;margin-bottom:14px;">{esc(title)}</div>
        <div style="display:flex;align-items:stretch;gap:10px;">{''.join(node_html)}</div>
        <div style="margin-top:12px;color:{accent};font-weight:800;font-size:.86rem;">☝ {esc(detail_label)}</div>
      </div>
    </div>
    </div>"""


if __name__ == "__main__":
    main()
