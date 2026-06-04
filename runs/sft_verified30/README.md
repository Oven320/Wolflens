# verified30 LoRA 试跑

本目录保存 verified30 小规模微调链路的运行记录。

## 运行命令

```powershell
python tools/train_wolflens_sft.py
python tools/train_wolflens_sft.py --train
python tools/test_sft_model_outputs.py
```

## 当前结果

- 训练数据：`data/sft/wolflens_sft_candidates_verified30.jsonl`
- 基座：`Qwen/Qwen2.5-0.5B-Instruct`
- 方式：FP16 LoRA，1 epoch，rank 8
- adapter：`models/wolflens_sft_verified30_lora/`
- 训练状态：见 `train_status.json`
- 数据校验状态：见 `validation_status.json`
- 输出评测：见 `eval_report.json`

当前 adapter 已跑通本地加载与推理，但抽查 5 条均未完整遵守 WolfLens 四块 JSON schema。它是链路试跑产物，不应直接覆盖稳定 pipeline 输出。
