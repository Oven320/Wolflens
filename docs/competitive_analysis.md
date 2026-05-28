# 竞品与相关项目分析

WolfLens v0.3 的差异化不是“再做一个 AI 狼人杀游戏”，而是做 **不完整日志输入 -> 结构化证据 -> 一屏结论 -> 证据链展开** 的复盘工具。

## 1. Werewolf Arena

- 定位：用狼人杀评估 LLM 的社会推理能力。Google 的 werewolf_arena repo 说明其目标是通过 Werewolf 评估 LLM social reasoning；论文 Werewolf Arena: A Case Study in LLM Evaluation via Social Deduction 也明确偏 benchmark。
- 差异：Werewolf Arena 偏 benchmark/self-play，关注模型表现；WolfLens 偏玩家复盘工具，接受不完整自然语言日志，输出证据链和建议。
- 参考：https://github.com/google/werewolf_arena ，https://arxiv.org/abs/2407.13943

## 2. AvalonBench / Avalon-LLM

- 定位：阿瓦隆环境、规则 bot、ReAct-style LLM agents、Strategist。AvalonBench 论文把 Avalon 作为 LLM self-play 和 agent framework test-bed。
- 差异：AvalonBench 偏研究环境和 Agent 对战；WolfLens 偏从不完整对局日志生成复盘，不要求完整环境或自动对战。
- 参考：https://arxiv.org/abs/2310.05036

## 3. Mafia Arena

- 定位：LLM 在 Mafia 中互相对战的 arena/leaderboard，评估 deception、deduction、strategic reasoning。
- 差异：Mafia Arena 是模型 arena；WolfLens 是 replay analyst，服务玩家、主播、社群管理员、运营者和 AI bot 开发者。
- 参考：https://mafia-arena.com/

## 4. LLMWereWolf

- 定位：AI-powered Werewolf game，包含完整狼人杀规则、多模型、TUI 和人类玩家入口。
- 差异：LLMWereWolf 偏 playable game；WolfLens 偏 after-game / mid-game analysis，不尝试替代游戏房间。
- 参考：https://pypi.org/project/llm-werewolf/

## 5. Werewolf-Agents / LLM Mafia Game / autogen-werewolf

- 定位：多 Agent 自动玩局、模拟发言、投票和阵营行为。
- 差异：这些项目偏模拟器；WolfLens 偏证据链复盘、缺失信息提示和反事实分析。

## 6. WolfLens 的差异化

- 输入是不完整自然语言对局文本，而不是完整机器日志。
- 自动结构化玩家、角色、事件、投票和死亡。
- 缺失信息不阻断推理，而是生成假设和可信度提示。
- 默认先输出关键结论，不平铺所有 Agent 结果。
- 支持证据链展开，所有判断尽量引用 event/evidence id。
- local-first，不默认上传和保存用户数据。
- 面向普通玩家、主播、社群管理员、游戏运营者和 AI bot 开发者。

## 设计结论

WolfLens 应避免和 playable game / self-play benchmark 正面竞争。更清晰的路线是成为 replay intelligence layer：

```text
messy game text -> structured replay -> compact conclusion -> evidence drilldown -> evaluation hooks
```
