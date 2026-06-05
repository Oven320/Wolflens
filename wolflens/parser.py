from __future__ import annotations

import json
import re
from typing import Any

import yaml

import csv
import io

from .llm_client import LLMClient
from .phase_normalizer import (
    PhaseCursor,
    canonical_phase_id,
    detect_canonical_phases,
    normalize_line_phase,
)
from .player_registry import is_valid_player_label
from .schema import GameConfig, GameEvent, ParseResult, TimelineFrame


class GameParser:
    """Parse YAML/JSON-like input or lightweight text logs into structured game data."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()

    def parse_yaml(self, text: str) -> tuple[GameConfig, list[GameEvent]]:
        raw = yaml.safe_load(text) or {}
        config_raw: dict[str, Any] = raw.get("config", raw.get("game", {}))
        if "players" not in config_raw and "players" in raw:
            config_raw = {
                "players": raw.get("players", []),
                "roles": raw.get("roles", {}),
                "mode": raw.get("mode", "player_view"),
                "hidden_roles": raw.get("hidden_roles", {}),
                "ruleset": raw.get("ruleset", "werewolf-lite"),
                "win_condition": raw.get("win_condition", "kill_side"),
                "has_sheriff": raw.get("has_sheriff", False),
            }
        config = GameConfig(**config_raw)
        events = [self._event_from_mapping(item, idx) for idx, item in enumerate(raw.get("events", []), start=1)]
        return config, events

    def parse_text(self, text: str) -> tuple[GameConfig, list[GameEvent]]:
        parsed = self.parse_text_result(text)
        return parsed.config, parsed.events

    def parse_text_result(self, text: str) -> ParseResult:
        llm_result = self._try_llm_parse(text)
        if llm_result:
            return llm_result
        players: list[str] = []
        roles: dict[str, int] = {}
        events: list[GameEvent] = []
        phase_cursor = PhaseCursor()

        normalized_text = self._sentence_split_text(text)
        for line in [item.strip() for item in normalized_text.splitlines() if item.strip()]:
            lower = line.lower()
            if lower.startswith("players:"):
                players = [p.strip() for p in line.split(":", 1)[1].replace("，", ",").split(",") if p.strip()]
                continue
            if lower.startswith("roles:"):
                roles = self._parse_roles(line.split(":", 1)[1])
                continue
            phase_cursor = normalize_line_phase(line, phase_cursor)
            current_round = phase_cursor.round_id
            phase = phase_cursor.phase

            parsed = self._parse_event_line(line, len(events) + 1, current_round, phase)
            if parsed:
                self._tag_event_phase(parsed, phase)
                events.append(parsed)
            extra_death = self._parse_embedded_death(line, len(events) + 1, current_round)
            if extra_death and (not parsed or parsed.phase != "death"):
                self._tag_event_phase(extra_death, phase)
                events.append(extra_death)

        if not roles:
            roles = self._infer_roles(text)
        if not players:
            players = self._infer_players(text, events, roles)
        events = self._postprocess_rounds(events)
        if not players:
            players = sorted({p for ev in events for p in (ev.actor, ev.target) if p})
        confidence = self._estimate_parse_confidence(players, roles, events)
        uncertain = []
        if not events:
            uncertain.append("events")
        if not players:
            uncertain.append("players")
        if not roles:
            uncertain.append("roles")
        return ParseResult(
            config=GameConfig(
                players=players,
                roles=roles,
                win_condition=self._infer_win_condition(text),
                has_sheriff=self._infer_has_sheriff(text),
            ),
            events=events,
            parse_confidence=confidence,
            parser_used="rule_fallback",
            uncertain_fields=uncertain,
        )

    def _parse_chinese_round(self, line: str) -> tuple[int, str] | None:
        mapping = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "首": 1}
        match = re.search(r"第?([一二三四五首])(?:轮|天|晚)", line)
        if not match:
            return None
        round_id = mapping.get(match.group(1), 0)
        phase = "night" if "晚" in line or "夜" in line else "day"
        return round_id, phase

    def parse_result(self, text: str, input_format: str = "yaml") -> ParseResult:
        if input_format == "text":
            return self.parse_text_result(text)
        if input_format == "csv":
            return self.parse_csv(text)
        config, events = self.parse_yaml(text)
        return ParseResult(config=config, events=events, parse_confidence=0.9, parser_used="yaml", uncertain_fields=[])

    def parse_csv(self, text: str) -> ParseResult:
        """Parse CSV formatted game log into structured game data.

        Expected columns: round, phase, actor, action, target, content
        """
        reader = csv.DictReader(io.StringIO(text))
        events: list[GameEvent] = []
        players: set[str] = set()
        event_idx = 0

        for row in reader:
            round_id = int(row.get("round", 0))
            phase = row.get("phase", "system").strip().lower()
            actor = row.get("actor", "").strip() or None
            action = row.get("action", "").strip().lower()
            target = row.get("target", "").strip() or None
            content = row.get("content", "").strip()

            action_phase_map = {
                "speech": "speech",
                "vote": "vote",
                "death": "death",
                "kill": "death",
                "claim": "speech",
                "reveal": "speech",
            }
            event_phase = action_phase_map.get(action, phase)
            if event_phase == "system" and action:
                event_phase = action

            event_idx += 1
            events.append(GameEvent(
                event_id=f"E{event_idx}",
                round_id=round_id,
                phase=event_phase,
                actor=actor,
                target=target,
                content=content,
                public=True,
                metadata={"csv_action": action} if action else {},
            ))

            if actor and actor.lower() not in {"system", "wolf", "wolves", "werewolf", "moderator", "gm", "host"}:
                players.add(actor)
            if target and target.lower() not in {"system", "wolf", "wolves", "werewolf", "moderator", "gm", "host"}:
                players.add(target)

        if not players:
            players = {f"P{i}" for i in range(1, 7)}

        sorted_players = sorted(players, key=lambda p: int(p[1:]) if p.startswith("P") and p[1:].isdigit() else 0)
        roles = self._infer_roles_from_events(events, len(sorted_players))

        return ParseResult(
            config=GameConfig(players=sorted_players, roles=roles),
            events=events,
            parse_confidence=0.85,
            parser_used="csv",
            uncertain_fields=[],
        )

    def _infer_roles_from_events(self, events: list[GameEvent], player_count: int) -> dict[str, int]:
        all_content = " ".join(e.content for e in events if e.content)
        roles = self._infer_roles(all_content)
        if not roles:
            wolf_count = max(1, player_count // 3)
            roles = {"werewolf": wolf_count, "seer": 1, "witch": 1, "villager": player_count - wolf_count - 2}
        return roles

    # ------------------------------------------------------------------
    # Phase detection from input text
    # ------------------------------------------------------------------

    # Chinese numeral → integer mapping
    _CN_NUM: dict[str, int] = {
        "零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
        "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
        "首": 1,
    }

    def _parse_phase_number(self, num_str: str) -> int:
        """Parse a phase number from Chinese or Arabic numeral."""
        num_str = num_str.strip()
        if num_str.isdigit():
            return int(num_str)
        return self._CN_NUM.get(num_str, 0)

    def detect_text_phases(self, text: str) -> list[dict]:
        """Detect day/night phases mentioned in the input text.

        Returns an ordered list of phase dicts:
          {'round': int, 'phase': 'day'|'night', 'label': str}

        Always starts with Night 0 (第0夜).  Generates the full sequence
        from Night 0 through the last phase referenced in *text* (not events),
        filling in intermediate phases so the nav looks complete.

        Example:
          Text ending at "第1夜" → Night 0, Day 1, Night 1
          Text ending at "第2天" → Night 0, Day 1, Night 1, Day 2
          Text ending at "第2夜" → Night 0, Day 1, Night 1, Day 2, Night 2
        """
        return detect_canonical_phases(self._sentence_split_text(text))

    def detect_phases_from_events(self, events: list[GameEvent]) -> list[dict]:
        """Fallback: detect phases purely from parsed events.

        Used when text-based detection returns only Night 0 but events
        indicate more phases exist.
        """
        return detect_canonical_phases("", events)

    def merge_phases(self, text_phases: list[dict], event_phases: list[dict]) -> list[dict]:
        """Merge text-detected and event-detected phases, preferring the longer list."""
        if len(event_phases) > len(text_phases):
            return event_phases
        return text_phases

    def build_timeline_frames(self, events: list[GameEvent], players: list[str]) -> list[TimelineFrame]:
        """Group events into Day/Night frames for step-by-step visualization."""
        from .player_state import death_display_phase, get_death_records

        if not events:
            return []

        frames: list[TimelineFrame] = []
        frame_id = 0
        alive = list(players)
        dead: list[str] = []

        grouped: dict[tuple[int, str], list[GameEvent]] = {}
        for event in events:
            is_night = event.phase == "night" or (event.phase == "death" and death_display_phase(event) == "night")
            bucket_phase = "night" if is_night else "day"
            key = (event.round_id, bucket_phase)
            grouped.setdefault(key, []).append(event)

        for (round_id, phase), frame_events in sorted(grouped.items()):
            frame_id += 1
            label = f"Day {round_id}" if phase == "day" else f"Night {round_id}"

            for ev in frame_events:
                if ev.phase == "death":
                    for record in get_death_records(ev):
                        target = record["player"]
                        if target and target in alive:
                            alive.remove(target)
                            dead.append(target)

            key_actions: list[str] = []
            for ev in frame_events:
                if ev.phase == "speech":
                    actor = ev.actor or "?"
                    preview = ev.content[:60] + ("..." if len(ev.content) > 60 else "")
                    key_actions.append(f"{actor}: {preview}")
                elif ev.phase == "vote":
                    key_actions.append(f"{ev.actor} votes {ev.target}")
                elif ev.phase == "death":
                    key_actions.extend(f"{record['player']} {record['label']}" for record in get_death_records(ev))
                elif ev.phase == "night":
                    txt = ev.content[:60] if ev.content else "Night phase"
                    key_actions.append(txt)

            summary = "; ".join(key_actions[:3]) if key_actions else "No events"
            if len(key_actions) > 3:
                summary += f" (+{len(key_actions) - 3} more)"

            frames.append(TimelineFrame(
                frame_id=frame_id,
                round_id=round_id,
                phase=phase,
                label=label,
                events=frame_events,
                summary=summary,
                key_actions=key_actions,
                alive_players=list(alive),
                dead_players=list(dead),
            ))

        return frames

    def parse(self, text: str, input_format: str = "yaml") -> tuple[GameConfig, list[GameEvent]]:
        if input_format == "text":
            return self.parse_text(text)
        if input_format == "csv":
            result = self.parse_csv(text)
            return result.config, result.events
        return self.parse_yaml(text)

    def _event_from_mapping(self, item: dict[str, Any], idx: int) -> GameEvent:
        data = dict(item)
        data.setdefault("event_id", f"E{idx}")
        data.setdefault("round_id", 0)
        data.setdefault("phase", "system")
        data.setdefault("content", "")
        data.setdefault("public", True)
        return GameEvent(**data)

    def _parse_roles(self, raw: str) -> dict[str, int]:
        roles: dict[str, int] = {}
        compact = self._normalize_role_words(raw)
        for part in compact.replace("，", ",").replace("、", ",").split(","):
            if not part.strip():
                continue
            if "=" in part:
                name, count = part.split("=", 1)
            elif ":" in part:
                name, count = part.split(":", 1)
            else:
                chunks = part.strip().split()
                if len(chunks) != 2:
                    continue
                name, count = chunks
            roles[name.strip()] = int(count.strip())
        return roles

    def _parse_event_line(self, line: str, idx: int, round_id: int, default_phase: str) -> GameEvent | None:
        is_player_speech_line = self._looks_like_player_speech_line(line)
        special_death = None if is_player_speech_line else self._parse_special_death_line(line, idx, round_id)
        if special_death:
            return special_death
        night_action = self._parse_night_action_line(line, idx, round_id, default_phase)
        if night_action:
            return night_action
        if not is_player_speech_line and any(token in line for token in ("白天被投出", "公投出局", "投票出局", "被投出", "放逐")):
            explicit_exile = self._parse_special_death_line(line, idx, round_id, include_day_exile=True)
            if explicit_exile:
                return explicit_exile

        speech = re.match(r"^(?P<actor>P\d+)\s*[:：]\s*(?P<content>.+)$", line, re.I)
        if speech and not line.lower().startswith(("players:", "roles:")):
            content = speech.group("content").strip()
            if self._is_fragment_speech(content):
                return GameEvent(
                    event_id=f"E{idx}",
                    round_id=round_id,
                    phase="speech",
                    actor=speech.group("actor").upper(),
                    content=content,
                    public=True,
                    metadata={"parse_warning": "fragment_speech", "exclude_from_advice": True},
                )
            return GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="speech",
                actor=speech.group("actor").upper(),
                content=content,
                public=True,
                metadata={"speech_function": self._speech_function(content)},
            )

        grouped_votes = self._parse_grouped_votes(line, idx, round_id)
        if grouped_votes:
            return grouped_votes[0] if len(grouped_votes) == 1 else GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="system",
                content=line,
                public=True,
                metadata={"expanded_events": [event.model_dump() for event in grouped_votes]},
            )

        freeform = self._parse_freeform_speech(line, idx, round_id, default_phase)
        if freeform:
            return freeform

        ordinary_death = self._parse_special_death_line(line, idx, round_id, include_day_exile=True)
        if ordinary_death:
            return ordinary_death

        death = re.search(r"(?:death|dead|killed|死亡|出局)\s*[:：]?\s*(?P<target>P\d+)", line, re.I)
        if death:
            return GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="death",
                target=death.group("target").upper(),
                content=line,
                public=True,
            )

        if line.lower().startswith(("day", "night", "d", "n")):
            return GameEvent(event_id=f"E{idx}", round_id=round_id, phase=default_phase, content=line, public=True)
        return None

    def _parse_night_action_line(self, line: str, idx: int, round_id: int, default_phase: str) -> GameEvent | None:
        if default_phase != "night":
            return None
        patterns = [
            (r"(?P<actor>P\d+|预言家)\s*(?:查验|验人|验)\s*(?P<target>P\d+)", "check"),
            (r"(?P<actor>P\d+|守卫)\s*(?:守护|守了|守)\s*(?P<target>P\d+)", "protect"),
            (r"(?P<actor>P\d+|女巫)\s*(?:救了|救)\s*(?P<target>P\d+)", "save"),
            (r"(?P<actor>狼人|狼队|P\d+)\s*(?:刀|击杀|袭击)\s*(?P<target>P\d+)", "kill"),
        ]
        for pattern, action in patterns:
            match = re.search(pattern, line, re.I)
            if not match:
                continue
            actor = match.group("actor")
            target = match.group("target").upper()
            return GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="night",
                actor=actor.upper() if re.fullmatch(r"P\d+", actor, re.I) else actor,
                target=target,
                content=line,
                public=False,
                metadata={"action": action, "bucket_phase": "night", "phase_id": f"N{round_id}"},
            )
        return None

    def _looks_like_player_speech_line(self, line: str) -> bool:
        return bool(re.match(r"^P\d+\s*(?:[:：]|说|觉得|认为|强推|跳|查杀|反跳)", line, re.I))

    def _parse_special_death_line(
        self,
        line: str,
        idx: int,
        round_id: int,
        include_day_exile: bool = False,
    ) -> GameEvent | None:
        wolf_king = re.search(
            r"(?P<actor>P\d+)\s*(?:白狼王)?\s*(?:自爆|出局)?\s*带走\s*(?P<target>P\d+)",
            line,
            re.I,
        )
        if wolf_king and ("白狼王" in line or "自爆" in line):
            actor = wolf_king.group("actor").upper()
            target = wolf_king.group("target").upper()
            return GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="death",
                actor=actor,
                target=target,
                content=line,
                public=True,
                metadata={
                    "display_phase": "day",
                    "death_records": [
                        {"player": actor, "death_type": "wolf_king_explode", "label": "自爆"},
                        {"player": target, "death_type": "wolf_king_take", "label": "带走"},
                    ],
                },
            )

        hunter = re.search(
            r"(?:猎人\s*)?(?P<actor>P\d+)\s*(?:开枪|枪杀|开枪带走)\s*(?P<target>P\d+)",
            line,
            re.I,
        )
        if hunter and ("猎人" in line or "开枪" in line or "枪杀" in line):
            return self._single_death_event(
                idx, round_id, line, hunter.group("target"), "hunter_shot", "day", actor=hunter.group("actor"),
            )

        poison = re.search(r"(?:女巫\s*)?(?:毒死|毒了|毒)\s*(?P<target>P\d+)", line, re.I)
        if poison and ("女巫" in line or "毒死" in line or "毒了" in line):
            return self._single_death_event(idx, round_id, line, poison.group("target"), "poison", "night")

        day_exile = re.search(
            r"(?P<target>P\d+)\s*(?:白天)?(?:被)?(?:公投出局|投票出局|投出|放逐|出局)",
            line,
            re.I,
        )
        if day_exile and include_day_exile:
            return self._single_death_event(idx, round_id, line, day_exile.group("target"), "day_exile", "day")

        night_death = re.search(
            r"(?:(?:夜里|夜晚|晚上|夜间)\s*(?P<prefix>P\d+)|(?P<suffix>P\d+)\s*(?:夜里|夜晚|晚上|夜间))"
            r".*?(?:死亡|死了|倒牌)",
            line,
            re.I,
        )
        if night_death:
            return self._single_death_event(
                idx, round_id, line, night_death.group("prefix") or night_death.group("suffix"), "night_kill", "night",
            )
        return None

    def _single_death_event(
        self,
        idx: int,
        round_id: int,
        line: str,
        target: str,
        death_type: str,
        display_phase: str,
        actor: str | None = None,
    ) -> GameEvent:
        normalized_target = target.upper()
        return GameEvent(
            event_id=f"E{idx}",
            round_id=round_id,
            phase="death",
            actor=actor.upper() if actor else None,
            target=normalized_target,
            content=line,
            public=True,
            metadata={
                "display_phase": display_phase,
                "death_type": death_type,
                "death_records": [{"player": normalized_target, "death_type": death_type}],
            },
        )

    def _try_llm_parse(self, text: str) -> ParseResult | None:
        if not self.llm.available or not text.strip():
            return None
        system = (
            "Parse a social deduction game log into JSON. Use unknown only when uncertain. "
            "Return keys: config(players list, roles object, mode, win_condition, has_sheriff), events list(event_id, round_id, phase, actor, target, content, public), "
            "parse_confidence number, uncertain_fields list. Do not invent hidden roles."
        )
        raw = self.llm.chat_json(system, text)
        if not raw:
            return None
        try:
            config = GameConfig(**raw.get("config", {}))
            events = [GameEvent(**event) for event in raw.get("events", [])]
            return ParseResult(
                config=config,
                events=events,
                parse_confidence=float(raw.get("parse_confidence", 0.75)),
                parser_used="llm",
                uncertain_fields=list(raw.get("uncertain_fields", [])),
            )
        except Exception:
            return None

    def _sentence_split_text(self, text: str) -> str:
        text = text.strip()
        text = self._normalize_inline_speech_annotations(text)
        text = re.sub(r"([。；;])", r"\1\n", text)
        text = re.sub(r"(?<=[.!?])\s+(?=P\d+)", "\n", text, flags=re.I)
        phase_marker = (
            r"第?[零一二三四五六七八九十首0-9]+(?:轮|天|夜|晚)|"
            r"Day\s*\d+|Night\s*\d+|[DN]\s*\d+"
        )
        text = re.sub(rf"({phase_marker})", r"\n\1", text, flags=re.I)
        text = re.sub(rf"((?:{phase_marker})[,，]?\s*)(P\d+)", r"\1\n\2", text, flags=re.I)
        text = re.sub(r"([，,]\s*)(P\d+\s*(?:反跳|跳|说|觉得|认为|强推|投|vote|claimed|said|pushed))", r"\1\n\2", text, flags=re.I)
        text = re.sub(r"([，,]\s*)((?:预言家|守卫|女巫|狼人|狼队|P\d+)\s*(?:查验|验人|验|守护|守了|守|救了|救|刀|击杀|袭击))", r"\1\n\2", text)
        return text

    def _normalize_inline_speech_annotations(self, text: str) -> str:
        phase_word = r"第?\s*[0-9零〇一二三四五六七八九十首]+\s*天"
        function = r"(?:补充|直接)?\s*(?:表水|追问|收束|反打|站边|发言|说)?"

        def with_colon(match: re.Match) -> str:
            actor = match.group("actor").upper()
            phase = match.group("phase")
            func = re.sub(r"\s+", "", match.group("func") or "")
            body = match.group("body").strip()
            prefix = f"{func}：" if func else ""
            return f"{phase}\n{actor}: {prefix}{body}"

        text = re.sub(
            rf"(?P<actor>P\d+)\s*在?\s*(?P<phase>{phase_word})\s*(?P<func>{function})\s*[:：]\s*(?P<body>[^。；;\n]+)",
            with_colon,
            text,
            flags=re.I,
        )

        def no_colon(match: re.Match) -> str:
            actor = match.group("actor").upper()
            phase = match.group("phase")
            body = match.group("body").strip()
            return f"{phase}\n{actor}: 补充说{body}"

        return re.sub(
            rf"(?P<actor>P\d+)\s*在?\s*(?P<phase>{phase_word})\s*补充说(?P<body>[^。；;\n]+)",
            no_colon,
            text,
            flags=re.I,
        )

    def _tag_event_phase(self, event: GameEvent, bucket_phase: str) -> None:
        display_phase = event.metadata.get("display_phase")
        if event.phase == "night":
            display_phase = "night"
        elif event.phase in {"speech", "vote", "claim"}:
            display_phase = "day"
        event.metadata.setdefault("bucket_phase", display_phase or bucket_phase)
        event.metadata.setdefault("phase_id", canonical_phase_id(event.round_id, str(event.metadata.get("bucket_phase") or bucket_phase)))

    def _infer_players(self, text: str, events: list[GameEvent], roles: dict[str, int]) -> list[str]:
        explicit = sorted({p.upper() for p in re.findall(r"\bP\d+\b", text, flags=re.I)}, key=lambda x: int(x[1:]))
        count_match = re.search(r"(\d+)\s*(?:人局|players?|player game)", text, re.I)
        if not count_match:
            count_match = re.search(r"(\d+)\s*-\s*player", text, re.I)
        target_count = int(count_match.group(1)) if count_match else sum(roles.values())
        if target_count and len(explicit) < target_count:
            explicit = [f"P{i}" for i in range(1, target_count + 1)]
        if explicit:
            return explicit
        return sorted({p for ev in events for p in (ev.actor, ev.target) if p})

    def _infer_roles(self, text: str) -> dict[str, int]:
        compact = text.replace(" ", "")
        role_patterns = {
            "werewolf": [r"(\d+)\s*(?:狼|狼人|werewolves|wolves|wolf)"],
            "seer": [r"(\d+)\s*(?:预言家|seer)"],
            "witch": [r"(\d+)\s*(?:女巫|witch)"],
            "villager": [r"(\d+)\s*(?:村民|平民|villagers?|villager)"],
            "guard": [r"(\d+)\s*(?:守卫|guard)"],
        }
        roles: dict[str, int] = {}
        for role, patterns in role_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, compact, re.I)
                if match:
                    roles[role] = int(match.group(1))
                    break
        return roles

    def _infer_win_condition(self, text: str) -> str:
        return "kill_all" if "屠城" in text else "kill_side"

    def _infer_has_sheriff(self, text: str) -> bool:
        if any(token in text for token in ("无警长", "无竞选警长", "不竞选警长")):
            return False
        return any(token in text for token in ("有警长", "竞选警长", "上警", "警下", "警徽", "警长"))

    def _normalize_role_words(self, raw: str) -> str:
        return (
            raw.replace("狼", " werewolf ")
            .replace("狼人", " werewolf ")
            .replace("预言家", " seer ")
            .replace("女巫", " witch ")
            .replace("村民", " villager ")
            .replace("平民", " villager ")
        )

    def _parse_grouped_votes(self, line: str, idx: int, round_id: int) -> list[GameEvent]:
        events: list[GameEvent] = []
        for match in re.finditer(
            r"(?P<actors>P\d+(?:\s*(?:和|、|,|，|and)\s*P\d+)*)\s*(?:投|投票|vote|voted|votes)\s*(?P<target>P\d+)",
            line,
            re.I,
        ):
            actors = re.findall(r"P\d+", match.group("actors"), re.I)
            target = match.group("target").upper()
            for actor in actors:
                events.append(
                    GameEvent(
                        event_id=f"E{idx + len(events)}",
                        round_id=round_id,
                        phase="vote",
                        actor=actor.upper(),
                        target=target,
                        content=line,
                        public=True,
                    )
                )
        if not events:
            vote = re.search(r"(?P<actor>P\d+|[A-Za-z0-9_\-\u4e00-\u9fff]+)\s*(?:vote|votes|投票|投)\s*(?P<target>P\d+|[A-Za-z0-9_\-\u4e00-\u9fff]+)", line, re.I)
            if vote:
                actor_raw = vote.group("actor")
                actor_match = re.search(r"P\d+", actor_raw, re.I)
                actor = actor_match.group(0).upper() if actor_match else actor_raw
                target = vote.group("target").upper()
                if not is_valid_player_label(actor) or not is_valid_player_label(target):
                    return events
                events.append(
                    GameEvent(
                        event_id=f"E{idx}",
                        round_id=round_id,
                        phase="vote",
                        actor=actor,
                        target=target,
                        content=line,
                        public=True,
                    )
                )
        return events

    def _parse_freeform_speech(self, line: str, idx: int, round_id: int, default_phase: str) -> GameEvent | None:
        actor_match = re.match(r"^(?P<actor>P\d+)", line, re.I)
        lowered = line.lower()
        if actor_match and (any(token in line for token in ["说", "觉得", "认为", "强推", "跳", "查杀", "反跳"]) or any(token in lowered for token in ["claim", "claimed", "counterclaimed", "push", "pushed", "said", "thought"])):
            return GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="speech",
                actor=actor_match.group("actor").upper(),
                content=line.strip(),
                public=True,
                metadata={"speech_function": self._speech_function(line), "exclude_from_advice": self._is_fragment_speech(line)},
            )
        death_match = re.search(r"(?P<target>P\d+)\s*(?:被)?(?:放逐|公投出局|投票出局|被投出|死亡|死了|died|was\s+eliminated|was\s+killed|eliminated)", line, re.I)
        if death_match:
            return GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="death",
                target=death_match.group("target").upper(),
                content=line,
                public=True,
            )
        return None

    def _is_fragment_speech(self, content: str) -> bool:
        compact = re.sub(r"\s+", "", str(content or ""))
        if re.fullmatch(r"P\d+在?", compact, re.I):
            return True
        return compact in {"自己上", "补充表水", "直接表水", "补充", "在"}

    def _speech_function(self, content: str) -> str:
        text = str(content or "")
        if "遗言" in text:
            return "遗言"
        if "表水" in text:
            return "补充表水" if "补充" in text else "直接表水"
        if any(token in text for token in ("追问", "问", "为什么")):
            return "追问"
        if any(token in text for token in ("收束", "归票", "票压")):
            return "收束"
        if any(token in text for token in ("反打", "抗推", "打我")):
            return "反打"
        if any(token in text for token in ("站边", "认 P", "信 P")):
            return "站边"
        return "发言"

    def _parse_embedded_death(self, line: str, idx: int, round_id: int) -> GameEvent | None:
        if self._looks_like_player_speech_line(line):
            return None
        if not any(token in line for token in ("最后", "最终", "公开结果", "投票结果", "票型", "被放逐", "被投出", "公投出局", "投票出局", "then", "finally")):
            return None
        death_match = re.search(r"(?P<target>P\d+)\s*(?:被)?(?:放逐|公投出局|投票出局|被投出|出局|死亡|died|was\s+eliminated|eliminated)", line, re.I)
        if not death_match:
            return None
        return GameEvent(
            event_id=f"E{idx}",
            round_id=round_id,
            phase="death",
            target=death_match.group("target").upper(),
            content=line,
            public=True,
        )

    def _postprocess_rounds(self, events: list[GameEvent]) -> list[GameEvent]:
        expanded: list[GameEvent] = []
        for event in events:
            if event.metadata.get("expanded_events"):
                for raw in event.metadata["expanded_events"]:
                    expanded.append(GameEvent(**raw))
            else:
                expanded.append(event)
        for idx, event in enumerate(expanded, start=1):
            event.event_id = f"E{idx}"
        return expanded

    def _estimate_parse_confidence(self, players: list[str], roles: dict[str, int], events: list[GameEvent]) -> float:
        score = 0.25
        if players:
            score += 0.25
        if roles:
            score += 0.2
        if events:
            score += 0.2
        if any(event.phase == "vote" for event in events):
            score += 0.05
        if any(event.phase == "death" for event in events):
            score += 0.05
        return round(min(score, 0.95), 2)
