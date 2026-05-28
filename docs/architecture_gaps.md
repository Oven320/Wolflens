# 当前多智能体架构短板与改进路线

## v0.3.3 已补上的部分

1. 固定 pipeline 改为任务感知路由
   - 新增 `SituationRouter`，可识别预言家对跳、查杀表水、自己被集火、平票/分票、女巫用药未知、夜死预言家、残局等局面。
   - 仍是规则路由，不依赖 LLM，便于测试和本地运行。

2. 策略建议增加 ToM 评估层
   - 新增 `PlayerMindState`、`ToMEvaluation`、`CandidateStrategy`。
   - 系统不假设所有玩家同等理性，而是按 reasoning level、攻击性、风险偏好和影响力评估策略表达。

3. 评测从 5 个 case 扩到 10 个 case
   - 覆盖平票、夜死预言家、女巫用药未知、自己被集火表水、查杀表水、视角泄露、过早站死边、投票压力局。
   - `scripts/evaluate_cases.py` 已支持 `expected_situation_type`、`expected_selected_analyzers`、`expected_tom_flags`、`expected_strategy_keywords` 等字段。

## 仍然简陋在哪里

1. Parser 仍偏规则
   - 对短中文样例表现可控，但长局、口语化、多轮换行、昵称和复杂技能仍不稳。
   - 可执行改进：引入 `parser_prompt` + few-shot LLM parser，同时保留 regex fallback；扩大 eval cases 标注集。

2. SituationRouter 还不是可学习路由器
   - 当前使用关键词和状态规则，容易在复杂文本中误判优先级。
   - 可执行改进：记录路由失败样例，建立 `situation_type` 标注集；未来可做轻量 classifier 或 LLM router，但必须保留规则 fallback。

3. ToM 心智画像仍是粗粒度
   - reasoning level 0-3 能表达理解层级，但还不能充分建模玩家风格、历史偏好和社交关系。
   - 可执行改进：加入 player profile memory，例如常见站边风格、是否激进、是否容易跟票、是否会倒钩。

4. Speech signals 粒度有限
   - 已区分 claim、checked_wolf_claim、strong_push、cautious_analysis，但倒钩、补票、冲锋、保人链仍偏弱。
   - 可执行改进：扩展 `speech_signal_taxonomy`，用 Werewolf Among Us / 自建样例评估信号召回。

5. BeliefTracker 不是真正贝叶斯
   - 当前是启发式分数，不建模玩家策略、阵营收益和技能结果。
   - 可执行改进：引入局面 feature -> risk scoring 的可解释规则表；长期可训练轻量模型。

6. Counterfactual 仍是定性
   - 已修正方向，但没有 rollout。
   - 可执行改进：先实现 deterministic branch simulator，再接 Monte Carlo rollout。

7. Evaluation 仍是 smoke test
   - 当前 10 个短局只验证关键能力，不代表真实长局表现。
   - 可执行改进：扩展到 20-50 个中文 eval cases，并接入 AIWolf / Mafiascum / Werewolf Among Us 子集。

## 推荐 v0.4 路线

1. 标注更多 `examples/eval_cases/*.txt` 和 manifest 期望字段。
2. 把 `SituationRouter` 的路由规则拆成可配置规则表。
3. 扩展 ToM profile：玩家风格、历史投票倾向、是否高估别人理解层级。
4. 新增 `VotePatternAnalyzer` 和 `RoleLogicAnalyzer` 的独立模块，而不是只作为路由标签。
5. 将 CounterfactualSimulator 拆成 branch generator + qualitative reviewer。
6. 用 MetaReviewer 自动检查：
   - 裸 ID
   - 语言混杂
   - 过度断言
   - 反事实方向错误
   - compact report 过长
   - ToM 建议是否把假设写成事实
