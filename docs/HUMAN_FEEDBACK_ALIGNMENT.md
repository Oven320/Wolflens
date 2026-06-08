# Human Feedback Alignment in WolfLens

WolfLens 的反馈对齐目标不是训练一个会玩狼人杀的新模型，而是让复盘建议更贴近用户自己的复盘表达习惯，同时不污染事实、证据链和阶段可见信息。

当前记忆模块升级为 **ERPM: Evidence-grounded Reflective Preference Memory**。它把用户对复盘建议的直接修改，提炼成可追溯、可检索、可禁用/删除、可评估的偏好反思卡。

当前采用的方法可以概括为：

```text
Human Edit
  -> Feedback Distillation
  -> Preference Memory
  -> Retrieval
  -> LLM Style Adaptation
  -> Critic Review
```

这是一种 inference-time human feedback alignment。它不会更新模型参数，也不声称系统完成了 RLHF 或 fine-tuning。

## 1. RLHF / InstructGPT 的启发与边界

InstructGPT 展示了人类反馈可以让语言模型更贴近用户意图：先做监督微调，再收集人类偏好排序训练 reward model，最后用 RLHF 继续优化 policy。这个方向说明“人类偏好”对于输出质量很关键。参考：OpenAI 的 [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155)。

但完整 RLHF 对 WolfLens 当前阶段并不合适：

- 需要大量标注样本；
- 需要 reward model；
- 需要模型训练和评测基础设施；
- 成本高，且容易把用户单次偏好误当成全局规律；
- WolfLens 的核心风险不是模型不够大，而是复盘建议必须保留证据边界。

因此 WolfLens 不做训练式 RLHF，而是把用户编辑当成可追溯、可撤回、弱约束的偏好记忆。

## 2. Fine-grained Feedback 的启发

狼人杀复盘不是简单的“好/不好”。用户经常需要指出具体问题：

- 这句话太强硬；
- 这条证据被误解；
- 建议不像我的复盘习惯；
- 这里应该先追问，不该直接下结论；
- 这条建议缺少 evidence_id 支撑。

