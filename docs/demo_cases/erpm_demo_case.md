# Demo Case: ERPM 偏好反思记忆

## 问题场景

用户看到系统给 P6 的建议：

```text
P6 这轮存在投票和发言不一致的风险，建议追问其投票理由。
```

这句话虽然结构正确，但仍像报告模板，不像真实狼人杀复盘者会说的话。

## 输入文本

```text
6人局，2狼1预言家1女巫2村民。
第一天发言：P1跳预言家说查杀P4。P4反跳说P1是狼。P6先说两个预言家都不要急着站死边，后面又说P4表水太弱，今天可以先出P4。
第一天投票：P2、P6投P4，P3、P5投P1，P4被放逐。
第一夜公开结果：P1死亡。
第二天发言：P6说自己昨天不是站死P1，只是觉得P4表水不好。
```

## 操作步骤

1. 启动 Streamlit，粘贴输入文本并完成解析。
2. 进入输出页，找到 P6 的个人建议。
3. 点击“编辑建议”，把建议改成更自然的追问式复盘话术。
4. 选择原因“太模板化”，勾选“记住这种改法 / 作为同类建议风格参考”。
5. 保存后打开记忆库，进入“表达偏好 / ERPM”。
6. 查看是否生成 Preference Reflection Card，并检查 `prefer`、`avoid`、`source_feedback_ids`、`strength`。

## Before

系统默认建议偏结构化：

- 使用“风险”“建议追问”等报告词；
- 没有直接给下一轮可以怎么问；
- 没有体现用户偏好的复盘口吻。

## Human correction

用户直接在输出页改写：

```text
P6 这轮要补清楚的是：前面说自己不想站死边，最后为什么又把票压到 P3。下一轮别先聊感觉，先让他说清楚这票是自保、认身份链，还是单纯跟票。
```

用户选择：

- 原因：太模板化；
- 作用范围：记住这种改法；
- 目标类型：personal_advice；
- focus_type：speech_vote_gap。

## Module intervention

`PreferenceDistiller` 将用户修改提炼为 Preference Reflection Card：

- `edit_delta.removed_patterns`：现象 / 分析 / 建议、收益 / 风险、这轮要重点听；
- `edit_delta.added_patterns`：先抓该玩家最具体的一条逻辑断点，给出下一轮可直接追问的话术；
- `preference_rule.prefer`：先指出最值得补清的一步；
- `preference_rule.avoid`：不要只替换玩家名；
- `evidence_guard`：不能新增 evidence_id，不能改变 risk_level，不能改变身份判断。

## After

后续相似 `speech_vote_gap` 场景中，`PreferenceRetriever` 最多取回 3 张相关卡，AlignmentAgent 把它们作为 style hints。

新建议更可能写成：

```text
这张牌先别急着打死，重点让他把发言和落票中间那一步补出来。只要他说不清为什么最后压这票，就先放进重点复查位。
```

## 预期输出

- 当前页 P6 建议立即替换为用户改写版。
- 记忆库“表达偏好 / ERPM”出现一张偏好卡。
- 卡片应包含：
  - `source_feedback_ids`
  - `focus_type: speech_vote_gap` 或相近值
  - `prefer`：先抓具体逻辑断点、给下一轮可追问话术
  - `avoid`：不要套固定模板、不要只替换玩家名
  - evidence guard：不能新增 evidence_id、不能改 risk_level、不能改身份判断
- 后续相似局面中，Agent Trace 的 `card_ids_used` 可显示该偏好卡被使用。

## 可截图位置

- 输出页：P6 建议编辑前后对比。
- 记忆库：“表达偏好 / ERPM”卡片。
- Agent Trace：`card_ids_used` 和 fallback / alignment 状态。

## 证明了什么

- WolfLens 的“学习”不是训练模型，而是推理时偏好记忆。
- 用户修改被转成可检索、可禁用、可删除的偏好卡。
- 偏好只影响表达，不改证据和身份判断。

## 当前限制

- 当前检索是规则匹配，不是向量检索。
- 偏好冲突只用 strength 和 disabled 做轻量处理。
- 还缺真实用户实验来证明 ERPM 能降低后续修改率。
