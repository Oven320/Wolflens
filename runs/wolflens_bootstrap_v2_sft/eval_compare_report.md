# WolfLens Bootstrap v2 Smoke Comparison

## Summary

- Bootstrap v2 SFT export: 60 rows.
- Train/eval split: 48 train / 12 eval, grouped by `game_id`.
- Training status: fallback trained.
- Preferred model `Qwen/Qwen2.5-1.5B-Instruct` was not available locally and network access to Hugging Face failed.
- Actual trained model: `Qwen/Qwen2.5-0.5B-Instruct`.
- Adapter path: `models/wolflens_bootstrap_v2_lora`.

## Training Metrics

- final_train_loss: `1.9786718156602647`
- final_eval_loss: `1.4907063245773315`
- max_seq_length_used: `2048`
- train_samples: `48`
- eval_samples: `12`

## Inference Smoke

- base pass: `0 / 3`
- adapter pass: `0 / 3`
- Status: failed.

The adapter exists and can be loaded, but free generation still does not reliably produce the strict WolfLens four-block JSON schema. The sampled adapter outputs were often malformed, truncated, repetitive, or used incorrect nested structures. This means the adapter should not be treated as product-stable.

## App/Data Readiness Checks

- base data readiness: ok
- bootstrap_v1_sft data readiness: ok
- bootstrap_v2_sft data readiness: ok

These checks validate approved records, player-specific advice references, faction advice difference, no `cause` field, no-sheriff wording, speech coverage, and vote coverage. They do not prove free-generation quality.

## Comparison

- JSON schema free-generation pass rate: base `0/3`, bootstrap_v2 adapter `0/3`.
- Selected-player grounding in approved data: v1 ok, v2 ok.
- Good/wolf faction distinction in approved data: v1 ok, v2 ok.
- No-sheriff forbidden terms in approved data: v1 ok, v2 ok.
- Training loss improved versus prior v1 smoke, but inference quality is not yet reliable enough.

## Recommendation

Do not ship `bootstrap_v2_sft` as the default generation model. Keep it as a smoke-training artifact. The next useful step is to improve inference constraints and data quality before expanding to 100 rows: shorter assistant JSON, stricter output-only loss formatting, and a post-generation repair/validation loop.
