# WolfLens 玩家游戏风格 / 策略画像规范

版本：设计草案 v0.1  
适用范围：单局复盘输出、用户主动保存后的跨局本地画像聚合、后续 UI adapter。  
不包含：UI 实现、底层存储实现、玩家身份判断、现实人格推断。

## 1. 目标与边界

WolfLens 可以在用户明确选择本地保存后，逐步形成同名玩家的“游戏风格 / 策略画像”。画像只描述已记录狼人杀对局中的可观察行为，不描述现实人格，不评价智力，不诊断心理动机，也不能成为身份定罪依据。

所有画像输出必须遵守：

1. 只使用当前分析范围允许读取的事件。阶段页面只允许使用 `visible_events`；完整复盘可以显式使用 `all_events`，但必须标注为事后复盘。
2. 每个非空判断必须能够回溯到 `game_id` 和至少一个 `evidence_id`。
3. “没有观察到”不等于“不会这样做”。没有足够行为机会时，维度值应为 `unknown`。
4. 同名玩家默认只按精确名称匹配，不自动推断两个昵称属于同一人。
5. 长期画像不是永久标签。新证据可以提高、降低或拆分旧模式的可信度。
6. 用户未主动保存时，不写入长期画像；不默认保存完整原始对局文本。
7. 面向用户统一使用“游戏风格”“策略画像”“已记录对局中的表现”。不得使用“性格画像”。

建议固定免责声明：

> 这是基于已记录狼人杀对局的游戏风格总结，不代表现实人格，也不用于直接判断身份。

## 2. 公共证据引用

单局画像和长期画像共用以下证据引用。字段名称可由 A 线程在实现时按核心 schema 调整，但含义必须保留。

```json
{
  "game_id": "game-20260601-001",
  "evidence_ids": ["E-day1-speech-03", "E-day1-vote-01"],
  "visibility_scope": "visible_events",
  "visible_through_phase": "day-1-vote",
  "context_tags": ["day-1", "vote-pressure"]
}
```

约束：

- `game_id` 必填。
- `evidence_ids` 至少包含一个值。
- `visibility_scope` 只能是 `visible_events` 或 `all_events`。
- 当 `visibility_scope == "visible_events"` 时，`visible_through_phase` 必填。
- `context_tags` 可选，用于区分发言轮次、票型压力、身份声明冲突、板子或角色上下文。
- 用户默认界面可以隐藏内部 ID，但“证据详情”必须可展开查看来源局、阶段、原文片段和内部引用。

## 3. 单局玩家画像 Schema

单局画像只总结一局中允许读取范围内的行为。每个维度均使用统一的 `StyleDimensionObservation`，避免把缺失信息误写成负面结论。

### 3.1 StyleDimensionObservation

```json
{
  "dimension": "speaking_activity",
  "value": "high",
  "summary": "在本局白天讨论中多次主动发言，并主动追问身份声明链。",
  "confidence": "medium",
  "evidence_refs": [
    {
      "game_id": "game-20260601-001",
      "evidence_ids": ["E-day1-speech-03", "E-day1-speech-07"],
      "visibility_scope": "visible_events",
      "visible_through_phase": "day-1-speech"
    }
  ],
  "counterevidence_refs": [],
  "observation_note": "仅覆盖第 1 天公开发言。"
}
```

通用字段：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `dimension` | string | 是 | 维度键 |
| `value` | enum / string | 是 | 受控值；无法判断时使用 `unknown` |
| `summary` | string | 是 | 仅描述本局可观察行为 |
| `confidence` | `insufficient` / `low` / `medium` / `high` | 是 | 证据充分度，不是正确率 |
| `evidence_refs` | list | 是 | 非 `unknown` 判断至少一条 |
| `counterevidence_refs` | list | 否 | 与当前总结方向不一致的证据 |
| `observation_note` | string | 否 | 可见范围、缺失信息、上下文限制 |

### 3.2 PerGamePlayerStyleProfile

