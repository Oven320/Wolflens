# WolfLens v0.3.3 架构

v0.3.3 引入 **Task-aware Routing + Theory-of-Mind Evaluation Layer**。

核心定位：WolfLens 不是普通狼人杀 AI 猜身份工具，而是“狼人杀对局复盘与下一步策略辅助工具”。它帮助用户分析发言、站边、投票、起跳、用药等操作在当时视角下是否合理，可能造成什么误解，以及下一次如何改进。

## 数据流

```text
User Input
  -> InputNormalizer
  -> GameParserAgent
  -> MissingInfoAgent
  -> AssumptionManager
  -> RuleAgent + StateTracker
  -> SpeechSignalAgent + BeliefTrackerAgent
  -> EvidenceBuilder
  -> SituationRouter
  -> CandidateStrategyGenerator
  -> ToMEngine / ToMEvaluatorAgent
  -> Risk-Benefit Ranker
  -> CounterfactualSimulator
  -> CompactReportWriter + DetailedReportWriter
  -> MetaReviewer
  -> Streamlit UI
```

## Agent / Analyzer 职责

| 模块 | 职责 | 是否 LLM |
|---|---|---:|
| InputNormalizer | 清理输入、保留原文、识别语言 | 否 |
| GameParserAgent | 解析自然语言/YAML 为玩家、角色、事件 | 可选 |
| MissingInfoAgent | 检测缺失信息并分类 | 否 |
| AssumptionManager | 把缺失信息转成明确假设 | 否 |
| RuleAgent | 规则合法性和一致性 warning | 否 |
| StateTracker | 维护公共状态 | 否 |
| SpeechSignalAgent | 识别对跳、强推、谨慎、视角问题等发言信号 | 可选 |
| BeliefTrackerAgent | 生成身份倾向和风险等级 | 否 |
| EvidenceBuilder | 生成证据卡、短标签、来源事件映射 | 否 |
| SituationRouter | 判断当前局面类型并选择分析器 | 否 |
| CandidateStrategyGenerator | 按局面生成候选下一步策略 | 否 |
| ToMEngine / ToMEvaluatorAgent | 建立玩家心智画像并评估策略影响 | 否 |
| GoodSideStrategist | 好人视角建议 | 否 |
| WerewolfSideStrategist | 游戏内狼队可能利用的信息缺口与反制 | 否 |
| CounterfactualSimulator | 定性反事实路线 | 否 |
| CompactReportWriter | 默认一屏关键结论 | 否 |
| DetailedReportWriter | 展开区证据链和分析详情 | 否 |
| MetaReviewer | 检查过度断言、语言混杂、证据不足 | 否 |
| UI Renderer | 展示 compact report、证据详情、局面识别、ToM 评估 | 否 |

## Situation Router

`SituationRouter` 先识别局面，再选择分析器。当前支持：

- `claim_conflict`：身份对跳/预言家对跳
- `checked_player_defense`：查杀表水
- `self_defense`：用户自己被集火
- `vote_pressure`：临近投票/票型分裂/平票风险
- `witch_decision`：女巫救药/毒药/未知用药
- `night_death_seer`：夜死预言家或疑似真预倒牌
- `speech_review`：单轮发言复盘
- `team_relation`：互保互踩/狼坑关系
- `endgame`：残局轮次
- `generic_review`：兜底

路由结果包括：

- `situation_type`
- `confidence`
- `selected_analyzers`
- `requires_tom`
- `requires_counterfactual`
- `missing_info_flags`
- `reason`

## ToM 接入方式

WolfLens 当前不是多个 LLM 玩家互相模拟辩论，而是：

```text
Game State / Events
  -> Situation Router
  -> Analyzer Pool
  -> Candidate Strategy Generator
  -> ToM Evaluator
  -> Risk-Benefit Ranker
  -> Replay / Next Move Report
```

`PlayerMindState` 为每位玩家记录：

- reasoning_level 0-3
- aggression
- risk_tolerance
- social_influence
- trust_scores / suspicion_scores
- current_beliefs
- likely_intents
- notes

用户可以在 UI 中手动设置每位玩家的 reasoning level。未设置时，系统使用默认混合画像，不假设所有玩家同等理性。

## 输出原则

v0.3.3 输出必须区分：

- 当时视角评价：只基于公开信息。
- 上帝视角评价：仅在 omniscient replay 并提供最终身份时使用。
- ToM 视角：别人可能如何理解你的发言/投票/站边。
- 下一步可选策略：不是唯一正确答案，而是可比较的候选行动。
- 可改进表达：帮助用户降低误解风险。

## 当前边界

- ToM 是启发式评估，不是心理学诊断，也不是精确胜率模型。
- 路由器是规则实现，后续可学习化，但必须保留本地 fallback。
- Candidate strategies 是模板生成，后续可结合 LLM 润色，但输出仍需结构化校验。
