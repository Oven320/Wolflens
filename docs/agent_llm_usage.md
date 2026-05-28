# Agent / LLM 使用说明

WolfLens 默认 local-first。没有 API key 时，系统仍可完整运行，只使用本地规则、模板和启发式逻辑。

LLM 配置来自环境变量：

- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`

如果配置了 `OPENAI_API_KEY`，当前可能调用 LLM 的模块包括：

1. `GameParserAgent`：尝试把自然语言对局文本解析为结构化事件。
2. `SpeechSignalAgent / SpeechAnalystAgent`：尝试分析发言信号。
3. `ConflictFrameAgent`：可选增强当前主线冲突识别。
4. `StanceInterpreterAgent`：可选增强玩家立场解释。
5. `QuestionGeneratorAgent`：可选改写具体追问。
6. `AdviceWriterAgent`：可选把结构化策略改写成更自然的狼人杀复盘话术。
7. `ConsistencyCriticAgent`：可选检查模板味、过度定罪和文案矛盾。

如果 LLM 调用失败或未配置 API key，会自动降级到本地 rule-based fallback。`SituationRouter`、`CandidateStrategyGenerator`、`ToMEngine / ToMEvaluatorAgent` 仍是本地规则实现，不默认调用 LLM。

| Agent / Module | 当前是否使用 LLM | 默认模型来源 | 无 API fallback | 作用 |
|---|---:|---|---|---|
| InputNormalizer | 否 | 无 | 规则清理 | 清理输入、识别语言、保留原文 |
| GameParserAgent | 可选 | `OPENAI_MODEL` | YAMLParser + RegexParser | 将自然语言/YAML 转为 `GameConfig` 和 `GameEvent` |
| MissingInfoAgent | 否 | 无 | 规则检查 | 检测 blocking / important / optional 缺失信息 |
| AssumptionManager | 否 | 无 | 模板规则 | 根据缺失信息生成分析假设 |
| RuleAgent | 否 | 无 | 规则校验 | 检查玩家、角色、投票、死亡和阶段顺序 |
| StateTracker | 否 | 无 | 确定性状态机 | 维护存活、死亡、claims、votes、timeline |
| EvidenceBuilder | 否 | 无 | 规则映射 | 生成 evidence cards 与 evidence_id -> short_label 映射 |
| SituationRouter | 否 | 无 | 关键词和状态规则 | 识别查杀表水、预言家对跳、女巫用药、平票压力、夜死预言家等局面 |
| SpeechSignalAgent / SpeechAnalystAgent | 可选 | `OPENAI_MODEL` | 关键词 fallback | 分析 claim、counterclaim、strong_push、cautious_analysis 等 |
| ConflictFrameAgent | 可选 | `OPENAI_MODEL` | claims/votes/speech 规则 | 识别 P1 vs P4、票型冲突、神职逻辑冲突等复盘主线 |
| StanceInterpreterAgent | 可选 | `OPENAI_MODEL` | 行为标签 + 票型规则 | 输出每个玩家当前立场、动作标签、关注原因 |
| QuestionGeneratorAgent | 可选 | `OPENAI_MODEL` | 行为模板 | 生成具体追问，避免每个玩家都一样 |
| BeliefTrackerAgent | 否 | 无 | 启发式规则 | 输出身份倾向、风险等级和证据引用 |
| GoodSideStrategist | 否 | 无 | 模板/规则 | 给好人侧追问和信息增益建议 |
| WerewolfSideStrategist | 否 | 无 | 模板/规则 | 分析游戏内狼队可能利用的信息缺口与好人反制 |
| CandidateStrategyGenerator | 否 | 无 | 情景策略模板 | 根据路由结果生成 2-4 个候选下一步策略 |
| ToMEvaluatorAgent / ToMEngine | 否 | 无 | 玩家心智画像规则 | 评估候选策略会被不同玩家如何理解、误解或接受 |
| AdviceWriterAgent | 可选 | `OPENAI_MODEL` | 复盘话术模板 | 输出“最该补的一句话”“最不该说的话”和玩家建议 |
| ConsistencyCriticAgent | 可选 | `OPENAI_MODEL` | 规则检查 | 检查可靠性矛盾、重复追问、定罪语言和 AI 味 |
| NeutralReviewer | 否 | 无 | 当前由 ReportWriter/MetaReviewer 承担 | 压缩、降级证据不足建议 |
| CounterfactualSimulator | 否 | 无 | 启发式路线 | 生成定性反事实路线，不输出胜率 |
| CompactReportWriter | 否 | 无 | 模板规则 | 生成默认一屏报告 |
| DetailedReportWriter | 否 | 无 | 模板规则 | 生成展开区详情 |
| MetaReviewer | 否 | 无 | 规则检查 | 检查语言混杂、过度断言、证据缺失等 |
| UI Renderer | 否 | 无 | Streamlit | 渲染 compact-first、evidence drilldown、局面识别和 ToM 结果 |

## 可替换模型

WolfLens 使用 OpenAI-compatible chat completions 接口。只要服务兼容 `/chat/completions`，就可以通过 `OPENAI_BASE_URL` 和 `OPENAI_MODEL` 切换模型。

## 当前 LLM 边界

- SituationRouter、ToMEngine、CandidateStrategyGenerator 和 MetaReviewer 目前是规则/模板实现，不会调用 LLM。
- LLM parser 的输出会被 Pydantic schema 校验，失败后回退到本地 parser。
- SpeechAnalyst 的 LLM 输出同样会被结构化校验，失败后回退到关键词规则。
- v0.3.3 不展示模型隐藏 chain-of-thought，只展示结构化证据链、Agent 摘要、局面路由和 ToM 评估摘要。
