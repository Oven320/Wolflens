# WolfLens v0.4-beta 架构

v0.4-beta 的目标是把 WolfLens 从“分析报告生成器”改成“狼人杀复盘教练”。

## 产品主线

WolfLens 不直接告诉用户“谁一定是狼”，而是基于公共信息、用户身份视角和玩家心智画像，帮助用户看清：

- 当前主线矛盾是什么
- 每个玩家现在更像站哪边
- 谁在推动票型，谁在观望，谁在保留回退空间
- 用户下一步可以怎么说、怎么问、怎么投
- 用户过去哪一步说太满、站太死、忽略票型或高估别人理解能力

## Pipeline

```text
User Text + UserPerspective + ToM Settings
  -> InputNormalizer
  -> GameParserAgent
  -> MissingInfoAgent + AssumptionManager
  -> RuleAgent + StateTracker
  -> SpeechSignalAgent + BeliefTrackerAgent
  -> EvidenceBuilder
  -> SituationRouter
  -> ConflictFrameAgent
  -> StanceInterpreterAgent
  -> QuestionGeneratorAgent
  -> CandidateStrategyGenerator
  -> ToMEngine
  -> AdviceWriterAgent
  -> ConsistencyCriticAgent
  -> Coach-first Streamlit UI
```

## 新增结构

- `UserPerspective`：用户自己的玩家编号、阵营、身份、已知队友和已知身份。
- `KnownRole`：已知或推测身份。
- `ConflictFrame`：主线冲突、两侧玩家、中立玩家、待复查玩家。
- `PlayerPublicState`：每个玩家公共信息下的状态、立场、动作、关注原因和建议追问。
- `PlayerAdvice`：当前处境、最该补的一句话、最不该说的话、候选策略和 ToM 影响。

## 新增 Agent

| Agent | 可选 LLM | fallback |
|---|---:|---|
| ConflictFrameAgent | 是 | claims/votes/speech 规则 |
| StanceInterpreterAgent | 是 | 行为标签、发言信号和票型规则 |
| QuestionGeneratorAgent | 是 | 具体狼人杀追问模板 |
| AdviceWriterAgent | 是 | 复盘教练话术模板 |
| ConsistencyCriticAgent | 是 | 可靠性矛盾、定罪语言和重复追问规则 |

`ToMEngine` 仍是规则评估层，不做多玩家 LLM 自由辩论。

## UI 信息层级

主界面只保留四块：

1. 一眼复盘
2. 场上玩家状态
3. 选择玩家查看建议
4. 复盘详情

局面识别、selected analyzers、missing info flags、raw evidence 和 LLM 状态被放到底部“系统诊断信息”折叠区。

## 为什么不是重型多玩家 LLM 模拟

WolfLens 当前设计是：

```text
游戏任务拆解 + 多分析器协作 + 玩家 ToM 心智画像评估层
```

不采用 12 个 LLM 玩家互相辩论，原因是：

- 成本高
- 输出不稳定
- 难评测
- 容易变成表演而不是复盘

轻量 Agent 只负责冲突识别、立场解释、追问生成、ToM 解读、建议改写和一致性检查。所有 Agent 都有本地 fallback。
