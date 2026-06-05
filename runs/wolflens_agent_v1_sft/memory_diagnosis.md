# WolfLens agent_v1 Training Memory Diagnosis

- Generated at: `2026-06-05T15:27:28.860215Z`
- Python: `3.12.7 | packaged by Anaconda, Inc. | (main, Oct  4 2024, 13:17:27) [MSC v.1929 64 bit (AMD64)]`
- Platform: `Windows-11-10.0.22631-SP0`
- CUDA available: `True`
- GPU: `NVIDIA GeForce RTX 4060 Laptop GPU` / `8.0 GB`
- System RAM available: `2.15 GB`
- Model path: `D:/Github/wolflens/.hf-cache/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/989aa7980e4cf806f80c7fef2b1adb7bc71aa306`
- Config/tokenizer: `ok` / `ok`
- Model load attempted: `False`
- OSError 1455 seen: `True`

## Recommendation

Do not block product work on LoRA. Use agent_v1 local_profile now. For 1.5B training on Windows, increase page file to 32768-65536 MB, close memory-heavy apps, or use WSL2/Linux CUDA/cloud GPU. No 0.5B fallback should be used for this smoke.
