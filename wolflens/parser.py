from __future__ import annotations

import json
import re
from typing import Any

import yaml

import csv
import io

from .llm_client import LLMClient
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
        current_round = 0
        phase = "system"

        normalized_text = self._sentence_split_text(text)
        for line in [item.strip() for item in normalized_text.splitlines() if item.strip()]:
            lower = line.lower()
            if lower.startswith("players:"):
                players = [p.strip() for p in line.split(":", 1)[1].replace("，", ",").split(",") if p.strip()]
                continue
            if lower.startswith("roles:"):
                roles = self._parse_roles(line.split(":", 1)[1])
                continue
            round_match = re.search(r"(?:day|d|night|n)\s*(\d+)", lower)
            if round_match:
                current_round = int(round_match.group(1))
                if lower.startswith(("night", "n")):
                    phase = "night"
                elif lower.startswith(("day", "d")):
                    phase = "day"
            chinese_round = self._parse_chinese_round(line)
            if chinese_round:
                current_round, phase = chinese_round

            parsed = self._parse_event_line(line, len(events) + 1, current_round, phase)
            if parsed:
                events.append(parsed)
            extra_death = self._parse_embedded_death(line, len(events) + 1, current_round)
            if extra_death and (not parsed or parsed.phase != "death"):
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
            config=GameConfig(players=players, roles=roles),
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
        # ── 1. Scan text for round markers ──
        max_round = 0
        last_phase_at_max: str = "night"  # "day" or "night"

        patterns: list[tuple[str, str]] = [
            # Chinese: 第N天, 第N夜, 第N晚, 第N轮
            (r"第\s*([0-9零一二三四五六七八九十首]+)\s*天", "day"),
            (r"第\s*([0-9零一二三四五六七八九十首]+)\s*(?:夜|晚)", "night"),
            (r"第\s*([0-9零一二三四五六七八九十首]+)\s*轮", "day"),  # "第N轮" usually means day round
            # Chinese: 白天N, 夜晚N
            (r"白天\s*(\d+)", "day"),
            (r"夜晚\s*(\d+)", "night"),
            # English: Day N, Night N
            (r"[Dd]ay\s*(\d+)", "day"),
            (r"[Nn]ight\s*(\d+)", "night"),
            # Chinese: 第一天, 第一晚, 第二夜 etc. (without 第 prefix already handled above)
            (r"([一二三四五六七八九])天", "day"),
            (r"([一二三四五六七八九])(?:夜|晚)", "night"),
            # Abbreviated: D1, N1
            (r"[Dd]\s*(\d+)", "day"),
            (r"[Nn]\s*(\d+)", "night"),
        ]

        for pattern, phase_type in patterns:
            for match in re.finditer(pattern, text):
                num_str = match.group(1)
                r = self._parse_phase_number(num_str)
                if r > max_round:
                    max_round = r
                    last_phase_at_max = phase_type
                elif r == max_round and phase_type == "night":
                    last_phase_at_max = "night"

        # ── 2. Also scan events for max round (belt-and-suspenders) ──
        # This is done elsewhere; text-based detection is the primary source.

        # ── 3. If no phases detected at all, return default Night 0 ──
        if max_round == 0:
            return [{"round": 0, "phase": "night", "label": "第0夜"}]

        # ── 4. Build the phase list ──
        phases: list[dict] = [{"round": 0, "phase": "night", "label": "第0夜"}]
        for r in range(1, max_round + 1):
            phases.append({"round": r, "phase": "day", "label": f"第{r}天"})
            # Include night for round r if it's before max_round, or if
            # the last detected phase is a night phase at max_round.
            if r < max_round or last_phase_at_max == "night":
                phases.append({"round": r, "phase": "night", "label": f"第{r}夜"})

        return phases

    def detect_phases_from_events(self, events: list[GameEvent]) -> list[dict]:
        """Fallback: detect phases purely from parsed events.

        Used when text-based detection returns only Night 0 but events
        indicate more phases exist.
        """
        max_round = 0
        has_night_at_max = False
        for ev in events:
            if ev.round_id > max_round:
                max_round = ev.round_id
                has_night_at_max = False
            if ev.round_id == max_round and ev.phase in ("night", "death"):
                has_night_at_max = True

        if max_round == 0 and not events:
            return [{"round": 0, "phase": "night", "label": "第0夜"}]

        # Merge with event info: for each round, check if night events exist
        night_rounds: set[int] = set()
        day_rounds: set[int] = set()
        for ev in events:
            if ev.phase in ("night", "death"):
                night_rounds.add(ev.round_id)
            else:
                day_rounds.add(ev.round_id)

        phases: list[dict] = [{"round": 0, "phase": "night", "label": "第0夜"}]
        for r in range(1, max_round + 1):
            phases.append({"round": r, "phase": "day", "label": f"第{r}天"})
            if r < max_round or has_night_at_max or r in night_rounds:
                phases.append({"round": r, "phase": "night", "label": f"第{r}夜"})
            elif r in day_rounds:
                pass  # day was the last for this round

        return phases

    def merge_phases(self, text_phases: list[dict], event_phases: list[dict]) -> list[dict]:
        """Merge text-detected and event-detected phases, preferring the longer list."""
        if len(event_phases) > len(text_phases):
            return event_phases
        return text_phases

    def build_timeline_frames(self, events: list[GameEvent], players: list[str]) -> list[TimelineFrame]:
        """Group events into Day/Night frames for step-by-step visualization."""
        if not events:
            return []

        frames: list[TimelineFrame] = []
        frame_id = 0
        alive = list(players)
        dead: list[str] = []

        grouped: dict[tuple[int, str], list[GameEvent]] = {}
        for event in events:
            is_night = event.phase in ("night", "death")
            bucket_phase = "night" if is_night else "day"
            key = (event.round_id, bucket_phase)
            grouped.setdefault(key, []).append(event)

        for (round_id, phase), frame_events in sorted(grouped.items()):
            frame_id += 1
            label = f"Day {round_id}" if phase == "day" else f"Night {round_id}"

            for ev in frame_events:
                if ev.phase == "death":
                    target = ev.target or ev.actor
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
                    key_actions.append(f"{ev.target or ev.actor} died")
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
        speech = re.match(r"^(?P<actor>P\d+|[A-Za-z0-9_\-\u4e00-\u9fff]+)\s*[:：]\s*(?P<content>.+)$", line)
        if speech and not line.lower().startswith(("players:", "roles:")):
            return GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="speech",
                actor=speech.group("actor"),
                content=speech.group("content"),
                public=True,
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

        death = re.search(r"(?:death|dead|killed|死亡|出局)\s*[:：]?\s*(?P<target>P\d+|[A-Za-z0-9_\-\u4e00-\u9fff]+)", line, re.I)
        if death:
            return GameEvent(
                event_id=f"E{idx}",
                round_id=round_id,
                phase="death",
                target=death.group("target"),
                content=line,
                public=True,
            )

        if line.lower().startswith(("day", "night", "d", "n")):
            return GameEvent(event_id=f"E{idx}", round_id=round_id, phase=default_phase, content=line, public=True)
        freeform = self._parse_freeform_speech(line, idx, round_id, default_phase)
        if freeform:
            return freeform
        return None

    def _try_llm_parse(self, text: str) -> ParseResult | None:
        if not self.llm.available or not text.strip():
            return None
        system = (
            "Parse a social deduction game log into JSON. Use unknown only when uncertain. "
            "Return keys: config(players list, roles object, mode), events list(event_id, round_id, phase, actor, target, content, public), "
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
        text = re.sub(r"([。；;])", r"\1\n", text)
        text = re.sub(r"(?<=[.!?])\s+(?=P\d+)", "\n", text, flags=re.I)
        text = re.sub(r"(第一轮|第二轮|第三轮|首轮|第二晚|第一晚|第二天|第一天|Day\s*\d+|Night\s*\d+)", r"\n\1", text, flags=re.I)
        text = re.sub(r"((?:第一轮|第二轮|第三轮|首轮|第二晚|第一晚|第二天|第一天|Day\s*\d+|Night\s*\d+)[,，]?\s*)(P\d+)", r"\1\n\2", text, flags=re.I)
        text = re.sub(r"([，,]\s*)(P\d+\s*(?:反跳|跳|说|觉得|认为|强推|投|vote|claimed|said|pushed))", r"\1\n\2", text, flags=re.I)
        return text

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
                events.append(
                    GameEvent(
                        event_id=f"E{idx}",
                        round_id=round_id,
                        phase="vote",
                        actor=vote.group("actor").upper(),
                        target=vote.group("target").upper(),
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
                content=line,
                public=True,
            )
        death_match = re.search(r"(?P<target>P\d+)\s*(?:出局|死亡|死了|died|was\s+eliminated|was\s+killed|eliminated)", line, re.I)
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

    def _parse_embedded_death(self, line: str, idx: int, round_id: int) -> GameEvent | None:
        death_match = re.search(r"(?:最后|最终|then|finally)?\s*(?P<target>P\d+)\s*(?:出局|死亡|died|was\s+eliminated|eliminated)", line, re.I)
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