Fine-grained human feedback 的研究说明，针对句子、片段、错误类型的反馈，比整段输出的点赞/点踩更适合长文本生成和复杂判断。参考：[Fine-Grained Human Feedback Gives Better Rewards for Language Model Training](https://arxiv.org/abs/2306.01693)。

WolfLens 的设计对应到产品上是：用户可以直接改写“个人建议”的文本，并选择原因，如“太模板化 / 太强硬 / 证据不足 / 不像我的复盘习惯”。这些反馈会被记录到具体 `target_id`、`focus_type` 和 `related_evidence_ids`。

## 3. Reflexion / Verbal Feedback Memory

Reflexion 提出一种不更新模型权重的思路：把反馈转成语言反思，保存到 episodic memory，在下一次任务中作为上下文使用。参考：[Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)。

WolfLens 借鉴的是这个“语言反馈记忆”思想：

- 用户改写建议；
- 系统把改写蒸馏成偏好规则；
- 后续类似建议生成前检索相关规则；
- Alignment Agent 把它作为 style hints；
- Critic 检查是否过拟合、是否新增事实、是否丢 evidence。

这不是模型训练，而是在推理时把用户偏好作为有限上下文。

## 4. Case-Based Reasoning for LLM Agents

Case-Based Reasoning 的基本思想是：遇到新问题时，检索过去相似案例，并借鉴当时的解决方式。参考基础概念：[Case-based reasoning](https://en.wikipedia.org/wiki/Case-based_reasoning)。

WolfLens 的 Preference Memory 就是一个轻量 case memory：

- case 是一次用户改写；
- case 的索引包括 `target_type`、`focus_type`、reason、玩家状态；
- 检索结果不是事实依据，而是表达风格参考；
- 每次最多注入 3 条，避免上下文污染和模板化反噬。

## 5. ERPM 与已有方法的关系

ERPM 不是直接照搬某一种方法，而是场景适配：

- **Reflexion**：原方法多是 agent 从任务反馈中自我反思；WolfLens 是从用户修改复盘建议中提炼偏好反思。
- **MemGPT**：主要解决长期上下文和层级记忆管理；WolfLens 把记忆明确分成 Game Memory、Player Profile Memory、Preference Memory、Reasoning Trace Memory。
- **Generative Agents**：强调 observation / reflection / retrieval；WolfLens 的 observation 是用户编辑，reflection 是偏好蒸馏，retrieval 是按 `focus_type` 和上下文签名取回 ERPM card。
- **Fine-grained feedback**：常用于训练或 reward；WolfLens 只在推理时把细粒度反馈作为 style hints。
- **DPO / RLHF**：会改变模型参数或优化策略；WolfLens 不训练参数，而是本地、少样本、可撤回的 preference memory。

关键约束是 **evidence guard**：偏好只能改变表达、建议组织、追问方式和断言强度，不能改变 `evidence_ids`、`risk_level`、身份判断和 `visible_events`。

## 当前实现

### Feedback Log

`data/feedback_store.json` 中的 `feedback` 保存单次用户修改：

```json
{
  "feedback_id": "fb-...",
  "created_at": "...",
  "game_id": "...",
  "player_id": "P2",
  "target_type": "personal_advice",
  "target_id": "advice:player:P2",
  "original_text": "...",
  "user_action": "edit",
  "user_revision": "...",
  "reason": "太模板化",
  "related_event_ids": ["E3"],
  "related_evidence_ids": ["EC-E3"],
  "focus_type": "speech_vote_gap",
  "apply_scope": "future_similar_cases",
  "opt_in_memory": true
}
```

默认情况下，反馈只作用当前局。只有用户主动选择“记住这种改法”或“作为同类建议风格参考”，才会写入长期偏好。

### Preference Memory

`preferences` 保存由用户 opt-in 修改提炼出的 Preference Reflection Card：

```json
{
  "card_id": "pref-...",
  "preference_id": "pref-...",
  "source_feedback_ids": ["fb-..."],
  "game_id": "...",
  "scope": "personal_advice",
  "target_type": "personal_advice",
  "player_id": "P2",
  "focus_type": "speech_vote_gap",
  "context_signature": {
    "alive_status": "alive",
    "phase_scope": "D2",
    "event_types": ["speech", "vote"],
    "relation_tags": ["反打", "落票"],
    "uncertainty": "medium"
  },
  "edit_delta": {
    "original_summary": "原建议过于模板化",
    "revision_summary": "用户改成更自然的追问式复盘建议",
    "removed_patterns": ["现象/分析/建议"],
    "added_patterns": ["先指出最值得追问的一条线"],
    "tone_change": "更自然、更具体",
    "assertion_change": "弱化强断言"
  },
  "preference_rule": {
    "prefer": ["先抓该玩家最具体的一条逻辑断点"],
    "avoid": ["不要只替换玩家名"],
    "evidence_guard": ["不能新增 evidence_id"]
  },
  "avoid_patterns": ["不要写成现象/分析/建议"],
  "prefer_patterns": ["先指出最值得追问的一条线"],
  "retrieval_keys": ["speech_vote_gap", "投票理由"],
  "strength": 1,
  "use_count": 0,
  "success_count": 0,
  "failure_count": 0,
  "disabled": false,
  "evidence_constraints": ["不能新增 evidence_id", "不能改变事实判断"],
  "last_used": "",
  "created_at": "..."
}
```

偏好规则只影响表达结构和话术，不改变：

- `evidence_ids`
- `risk_level`
- 玩家身份判断
- visible_events
- 玩家游戏风格/策略画像

## OverfitGuard

WolfLens 的防过拟合规则：

1. 单次反馈默认只作用当前局。
2. 只有用户 opt-in 才进入 Preference Memory。
3. 每条偏好初始 `strength=1`，不是硬规则。
4. 多次同类反馈才会提升强度。
5. 每次 Alignment 最多注入 3 条偏好。
6. StyleCritic / DiversityCritic 检查模板重复、换名模板、新增玩家、新增 evidence_id。
7. 用户可以在记忆库的“反馈偏好 / 表达记忆”中删除偏好。
8. 偏好不能覆盖证据链和事实判断。
9. 如果用户改写含有“铁狼 / 必狼 / 定狼”等强断言但缺少证据，会提示：该修改可能缺少证据支撑，只作为表达偏好保存。

## 为什么这对狼人杀复盘有价值

狼人杀复盘的难点不只是“谁像狼”，而是“该怎么说、怎么追问、怎么避免事后诸葛”。同一条证据，不同复盘者会有不同表达习惯：

- 有的人喜欢先给追问；
- 有的人希望少下结论；
- 有的人希望把强判断降级为“偏像”；
- 有的人更关注发言和落票之间的断点。

WolfLens 让用户直接改建议，并把这种改法变成可检索的偏好记忆。这样后续同类建议会更像用户自己的复盘风格，但仍被 evidence_ids 和 Critic 约束。

## 当前限制

- 偏好检索还是规则匹配，不是向量检索。
- 偏好强度只做轻量合并，还没有完整的冲突解决界面。
- 当前主要接入“个人建议”，团队建议和总结建议也支持 schema，但 UI 细节还可继续增强。
- 这不是 RLHF，不会让底层模型学会新参数。

## 论文边界

当前 ERPM 是项目级创新亮点和研究原型，不应夸大成成熟论文贡献。如果要发展成论文，需要补充：

- 更大的复盘评测集；
- baseline：无记忆、固定 style guide、ERPM；
- 用户实验：修改率、满意度、证据保留率；
- 消融实验：去掉 evidence guard / retriever cap / DiversityCritic；
- 更系统的错误分析。

较合适的定位是 workshop demo、undergraduate research poster 或 human-in-the-loop agent prototype。
