# WolfLens v0.3.3 自动评测结果

命令：

```bash
python scripts/evaluate_cases.py
```

结果：

- cases: 10
- checks: 116
- passed: 108
- accuracy: 0.931
- 输出文件：`results/eval_v0_3_3.json`

## 本版新增检查

v0.3.3 的 eval runner 在 v0.3.2 基础上新增：

- `expected_situation_type`
- `expected_selected_analyzers`
- `expected_tom_flags`
- `expected_missing_info_flags`
- `expected_strategy_keywords`
- `expected_risk_labels`
- `expected_evidence_labels`

## 覆盖场景

当前 10 个短局覆盖：

- 双预言家对跳
- 单预言家查杀
- 平票/分票出局
- 夜死预言家
- 女巫用药未知
- 自己被集火表水
- 狼人视角泄露
- 过早站死边
- 临近投票压力
- 警徽流复盘

## 主要失败点

1. 单预言家查杀场景的 key conflict 摘要仍偏保守，没有稳定把 P1/P3 冲突写进 compact takeaway。
2. 平票场景的风险玩家排序仍偏向强推者，未充分体现平票规则未知带来的结构性风险。
3. 部分 claim conflict 场景中，risk player 检查不稳定，说明 BeliefTracker 仍需要更强的投票/收益建模。

## 结论

v0.3.3 相比 v0.3.2 的 5 cases / 40 checks / 28 passed / accuracy 0.70，已经扩展到 10 cases，并把评测维度扩展到局面路由、ToM、策略关键词和证据标签。当前结果适合作为本地 smoke evaluation，不代表真实长局 benchmark。
