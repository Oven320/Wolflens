# WolfLens v0.3 架构

## Compact-first Evidence-drilldown Multi-Agent Architecture

WolfLens v0.3 的核心原则是：**先给关键结论，再让用户展开证据链**。

v0.2 已经能生成完整复盘报告，但默认信息太多。v0.3 改为 compact-first：

- 默认只展示一屏关键结论。
- 风险表只显示等级，不显示复杂小数。
- 只展示最重要 3 条证据。
- 详细时间线、缺失信息、假设、身份倾向和内部结构放进展开区。
- 不展示模型原始 chain-of-thought；只展示结构化证据、事件引用、假设和 Agent 摘要。

## 流程

```text
User Input
↓
InputNormalizer
↓
GameParserAgent
↓
MissingInfoAgent
↓
AssumptionManager
↓
RuleAgent + StateTracker
↓
EvidenceBuilder
↓
SpeechSignalAgent + BeliefTrackerAgent
↓
GoodSideStrategist + WerewolfSideStrategist + NeutralReviewer
↓
CounterfactualSimulator
↓
CompactReportWriter
↓
DetailedReportWriter
↓
MetaReviewer
↓
UI Renderer
```

## 新增 EvidenceBuilder

职责：

- 把事件转成 evidence cards。
- 维护 `evidence_id -> human-readable label` 的映射。
- 给 compact UI 提供 short_label，避免默认界面暴露 `B-E1-1` / `S-E3-claim` 这类内部编号。
- 将 SpeechSignalAgent / BeliefTrackerAgent 输出绑定到来源事件。
- 根据 importance 和 display_order 支持证据排序。
- 每张 evidence card 包含：
  - `evidence_id`
  - `source_event_id`
  - `short_label`
  - `source_text`
  - `fact`
  - `interpretation`
  - `uncertainty`
  - `affected_players`
  - `supports`
  - `weakens`
  - `agent_source`
  - `importance`
  - `display_order`

EvidenceBuilder 不做隐藏推理，只负责把事件事实、Agent 摘要和可展示解释整理成 UI 证据卡。

## v0.3.1 Evidence Drilldown

v0.3.1 把内部证据编号模块化：

- 默认 UI 只显示自然语言证据标签，例如“P2 强推 P1”。
- 标签旁可以显示来源事件 badge，例如“E3”。
- 点击“查看依据”或展开证据详情后，才显示内部编号。
- 证据详情包含来源事件、原文、系统解释、影响玩家、支持/削弱判断、不确定性和相关模块。
- 高级结构化数据中仍保留完整 evidence_id，方便开发者调试。

这不是模型思维链。WolfLens 不展示隐藏 chain-of-thought，只展示结构化证据和 Agent 输出摘要。

## CompactReportWriter

职责：

- 只挑 3-5 条最重要结论。
- 输出：
  - headline
  - key_takeaways
  - player_risk_cards
  - top_evidence
  - next_actions
  - confidence_note
- 默认 UI 只展示 CompactReport。

## DetailedReportWriter

职责：

- 生成完整证据链、时间线、缺失信息、假设、发言信号、身份倾向依据、阵营建议和反事实路线。
- 只在用户展开时显示。
- 内容是结构化证据和 Agent 摘要，不是模型隐藏思维链。

## MetaReviewer 新增检查

v0.3 的 MetaReviewer 关注：

- 是否输出过长。
- 是否过度断言。
- 是否把模型内部思维链当成用户内容暴露。
- 是否把假设写成事实。
- 是否反事实方向和真实事件矛盾。
- 是否中英文混杂。

## 启发式修正

v0.3 修正了几个关键误差：

- “P1 跳预言家查杀 P4”被拆成 `seer_claim` 和 `checked_wolf_claim`，不再算普通强推。
- “P5 说两个预言家都要听”被标记为 `cautious_analysis`，不应默认加高嫌疑。
- 投票分析会考虑身份声明链，不能只因为投到出局者就提高嫌疑。
- 夜死信息会影响复查优先级，但不会在没有最终身份时直接定罪。
- 反事实推演会先识别实际出局玩家，再选择主要对立对象。

## v0.3.3 Task-aware Routing + ToM

v0.3.3 在 compact-first 证据展开架构上新增两层：

1. `SituationRouter`
   - 先识别当前局面，再选择对应分析器。
   - 支持 `claim_conflict`、`checked_player_defense`、`self_defense`、`vote_pressure`、`witch_decision`、`night_death_seer`、`speech_review`、`team_relation`、`endgame`、`generic_review`。
   - 输出 `RoutingDecision`，包含局面类型、置信度、selected analyzers、是否需要 ToM、是否需要反事实、缺失信息 flags 和识别理由。

2. `ToMEngine / ToMEvaluatorAgent`
   - 为每位玩家维护 `PlayerMindState`。
   - 按 reasoning level 0-3、攻击性、风险偏好和社交影响力评估候选策略。
   - 输出 `ToMEvaluation`，包括说服力、暴露风险、误解风险、可能票型影响和更稳表达。

这不是多个 LLM 玩家互相模拟辩论，而是“局面任务拆解 + 玩家心智画像评估层”。完整说明见 `docs/architecture_v0_3_3.md` 和 `docs/tom_design.md`。

## v0.4-beta Coach-first UI

v0.4-beta 把主界面改为复盘教练式四区块：

1. 一眼复盘：基于 `ConflictFrame` 展示主线、两侧玩家、中立摇摆和待复查。
2. 场上玩家状态：基于 `PlayerPublicState` 展示生存状态、当前立场、动作标签、关注原因和具体追问。
3. 选择玩家查看建议：基于 `PlayerAdvice` 展示当前处境、最该补的一句话、最不该说的话、候选策略和 ToM 影响。
4. 复盘详情：证据链、缺失信息、反事实和系统诊断折叠展示。

新增 Agent：

- `ConflictFrameAgent`
- `StanceInterpreterAgent`
- `QuestionGeneratorAgent`
- `AdviceWriterAgent`
- `ConsistencyCriticAgent`

这些 Agent 都可以接入 LLM，但无 API key 时全部走本地 fallback。完整说明见 `docs/architecture_v0_4_beta.md`。
