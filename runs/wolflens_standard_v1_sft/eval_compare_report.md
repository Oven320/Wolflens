# standard_v1 eval compare

- base: see_inference_report
- profile_rule_v1: ok (default remains profile_rule_v1)
- bootstrap_v2: adapter_exists_not_promoted
- standard_v1: trained
- standard_v1 base_model_used: Qwen/Qwen2.5-0.5B-Instruct
- standard_v1 final_train_loss: 1.6330465806855097
- standard_v1 final_eval_loss: 0.8651794791221619
- standard_v1 inference: failed
- standard_v1 target schema_ok: True
- standard_v1 target p7_ok: True

Conclusion: standard_v1 can be tested as an optional adapter only if training and inference smoke both pass. It should not replace profile_rule_v1 on this dataset size.
