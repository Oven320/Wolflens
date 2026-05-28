from __future__ import annotations

import json
import re
from typing import Any

import yaml

from .llm_client import LLMClient
from .schema import GameConfig, GameEvent, ParseResult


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

    def parse(self, text: str, input_format: str = "yaml") -> tuple[GameConfig, list[GameEvent]]:
        if input_format == "text":
            return self.parse_text(text)
        return self.parse_yaml(text)

    def parse_result(self, text: str, input_format: str = "yaml") -> ParseResult:
        if input_format == "text":
            return self.parse_text_result(text)
        config, events = self.parse_yaml(text)
        return ParseResult(config=config, events=events, parse_confidence=0.9, parser_used="yaml", uncertain_fields=[])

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
