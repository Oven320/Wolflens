# Agent / LLM 使用说明

WolfLens 默认 local-first。没有 API key 时，系统仍可完整运行，只使用本地规则、模板和启发式逻辑。

LLM 配置来自环境变量。推荐优先使用 DeepSeek OpenAI-compatible endpoint；未配置 DeepSeek 时仍兼容原有 OpenAI-compatible 配置：

- `DEEPSEEK_API_KEY`
- `DEEPSEEK_BASE_URL`，默认 `https://api.deepseek.com`
- `WOLFLENS_LLM_MODEL`，默认建议 `deepseek-v4-flash`
- `WOLFLENS_REASONING_MODEL`，可单独覆盖 Reasoning Agent
- `WOLFLENS_ALIGNMENT_MODEL`，可单独覆盖 Alignment Agent
- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`

PowerShell 示例：

```powershell
$env:DEEPSEEK_API_KEY="你的key"
$env:WOLFLENS_LLM_MODEL="deepseek-v4-flash"
$env:WOLFLENS_REASONING_MODEL="deepseek-v4-flash"
$env:WOLFLENS_ALIGNMENT_MODEL="deepseek-v4-flash"
$env:WOLFLENS_ENABLE_REASONING_AGENT="0"
```

Live-call 诊断：

```powershell
python scripts/smoke_deepseek_live.py
```

脚本不会打印 API key；失败时会明确显示 `no_api_key`、`auth_failed`、`insufficient_balance`、`model_not_found`、`timeout` 或 `json_error`。

如果配置了 `DEEPSEEK_API_KEY` 或 `OPENAI_API_KEY`，当前可能调用 LLM 的模块包括：

1. `GameParserAgent`：尝试把自然语言对局文本解析为结构化事件。
2. `SpeechSignalAgent / SpeechAnalystAgent`：尝试分析发言信号。
3. `ConflictFrameAgent`：可选增强当前主线冲突识别。
4. `StanceInterpreterAgent`：可选增强玩家立场解释。
5. `QuestionGeneratorAgent`：可选改写具体追问。
6. `AdviceWriterAgent`：可选把结构化策略改写成更自然的狼人杀复盘话术。
7. `ConsistencyCriticAgent`：可选检查模板味、过度定罪和文案矛盾。
8. `ReasoningAgent`：可选增强证据约束下的复盘判断。
9. `AlignmentAgent`：可选把结构化结论改写成人类狼人杀复盘话术，并使用用户 opt-in 的偏好提示。

如果 LLM 调用失败或未配置 API key，会自动降级到本地 rule-based fallback。`SituationRouter`、`CandidateStrategyGenerator`、`ToMEngine / ToMEvaluatorAgent` 仍是本地规则实现，不默认调用 LLM。

| Agent / Module | 当前是否使用 LLM | 默认模型来源 | 无 API fallback | 作用 |
|---|---:|---|---|---|
| InputNormalizer | 否 | 无 | 规则清理 | 清理输入、识别语言、保留原文 |
| GameParserAgent | 可选 | `WOLFLENS_LLM_MODEL` / `OPENAI_MODEL` | YAMLParser + RegexParser | 将自然语言/YAML 转为 `GameConfig` 和 `GameEvent` |
| MissingInfoAgent | 否 | 无 | 规则检查 | 检测 blocking / important / optional 缺失信息 |
| AssumptionManager | 否 | 无 | 模板规则 | 根据缺失信息生成分析假设 |
| RuleAgent | 否 | 无 | 规则校验 | 检查玩家、角色、投票、死亡和阶段顺序 |
| StateTracker | 否 | 无 | 确定性状态机 | 维护存活、死亡、claims、votes、timeline |
| EvidenceBuilder | 否 | 无 | 规则映射 | 生成 evidence cards 与 evidence_id -> short_label 映射 |
| SituationRouter | 否 | 无 | 关键词和状态规则 | 识别查杀表水、预言家对跳、女巫用药、平票压力、夜死预言家等局面 |
| SpeechSignalAgent / SpeechAnalystAgent | 可选 | `WOLFLENS_LLM_MODEL` / `OPENAI_MODEL` | 关键词 fallback | 分析 claim、counterclaim、strong_push、cautious_analysis 等 |
| ConflictFrameAgent | 可选 | `WOLFLENS_LLM_MODEL` / `OPENAI_MODEL` | claims/votes/speech 规则 | 识别 P1 vs P4、票型冲突、神职逻辑冲突等复盘主线 |
| StanceInterpreterAgent | 可选 | `WOLFLENS_LLM_MODEL` / `OPENAI_MODEL` | 行为标签 + 票型规则 | 输出每个玩家当前立场、动作标签、关注原因 |
| QuestionGeneratorAgent | 可选 | `WOLFLENS_LLM_MODEL` / `OPENAI_MODEL` | 行为模板 | 生成具体追问，避免每个玩家都一样 |
| BeliefTrackerAgent | 否 | 无 | 启发式规则 | 输出身份倾向、风险等级和证据引用 |
| GoodSideStrategist | 否 | 无 | 模板/规则 | 给好人侧追问和信息增益建议 |
| WerewolfSideStrategist | 否 | 无 | 模板/规则 | 分析游戏内狼队可能利用的信息缺口与好人反制 |
| CandidateStrategyGenerator | 否 | 无 | 情景策略模板 | 根据路由结果生成 2-4 个候选下一步策略 |
| ToMEvaluatorAgent / ToMEngine | 否 | 无 | 玩家心智画像规则 | 评估候选策略会被不同玩家如何理解、误解或接受 |
| AdviceWriterAgent | 可选 | `WOLFLENS_LLM_MODEL` / `OPENAI_MODEL` | 复盘话术模板 | 输出“最该补的一句话”“最不该说的话”和玩家建议 |
| ConsistencyCriticAgent | 可选 | `WOLFLENS_LLM_MODEL` / `OPENAI_MODEL` | 规则检查 | 检查可靠性矛盾、重复追问、定罪语言和 AI 味 |
| ReasoningAgent | 可选 | `WOLFLENS_REASONING_MODEL` | 本地 `StyleRealizer` / report_writer | 只做证据约束推理，必须保留 evidence_ids、不确定性和反证 |
| AlignmentAgent | 可选 | `WOLFLENS_ALIGNMENT_MODEL` | 本地 `StyleRealizer` | 只改写表达，使用 feedback style hints，不新增玩家或证据 |
| StyleCritic | 否 | 无 | 规则自评 | 检查模板味、重复句式、未知玩家和未知 evidence_id，必要时让 Alignment 最多重写一次 |
| ReviewAgent Harness | 可选 | 同上 | 原样保留本地输出 | 默认 Alignment + StyleCritic；`WOLFLENS_ENABLE_REASONING_AGENT=1` 时额外调用 Reasoning；任一步失败即 fallback |
| NeutralReviewer | 否 | 无 | 当前由 ReportWriter/MetaReviewer 承担 | 压缩、降级证据不足建议 |
| CounterfactualSimulator | 否 | 无 | 启发式路线 | 生成定性反事实路线，不输出胜率 |
| CompactReportWriter | 否 | 无 | 模板规则 | 生成默认一屏报告 |
| DetailedReportWriter | 否 | 无 | 模板规则 | 生成展开区详情 |
| MetaReviewer | 否 | 无 | 规则检查 | 检查语言混杂、过度断言、证据缺失等 |
| UI Renderer | 否 | 无 | Streamlit | 渲染 compact-first、evidence drilldown、局面识别和 ToM 结果 |

## 模型比选与默认选择

WolfLens 当前任务分成两类：

- **Reasoning**：更看重证据约束、JSON 稳定和不确定性表达。复杂局可使用高质量模型；交互成本优先时使用 flash。
- **Alignment**：更看重中文狼人杀话术、句式多样性和低延迟。推荐使用轻量模型，不需要高强度 reasoning。

当前默认建议：

- `WOLFLENS_LLM_MODEL=deepseek-v4-flash`
- `WOLFLENS_REASONING_MODEL=deepseek-v4-flash`
- `WOLFLENS_ALIGNMENT_MODEL=deepseek-v4-flash`

如果后续局面更复杂，可只把 `WOLFLENS_REASONING_MODEL` 切到高质量模型，Alignment 仍保留 flash。这样能把成本集中在“证据判断”，而不是把所有输出都交给大模型。

## 可替换模型

WolfLens 使用 OpenAI-compatible chat completions 接口。只要服务兼容 `/chat/completions`，就可以通过 `DEEPSEEK_BASE_URL` / `OPENAI_BASE_URL` 和模型环境变量切换模型。

## 当前 LLM 边界

- SituationRouter、ToMEngine、CandidateStrategyGenerator 和 MetaReviewer 目前是规则/模板实现，不会调用 LLM。
- LLM parser 的输出会被 Pydantic schema 校验，失败后回退到本地 parser。
- SpeechAnalyst 的 LLM 输出同样会被结构化校验，失败后回退到关键词规则。
- ReasoningAgent 和 AlignmentAgent 位于 `StyleRealizer` 之后。它们只增强输出语言和证据约束，不改变 parser、状态追踪或事件修正。
- 用户反馈只作为 style hints 和断言强度偏好，不训练模型参数。
- v0.3.3 不展示模型隐藏 chain-of-thought，只展示结构化证据链、Agent 摘要、局面路由和 ToM 评估摘要。
