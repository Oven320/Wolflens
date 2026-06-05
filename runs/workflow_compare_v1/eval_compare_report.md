# WolfLens workflow_compare_v1 评测对比

| Workflow | Active / Rows | Overall | Schema | Grounding | Player Specific | Human Tone | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| profile_rule_v1 | 27 / 27 | 0.905 | 1.0 | 0.533 | 1.0 | 1.0 | ok |
| sft_adapter_v2 | 0 / 27 | 0.528 | 0.0 | 0.0 | 0.0 | 0.4 | skipped_no_cached_base_model_or_reliable_free_generation |
| structured_prompt_v1 | 0 / 3 | 0.526 | 0.0 | 0.0 | 0.0 | 0.4 | skipped_no_provider |
| critic_refine_prompt_v1 | 0 / 3 | 0.526 | 0.0 | 0.0 | 0.0 | 0.4 | skipped_no_provider |

结论：当前只有 `profile_rule_v1` 实际生成产品可用结果；prompt/critic 分支已生成 prompt，等待外部强模型；bootstrap_v2 adapter 不建议作为默认。
