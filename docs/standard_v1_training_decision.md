# standard_v1 Training Decision

## Decision

Run `standard_v1` only as a LoRA smoke trial. Do not make it the WolfLens default model.

The product default remains `profile_rule_v1`, because it is grounded in parser/profile outputs and currently gives the most reliable factual control. The `standard_v1` adapter is only meant to test whether a small human-supervised seed set can stabilize WolfLens JSON format and reduce stiff wording.

## Constraints

- Data size: 27 player-level rows from 3 human-supervised seed games.
- Source level: `human_supervised_seed`.
- Dataset status: `standard_v1_smoke`.
- Not gold: true. These rows are not A0 real-program full gold.
- Local GPU target: RTX 4060 Laptop 8GB.
- Prior result: 1.5B was not reliably cached/available; 0.5B LoRA smoke ran but free generation was unstable.
- Training target: format and user-style alignment, not replacing parser/profile reasoning.

## Method

- Use TRL/Transformers Trainer + PEFT LoRA through `tools/train_wolflens_sft.py`.
- Prefer locally cached model files.
- Try `Qwen/Qwen2.5-1.5B-Instruct` first if cached.
- Fallback to `Qwen/Qwen2.5-0.5B-Instruct`.
- Do not require bitsandbytes.
- Do not overwrite bootstrap adapters.

## Commands

```powershell
python tools\validate_standard_v1_sft.py --input data\sft\exports\wolflens_sft_standard_v1.jsonl
python tools\train_wolflens_sft.py --config configs\sft_standard_v1_smoke.json --train
python tools\run_bootstrap_inference_smoke.py --config configs\sft_standard_v1_smoke.json
python tools\compare_standard_v1_outputs.py
```

## App Mode

If the adapter trains successfully, test it explicitly:

```powershell
$env:WOLFLENS_MODEL_MODE="standard_v1_sft"
$env:WOLFLENS_ADAPTER_PATH="models/wolflens_standard_v1_lora"
streamlit run app.py
```

Do not set this mode as default unless evaluation shows it clearly beats `profile_rule_v1` on schema, grounding, P7 handling, and faction-advice specificity.
