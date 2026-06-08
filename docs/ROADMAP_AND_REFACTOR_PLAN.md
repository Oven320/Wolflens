# WolfLens Roadmap 与减法重构计划

本文回答一个关键问题：当前 WolfLens 是否需要先做减法，再作为项目材料提交？

结论：**需要做叙事和界面层面的减法；暂时不建议大规模删除代码。**

WolfLens 当前已经有 parser、阶段可视化、事件修正、报告、记忆库、ToM、策略生成、反事实和多种 agent/analyzer 名称。作为工程探索这是正常演进；但作为项目展示，如果把所有模块都平铺出来，会显得主线不清晰，甚至让人误以为项目在做复杂 autonomous agent，而不是一个阶段化复盘工具。

更稳的包装方式是：

> WolfLens 是一个 LLM-assisted structured review pipeline。核心是阶段化事件、visible_events、可视化修正、证据链报告和可选本地记忆库。

## 1. 当前是否存在 agent 架构过度复杂的问题？

存在，主要体现在“概念层”和“展示层”，而不是主流程完全不可用。

### 过度复杂的表现

- README 和旧架构文档中 agent/analyzer 名称很多：Situation Router、ToM Engine、Strategy Generator、Good/Wolf Strategist、Consistency Critic、Advice Writer 等。
- `pipeline.py` 的 `run_from_events` 串联了较多模块，虽然每个模块大多是轻量规则或模板，但材料中容易被理解成重型多智能体系统。
- ToM、长期记忆、风格画像、SFT 实验、React 原型等方向并列出现，容易压过“阶段化复盘”主线。
- UI 曾经追求强视觉原型，导致 HTML/CSS、SVG 和 Streamlit 状态管理复杂度上升。

### 目前不宜夸大的点

- 当前不是多个 LLM 玩家互相模拟辩论。
- 当前不是成熟的身份预测器。
- 当前不是论文级 deception detection 系统。
- 当前记忆库不是自动学习长期人格，而是用户主动保存后的本地游戏风格/策略画像。
- 当前 LLM 主要是可选增强；无 API key 时仍走本地规则 fallback。

## 2. 哪些模块是必要的？

这些模块支撑 WolfLens 的核心价值，应保留并优先稳定。

### 必要主链路

```text
输入文本
  -> GameParser / parse_only
  -> GameEvent / GameConfig
  -> phase_normalizer / visible_events
  -> 可视化修正
  -> corrected_config + corrected_events
  -> run_from_events
  -> evidence/report/styled output
```

### 必要模块清单

- `wolflens/schema.py`：唯一核心数据结构来源。
- `wolflens/parser.py`：自然语言、YAML、CSV 解析。
- `wolflens/phase_normalizer.py`：阶段识别。
- `wolflens/player_state.py`：死亡、放逐、阶段状态。
- `wolflens/rule_agent.py`：基础规则检查。
- `wolflens/state_tracker.py`：公共状态追踪。
- `wolflens/pipeline.py`：主流程编排。
- `wolflens/evidence_builder.py`：证据卡。
- `wolflens/report_writer.py`：报告结构。
- `wolflens/style_realizer.py`：狼人杀自然话术。
- `app.py` / `wolflens/ui_components.py`：三步 UI、修正页、输出页。
- `wolflens/memory_store.py` / `wolflens/player_memory_profile.py`：可选本地记忆库。
- `wolflens/feedback_store.py`：可选的人类反馈记忆，记录用户对建议的修正偏好。

## 3. 哪些模块可以暂缓？

这些模块可以保留代码，但不建议在提交材料中放到核心位置。

- 复杂 ToM 讲法：保留“玩家理解层级/策略影响评估”，不要包装成心理模拟。
- 多 agent 术语：可以改称“分析器”或“辅助模块”。
- 反事实模拟：作为轻量定性推演，不要强调胜率或 rollout。
- SFT / adapter 实验：除非本轮材料专门讲训练，否则建议放到附录或不展示。
- React `frontend/` 原型：若没有接入真实 pipeline，材料中只能说是 UI 原型探索。
- 大规模 benchmark：当前 eval cases 可作为回归评测，不要声称全面评估。

## 4. 哪些地方为了演示效果写得太重？

- UI 视觉层曾经尝试高度复刻产品图，带来 SVG、HTML、CSS、Streamlit 交互混杂的问题。
- 输出页同时承载三张建议卡、详情面板、诊断信息、保存记忆入口，容易让用户第一屏信息过多。
- `pipeline.py` 的模块串联很多，但部分结果只用于输出润色或诊断；后续可考虑把“核心报告链”和“增强分析链”分开。
- README 的 roadmap 很长，容易让读者误以为所有版本能力都同等成熟。

## 5. 是否需要在提交材料前做减法？

建议做。这里的“减法”优先是产品叙事和默认界面减法，而不是删除所有代码。

### 推荐减法方向

1. 项目定位统一为“狼人杀阶段化复盘工具”。
2. 默认展示只讲三步：输入、可视化修正、输出。
3. 把 agent 命名从核心介绍中降级为“分析器/辅助模块”。
4. 把 ToM 说成“游戏内理解层级评估”，不说现实心理画像。
5. 把记忆库说成“主动保存后的本地历史复盘”，不说自动学习人格。
6. 把反事实说成“定性路线提示”，不说准确胜率。
7. 把 React 原型、SFT 实验、复杂 benchmark 放入后续计划。

## P0：必须修，否则不能交

