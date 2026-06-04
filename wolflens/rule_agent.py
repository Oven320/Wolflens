from __future__ import annotations

from .player_state import get_death_records
from .schema import GameConfig, GameEvent, RuleCheckResult


class RuleAgent:
    """Deterministic validation. It reports incomplete logs as warnings where possible."""

    phase_order = {"system": 0, "night": 1, "day": 2, "speech": 3, "vote": 4, "death": 5}

    def validate(self, config: GameConfig, events: list[GameEvent]) -> RuleCheckResult:
        result = RuleCheckResult()
        players = set(config.players)

        if len(config.players) < 5:
            result.warnings.append("玩家数量少于常见狼人杀配置，第一版仍会继续分析。")
        if sum(config.roles.values()) != len(config.players):
            result.warnings.append(
                f"角色数量合计为 {sum(config.roles.values())}，玩家数量为 {len(config.players)}；将按启发式概率继续。"
            )
        if config.mode == "omniscient_replay" and config.hidden_roles:
            missing = set(config.hidden_roles) - players
            if missing:
                result.warnings.append(f"hidden_roles 中存在未知玩家: {sorted(missing)}")

        seen_ids: set[str] = set()
        dead: set[str] = set()
        last_round = -1
        last_phase_order = -1
        for event in events:
            if event.event_id in seen_ids:
                result.errors.append(f"重复 event_id: {event.event_id}")
            seen_ids.add(event.event_id)

            for field_name, player in {"actor": event.actor, "target": event.target}.items():
                if player and player not in players:
                    result.warnings.append(f"{event.event_id}: {field_name}={player} 不在玩家列表中。")

            if event.round_id < last_round:
                result.warnings.append(f"{event.event_id}: round_id 回退，可能是日志顺序问题。")
            if event.round_id != last_round:
                last_round = event.round_id
                last_phase_order = -1
            order = self.phase_order.get(event.phase, 99)
            if order < last_phase_order:
                result.warnings.append(f"{event.event_id}: 阶段顺序看起来不常规：{event.phase}。")
            last_phase_order = max(last_phase_order, order)

            if event.phase == "vote":
                if not event.actor or not event.target:
                    result.warnings.append(f"{event.event_id}: 投票事件缺少 actor 或 target。")
                if event.actor in dead:
                    result.warnings.append(f"{event.event_id}: 已死亡玩家 {event.actor} 仍在投票。")
                if event.target in dead:
                    result.warnings.append(f"{event.event_id}: 投票目标 {event.target} 已死亡。")
            if event.phase == "death":
                records = get_death_records(event)
                if not records:
                    result.warnings.append(f"{event.event_id}: 死亡事件缺少 target。")
                for record in records:
                    target = record["player"]
                    if target in dead:
                        result.warnings.append(f"{event.event_id}: {target} 重复死亡。")
                    else:
                        dead.add(target)

        if not events:
            result.warnings.append("未提供事件日志，报告只会基于配置生成空状态。")
        return result
