# WolfLens v0.4-beta 自动评测结果

命令：

```bash
python scripts/evaluate_cases.py
```

结果：

- cases: 15
- checks: 183
- passed: 176
- accuracy: 0.962
- 输出文件：`results/eval_v0_4_beta.json`

## v0.4-beta 新增检查

- 是否输出 `ConflictFrame`
- 是否能识别 side_a / side_b / neutral / review_priority
- 是否生成 `PlayerPublicState`
- 是否有具体 `suggested_question`
- 建议追问重复率不能太高
- 是否区分“复查优先级”和“定罪”
- 是否生成“最该补的一句话”
- 是否生成“最不该说的话”
- 是否输出用户视角建议
- 是否避免“可靠性高，因为有缺口”这类矛盾表达

## 新增覆盖场景

- 用户是好人但过早站死边
- 用户是狼人且保队友过重
- 跟票无独立理由
- 倒钩/切割可能性
- 查杀方警徽流不完整，同时被查杀牌表水弱

## 剩余失败点

少数失败集中在：

- `key_conflict` 的 compact 摘要仍偏保守。
- 部分单查杀局尚未稳定构成 `ConflictFrame` 的两侧阵营。
- 跟票无理由场景的 AdviceWriter 还可更明确输出“第一理由”。

这些不阻断 v0.4-beta，因为主界面已经改成 ConflictFrame + PlayerPublicState + PlayerAdvice，旧 compact key conflict 只是兼容层。
