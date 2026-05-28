# WolfLens 调研笔记

WolfLens 的定位不是“让 LLM 玩一局狼人杀”，而是把社交推理游戏的对局日志转成可审计的状态、证据链、信念变化和反事实路线。下面按相关研究方向整理：研究问题、方法核心、对 WolfLens 的启发、v0.1 采用情况与未来扩展。

## 1. Werewolf Arena: LLM evaluation via social deduction

- 研究问题：狼人杀这类游戏同时考验语言理解、隐藏身份推理、欺骗、联盟、长期策略与 Theory of Mind，适合作为 LLM agent benchmark。
- 方法核心：用 Werewolf/Arena 式环境让多个 LLM agent 扮演不同身份，观察发言、投票、阵营胜率、推理质量和合作/欺骗行为。
- 对 WolfLens 的启发：Arena 类工作证明“社交推理”比普通问答更接近多智能体真实交互；但 benchmark 产物通常偏 self-play 和胜负指标，用户很难拿它复盘一局真实游戏。
- v0.1 是否采用：采用“多 agent 分工”和“公开信息视角”思想，不做自动对战。
- 未来扩展：可把 WolfLens 输出的 replay state 接入 self-play agent，用复盘报告反哺策略库。

## 2. AvalonBench: evaluating LLMs playing Avalon

- 研究问题：阿瓦隆比狼人杀更强调队伍提名、任务成功/失败、梅林隐藏和刺杀，能评估 LLM 的长期信念更新和阵营协作。
- 方法核心：构造 Avalon 环境与指标，评估 LLM 在隐信息、联盟判断、发言策略中的表现。
- 对 WolfLens 的启发：社交推理游戏不是一个规则集；工具应把 GameConfig、GameEvent、RuleAgent 抽象出来，未来支持 Avalon/Mafia/Blood on the Clocktower 的简化规则。
- v0.1 是否采用：采用抽象事件 schema，不绑定狼人杀完整技能。
- 未来扩展：增加 Avalon 的 team proposal、quest result、assassination event 类型。

## 3. Language Agents with Reinforcement Learning for Strategic Play in the Werewolf Game

- 研究问题：语言 agent 如何在狼人杀中通过强化学习或策略优化学习更强的发言和投票行为。
- 方法核心：把自然语言行为与游戏反馈连接起来，让 agent 在多轮局势中优化策略。
- 对 WolfLens 的启发：策略建议不能只看单句发言；要把状态、票型、死亡和身份声明放到同一条证据链里。
- v0.1 是否采用：不做 RL 训练，只保留 strategy agent 接口和证据引用。
- 未来扩展：把复盘中的 turning_points 与 counterfactual routes 作为训练样本或 reward shaping 素材。

## 4. STRATEGIST: strategic skill learning via bi-level tree search / MCTS

- 研究问题：LLM 如何获得可迁移的战略技能，而不是每次只靠 prompt 即兴发挥。
- 方法核心：用树搜索、反思和策略抽象在“行动选择”和“策略学习”两个层次上迭代。
- 对 WolfLens 的启发：反事实推演不应直接宣称准确胜率；更合适的是生成多条可解释路线，并逐步升级到 rollout/MCTS。
- v0.1 是否采用：实现轻量启发式 CounterfactualSimulator，只输出 low/medium/high。
- 未来扩展：引入 Monte Carlo rollout、局面价值函数和 bi-level strategy library。

## 5. ReAct: reasoning + acting

- 研究问题：语言模型如何把推理步骤和外部行动交错起来，避免只生成静态答案。
- 方法核心：Reasoning trace + Action + Observation 的循环。
- 对 WolfLens 的启发：复盘也应分成 parse、validate、track、analyze、review 多步，每步产生结构化 observation。
- v0.1 是否采用：pipeline 中每个 Agent 都有明确输入输出；报告引用 evidence_id。
- 未来扩展：让 Agent 在发现信息缺口时提出澄清问题或请求更多日志。

## 6. Reflexion: verbal reinforcement learning and episodic memory

- 研究问题：LLM agent 如何通过自然语言反思记住失败经验，并在后续任务改进。
- 方法核心：把失败原因、策略总结、episodic memory 写成可检索文本，供下次行动使用。
- 对 WolfLens 的启发：复盘报告中的 turning_points、risks、countermeasures 可以成为后续 memory。
- v0.1 是否采用：不保存用户输入，不启用长期记忆；只在报告里输出反思性结论。
- 未来扩展：本地 memory store、玩家风格建模、策略库复用。

## 7. Generative Agents: memory, reflection, planning

- 研究问题：如何让 agent 在模拟社会中表现出连续记忆、反思和计划。
- 方法核心：memory stream、reflection、planning 三层机制。
- 对 WolfLens 的启发：社交推理复盘需要时间线和记忆流，而不是孤立句子分类。
- v0.1 是否采用：StateTracker 维护 timeline、claims、votes、deaths。
- 未来扩展：引入 player memory、局间风格迁移、按时间窗口检索证据。

## 8. AutoGen / CAMEL / AgentVerse: multi-agent collaboration

- 研究问题：多个 LLM/工具 agent 如何协作完成复杂任务。
- 方法核心：角色分工、消息协议、群聊/审查机制、任务分解。
- 对 WolfLens 的启发：RuleAgent 不应由 LLM 幻觉判断；SpeechAnalyst 可以使用 LLM；MetaReviewer 负责一致性检查。
- v0.1 是否采用：Hybrid Rule-Guided Multi-Agent Review Architecture。
- 未来扩展：让 agents 可插拔，支持模型路由、专家 agent 和 reviewer voting。

