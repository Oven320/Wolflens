# WolfLens SFT 数据集 v0 示例包

建议把本目录复制到你的项目：

```text
D:\Github\wolflens\data\sft\
```

如果项目里没有 `data` 文件夹，就新建。

## 文件说明

- `wolflens_sft_v0_example.jsonl`：示例训练样本，ShareGPT/messages 格式。可以作为第一版人工/半自动数据集的起点。
- `wolflens_sft_blank_template.jsonl`：空白样本模板。后续你构造新样本时可以复制这一行再改。
- `wolflens_output_schema_v0.json`：助手输出 JSON 的字段约束，用来做格式检查。

## 每条样本的基本结构

```json
{
  "messages": [
    {"role": "system", "content": "WolfLens 系统约束"},
    {"role": "user", "content": "自然语言对局文本 + selected_player + 输出要求"},
    {"role": "assistant", "content": "严格 JSON 字符串"}
  ],
  "meta": {
    "project": "WolfLens",
    "task_type": "sft_review_advice",
    "game_id": "wolf_001",
    "selected_player": "P1",
    "schema_version": "wolflens_sft_v0",
    "board_config": "9人标准局：预言家、女巫、猎人、3狼人、3平民；屠边；有警长",
    "win_condition": "kill_side",
    "has_sheriff": true,
    "truth_completeness": "complete",
    "verification_ready": true,
    "dataset_use": "reasoning_verification"
  }
}
```

## 助手输出字段

助手输出必须是 JSON 字符串，顶层字段固定为：

```text
schema_version
selected_player_advice
good_faction_advice
wolf_faction_advice
review_summary
quality_flags
```

四个建议块都必须包含：

```text
title
phenomenon  # 现象
analysis    # 分析，禁止写“原因”
advice      # 建议
evidence_refs
```

## 构造数据时的优先规则

1. 同一局至少做多个 selected_player 样本，例如 P1、P2、低信息玩家、关键归票位。
2. 不同 selected_player 的个人建议不能完全一样。
3. 所有文本使用“现象 / 分析 / 建议”，不要再出现“原因”。
4. `wolf_faction_advice` 必须是狼人阵营视角，不要写成好人阵营提醒。
5. 不要让模型输出绝对身份定论，例如“P2 一定是狼”。建议使用“值得复查”“倾向”“需要追问”。
6. 先做 50 条高质量样本，比直接做 500 条粗糙样本更有用。
7. `win_condition` 必须独立使用 `kill_side` 或 `kill_all`；`has_sheriff` 必须独立使用布尔值。
8. `has_sheriff=false` 时，公共文本和建议都不能出现上警、警下、警徽流、警徽归属或警长归票。
9. 推理验证样本必须使用 `complete / true / reasoning_verification`；身份不全的样本只能使用 `partial / false / style_alignment`。
10. 12 人 A 级样本必须在 `hidden_truth_for_dataset_construction.identities` 写清全部 12 个玩家身份。

## Blank Template 兼容扩展

`wolflens_sft_blank_template.jsonl` 保持只读，继续作为 assistant 输出结构和基础 meta 结构的基准。
当前 candidates 在基础 meta 上新增 `win_condition`、`has_sheriff`、`truth_completeness`、`verification_ready` 与 `dataset_use`。
`case-to-sft` 会检查这些字段，同时拒绝其他未声明的 meta 扩展。

## verified30 审核集

- `wolflens_sft_candidates.jsonl`：保留原始 30 条候选，不覆盖。
- `wolflens_sft_candidates_verified30.jsonl`：补齐隐藏真相后的推理答案验证审核集。
- `wolflens_sft_candidates_verified30.pretty.json`：verified30 的人工核查版本。

## 推荐目录

```text
D:\Github\wolflens\data\sft\
├─ wolflens_sft_v0_example.jsonl
├─ wolflens_sft_blank_template.jsonl
├─ wolflens_output_schema_v0.json
└─ README.md
```

后续如果数据变多，可以再拆成：

```text
D:\Github\wolflens\data\sft\train.jsonl
D:\Github\wolflens\data\sft\val.jsonl
D:\Github\wolflens\data\sft\test.jsonl
```
