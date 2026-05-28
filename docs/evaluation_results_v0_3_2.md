# WolfLens v0.3.2 自动评测结果

## 评测范围

v0.3.2 新增第一版本地自动评测脚本：

```bash
python scripts/evaluate_cases.py
```

当前评测使用 `examples/eval_cases/` 下 5 个中文短局样例：

- 双预言家对跳
- 单预言家查杀
- 平票出局
- 夜死预言家
- 女巫用药未知

这些样例是 Werewolf / Mafia / social deduction 数据集接入前的 seed benchmark。它们不是 Werewolf Among Us、Mafiascum 或 AIWolf 的完整替代，但指标设计参考了这些可信数据集常见任务：

- parser coverage
- missing-info detection
- key conflict detection
- reasonable risk player ranking
- counterfactual direction
- compact report length
- raw internal ID hiding

## 本次结果

```text
cases: 5
checks: 40
passed: 28
accuracy: 0.70
```

结果文件：

```text
results/eval_v0_3_2.json
```

## Case 结果摘要

| Case | Score | 主要通过项 | 暴露问题 |
|---|---:|---|---|
| double_seer_counterclaim | 8/8 | 对跳、缺失信息、反事实方向、compactness 全通过 | 暂无 |
| single_seer_check | 6/8 | 玩家、缺失信息、风险玩家、compactness 通过 | 反事实方向仍偏向对立玩家而非延后观察 |
| tie_vote_elimination | 5/8 | 玩家、缺失信息、反事实包含 P1、compactness 通过 | key conflict 和 risk ranking 对平票局不稳 |
| night_dead_seer | 5/8 | 玩家、缺失信息、风险玩家、compactness 通过 | 夜死预言家场景的 key conflict / counterfactual 仍需增强 |
| witch_unknown | 4/8 | 玩家、风险玩家、compactness、raw ID hiding 通过 | 女巫用药缺失检测和反事实方向需要改进 |

## 评价

v0.3.2 的目标不是追求高分，而是建立可重复评估闭环。从结果看：

- compact report 长度控制和 raw internal ID hiding 稳定。
- 基础 parser 对短中文局可用。
- 双预言家对跳样例表现最好。
- 平票、夜死预言家、女巫用药未知仍是短板。
- CounterfactualSimulator 需要更细的“无法确定对立对象时延后观察”策略。
- MissingInfoAgent 需要更敏感地识别“女巫是否用药未知”的表达。

## 下一步

1. 扩充 `examples/eval_cases/manifest.yaml` 到 20+ cases。
2. 给每个 case 增加 expected_events 和 expected_evidence_labels。
3. 增加 AIWolf log adapter，评估规则合法性与 action-dialogue consistency。
4. 增加 Mafiascum 子集 adapter，评估长文本压缩和风险排序。
5. 增加 Werewolf Among Us adapter，评估 persuasion / pressure / cautious analysis 信号。
