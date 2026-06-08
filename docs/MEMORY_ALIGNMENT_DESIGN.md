# ERPM: Evidence-grounded Reflective Preference Memory

ERPM 是 WolfLens 的表达偏好记忆模块。它的目标是让系统从用户直接修改复盘建议中学到“怎么表达更像这个用户”，而不是学习新的身份判断或改变事实。

## 1. 设计目标

WolfLens 的复盘建议必须同时满足两件事：

1. 有证据约束：不能新增 evidence_id，不能改 risk_level，不能改玩家身份判断。
2. 有人味：不能所有玩家都写成同一类“现象/分析/建议”模板。

ERPM 把用户 opt-in 的建议改写提炼成 Preference Reflection Card，并在后续相似建议生成前检索使用。

## 2. 与相关方法的关系

- Reflexion：借鉴“语言反馈记忆”，但 WolfLens 的反馈来自用户修改建议，不是 agent 自己从任务分数反思。
- MemGPT：借鉴分层记忆思想，但 WolfLens 的分层是 Game Memory / Player Profile Memory / Preference Memory / Reasoning Trace Memory。
- Generative Agents：借鉴 observation / reflection / retrieval；WolfLens 的 observation 是用户编辑，reflection 是偏好卡，retrieval 是按 focus_type 和上下文匹配。
- Fine-grained feedback：借鉴对具体句子和建议的细粒度反馈，而不是只用整体点赞/点踩。
- DPO / RLHF：这些是训练式偏好优化；WolfLens 不训练模型参数，只在推理时注入可撤回的偏好卡。

## 3. Preference Reflection Card schema

```json
{
  "card_id": "pref-...",
  "created_at": "...",
  "source_feedback_ids": ["fb-..."],
  "game_id": "...",
  "target_type": "personal_advice",
  "player_id": "P6",
  "focus_type": "speech_vote_gap",
  "context_signature": {
    "alive_status": "alive",
    "phase_scope": "D2",
    "event_types": ["speech", "vote"],
    "relation_tags": ["反打", "落票", "被质疑"],
    "uncertainty": "medium"
  },
  "edit_delta": {
    "original_summary": "原建议过于模板化",
    "revision_summary": "用户改成更自然的追问式复盘建议",
    "removed_patterns": ["现象/分析/建议", "收益是/风险在于"],
    "added_patterns": ["先指出最值得补清的一步"],
    "tone_change": "更自然、更具体",
    "assertion_change": "弱化强断言"
  },
  "preference_rule": {
    "prefer": ["先抓该玩家最具体的一条逻辑断点"],
    "avoid": ["不要只替换玩家名"],
    "evidence_guard": ["不能新增 evidence_id"]
  },
  "retrieval_keys": ["speech_vote_gap", "反打", "投票理由", "建议太模板化"],
  "strength": 1,
  "use_count": 0,
  "success_count": 0,
  "failure_count": 0,
  "disabled": false,
  "last_used": null
}
```

## 4. 三个轻量模块

### PreferenceDistiller

文件：`wolflens/agents/preference_distiller.py`

作用：

- 比较 `original_text` 和 `user_revision`；
- 提炼 edit_delta；
- 生成 Preference Reflection Card；
- 无 DeepSeek API 时使用规则 fallback；
- 不保存完整原始对局文本；
- 不把用户修改当成事实。

### PreferenceRetriever

文件：`wolflens/agents/preference_retriever.py`

作用：

- 根据当前 `player_context.focus_type` 检索最多 3 张 card；
- disabled card 不返回；
- 当前规则分数包含 focus match、target match、key overlap、strength bonus。

### PreferenceEffectTracker

文件：`wolflens/agents/preference_effect_tracker.py`

作用：

- 记录 card 注入后是否有效；
- success 增加 `success_count` 和 `strength`；
- failure 增加 `failure_count` 并降低 `strength`；
- 表示偏好是持续校准的弱规则，不是永久真理。

## 5. 接入 AlignmentAgent

`AgentHarness` 在调用 AlignmentAgent 前：

1. 构造每个玩家 `player_context`；
2. 用 `PreferenceRetriever` 检索 ERPM cards；
3. 把 prefer / avoid / evidence_guard 转成 style hints；
4. 最多注入 3 条；
5. trace 记录 `card_ids_used`。

AlignmentAgent 只能把这些 hints 用于语言表达、结构组织、追问方式和断言强度，不能改变 ReasoningAgent 的事实字段。

## 6. 记忆层边界

- Game Memory：保存对局摘要。
- Player Profile Memory：保存玩家游戏风格/策略画像，只来自可观察行为和 evidence_ids。
- Preference Memory：保存用户希望系统如何表达建议，只来自 opt-in 的改写。
- Feedback Log：保存某次用户修改的原始记录，用于追溯和撤回。

Preference Memory 不能混进 Player Profile Memory。

## 7. Evidence Guard

ERPM 不能：

- 新增 evidence_id；
- 删除原证据链；
- 改 risk_level；
- 改身份判断；
- 写入玩家画像事实；
- 影响 visible_events。

如果用户改写里出现“铁狼 / 必狼 / 定狼”等强断言但缺少证据，系统只把它作为表达偏好保存，并记录 warning。
