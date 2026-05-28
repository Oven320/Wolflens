# 可选公共数据集与 Adapter 计划

本页只列出可选资源和接入计划，不默认下载任何数据。使用前必须检查 license、论文条款、仓库说明和再发布限制。

## Werewolf Among Us / PersuasionGames

用途：

- persuasion strategy recognition
- vote prediction
- evidence extraction
- 发言策略与票型关系评估

接入计划：

- 手动下载到 `data/raw/werewolf_among_us/`。
- 转换为 `examples/public_games/werewolf_among_us/games.jsonl`。
- 保留 `license_note` 和原始来源引用。

## AIWolf / AIWolfDial resources

用途：

- action-conversation consistency
- rule legality
- dialogue-action alignment
- 多智能体游戏日志结构化

接入计划：

- 先支持 action / talk / vote / status 的 adapter。
- 不直接训练模型，先用于 parser 和 rule legality evaluation。

## Mafiascum Dataset

用途：

- 长论坛局压缩
- deception / role ranking
- long-form replay summarization

注意：

- Mafiascum 属于论坛风格数据，必须特别注意使用条款和隐私边界。
- WolfLens 不应默认爬取论坛；只支持用户本地提供并确认可用的数据。

## boluoweifenda / werewolf open-source dataset

用途：

- 中文狼人杀文本或问答式样例
- 中文 parser 和 stance interpreter 评测

接入计划：

- 检查仓库 LICENSE 后再决定是否支持自动 adapter。
- 初期只记录数据格式转换说明，不内置数据。

## LLM Mafia / Human Mafia dataset references

用途：

- Mafia 场景下的欺骗、说服、投票和角色推理评估。
- 验证 WolfLens 是否能迁移到 Mafia 规则。

## Adapter 输出格式

所有来源最终统一到：

```text
examples/public_games/{source}/games.jsonl
```

每行：

```json
{
  "game_id": "...",
  "source": "...",
  "language": "zh/en/ja",
  "ruleset": "...",
  "players": [],
  "events": [],
  "speeches": [],
  "votes": [],
  "night_actions": [],
  "final_roles": {},
  "winner": "",
  "license_note": ""
}
```

## 当前不做

- 不默认下载大文件。
- 不默认爬论坛。
- 不把 license 不明确的数据放进仓库。
- 不把公开数据和用户私有复盘混在一起。