```json
{
  "profile_type": "per_game_player_style",
  "game_id": "game-20260601-001",
  "player_name": "P3",
  "visibility_scope": "visible_events",
  "visible_through_phase": "day-1-vote",
  "sample_status": "provisional",
  "style_summary": "在本局当前可见信息中，P3 更常先追问身份声明链，再决定投票方向。",
  "dimensions": {
    "speaking_activity": {},
    "voting_aggressiveness": {},
    "alignment_consistency": {},
    "evidence_preference": {},
    "pressure_response": {},
    "cooperation_pattern": {},
    "risk_pattern": {}
  },
  "advice": [
    {
      "text": "下局可在投票前更明确地说明：哪条证据会改变你的站边。",
      "evidence_refs": []
    }
  ],
  "evidence_ids": ["E-day1-speech-03", "E-day1-vote-01"],
  "uncertainty": "当前只覆盖第 1 天公开信息，尚不足以判断压力下的长期反应。"
}
```

顶层字段：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `profile_type` | constant | 是 | 固定为 `per_game_player_style` |
| `game_id` | string | 是 | 来源对局 |
| `player_name` | string | 是 | 精确玩家名 |
| `visibility_scope` | enum | 是 | 当前分析使用的事件范围 |
| `visible_through_phase` | string / null | 条件必填 | 阶段页面必填 |
| `sample_status` | `insufficient` / `provisional` / `supported` | 是 | 单局画像状态 |
| `style_summary` | string | 是 | 克制、可追溯的本局摘要 |
| `dimensions` | object | 是 | 七个固定维度 |
| `advice` | list | 是 | 面向下一局的可执行建议 |
| `evidence_ids` | list | 是 | 所有使用证据 ID 的去重并集，兼容当前旁路存储 |
| `uncertainty` | string | 是 | 必须说明样本限制 |

### 3.3 七个固定维度

| 维度 | 受控值建议 | 只允许描述的内容 |
|---|---|---|
| `speaking_activity` | `unknown` / `low` / `medium` / `high` | 可见发言轮次中的发言频率、主动追问、主动整理 |
| `voting_aggressiveness` | `unknown` / `reserved` / `balanced` / `aggressive` | 投票时点、是否提前锁票、是否主动归票、是否保留回退条件 |
| `alignment_consistency` | `unknown` / `stable` / `conditional_shift` / `frequent_shift` | 站边是否变化、变化是否说明触发证据 |
| `evidence_preference` | `unknown` / `speech_logic` / `vote_pattern` / `claim_chain` / `relationship` / `mixed` | 玩家在发言中明确引用的游戏内证据类型 |
| `pressure_response` | `unknown` / `clarifies` / `counterquestions` / `reframes` / `holds_position` / `changes_position` / `mixed` | 被质疑后可观察到的表达调整；不推断情绪和心理 |
| `cooperation_pattern` | `unknown` / `independent` / `coordinates` / `follows_explicit_reason` / `follows_without_stated_reason` / `mixed` | 是否主动整理、协同、跟随，及是否给出可见理由 |
| `risk_pattern` | `unknown` / `early_commitment` / `late_commitment` / `insufficient_reasoning` / `overextended_claim` / `limited_fallback` / `none_observed` / `mixed` | 本局中可复查的游戏内决策风险，不是人格缺陷 |

注意：

- `none_observed` 只能表示“在当前可见范围内未观察到该类风险”，不能输出“没有风险”。
- `pressure_response` 只描述表达动作。例如写“被追问后补充票型理由”，不要写“被质疑后心虚”。
- `cooperation_pattern` 只描述公开协作方式。例如写“本局两次跟票但未说明理由”，不要写“没有主见”。
- `evidence_preference` 只根据玩家实际引用的证据类型填写，不根据系统认为最重要的证据填写。
- 单局建议可以由画像总结生成，但强建议仍需引用对应画像证据；通用建议可为空引用，并标记为通用提示。

## 4. 跨局长期画像 Schema

长期画像聚合多局单局画像，不直接扫描原始对局文本，也不把最后一局总结覆盖为永久结论。

### 4.1 StablePattern

```json
{
  "pattern_id": "pattern-claim-chain-before-vote",
  "dimension": "evidence_preference",
  "value": "claim_chain",
  "summary": "在已记录对局中，P3 更常先核对身份声明链，再决定投票方向。",
  "confidence": "medium",
  "supporting_game_ids": ["game-001", "game-004", "game-006"],
  "supporting_evidence_refs": [],
  "counterevidence_refs": [],
  "applicable_contexts": ["public-speech", "before-vote"],
  "status": "stable"
}
```

