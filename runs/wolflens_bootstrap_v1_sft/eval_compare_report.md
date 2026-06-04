# WolfLens Bootstrap v1 Smoke Eval Compare

## Summary

- Base model used for inference: `Qwen/Qwen2.5-0.5B-Instruct`
- Adapter path: `models/wolflens_bootstrap_v1_lora`
- Training status: `fallback_trained`
- Train samples: 24
- Eval samples: 6
- Epochs: 3
- Final train loss: 2.2168328364690146
- Final eval loss: 2.1648714542388916

The intended 1.5B model was not available from local cache and network access to HuggingFace was blocked. The smoke run correctly fell back to `Qwen/Qwen2.5-0.5B-Instruct`.

## Inference Smoke

- Base JSON/schema pass: 1 / 3
- Adapter JSON/schema pass: 2 / 3
- Result: slight improvement, but not stable enough for product use.

Observed behavior:

- The base model often returned a shallow single-block JSON with `phenomenon / analysis / advice`, missing WolfLens top-level blocks.
- The adapter more often followed the requested top-level schema, but still failed one of three eval generations.
- No `cause` field appeared in the passed checks.

## App Readiness Checks

Both reports passed data/advice readiness checks:

- `runs/wolflens_bootstrap_v1_sft/eval_report_base.json`
- `runs/wolflens_bootstrap_v1_sft/eval_report_after_train.json`

These checks validate data and approved AnalysisRecord readiness, not full model quality.

## Criteria

1. selected_player 建议是否更围绕当前玩家：提升。Adapter schema pass 增加，且通过样本能保留 selected_player 块。
2. 好人阵营建议和狼人阵营建议是否更不同：持平。Readiness 检查中 base / adapter 使用同一 approved record 基准，均通过。
3. 是否减少模板句：持平。当前 smoke inference 只测 3 条，无法证明明显减少。
4. 是否仍引用具体发言、投票或行动：持平。Approved records 具备引用；模型自由生成仍需更多样本验证。
5. 是否出现 cause 字段：通过。Smoke 检查未在通过样本发现 `cause`。
6. 无警长是否误用警徽相关话术：通过。Readiness 检查通过。
7. 是否出现明显幻觉或隐藏信息泄露：未发现明确隐藏信息泄露，但 0.5B 输出仍有概括化和 schema 漏块。

## Five-Sample Human Notes

- `boot_v1_001_6p_standard_good_win`：持平。数据级检查通过；未单独跑模型生成。
- `boot_v1_004_9p_standard_wolf_win`：持平。数据级检查通过；未单独跑模型生成。
- `boot_v1_005_12p_standard_good_win`：持平。数据级检查通过；未单独跑模型生成。
- `boot_v1_007_12p_white_wolf_king_good_win`：持平。数据级检查通过；未单独跑模型生成。
- `boot_v1_010_10p_kill_all_wolf_win`：提升。该局 eval smoke 中 adapter 比 base 更接近完整 schema，但仍未稳定到 3/3。

## Conclusion

This run completed the reproducible small LoRA loop:

SFT -> train -> adapter -> inference smoke -> base/adapter readiness comparison.

The adapter is usable as a smoke artifact, not as a product-quality model. The current 30 rows are enough to verify the pipeline, but more data is needed before relying on the model output. The next practical target is expanding to 60 labeled AnalysisRecords and rerunning the same smoke loop, preferably with `Qwen/Qwen2.5-1.5B-Instruct` cached locally or available through a network-enabled environment.
