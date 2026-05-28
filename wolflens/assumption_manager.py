from __future__ import annotations

from .schema import Assumption, AssumptionSet, Language, MissingInfoReport


class AssumptionManager:
    """Convert missing information into explicit analysis assumptions."""

    ZH_DEFAULT = "以下结论基于当前可见信息，缺失信息可能影响判断。"
    EN_DEFAULT = "The following conclusions are based on currently visible information; missing details may affect the assessment."

    def build(self, missing: MissingInfoReport, language: Language = "zh") -> AssumptionSet:
        assumptions: list[Assumption] = [
            Assumption(assumption_id="A0", text=self.ZH_DEFAULT if language == "zh" else self.EN_DEFAULT)
        ]
        for idx, item in enumerate(missing.items, start=1):
            text = self._assumption_for_code(item.code, language)
            if text:
                assumptions.append(
                    Assumption(
                        assumption_id=f"A{idx}",
                        text=text,
                        based_on_missing_codes=[item.code],
                    )
                )
        return AssumptionSet(assumptions=assumptions)

    def _assumption_for_code(self, code: str, language: Language) -> str | None:
        zh = {
            "missing_night_actions": "未提供完整夜晚行动，因此夜间死亡只作为公开结果处理。",
            "missing_final_roles": "未提供最终身份，因此身份概率仅基于公开发言和投票行为。",
            "missing_tie_rule": "平票处理规则未知，因此已出局玩家被视为已发生事实，不推断具体裁决是否合理。",
            "missing_full_votes": "未提供完整投票结果，因此票型分析只覆盖已识别的投票。",
            "missing_witch_usage": "未提供女巫用药信息，因此涉及夜间死亡的判断保持低到中等置信度。",
            "missing_speech_order": "未提供完整发言顺序，因此不把沉默或顺序缺口过度解释为嫌疑。",
            "summarized_speeches": "部分发言是概述，报告会优先分析明确声明、投票和死亡事件。",
            "role_count_mismatch": "角色配置与玩家数量不一致，身份倾向会比角色概率更可靠。",
        }
        en = {
            "missing_night_actions": "Night actions were not provided, so night deaths are treated only as public outcomes.",
            "missing_final_roles": "Final roles were not provided, so role beliefs rely only on public speech and voting behavior.",
            "missing_tie_rule": "Tie-break rules are unknown, so the eliminated player is treated as an observed fact rather than a rules claim.",
            "missing_full_votes": "Full vote records were not provided, so vote-pattern analysis only covers recognized votes.",
            "missing_witch_usage": "Witch potion usage was not provided, so night-death reasoning stays low to medium confidence.",
            "missing_speech_order": "Full speech order was not provided, so silence or ordering gaps are not over-weighted.",
            "summarized_speeches": "Some speeches are summaries, so the report focuses on explicit claims, votes, and deaths.",
            "role_count_mismatch": "Role counts do not match player counts, so behavioral tendencies are more reliable than role priors.",
        }
        return (zh if language == "zh" else en).get(code)
