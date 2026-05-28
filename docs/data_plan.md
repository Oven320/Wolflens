# WolfLens v0.4-beta 数据计划

WolfLens 要更像真正的狼人杀复盘教练，不能只靠几条规则和短样例。后续最需要的是可复盘、可标注、可评测的数据，而不是一上来训练大模型。

## 1. 完整对局文本

理想数据应包含：

- 每一天每一轮发言
- 发言顺序
- 投票记录和归票/平票规则
- 夜晚死亡
- 身份声明、对跳、查杀、金水、银水、用药
- 最终身份和胜负
- 板子规则

用途：

- 训练和评估 GameParserAgent。
- 检查 RuleAgent / StateTracker 是否能还原公共状态。
- 评估 CounterfactualSimulator 是否能找到合理替代路线。

## 2. 专家复盘标注

每个关键行动最好有复盘标注：

- 当时视角下是否合理
- 上帝视角结果如何
- 主要问题类型：
  - 说太满
  - 站边太早
  - 跟票无理由
  - 视角泄露
  - 忽略票型
  - 高估他人理解能力
  - 低估他人警觉
- 更好的替代表达

用途：

- 评估 AdviceWriterAgent 是否像真人复盘。
- 评估 ConsistencyCriticAgent 是否能把“定罪”降级为“复查优先级”。
- 训练/调参 ToM evaluator 的误解风险判断。

## 3. 玩家画像数据

玩家画像可以先由用户手动设置，不强求自动学习：

- 玩家是否强势
- 是否经常跟票
- 是否擅长盘票型
- 是否容易被身份跳说服
- 是否喜欢倒钩/冲锋
- 是否习惯保留回退空间

用途：

- 构建 `PlayerMindState`。
- 让同一句发言在不同玩家眼中有不同解释。
- 支持“我是不是高估别人理解能力”的复盘。

## 4. 内部标准格式

建议把公共数据和自建数据都转换为：

```json
{
  "game_id": "...",
  "source": "...",
  "language": "zh/en/ja",
  "ruleset": "...",
  "players": ["P1", "P2"],
  "events": [],
  "speeches": [],
  "votes": [],
  "night_actions": [],
  "final_roles": {},
  "winner": "...",
  "license_note": "..."
}
```

路径：

```text
examples/public_games/{source}/games.jsonl
```

## 5. 当前最现实的评测路线

1. 继续扩展 `examples/eval_cases/` 到 30-50 个中文短局。
2. 每个 case 标注：
   - expected_situation_type
   - expected_conflict_type
   - expected_side_a / side_b / neutral
   - expected_review_priority
   - expected_state_keywords
   - expected_advice_keywords
   - 是否避免定罪语言
3. 用 `scripts/evaluate_cases.py` 做 smoke evaluation。
4. 再把公开数据集 adapter 接进同一内部 schema。

## 原则

- 不默认上传用户数据。
- 不默认下载大文件。
- 不无授权爬论坛。
- 数据集必须保留 source 和 license note。
- 优先做 adapter schema 和评测闭环，再考虑训练。
