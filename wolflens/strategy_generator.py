from __future__ import annotations

from .schema import CandidateStrategy, GameConfig, GameState, RoutingDecision


class CandidateStrategyGenerator:
    """Generate situation-aware candidate next moves without requiring LLM calls."""

    def generate(
        self,
        route: RoutingDecision,
        state: GameState,
        focus_player: str | None = None,
        config: GameConfig | None = None,
    ) -> list[CandidateStrategy]:
        situation = route.situation_type
        focus = focus_player or (state.alive_players[0] if state.alive_players else "你")
        method = getattr(self, f"_for_{situation}", self._for_generic_review)
        return method(focus, state, config)

    def _for_claim_conflict(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        sheriff_detail = "验人链、警徽流和出局后的收益解释" if config and config.has_sheriff else "验人链、后续验人顺序和出局后的收益解释"
        sheriff_script = "验人逻辑、警徽流和今晚倒牌后的解释" if config and config.has_sheriff else "验人逻辑、后续验人顺序和今晚倒牌后的解释"
        return [
            CandidateStrategy(
                action=f"要求双方预言家给出{sheriff_detail}",
                intended_goal="把对跳从情绪站边拉回可验证信息",
                benefit="减少被强势发言带节奏的概率",
                risk="发言太抽象会被认为划水",
                speech_template=f"我先不站死边，请两边分别给出{sheriff_script}。",
                suitable_when="双预言家或身份对跳刚形成",
                not_suitable_when="已经临近必须归票且信息充分",
                target_players=list(state.claims.keys()),
            ),
            CandidateStrategy(
                action="暂时压被查杀牌表水质量，不立刻完全站边",
                intended_goal="保留回退空间并观察后置位反应",
                benefit="降低误站边造成的身份压力",
                risk="可能被激进玩家解读为不敢表态",
                speech_template="我先听被查杀牌的表水质量，再看投票链，不急着把边站死。",
                suitable_when="前置位信息不足",
                not_suitable_when="被查杀牌已经明显爆狼",
            ),
        ]

    def _for_checked_player_defense(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        follow_up = "明天警徽流怎么留" if config and config.has_sheriff else "下一轮准备验谁"
        return [
            CandidateStrategy(
                action="让被查杀牌按时间线表水",
                intended_goal="检查其发言是否自洽",
                benefit="便于基础逻辑型玩家理解",
                risk="如果问题太散会降低信息密度",
                speech_template="请你按昨晚到今天的时间线讲清楚：你为什么不是狼、谁最像冲你的人。",
                suitable_when="查杀刚出现",
                not_suitable_when="已经形成确定出局票型",
            ),
            CandidateStrategy(
                action="反问查杀方验人逻辑和下一验",
                intended_goal="检查查杀方是否有稳定预言家视角",
                benefit="可以识别悍跳预言家的临场编造",
                risk="容易被误解为强保被查杀牌",
                speech_template=f"我不是保人，我要听查杀方为什么验这里，以及{follow_up}。",
                suitable_when="查杀方理由不足",
                not_suitable_when="查杀方已有强证据链",
            ),
        ]

    def _for_vote_pressure(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        return [
            CandidateStrategy(
                action="要求每个投票推动者给出独立理由",
                intended_goal="拆解跟票与冲票",
                benefit="能暴露组织性站边",
                risk="时间不足时会显得拖票",
                speech_template="临近投票前，每个推票的人给一句独立理由，不要只说跟谁。",
                suitable_when="平票、分票或归票混乱",
                not_suitable_when="已经需要立即落票",
            ),
            CandidateStrategy(
                action="提出延后一轮观察关键对立牌",
                intended_goal="避免在信息不足时误出核心信息位",
                benefit="能换取更多夜晚/发言信息",
                risk="可能被认为不敢承担归票责任",
                speech_template="如果这轮信息不足，我倾向先不急出核心对立位，至少明确谁为这个票型负责。",
                suitable_when="平票或信息严重缺失",
                not_suitable_when="场上已有明确爆点",
            ),
        ]

    def _for_witch_decision(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        return [
            CandidateStrategy(
                action="把夜死和女巫用药拆开讨论",
                intended_goal="避免把未知药信息当成事实",
                benefit="降低错误归因",
                risk="可能让讨论变慢",
                speech_template="先把公开死亡当结果，不把女巫是否用药当事实，除非女巫自己给信息。",
                suitable_when="女巫用药未知",
                not_suitable_when="女巫已明确报药",
            )
        ]

    def _for_night_death_seer(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        return [
            CandidateStrategy(
                action="复查前一天强推预言家的人",
                intended_goal="找出夜死信息后的最大受益者",
                benefit="能把夜死和白天票型串联",
                risk="没有最终身份时不能定罪",
                speech_template="P1 夜死只能提高复查优先级，不能直接定身份；先看昨天谁最强推、谁今天淡化。",
                suitable_when="跳预言家玩家夜死",
                not_suitable_when="夜晚行动信息完整且另有解释",
            )
        ]

    def _for_self_defense(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        return [
            CandidateStrategy(
                action="用三段式表水：事实、动机、可验证承诺",
                intended_goal="降低别人误解你划水或视角泄露",
                benefit="对低阶和高阶玩家都更可读",
                risk="太长会被认为解释过度",
                speech_template="我先说事实，再说我当时为什么这么投，最后给一个后续可验证点。",
                suitable_when=f"{focus} 被集火或需要表水",
                not_suitable_when="时间极短只允许一句归票",
                target_players=[focus],
            )
        ]

    def _for_team_relation(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        return [
            CandidateStrategy(
                action="把互保互踩拆成收益关系",
                intended_goal="判断是真互认还是做身份",
                benefit="适合博弈关系型玩家",
                risk="新手玩家可能觉得过度复杂",
                speech_template="这组关系先别只看态度，要看谁因为谁的发言实际受益。",
                suitable_when="互保互踩明显",
                not_suitable_when="缺少任何投票或站边信息",
            )
        ]

    def _for_endgame(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        return [
            CandidateStrategy(
                action="只讨论可改变投票的证据",
                intended_goal="减少残局噪音",
                benefit="提高归票效率",
                risk="可能忽略历史细节",
                speech_template="残局只讲能改变投票的证据：票型、夜死收益、关键发言矛盾。",
                suitable_when="存活人数少于等于 3",
                not_suitable_when="还有完整发言轮可展开",
            )
        ]

    def _for_speech_review(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        return [
            CandidateStrategy(
                action="把发言拆成身份声明、攻击目标和证据来源",
                intended_goal="判断这段发言是否自洽",
                benefit="适合复盘单段发言",
                risk="无法替代完整票型",
                speech_template="这段发言我先拆三块：他声明了什么、打了谁、证据从哪来。",
                suitable_when="主要输入是发言文本",
                not_suitable_when="投票和夜晚信息更关键",
            )
        ]

    def _for_generic_review(self, focus: str, state: GameState, config: GameConfig | None = None) -> list[CandidateStrategy]:
        return [
            CandidateStrategy(
                action="先补齐关键缺口，再给倾向结论",
                intended_goal="避免在信息不足时过度断言",
                benefit="复盘更稳",
                risk="结论不够刺激",
                speech_template="我先标记当前缺口，再说哪些判断只是倾向，不是定论。",
                suitable_when="日志不完整",
                not_suitable_when="用户只想快速归票",
            )
        ]
