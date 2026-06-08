# WolfLens 模块亮点

本文按真实代码模块整理 WolfLens 的亮点、方法来源、场景适配和当前边界。

## 1. 阶段化解析模块

**解决的问题**

原始狼人杀记录通常混杂发言、投票、夜晚结果、公开放逐、身份声明和赛后评论。用户很难直接从长文本中拆出“第几天、谁说了什么、谁投了谁、谁出局”。

**当前实现**

- `WolfLensPipeline.parse_only`
- `GameParser`
- `phase_normalizer`
- `GameEvent`
- `TimelineFrame`

**亮点**

把自然语言对局拆成可编辑事件，先让系统提取结构，再让用户在可视化修正页校准。

**方法来源**

信息抽取、事件抽取、结构化中间表示。

**WolfLens 适配**

针对狼人杀的天 / 夜阶段、发言、投票、放逐、夜死、身份声明和公开结果做了规则适配。

**当前边界**

复杂自然语言仍可能误抽。例如普通发言里出现“抗推位”“包装干净”“放逐”等词时，需要严格区分 speech 与 public result。当前已有回归测试，但仍需要人工修正入口兜底。

## 2. Phase Visibility / visible_events 模块

**解决的问题**

复盘时很容易用未来信息评价过去操作，例如知道 P1 后面夜死后，反过来批评第一天所有站边行为。狼人杀属于不完全信息场景，必须区分当时可见信息和事后完整信息。

**当前实现**

- `current_phase_idx`
- 阶段导航
- `ui_components.get_correction_phase_events`
- `_compute_alive_dead_for_phase`

**亮点**

每个阶段只展示当前及之前公开可见信息。夜晚普通视角默认只展示公开死亡 / 公开结果，不展示狼人刀人、女巫救药、守卫保护等私人信息。

**方法来源**

不完全信息决策、部分可观察博弈、社会推理游戏复盘。

**WolfLens 适配**

白天展示发言和投票；夜晚展示公开结果；阶段牌桌状态随阶段推进更新。

**当前边界**

UI 层已有 visible_events 防线，但完整报告的 `run_from_events` 仍默认使用整局修正事件。最终复盘可以使用 `all_events`，但若做“当时视角建议”，后续需要显式传入 `visible_events` 并标记 hindsight。

## 3. 可视化修正模块

**解决的问题**

模型解析不可能一次全对。狼人杀日志里玩家名、口语化发言、票型、死亡结果都容易误抽，用户需要低成本修正。

**当前实现**

- 阶段导航
- 圆环玩家图 / 阶段牌桌图
- 发言流
- 投票区
- 公开结果
- 改名同步
- 事件编辑面板

**亮点**

Human-in-the-loop：模型先抽取，用户再校准，不把模型解析直接当事实。

**方法来源**

人机协同、HITL、可解释决策辅助。

**WolfLens 适配**

玩家名、票型、夜死、放逐、阶段信息都可以被修正；玩家改名会同步进入 `GameConfig.players`、`hidden_roles`、事件 `actor` 和 `target`，但不会污染原文 `content` / `source_text`。

**当前边界**

Streamlit 交互限制较多，SVG 节点不能稳定直接点击，因此目前通过贴近元素的按钮 / 卡片进入编辑。UI 仍需继续简洁化和稳定化。

## 4. Player Evidence Bundle 模块

**解决的问题**

如果只把全局局势交给 LLM，不同玩家建议很容易变成换名字模板，例如所有存活玩家都写成“站边太快、理由不清”。

**当前实现**

`AgentHarness._build_player_contexts` 为每个玩家构造 `player_context`，包含：

- `key_speeches`
- `vote_actions`
- `received_votes`
- `claims`
- `pressure_events`
- `alignment_shifts`
- `conflicts`
- `public_results_related`
- `evidence_ids`
- `counter_evidence_ids`
- `focus_type`
- `unresolved_question`

**亮点**

每个玩家先形成独立证据包，再生成个人建议。这样建议能围绕该玩家自己的发言、投票、受压、死亡或出局结果，而不是只围绕全局冲突。

**方法来源**

case-based reasoning、evidence-grounded generation、信息分解。

**WolfLens 适配**

把狼人杀里的发言、落票、站边、受压、死亡、放逐、对跳等行为转成玩家级 evidence bundle。

**当前边界**

`focus_type` 仍是启发式规则，不是训练分类器。复杂局里多个玩家可能共享相似 focus，需要后续评测集继续校准。

## 5. DeepSeek 双 Agent 输出模块

**解决的问题**

本地模板输出容易生硬、重复、不像真实狼人杀复盘者；但把整份报告交给一个大模型又容易新增事实、丢证据边界。

**当前实现**

- `ReasoningAgent`：证据约束推理。
- `AlignmentAgent`：自然复盘口吻改写。
- `StyleCritic` / `DiversityCritic`：检查模板味、重复、无证据新增。
- `AgentHarness`：受控调用双 Agent，并记录 trace。