### 4.2 ChangingPattern

```json
{
  "pattern_id": "pattern-vote-commitment-shift",
  "dimension": "voting_aggressiveness",
  "previous_value": "reserved",
  "recent_value": "aggressive",
  "summary": "最近 3 局中，P3 更常提前明确投票方向；这是近期变化，尚不视为稳定模式。",
  "confidence": "low",
  "previous_game_ids": ["game-001", "game-002", "game-003"],
  "recent_game_ids": ["game-005", "game-006"],
  "supporting_evidence_refs": [],
  "counterevidence_refs": [],
  "status": "changing"
}
```

### 4.3 LongTermPlayerStyleProfile

```json
{
  "profile_type": "long_term_player_style",
  "player_name": "P3",
  "appearance_count": 6,
  "profiled_game_count": 5,
  "sample_status": "supported",
  "stable_patterns": [],
  "changing_patterns": [],
  "conflicting_patterns": [],
  "uncertainty": "当前结论基于 5 局已保存对局。不同身份和板子下的表现可能不同。",
  "recommended_strategy": [
    {
      "text": "面对 P3 时，优先把身份声明链和投票触发条件说清楚。",
      "supporting_pattern_ids": ["pattern-claim-chain-before-vote"],
      "supporting_game_ids": ["game-001", "game-004", "game-006"]
    }
  ],
  "supporting_game_ids": ["game-001", "game-002", "game-003", "game-004", "game-006"],
  "last_updated": "2026-06-01T08:00:00Z"
}
```

字段要求：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `profile_type` | constant | 是 | 固定为 `long_term_player_style` |
| `player_name` | string | 是 | 精确名称匹配 |
| `appearance_count` | int | 是 | 已保存记录中出现局数 |
| `profiled_game_count` | int | 是 | 实际存在可用画像证据的局数 |
| `sample_status` | `insufficient` / `provisional` / `supported` | 是 | 长期画像状态 |
| `stable_patterns` | list | 是 | 达到稳定门槛的多局模式 |
| `changing_patterns` | list | 是 | 近期变化，不覆盖旧模式 |
| `conflicting_patterns` | list | 是 | 暂时无法合并的相反观察 |
| `uncertainty` | string | 是 | 样本数、上下文和可见范围限制 |
| `recommended_strategy` | list | 是 | 面对该玩家时可执行、非操控性的游戏建议 |
| `supporting_game_ids` | list | 是 | 所有支撑局 ID 去重并集 |
| `last_updated` | datetime | 是 | 最近一次显式更新 |

## 5. 更新规则

### 5.1 写入前提

只有同时满足以下条件，单局画像才能进入长期聚合：

1. 用户明确选择保存该局到本地记忆。
2. `player_name` 在该局已记录玩家列表中存在，并按精确名称匹配。
3. 每个非 `unknown` 维度都有至少一个 `evidence_id`。
4. 阶段画像带有 `visibility_scope="visible_events"` 和 `visible_through_phase`。
5. 事后画像显式标记 `visibility_scope="all_events"`，不能伪装成当时可见判断。
6. 建议画像与最终身份判断解耦。长期风格画像不能直接提高或降低某位玩家“像狼”的分数。

### 5.2 样本状态

建议使用以下门槛。A 线程可在实现后用评测数据微调，但不得降低“不足样本”提示的优先级。

| 条件 | `sample_status` | 用户可见输出 |
|---|---|---|
| `profiled_game_count < 3` | `insufficient` | “样本不足，暂不形成稳定画像。” |
| `profiled_game_count >= 3`，但没有模式达到稳定门槛 | `provisional` | “已有初步观察，但暂不形成稳定画像。” |
| 至少一个模式达到稳定门槛 | `supported` | 展示稳定模式，并保留不确定性说明 |

`appearance_count` 与 `profiled_game_count` 必须分开：玩家出现过，不代表该局一定有足够证据用于画像。

### 5.3 稳定模式门槛

单个模式进入 `stable_patterns`，至少满足：

1. 来自至少 3 局有可比上下文的单局画像；
2. 至少 2 局明确支持同一方向；
3. 支持局数 / 可比局数不低于 `2/3`；
4. 每个支持局都有证据引用；
5. 没有被最近连续反例推翻；
6. 文案始终使用“更常表现为”“在已记录对局中”等概率表达。

