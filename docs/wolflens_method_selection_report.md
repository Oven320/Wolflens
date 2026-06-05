# WolfLens 复盘生成方案选择报告

更新时间：2026-06-05

## 背景

当前 WolfLens 已有三条强人工监督标准局 eval case、60 条 bootstrap SFT，以及一个 bootstrap_v2 LoRA smoke adapter。项目目标不是“能吐 JSON”这么简单，而是稳定地围绕中文狼人杀完整对局输出：

- 个人建议；
- 好人阵营建议；
- 狼人阵营建议；
- 复盘总结；
- 可追溯证据；
- 玩家级个性化；
- 不误读警长票、放逐票、夜死、警徽流和遗言。

硬件与现实约束：

- 当前本地为 RTX 4060 Laptop GPU，8GB 显存。
- 之前 1.5B 模型因 Hugging Face 网络/缓存问题失败。
- 0.5B smoke 能跑通 LoRA，但自由生成严格 WolfLens JSON 不稳定。
- 当前高质量人工监督数据只有 3 条标准局；bootstrap SFT 仍偏小，不能承担复杂推理替代。

## 方法对比

| 方法 | 优点 | 风险 | 当前适配度 |
|---|---|---|---|
| 规则画像 + 话术库生成 | 稳定、可解释、可本地运行、便于定位误读 | 语言和复杂局势理解上限有限 | 高，适合作为默认底座 |
| 单强模型结构化输出 | 语言自然，能处理复杂上下文 | 成本、稳定性、schema 漂移，需 API | 中，适合 teacher / draft |
| 强模型初稿 + critic/refine + schema repair | 质量最高，能加入人工监督闭环 | 流程复杂，需要严格记录 prompt/output | 高，适合下一阶段主路线 |
| 多视角复盘再融合 | 能同时兼顾好人、狼人、裁判视角 | 容易互相矛盾，需要合并器和 critic | 中高，适合长期增强 |
| bootstrap_v2 LoRA adapter | 已有 smoke artifact，可做对照 | 0.5B 自由生成不稳，不能承担推理 | 低，不适合作默认 |
| 继续微调 Qwen 小模型 | 本地可控，可优化格式和话术 | 数据太少时会记模板，推理和证据归属不会自然解决 | 暂缓，只做 smoke |
| DSPy / prompt search | 可系统优化提示词 | 需要稳定 eval cases 和可调用模型 | 中，等 eval set 扩到 30+ 后再做 |
| Unsloth / TRL / PEFT LoRA | 低显存训练友好，适合 LoRA/QLoRA | Windows/依赖/显存/模型缓存仍是摩擦点 | 中，作为训练路线保留 |

## 当前推荐

### 产品默认方案

默认使用 **profile_rule_v1：本地 parser + player_profile + style phrase bank + schema 校验**。

原因：

1. 不依赖外部 API，无 key 也能跑。
2. 每个判断能追溯到事件、发言、投票、死亡、警徽流。
3. 对“夜死玩家不能写下一轮怎么说”“警长票不是压力票”等产品红线更容易写测试约束。
4. 当前数据量不足以让小模型可靠学习完整狼人杀推理。

### 标注 / 高质量输出方案

推荐下一步使用 **强模型初稿 + critic/refine + schema repair + 人工审核**。

具体流程：

```text
GameRecord / EvalCase
  -> structured generator prompt
  -> critic prompt 检查事实、证据、话术
  -> refiner prompt 修正
  -> schema repair
  -> human_reviewed=true
  -> AnalysisRecord
  -> 通过后才可导出 SFT
```

强模型只做草稿和 critic，不直接成为 gold。所有输出必须通过：

- schema 检查；
- grounding 检查；
- human tone 检查；
- player-specific 检查；
- 人工审核。

### 训练 / 微调方案

暂不建议马上训练。

训练条件：

1. 三条 eval case 的结构化事实全部稳定；
2. `profile_rule_v1` 关键事实识别正确；
3. 至少 30 条高质量 reference_analysis 可用；
4. SFT 输出通过 schema、grounding、human tone 检查；
5. 明确微调目标是“稳定格式/话术风格”，不是替代推理。

若训练：

- 使用 TRL + PEFT LoRA/QLoRA；
- 优先使用本地已缓存模型；
- 0.5B 只作为链路 smoke；
- 8B/14B 如需训练建议走 WSL2/Linux CUDA/云 GPU；
- 训练前后必须跑三条 human style eval case 对比。

## 长期增强路线

1. 扩 eval cases 到 30 条人工监督完整局。
2. 对每条生成 `expected_key_facts` 和 `expected_player_focus`。
3. 建立 workflow compare 固定榜单。
4. 引入强模型 generator/critic/refiner。
5. 人工 approve 形成 AnalysisRecord。
6. 再导出 SFT 并做 LoRA smoke。

## 本轮决策

- 不盲训。
- 不把 bootstrap_v2 adapter 设为默认。
- 不用 ExampleInput 直接训练。
- 当前默认：`profile_rule_v1`。
- 当前最佳下一步：修 profile/workflow 和人工监督集，优先处理 9 人 P7、12 人 P4/P6/P7 这类复杂身份动作位。