**亮点**

推理和表达分离。ReasoningAgent 只处理 evidence-grounded structured claims；AlignmentAgent 只改写自然语言，不允许新增玩家、事实或 evidence_id。

**方法来源**

ReAct 的受控工具思想、LLM judge / critic、自评重写、structured generation。

**WolfLens 适配**

所有建议必须基于 `evidence_ids` 和 `player_context`。输出页显示 DeepSeek 是否调用、fallback reason、token usage、latency 和 `card_ids_used`。

**当前边界**

LLM live 调用依赖 API key；无 key 时 fallback。ReasoningAgent 默认可关闭以降低成本，复杂局可通过环境变量开启。

## 6. Human Feedback Alignment 模块

**解决的问题**

用户觉得建议不自然、不符合自己的复盘习惯时，点赞 / 点踩太粗。狼人杀复盘更需要细粒度修改，比如“不要直接定狼，先给追问问题”。

**当前实现**

- 用户直接编辑个人建议。
- 可选择原因：太模板化、太强硬、证据不足、不像我的复盘习惯等。
- 可选择仅本局使用或记住这种改法。
- 当前局立即显示用户修正版。
- opt-in 后写入本地反馈记忆。

**亮点**

细粒度文本反馈，比整体反馈更适合长文本复盘。

**方法来源**

RLHF、fine-grained feedback、Reflexion 语言反馈记忆。

**WolfLens 适配**

用户改的是复盘建议，不是模型参数，不是身份事实。反馈只作为表达偏好或修正规则。

**当前边界**

不是 RLHF / DPO / fine-tuning，不改变模型权重。团队建议和总结建议已有 schema 支持，但 UI 细节仍可继续统一。

## 7. ERPM 记忆模块

**全称**

Evidence-grounded Reflective Preference Memory，证据约束反思型偏好记忆。

**解决的问题**

普通记忆只是保存用户文本，难以解释系统到底学到了什么。ERPM 把用户修改提炼成可追溯、可检索、可撤回的 Preference Reflection Card。

**当前实现**

- Preference Reflection Card
- `PreferenceDistiller`
- `PreferenceRetriever`
- `PreferenceEffectTracker`
- 表达偏好 / ERPM 管理页

**亮点**

- 用户改写建议后，系统提炼偏好反思卡。
- 记录适用场景、edit_delta、prefer / avoid、evidence_guard。
- 后续相似场景检索使用。
- 偏好只影响表达，不改变 `evidence_ids`、`risk_level`、身份判断和 `visible_events`。

**方法来源**

- Reflexion：verbal feedback memory。
- MemGPT：分层记忆。
- Generative Agents：observation / reflection / retrieval。
- Case-based reasoning：相似案例复用。
- DPO / RLHF：偏好思想，但不采用训练式路线。

**WolfLens 适配**

把用户对狼人杀复盘建议的修改转成偏好反思，绑定 `focus_type`、`player_context` 和 evidence guard；支持可撤回、可禁用、可删除。

**当前边界**

规则检索，不是向量检索；缺少大规模用户反馈评测；目前是项目级创新亮点，不是成熟论文贡献。

## 8. 记忆库与玩家画像模块

**解决的问题**

熟人局和社群局里玩家反复出现，但跨局复盘时很难沉淀“这个人经常怎么发言、怎么投票、怎么站边”。

**当前实现**

- Game Memory
- Player Profile Memory
- Preference Memory
- Feedback Log
- `memory_store.py`
- `player_memory_profile.py`

**亮点**

玩家画像只基于可观察行为，不推断现实人格。样本不足时提示“样本不足，暂不形成稳定画像”。

**方法来源**

agent memory、long-term user modeling、可解释画像。

**WolfLens 适配**

围绕发言活跃度、投票方式、站边一致性、证据偏好等游戏行为聚合。历史画像只作为复盘参考，不直接改变本局身份风险或身份判断。

**当前边界**

少于 3 局提示样本不足；同名合并仍是精确匹配；画像只是游戏风格，不是性格判断。

## 9. Evaluation / Harness 模块

**解决的问题**

功能多并不等于可展示。项目需要证明：不会崩、不偷看未来、不丢证据、不全是模板。

**当前实现**

- `pytest`
- fallback harness
- `template_score`
- `diversity_score`
- `evidence_preservation_rate`
- `preference_hit_rate`
- `overfit_warning_count`

**亮点**

不仅做功能，也给出最小可验证指标。

**方法来源**

agent evaluation、human preference evaluation、robustness testing。

**WolfLens 适配**

指标关注狼人杀复盘的核心质量：建议差异度、证据保留率、偏好命中率和过拟合警告。

**当前边界**

还缺真实用户实验、baseline 和更系统的数据集评估。

