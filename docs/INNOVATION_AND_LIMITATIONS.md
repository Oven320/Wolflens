# WolfLens 创新边界与限制

本文用于说明 WolfLens 哪些部分来自已有方法，哪些属于狼人杀复盘场景适配，以及当前是否达到论文级贡献。

## 1. 已有方法迁移

WolfLens 借鉴了多类已有思想，但没有声称完整复现这些方法。

### ReAct / 受控工具工作流

WolfLens 借鉴的是“把复杂任务拆成步骤、状态和工具”的思想：先解析、再校验、再修正、再生成报告，而不是让一个 autonomous agent 自由行动。

### Reflexion / 语言反馈记忆

Reflexion 启发了“把反馈写成语言记忆，在下次任务中检索使用”。WolfLens 没有让 agent 根据任务分数自我反思，而是从用户改写复盘建议中提炼偏好反思。

### MemGPT / 分层记忆

MemGPT 启发了长期上下文和分层记忆管理。WolfLens 将记忆拆成 Game Memory、Player Profile Memory、Preference Memory、Feedback Log / Reasoning Trace Memory。

### Generative Agents / observation-reflection-retrieval

Generative Agents 启发了 observation、reflection、retrieval 的流程。WolfLens 中 observation 是用户编辑，reflection 是 Preference Reflection Card，retrieval 是按 `focus_type` 和上下文检索。

### HITL / 人类修正

Human-in-the-loop 是 WolfLens 的核心工程原则：解析结果、玩家名、事件、投票、死亡和输出建议都可以由用户修正。

### DPO / RLHF / 偏好对齐思想

WolfLens 借鉴“人类偏好能改善输出”的思想，但不训练 reward model，不做策略优化，也不 fine-tune 模型。当前是 inference-time preference memory。

### Werewolf LLM Agent / 社会推理游戏研究

Werewolf、Avalon、Mafia 等研究说明社交推理游戏适合作为 LLM 推理、欺骗识别、ToM 和多智能体互动测试场。WolfLens 的重点不是让 LLM 玩家对战，而是服务人类复盘者。

## 2. WolfLens 的场景适配

### visible_events 防止复盘偷看未来

狼人杀复盘必须回答“当时玩家能看到什么”。WolfLens 的阶段页和可视化修正层围绕 `visible_events` 设计，避免用未来死亡、后续发言和最终身份评价过去。

### Player Evidence Bundle 防止换名模板

系统为每个玩家构造独立证据包，包含发言、落票、收到的票、受压事件、冲突、公开结果、evidence_ids 和 focus_type。这样个人建议不再只根据“存活 / 死亡”套模板。

### 双 Agent：推理和表达分离

ReasoningAgent 只做证据约束推理，AlignmentAgent 只改写语言风格。这样可以明确限制：表达可以更自然，但不能新增玩家、事实或 evidence_id。

### ERPM：用户改写建议 -> 证据约束偏好反思卡

ERPM 把用户对复盘建议的修改提炼成 Preference Reflection Card，记录适用场景、edit_delta、prefer / avoid 和 evidence_guard。它不是保存一段文本，而是保存“在类似场景下怎样表达更好”。

### 偏好只影响表达，不污染身份判断

ERPM 的 evidence guard 明确限制：

- 不能新增 `evidence_id`；
- 不能改变 `risk_level`；
- 不能改变身份判断；
- 不能影响 `visible_events`；
- 不能写入玩家画像事实。

### 玩家画像限定为游戏风格 / 策略画像

WolfLens 只描述游戏内可观察行为，例如发言活跃度、投票方式、站边变化、证据偏好。不能推断现实人格、智商、恶意或心理动机。

## 3. 当前是否达到论文级贡献

结论：当前还不能直接说是成熟论文级贡献。

更诚实的定位是：

- 项目级创新亮点；
- 本科研究原型；
- workshop demo 潜力；
- human-in-the-loop agent prototype。

它有清晰问题意识，也有可运行工程和测试，但还缺系统实验来支撑论文主张。

## 4. 如果要发论文还缺什么

### 标准化复盘数据集

需要收集或构造多局狼人杀阶段片段，包含：

- 原始文本；
- 结构化事件标注；
- 阶段可见范围；
- 关键证据；
- 专家复盘建议；
- 用户改写建议。

### Baseline

至少需要比较：

- 普通 LLM 总结；
- 无 LLM 的规则报告；
- 无 Evidence Bundle 的 LLM 建议；
- 无 ERPM 的 Alignment；
- 完整 WolfLens。

### 消融实验

可以分别去掉：

- visible_events；
- Player Evidence Bundle；
- StyleCritic / DiversityCritic；
- ERPM retrieval；
- evidence guard。

### 用户实验

需要让真实玩家或复盘者使用系统，比较：

- 建议满意度；
- 修改率；
- 证据保留率；
- 是否更容易定位关键问题；
- ERPM 使用前后是否减少重复修改。

### 长期反馈日志

ERPM 需要证明“相似偏好会被正确检索并减少用户修改”，这需要多轮真实反馈数据，而不只是单次测试。

### DeepSeek / LLM 调用对比

需要记录不同模型在推理、表达、成本和延迟上的表现，评估双 Agent 架构是否比单模型直接总结更稳。

## 5. 不建议在材料中夸大的点

- 不说 WolfLens 能准确识别狼人。
- 不说它实现了完整自动对局 agent。
- 不说它完成 RLHF / DPO / fine-tuning。
- 不说 ERPM 是模型训练。
- 不说玩家画像是性格画像。
- 不说记忆库会直接提升身份判断准确率。
- 不说当前已经是成熟论文贡献。

## 6. 推荐表述

可以这样表述：

> WolfLens 是一个 Human-in-the-loop Werewolf Review Agent 原型。它把狼人杀复盘拆成阶段化事件、可见信息、人工修正、证据链报告和偏好记忆。项目的创新不在于让 LLM 自动玩狼人杀，而在于把不完全信息复盘、人类修正和证据约束偏好记忆结合成一个可运行工作流。

