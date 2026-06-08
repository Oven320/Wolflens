# WolfLens Demo Cases

本目录用于整理当前最适合展示 WolfLens 项目亮点的 demo。所有 demo 都应走真实 pipeline 或明确标注为说明材料，不应在 UI 中硬编码结论。

## 推荐展示顺序

1. `phase_visibility_demo_case.md`  
   展示为什么狼人杀复盘不能偷看未来，以及 WolfLens 如何用阶段可见信息约束当前页面。

2. `evidence_bundle_demo_case.md`  
   展示为什么个人建议不能只给 LLM 全局信息，以及 Player Evidence Bundle 如何减少“换名字模板”。

3. `erpm_demo_case.md`  
   展示用户直接改写建议后，WolfLens 如何提炼 Preference Reflection Card，并在后续相似场景中适配表达。

## 当前 demo 边界

- Demo 目标是展示工作流，不是证明 WolfLens 能准确猜狼。
- 如果用示例数据，必须说明它只是演示输入。
- Demo 中的玩家画像只能称为“游戏风格 / 策略画像”。
- 证据详情不是模型思维链，而是 event_id / evidence_id 可追溯信息。

## 展示话术

可以把 WolfLens 介绍为：

> 一个面向狼人杀复盘的 Human-in-the-loop Review Agent：它先把对局文本拆成阶段事件，允许用户校准，再基于玩家证据包生成复盘建议；用户还可以直接改建议，系统把改法保存为证据约束的偏好反思记忆。

