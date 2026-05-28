# WolfLens 评估数据集调研

WolfLens 既可以用人工评估，也可以逐步接入社交推理相关数据集做自动化评估。

## 1. Werewolf Among Us

- 内容：Werewolf/Among Us 风格多人社交推理数据，包含对话转录、视频、多轮游戏结果和 persuasion strategy annotations。
- 可用于：
  - persuasion strategy recognition
  - vote prediction
  - role/vote/outcome-based report evaluation
  - evidence extraction
- 对 WolfLens 的价值：可评估 SpeechSignalAgent 是否识别出 persuasion / pressure / cautious analysis 等信号。
- 参考：https://arxiv.org/abs/2212.08279 ，https://bolinlai.github.io/projects/Werewolf-Among-Us/

## 2. Mafiascum Dataset

- 内容：700+ 局论坛 Mafia 游戏文本，玩家有 deceptive / non-deceptive roles。
- 可用于：
  - deception detection
  - mafia/wolf role ranking
  - long-form forum-style replay compression
- 对 WolfLens 的价值：适合测试长文本压缩、证据抽取和角色风险排序。
- 参考：https://arxiv.org/abs/1811.07851

## 3. AIWolf logs / AIWolf competition

- 内容：AIWolf 竞赛日志，包含 agent 行动、对话和规则流程。
- 可用于：
  - action-conversation consistency
  - naturalness/coherence evaluation
  - rule legality and dialogue-action alignment
- 对 WolfLens 的价值：适合验证 RuleAgent、StateTracker 和 CounterfactualSimulator 是否与规则事件一致。
- 参考：https://aiwolf.org/en/archives/category/program ，https://www.kaggle.com/datasets/cashfeg/aiwolf-log

## 4. Idiap WOLF

- 内容：狼人杀音视频语料，包含小组游戏中的音频、视频和群体行为。
- 可用于：
  - future multimodal extension
  - audio-video human interaction analysis
- 对 WolfLens 的价值：未来扩展到表情、语音、沉默时间和互动模式时可参考。
- 参考：https://zenodo.org/records/4633635

## 5. C2W2D Chinese Werewolf Deception Database

- 内容：中文狼人杀欺骗/诚实检测相关数据方向。
- 可用于：
  - Chinese deception/honesty detection
  - future video-based lie/suspicion evaluation
- 对 WolfLens 的价值：中文场景下的发言信号和欺骗检测更贴近目标用户。
- 备注：v0.3 只做调研记录，未接入该数据。

## 6. 自建小型评测集

当前最现实的路线是在 `examples/eval_cases/` 中维护 10-20 个中文短局文本，并人工标注：

- expected_events
- expected_missing_info
- expected_key_conflict
- reasonable_risk_players
- counterfactual_direction

pytest 可以覆盖：

- parser 是否抽出关键事件。
- MissingInfoAgent 是否识别关键缺失。
- CounterfactualSimulator 方向是否与真实出局矛盾。
- CompactReport 是否足够短、是否包含证据 ID、是否不暴露 JSON/YAML。

v0.3 已先放入 5 个中文小样例，作为后续评估集雏形。