- 主流程不能崩：输入、可视化修正、输出都必须走通。
- 输出页不能出现“分析失败”。
- HTML / SVG 源码不能暴露到页面。
- `visible_events` 不能偷看未来；较早阶段不能被未来死亡、未来投票、未来发言污染。
- 玩家改名和事件修正必须影响最终输出。
- 非法 actor / target 必须容错为 unknown / needs_review，不能让报告失败。
- README 必须讲清楚怎么运行：`pip install -r requirements.txt`、`streamlit run app.py`、`pytest`。
- 无 API key 时必须可用。
- 记忆库必须 opt-in 保存，默认不上传、不保存。
- 输出建议的用户修正版必须能在当前局即时生效；opt-in 才写入反馈记忆。

## P1：建议修，提高完成度

- 第二页 UI 更简洁，减少诊断信息对普通用户的干扰。
- 发言、投票、公开结果分区稳定，减少箭头和关系图噪音。
- 记忆库保留手动保存按钮，并明确提示本地持久化。
- 增加一个最小 demo 样例，保证老师可以 1 分钟看到完整流程。
- 增加截图说明：输入页、可视化修正页、输出页、证据详情。
- README 改写为“项目说明 + 快速运行 + 核心设计”，减少长 roadmap 对主线的干扰。
- 把玩家风险、关键证据和画像修正接入同一套反馈 schema。
- 输出层使用受控 ReviewAgent：Reasoning Agent 只做证据约束推理，Alignment Agent 只做自然话术和反馈偏好对齐。

## P2：可以以后做

- 多局玩家游戏风格/策略画像更细。
- 更复杂的怀疑图谱和阵营立场变化。
- 自动对局质量评分。
- 多模型解析/报告对比。
- 更完整 benchmark 和公开数据 adapter。
- 反事实模拟增强或 Monte Carlo rollout。
- React 前端正式接入 Python API。
- 把 opt-in 反馈总结成更稳定的用户表达偏好，但仍不做模型训练。
- 成本感知 LLM routing：简单局只用本地输出，复杂局启用 Reasoning Agent，高质量模型只用于证据判断。

## DeepSeek / LLM 接入的减法原则

本项目不建议改成复杂 autonomous agent。当前更适合的包装是：

```text
本地结构化复盘流水线
  -> 可选 Reasoning Agent 做证据约束推理
  -> 可选 Alignment Agent 做人类话术和偏好对齐
  -> 用户反馈只影响表达偏好，不训练模型参数
```

提交材料时不要夸大为“系统会自动学习玩家风格”或“模型会被训练”。更准确的说法是：用户修正会形成本地反馈记忆，后续作为 style hints 影响建议措辞、断言强度和建议排序；证据链始终优先。

## 最小改进路线（最多 4 步）

1. **稳定主流程**：跑通输入、修正、输出、保存记忆；确认无 HTML 裸露、无分析失败、pytest 通过。
2. **收敛文档叙事**：README 和展示材料统一成“阶段化复盘工具”，弱化复杂 agent 术语。
3. **强化 visible_events 测试**：补充早期阶段不读取未来事件、夜晚只展示公开结果、修正后报告使用 corrected events 的回归测试。
4. **准备演示样例**：挑一个 6/9 人局短文本，能展示解析、修正、输出证据链和手动保存，避免现场依赖 API key。

## Human Feedback Learning 的边界

推荐在材料中这样讲：

```text
WolfLens 支持人类反馈闭环：用户不仅能修正事件，也能修正建议本身。
这些修正默认只作用当前局；只有用户勾选“记住这种改法”，系统才把它保存为本地反馈记忆。
反馈会被当成表达偏好和修正规则，不会被说成模型训练。
```

不建议说：

- “模型会自动学习玩家风格”；
- “系统被用户反馈训练了”；
- “一次用户反馈会变成长期真理”；
- “反馈记忆会直接改变身份判断”。

## 给夏令营老师看的项目介绍版本

我做 WolfLens，是因为狼人杀复盘其实很难：一局里发言、投票、夜晚死亡和身份声明混在长文本里，赛后又很容易用已经知道的结果去评价过去决策。普通 LLM 可以总结文本，但经常直接给结论，缺少“这句话来自哪一轮、谁说的、当时玩家能看到什么”的证据链。

WolfLens 尝试把狼人杀复盘做成一个阶段化工具：用户粘贴对局文本，系统先抽取玩家、阶段、发言、投票和公开结果；然后在可视化修正页按天/夜检查解析是否正确，可以改玩家名和事件；最后生成基于证据的复盘建议。项目强调 `visible_events`，即当前阶段只能使用当前及之前公开信息，避免偷看未来。它也保留本地记忆库，但只总结玩家的游戏风格/策略画像，不推断现实人格。

这个项目和 LLM、多智能体、不完全信息博弈、Theory of Mind 有关，但我没有把它做成多个 AI 玩家互相表演，而是做成“LLM 辅助的结构化复盘流水线”。下一步我想继续减少复杂度，强化阶段隔离测试、解析鲁棒性和演示样例，让它更像一个真正能帮助玩家复盘的工具。

## 不建议在材料中夸大的点

- 不说“自动判断谁一定是狼”。
- 不说“完整多智能体狼人杀系统”。
- 不说“真实心理画像”或“人格分析”。
- 不说“论文级欺骗检测”。
- 不说“长期记忆会直接提升本局身份判断”。
- 不说“反事实推演有准确胜率”。

## 建议材料中的一句话定位

> WolfLens 是一个本地优先的狼人杀阶段化复盘工具：它把对局文本转成可修正的事件时间线，并基于当时可见信息生成可追溯的证据链建议。