建议置信度：

| `confidence` | 内部门槛建议 |
|---|---|
| `insufficient` | 缺少可比较行为机会，或没有有效证据 |
| `low` | 有 1 局支持，或存在明显反例 |
| `medium` | 至少 2 局支持，且支持比例不低于 `2/3` |
| `high` | 至少 4 局支持、至少 5 局可比，且支持比例不低于 `3/4` |

`high` 仍然不允许写成确定性标签。

### 5.4 新证据如何更新旧画像

按维度和上下文更新，不做整段摘要覆盖：

1. **同方向新证据**：增加支持局、追加 `evidence_refs`，按门槛提高置信度。
2. **相反方向新证据**：保留旧模式，追加 `counterevidence_refs`，降低置信度；必要时移动到 `conflicting_patterns`。
3. **近期连续变化**：最近 3 个可比局中至少 2 局出现与旧稳定模式不同的方向时，新增 `changing_patterns`。文案写“近期出现变化”，不写“已经变成”。
4. **上下文差异**：如果差异与角色、板子、阶段或局面类型有关，拆分 `applicable_contexts`。例如“在身份声明冲突中更早锁票”和“普通讨论中保留观察空间”可以同时成立。
5. **证据撤回或修正**：从支持集合移除对应引用，重新计算状态。不能只改展示摘要。
6. **重复保存同一局**：按 `game_id` 幂等更新，不重复增加 `appearance_count`。
7. **长期建议**：只能从当前仍有效的 `stable_patterns` 或明确标注的 `changing_patterns` 生成，并保留支撑模式和支撑局。

### 5.5 不允许作为更新信号的内容

- 没有证据引用的模型自由发挥；
- 玩家现实社交信息、职业、年龄、性别刻板印象；
- 单局输赢本身；
- 最终身份本身；
- UI 手工硬编码的标签；
- 来自未来阶段、但未标记为 `all_events` 的信息；
- “没说话所以一定不会盘逻辑”这类从缺失行为推导稳定偏好的结论。

## 6. 不确定性表达规则

不确定性必须同时存在于结构化字段和中文文案中。

推荐表达：

- “样本不足，暂不形成稳定画像。”
- “当前结论基于 3 局已保存对局，仍可能受身份、板子和发言机会影响。”
- “在已记录对局中，P3 更常在投票前追问身份声明链。”
- “最近 3 局中出现更早明确投票方向的趋势，暂时视为近期变化。”
- “本局没有观察到足够的被质疑场景，暂不判断压力下的表达方式。”
- “当前可见范围只到第 1 天投票，后续事件未用于本阶段画像。”

避免表达：

- “P3 就是这种人。”
- “P3 一定会跟票。”
- “P3 很容易被操控。”
- “P3 没有逻辑。”
- “P3 天生不适合带队。”

## 7. 过度推断禁用词表

禁用规则既适用于固定模板，也适用于 LLM 输出校验。出现禁用表达时，应拒绝写入或改写为可观察的游戏内行为。

### 7.1 现实人格与道德评价

禁用词或近义表达：

- 狡猾、阴险、自私、恶意、虚伪、诚实、善良、坏、卑鄙
- 人品、性格有问题、控制欲、表演型人格

改写方向：

- “在已记录对局中更常保留回退空间。”
- “本局出现两次未解释原因的跟票。”

### 7.2 智力、能力本质化与羞辱

禁用词或近义表达：

- 聪明、笨、蠢、智商低、没脑子、理解能力差、逻辑差
- 高玩、菜、废物、天生会玩、不会玩

改写方向：

- “本局发言较少引用票型证据。”
- “当前证据不足以判断其常用分析方式。”

### 7.3 心理诊断与未经证实的内心状态

禁用词或近义表达：

- 心虚、急了、破防、焦虑、情绪不稳定、偏执
- 他内心知道、她其实害怕、故意恶心人、享受操控

改写方向：

- “被追问后改变了投票方向，但未补充新的公开理由。”
- “被质疑后连续反问，未回应原问题。”

### 7.4 决定论、身份定罪与操控性建议

禁用词或近义表达：

- 永远、从不、一定、必然、注定、就是这种人
- 他这种风格就是狼、她一强推就一定有问题
- 很好骗、容易操控、拿捏、利用他的弱点、刺激她情绪

