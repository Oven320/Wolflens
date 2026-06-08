# WolfLens 阶段性总结

## 当前定位

WolfLens 当前最准确的定位是 **Human-in-the-loop Werewolf Review Agent**。

它不是自动狼人杀玩家，也不是普通 LLM 文本总结器，而是面向狼人杀复盘的证据约束、人类可修正、偏好可记忆的复盘 Agent 原型。

当前主线：

```text
自然语言对局文本
  -> 阶段化事件解析
  -> visible_events 防偷看未来
  -> 可视化人工修正
  -> 玩家 Evidence Bundle
  -> DeepSeek 双 Agent 复盘建议
  -> 用户直接修改建议
  -> ERPM 偏好反思记忆
  -> 后续相似建议表达适配
  -> 记忆库与玩家游戏风格画像
```

## 当前完成度

WolfLens 现在已经具备一条可运行的端到端演示链路：

- Streamlit 主应用可运行三步流程：输入、可视化修正、输出。
- 支持自然语言文本、文件上传、示例数据和板子配置。
- `parse_only` 可把对局文本拆成 `GameConfig`、`GameEvent` 和阶段时间线。
- 可视化修正页支持阶段导航、圆环牌桌、发言流、投票区、公开结果、玩家改名和事件编辑。
- 输出页支持三类建议卡、证据详情、DeepSeek / fallback trace、用户直接编辑建议。
- 支持无 API key 本地 fallback；配置 DeepSeek 后可启用 AlignmentAgent，复杂局可显式开启 ReasoningAgent。
- 支持本地记忆库：历史对局、玩家游戏风格/策略画像、表达偏好 / ERPM。
- 支持用户 opt-in 后将建议改写提炼为 Preference Reflection Card。
- 已有自动测试覆盖 parser 回归、UI helper、反馈记忆、ERPM、Alignment evidence guard、建议多样性等。

最近完整测试结果记录为：`pytest -q` 通过，`178 passed, 3 warnings`。警告主要来自依赖弃用提示。

## 当前最有价值的三个成果

### 1. 阶段可见信息约束

狼人杀复盘最大的风险之一是事后诸葛。WolfLens 在 UI 层明确使用阶段切片和 `visible_events` 思路：用户查看某个阶段时，只展示当前阶段及之前的公开可见事件。夜晚阶段默认只展示公开死亡 / 公开结果，不展示私人夜间行动。

这让项目不只是“总结整局”，而是开始接近“不完全信息决策复盘”。

### 2. 玩家证据包 + 双 Agent 自然建议

早期输出容易把不同玩家写成同一套模板。当前版本先构造每个玩家的 `player_context` / Player Evidence Bundle，再交给 ReviewAgent：

- ReasoningAgent 负责证据约束推理；
- AlignmentAgent 负责自然狼人杀复盘话术；
- StyleCritic / DiversityCritic 检查模板味、重复、无证据新增。

这种“推理和表达分离”的结构，比一个大模型直接写报告更容易守住事实边界。

### 3. ERPM 证据约束偏好记忆

ERPM: Evidence-grounded Reflective Preference Memory 是当前最有展示价值的记忆模块。用户可以直接改写建议；如果选择“记住这种改法”，系统会提炼出 Preference Reflection Card，记录适用场景、edit_delta、prefer / avoid 和 evidence_guard。

偏好只影响表达方式、追问顺序和断言强度，不改变 `evidence_ids`、`risk_level`、身份判断或 `visible_events`。

## 需要谨慎表述的点

- 不说 WolfLens 能自动判断谁一定是狼。
- 不说它完成了完整 autonomous multi-agent system。
- 不说它完成 RLHF、DPO 或 fine-tuning。
- 不说玩家画像是现实人格画像，只能说“游戏风格 / 策略画像”。
- 不说当前成果已经达到成熟论文级贡献。
- 不说记忆库会直接提高身份判断准确率。
- 不把证据详情称为模型思维链。

## 当前主要风险

- UI 层已有 `visible_events` 防线，但报告层 `run_from_events` 仍默认分析完整修正事件；如要输出“当时视角建议”，后续应由 A 线程显式传入 `visible_events`。
- 自然语言 parser 仍以规则 fallback 为主，复杂话术需要人工修正。
- ERPM 当前是规则检索，不是向量检索，偏好冲突管理仍较轻。
- React 前端仍是原型，不是当前真实 pipeline 入口。
- DeepSeek 成功调用依赖用户在启动 Streamlit 的同一个 shell 中配置环境变量。

## 后续改进路线

### P0：提交前必须稳定

- DeepSeek live smoke 成功，或明确显示 `no_api_key` / fallback reason。
- 输出页 trace 清楚展示 `reasoning_used`、`alignment_used`、`style_critic_used`、`fallback_used`、`card_ids_used`。
- README 能讲清楚怎么运行、怎么配置 DeepSeek、无 key 如何 fallback。
- 至少准备 3 个完整 demo case。
- HTML / SVG 源码不能裸露。
- 主流程不能崩；输出页不能出现“分析失败”。

### P1：短期增强

- 固定 3 个展示用 demo cases：阶段可见信息、Evidence Bundle、ERPM。
- 做 ERPM 前后对比截图。
- 偏好管理页进一步美化，展示“系统学到了什么”。
- 增加评估表格，展示 template_score / diversity_score / evidence_preservation_rate。
- 截图整理和 README 展示说明。
- 适度简化 UI，降低“模块太多”的观感。

### P2：科研扩展

- 构建小型复盘评测集。
- 做 baseline 对比：无 LLM / 无 ERPM / 无 Evidence Bundle / 完整 WolfLens。
- 做人类偏好实验，统计修改率、满意度、证据保留率。
- 引入向量检索和偏好冲突管理。
- 跨场景迁移到辩论复盘、会议复盘、策略类桌游复盘。
- 准备 workshop demo 或本科研究 poster。