## 9. LLM deception / Mafia / social deduction / trust / Theory of Mind

- 研究问题：LLM 是否能理解欺骗、信任、阵营视角和他人信念；以及如何避免把现实欺骗能力泛化到危险场景。
- 方法核心：Mafia/Werewolf/Avalon 环境、ToM 测试、信任估计、欺骗检测与安全边界。
- 对 WolfLens 的启发：狼队策略分析必须限定在游戏场景，并给出好人侧 countermeasures。
- v0.1 是否采用：WerewolfStrategistAgent 输出 safety_note 和 countermeasures，不服务现实欺骗。
- 未来扩展：更细的 perspective slip、trust calibration、玩家视角隔离和安全策略。

## 10. LLM routing / aggregation: performance-cost-aware routing

- 研究问题：不同模型在成本、速度、质量上差异明显，如何动态选择模型或聚合多个模型。
- 方法核心：router 根据任务难度、预算、置信度选择小模型/大模型；aggregator/reviewer 做一致性检查。
- 对 WolfLens 的启发：规则任务用 deterministic core，社交语言任务才调用 LLM；高风险结论交给 MetaReviewer。
- v0.1 是否采用：无 API key 时 fallback；LLM 只用于 SpeechAnalyst。
- 未来扩展：v0.5 加入 performance-cost-aware agent routing、多模型聚合与 reviewer consistency check。

## 参考线索

- ReAct: Synergizing Reasoning and Acting in Language Models.
- Reflexion: Language Agents with Verbal Reinforcement Learning.
- Generative Agents: Interactive Simulacra of Human Behavior.
- AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation.
- CAMEL: Communicative Agents for Mind Exploration of Large Language Model Society.
- AgentVerse: Facilitating Multi-Agent Collaboration and Exploring Emergent Behaviors.
- Werewolf Arena、AvalonBench、LLM Werewolf RL、STRATEGIST 等社交推理与战略学习工作。

# v0.2 补充调研：信息缺失下的复盘与人类可读报告

## 1. 为什么社交推理游戏适合研究 LLM 多智能体

社交推理游戏是一个非常紧凑的多智能体研究环境：

- **部分可观测**：每个玩家只看到公共发言、投票和少量技能结果。
- **隐藏身份**：真实状态和公共叙事不一致，迫使 agent 做信念更新。
- **欺骗与识别欺骗**：狼人/Mafia 阵营需要伪装，好人阵营需要识别不一致。
- **战略沟通**：发言不是普通文本，而是会改变他人信念和投票的行动。
- **长程记忆**：Day 1 的站边、投票和发言会影响 Day 3 的可信度。
- **合作与背叛**：同阵营合作、倒钩、切割、带节奏都需要 Theory of Mind。

Werewolf Arena 和 AvalonBench 这类工作把这些特性用于 benchmark，而 WolfLens 更关注把真实或模拟对局复盘成可读证据链。

## 2. 为什么 WolfLens 要做“信息缺失下仍可推理”

真实世界的对局文本通常不完整：玩家不会逐字记录所有发言，主播可能只写关键冲突，社群管理员可能只有投票和出局结果。如果要求输入完整状态，工具会变成开发者玩具。

WolfLens v0.2 的原则是：

- 不因为 important/optional 缺失而停止分析。
- 明确告诉用户缺了什么。
- 把缺失信息转成可读假设。
- 把结论写成倾向，而不是绝对身份判断。

这和 explainable AI / human-centered AI 的思路一致：系统可信度不只来自“给答案”，也来自“知道自己不知道什么”。

## 3. 为什么报告要面向人，而不是输出 YAML

YAML 对开发者有价值，但普通玩家、主播、社群管理员和运营者真正需要的是：

- 当前局势概览。
- 缺失信息提示。
- 身份倾向表。
- 关键矛盾和证据链。
- 下一步复查建议。
- 反事实讨论素材。

因此 v0.2 把 YAML/JSON 移到“高级结构化数据”视图，默认输出本地化自然语言报告。这个设计也受 human-centered AI 的启发：解释应服务用户决策，而不是展示模型内部格式。

## 4. 相关研究如何启发 v0.2

- **Werewolf Arena**：启发 WolfLens 把发言、投票、隐藏身份和阵营目标放在同一复盘框架中，但 WolfLens 不以胜率 benchmark 为第一目标。
- **AvalonBench**：说明 Avalon 等游戏同样需要 ReAct-style agent 和队伍/任务事件；因此 v0.2 保持 GameEvent 抽象，未来可扩展阵营任务制游戏。
- **Language Agents with RL for Werewolf**：启发策略语言 agent 的训练方向；v0.2 暂不训练，只输出可作为未来训练样本的 turning points 和建议。
- **STRATEGIST / tree search**：启发反事实推演的未来路线；v0.2 只做定性路线，不伪造胜率。
- **ReAct / Reflexion / Generative Agents**：分别启发分步 pipeline、复盘反思和记忆接口。v0.2 的 MissingInfoAgent 与 AssumptionManager 可以看作“观察缺口”和“反思约束”的工程化版本。
- **LLM routing / aggregation**：启发未来按任务复杂度选择模型。v0.2 已经把规则任务、语言任务和报告任务拆开，为 v0.5 的成本感知路由做准备。
- **Human-centered AI / explainable AI**：启发报告中的不确定性表达、证据引用和缺失信息提示。WolfLens 的目标不是显得“很确定”，而是在不完整信息下保持可审计。