改写方向：

- “在已记录对局中更常……”
- “可优先把证据链讲清楚，并观察其是否补充可验证理由。”

### 7.5 允许但必须绑定上下文的游戏术语

以下词语不是禁用词，但只能描述具体对局行为，不能升级为现实人格：

- 强推、跟票、冲锋、倒钩、保人、踩人、锁票、带队、划水

允许：

> 在 `game-004` 的第 1 天投票前，P3 提前锁票 P5，并引用了身份声明冲突（证据：`E-day1-speech-08`）。

不允许：

> P3 是爱冲锋的人。

## 8. 中文输出模板

### 8.1 单局画像

```text
## {player_name} 的本局游戏风格

在本局当前可见信息中，{player_name} 更常表现为：{style_summary}

- 发言活跃度：{speaking_activity.summary}
- 投票方式：{voting_aggressiveness.summary}
- 站边变化：{alignment_consistency.summary}
- 常引用的证据：{evidence_preference.summary}
- 被质疑后的公开回应：{pressure_response.summary}
- 协作方式：{cooperation_pattern.summary}
- 本局可复查风险：{risk_pattern.summary}

不确定性：{uncertainty}
下局建议：{advice}
证据详情：来源局 {game_id}；来源事件 {evidence_ids}
```

### 8.2 长期画像：样本不足

```text
## {player_name} 的游戏风格 / 策略画像

样本不足，暂不形成稳定画像。
当前已记录 {appearance_count} 局，其中 {profiled_game_count} 局包含可用于画像的证据。
你仍可以展开查看单局观察，但不要把它当作长期标签。
```

### 8.3 长期画像：存在稳定模式

```text
## {player_name} 的游戏风格 / 策略画像

这是基于已记录狼人杀对局的游戏风格总结，不代表现实人格，也不用于直接判断身份。

在已记录对局中，{player_name} 更常表现为：
{stable_patterns}

近期变化：
{changing_patterns_or_none}

面对该玩家时，可以优先：
{recommended_strategy}

不确定性：{uncertainty}
证据详情：支撑对局 {supporting_game_ids}；可展开查看每局 evidence_id。
```

### 8.4 稳定模式条目

```text
- {summary}
  依据：{support_count} 局支持，来源局 {supporting_game_ids}。
  置信度：{confidence_label}。{counterevidence_note}
```

### 8.5 近期变化条目

```text
- 最近 {recent_game_count} 局中，{summary}
  这是一项近期变化，尚不视为稳定模式。
  依据：来源局 {recent_game_ids}。
```

### 8.6 证据详情

```text
来源局：{game_id}
阶段：{visible_through_phase}
分析范围：{visibility_scope_label}
来源事件：{evidence_ids}
原文片段：{source_text}
分析依据：{fact_summary}
限制说明：{observation_note}
```

`visibility_scope_label` 建议：

- `visible_events` -> “仅使用当时可见信息”
- `all_events` -> “事后完整复盘信息”

## 9. 好 / 坏输出示例

### 示例 1：投票方式

坏：

> P3 性格冲动，经常乱票。

好：

> 在已记录的 3 局中，P3 有 2 局在投票前较早明确方向，其中 `game-004` 引用了身份声明冲突，`game-006` 未说明新的公开理由。当前可描述为“更常较早表态”，但样本仍有限。证据：`game-004 / E-day1-speech-08`、`game-006 / E-day1-vote-02`。

### 示例 2：被质疑后的回应

坏：

> P5 被质疑就心虚，而且很容易破防。

好：

> 在 `game-008` 中，P5 被追问站边理由后改变了投票方向，但没有补充新的公开证据。当前只有 1 局可比场景，样本不足，暂不形成稳定画像。证据：`game-008 / E-day2-speech-04`。

### 示例 3：协作方式

坏：

> P2 没有主见，很好带票。

好：

> 在已记录的 4 局中，P2 有 3 局在明确理由出现后跟随团队投票。面对 P2 时，可以优先把票型依据和改变条件讲清楚。这个总结只描述已记录对局中的公开协作方式。证据：`game-002 / E-day1-vote-03`、`game-005 / E-day2-speech-06`、`game-009 / E-day1-vote-01`。

### 示例 4：证据偏好

