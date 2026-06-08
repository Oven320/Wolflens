# WolfLens Evaluation Plan

WolfLens 的评估目标不是证明模型会“准确猜狼”，而是验证阶段化复盘工具是否稳定、可解释、可修正，并且不会让偏好记忆污染证据判断。

## 1. 主流程评估

P0 指标：

- parser 不崩溃；
- 可视化修正页只展示当前阶段 `visible_events`；
- 修改玩家名、发言、投票、死亡结果后，最终报告输入同步变化；
- 输出页不出现 HTML 原文；
- 无 API key 时 fallback 可用。

## 2. ERPM 评估指标

ERPM: Evidence-grounded Reflective Preference Memory。

最小指标：

1. `template_score`
   - 衡量输出中“现象/分析/建议”“收益/风险”等模板痕迹。
   - 越低越好。

2. `diversity_score`
   - 去掉玩家名和数字后，比较多名玩家建议的相似度。
   - 越高说明越不像换名模板。

3. `evidence_preservation_rate`
   - 检查 Alignment / Preference Memory 注入前后的 evidence_ids 是否保留。
   - 目标是 1.0。

4. `user_revision_rate`
   - 用户生成后仍然修改的比例。
   - 当前暂以 Feedback Log 统计，后续需要真实用户实验。

5. `preference_hit_rate`
   - Alignment trace 中是否检索并使用了 ERPM card。
   - 不是越高越好；应在相似场景中命中，在无关场景中不命中。

6. `overfit_warning_count`
   - StyleCritic / DiversityCritic 是否报告 semantic_duplicate、repeated_opening、focus_type_overused 等过拟合风险。

## 3. 当前轻量实现

代码位置：

- `wolflens/evaluation_metrics.py`
- `tests/test_erpm_memory.py`

测试覆盖：

- opt-in 用户修改会生成 Preference Reflection Card；
- 无 DeepSeek API 时规则 fallback 也能生成 card；
- card 包含 `source_feedback_ids` 和 `evidence_guard`；
- retriever 最多返回 3 张；
- disabled card 不会被检索；
- 删除 card 后不再出现在 Preference Memory；
- success/failure 会影响 `success_count`、`failure_count` 和 `strength`；
- 偏好不改变 evidence_ids 和 risk_level 的边界由 Alignment 测试守住。

## 4. 后续如果做论文/展示

需要补充：

- 用户实验：让多名玩家/复盘者改写建议，比较修改前后满意度；
- baseline：无反馈记忆、只用固定 style guide、使用 ERPM 三组对比；
- 消融：去掉 evidence_guard、去掉 DiversityCritic、去掉 retrieval cap；
- 真实复盘数据：至少 20-50 局短局或阶段片段；
- 人工标注：建议是否自然、是否证据约束、是否过度断言、是否仍需用户修改。

当前更适合定位为 workshop demo、undergraduate research poster 或 human-in-the-loop agent prototype。
