from __future__ import annotations

from .schema import GameConfig, GameEvent, MissingInfoItem, MissingInfoReport, ParseResult


class MissingInfoAgent:
    """Detect missing information without blocking useful replay analysis."""

    def inspect(self, parse_result: ParseResult) -> MissingInfoReport:
        return self.inspect_from_config_and_events(parse_result.config, parse_result.events)

    def inspect_from_config_and_events(self, config: GameConfig, events: list[GameEvent]) -> MissingInfoReport:
        items: list[MissingInfoItem] = []

        if not config.players:
            items.append(
                MissingInfoItem(
                    category="blocking",
                    code="missing_players",
                    message="玩家数量和玩家列表完全未知。",
                    impact="无法建立基础状态表。",
                    suggestion="请至少提供玩家数量，例如 6人局，或列出 P1-P6。",
                )
            )
        if not events:
            items.append(
                MissingInfoItem(
                    category="blocking",
                    code="missing_events",
                    message="没有识别到任何发言、投票或死亡事件。",
                    impact="无法形成时间线和证据链。",
                    suggestion="请粘贴至少一段关键发言、投票或出局信息。",
                )
            )
        if not config.roles:
            items.append(
                MissingInfoItem(
                    category="blocking",
                    code="missing_roles",
                    message="角色配置完全未知，且无法从文本推断。",
                    impact="身份概率只能退化为极弱的行为倾向。",
                    suggestion="请提供类似 2狼1预言家1女巫2村民 的配置。",
                )
            )

        if config.players and sum(config.roles.values()) != len(config.players):
            items.append(
                MissingInfoItem(
                    category="important",
                    code="role_count_mismatch",
                    message="角色数量与玩家数量不一致。",
                    impact="身份倾向会保留，但角色概率基线可能偏差。",
                    suggestion="确认是否漏写角色或玩家。",
                )
            )
        if not any(event.phase == "vote" for event in events):
            items.append(
                MissingInfoItem(
                    category="important",
                    code="missing_full_votes",
                    message="没有完整投票结果。",
                    impact="票型和冲票判断会变弱。",
                    suggestion="补充每轮谁投给谁，可以显著提高复盘质量。",
                )
            )
        if any(event.phase == "vote" for event in events) and not self._has_tie_rule(events):
            items.append(
                MissingInfoItem(
                    category="important",
                    code="missing_tie_rule",
                    message="没有说明平票或归票规则。",
                    impact="若存在平票，系统会把最终出局结果视为已发生事实，不推断裁决过程。",
                    suggestion="补充警长票、PK、加时或随机等规则。",
                )
            )
        if not any(event.phase == "night" or "夜" in event.content or "night" in event.content.lower() for event in events):
            items.append(
                MissingInfoItem(
                    category="important",
                    code="missing_night_actions",
                    message="缺少夜晚行动细节。",
                    impact="夜间死亡只能作为公开结果处理，无法还原刀人、查验或用药链。",
                    suggestion="补充狼人刀人、预言家查验、女巫用药等信息。",
                )
            )
        if not config.hidden_roles:
            items.append(
                MissingInfoItem(
                    category="important",
                    code="missing_final_roles",
                    message="没有最终身份信息。",
                    impact="报告只能输出公开视角的身份倾向，不能做完整上帝视角校验。",
                    suggestion="赛后复盘可在高级输入中补充 hidden_roles。",
                )
            )
        if not self._mentions_witch_action(config, events):
            items.append(
                MissingInfoItem(
                    category="important",
                    code="missing_witch_usage",
                    message="没有女巫是否用药的信息。",
                    impact="涉及夜间死亡的推理不应过度确定。",
                    suggestion="如有女巫角色，可补充救药/毒药使用情况。",
                )
            )

        if not self._has_full_speech_order(events):
            items.append(
                MissingInfoItem(
                    category="optional",
                    code="missing_speech_order",
                    message="没有完整发言顺序。",
                    impact="压力传导和跟风发言判断会较粗略。",
                    suggestion="按真实顺序记录发言可以提升矛盾分析。",
                )
            )
        if not self._has_nicknames(config):
            items.append(
                MissingInfoItem(
                    category="optional",
                    code="missing_nicknames",
                    message="没有玩家昵称。",
                    impact="不影响推理，只影响报告可读性。",
                    suggestion="可以继续使用 P1、P2 这类编号。",
                )
            )
        if self._mostly_summaries(events):
            items.append(
                MissingInfoItem(
                    category="optional",
                    code="summarized_speeches",
                    message="部分发言是概述而非原文。",
                    impact="语气、犹豫、改口等细微信号可能无法识别。",
                    suggestion="如果有原话，建议补充关键轮次原文。",
                )
            )
        return MissingInfoReport(items=items)

    def _has_tie_rule(self, events: list[GameEvent]) -> bool:
        return any(any(token in event.content for token in ["平票", "PK", "警长", "tie", "tiebreak"]) for event in events)

    def _mentions_witch_action(self, config: GameConfig, events: list[GameEvent]) -> bool:
        if "witch" not in config.roles:
            return True
        combined = "\n".join(event.content for event in events)
        if any(token in combined for token in ["不知道女巫是否用药", "用药未知", "是否用药", "未知用药"]):
            return False
        return any(any(token in event.content for token in ["救", "毒", "witch used", "potion used", "用药"]) for event in events)

    def _has_full_speech_order(self, events: list[GameEvent]) -> bool:
        speech_count = len([event for event in events if event.phase == "speech"])
        player_count = max(1, len({event.actor for event in events if event.actor}))
        return speech_count >= player_count

    def _has_nicknames(self, config: GameConfig) -> bool:
        return any(not player.upper().startswith("P") for player in config.players)

    def _mostly_summaries(self, events: list[GameEvent]) -> bool:
        speeches = [event.content for event in events if event.phase == "speech"]
        if not speeches:
            return False
        summary_tokens = ["说", "觉得", "认为", "claimed", "said", "thought"]
        return sum(any(token in speech for token in summary_tokens) for speech in speeches) >= max(1, len(speeches) // 2)