坏：

> P6 是逻辑型高玩，一眼就能看穿悍跳。

好：

> 在已记录对局中，P6 更常引用身份声明链和前后发言一致性来说明站边。当前结论基于 3 局，不代表其在其他板子或角色下都会采用同样方式。证据：`game-003 / E-day1-speech-02`、`game-007 / E-day1-speech-05`、`game-010 / E-day2-speech-01`。

### 示例 5：长期画像不足

坏：

> 只打了一局，但已经能看出 P1 喜欢倒钩。

好：

> 样本不足，暂不形成稳定画像。`game-011` 中出现过一次保留站边空间的表达，可以作为单局观察查看。证据：`game-011 / E-day1-speech-09`。

## 10. 给 A 线程的接口建议

A 线程负责 schema、pipeline 和分析器。建议先定义领域接口，再决定如何迁移当前 `wolflens/memory_store.py` 的 v1 JSON：

1. 新增可校验的结构化模型：
   - `EvidenceRef`
   - `StyleDimensionObservation`
   - `PerGamePlayerStyleProfile`
   - `StablePattern`
   - `ChangingPattern`
   - `LongTermPlayerStyleProfile`
2. 聚合器只接收显式传入的单局画像，不默认读取整局 `all_events`。
3. 聚合器按 `dimension + value + applicable_contexts` 合并模式，保留支持证据和反例，不用最新 `style_summary` 覆盖历史。
4. 保持 `game_id` 幂等和 `player_name` 精确匹配。
5. 当前 `memory_store.py` 的 `style_summary`、`observed_patterns`、`evidence_ids` 可作为兼容字段保留；迁移时增加 adapter，不一次性破坏 v1 文件。
6. 长期画像与身份判断解耦。不得把“历史上更常提前锁票”等风格模式直接转成狼面加分。
7. 若长期画像影响 ToM，只能通过显式 adapter 提供保守的策略沟通提示；不得自动推断 `reasoning_level`、现实能力或心理状态。
8. 画像文本若使用 LLM 生成，必须经过 schema 校验、禁用词检查和证据引用检查；失败时退回规则模板。

建议后续测试：

- 少于 3 局时固定输出“样本不足，暂不形成稳定画像”；
- 相反新证据不会被覆盖丢失；
- 同一 `game_id` 重复更新不会重复累计；
- `Alice` 与 `alice` 不自动合并；
- 阶段画像不能引用未来阶段证据；
- `all_events` 画像会标注为事后复盘；
- 缺少 `evidence_id` 的强结论拒绝写入；
- 禁用词会触发拒绝或模板降级；
- 长期画像不会改变身份风险分数。

## 11. 给 C 线程的接口建议

C 线程只消费 adapter 输出，不在 UI 中生成画像事实。建议：

1. 页面标题固定使用“游戏风格 / 策略画像”，不要使用“性格画像”。
2. 默认先展示 `sample_status`、样本局数、不确定性和 1 至 3 条摘要；证据 ID 放在可展开的“证据详情”中。
3. `sample_status == "insufficient"` 时显示固定空状态：“样本不足，暂不形成稳定画像。”
4. 单局画像和长期画像明确分区，避免用户把本局观察误认为长期标签。
5. `visible_events` 与 `all_events` 使用不同标签：“仅使用当时可见信息”与“事后完整复盘信息”。
6. 不用历史画像给玩家增加“狼面”颜色、风险徽标或身份概率。
7. 保存入口必须明确表示“主动保存到本地记忆”；默认关闭，不暗中上传或保存原文。
8. UI 只能展示 adapter 提供的建议、证据和不确定性，不根据玩家名称或 mock 数据补充结论。

## 12. 与当前实现的关系

当前 `wolflens/memory_store.py` 已提供本地旁路存储和最小聚合能力：

- 显式保存已记录对局；
- 不接收完整 `raw_text`；
- 精确名称匹配；
- 保留 `game_id`、`evidence_ids`、`visibility_scope` 和 `visible_through_phase`；
- 保存与画像更新分离。

本规范是下一步领域模型建议，不代表当前代码已经实现全部字段和更新算法。后续应由 A 线程小步迁移，先补结构化 adapter 和测试，再调整存储版本；C 线程不应在 UI 内自行实现聚合逻辑。
