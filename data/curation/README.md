# WolfLens 数据收集与重构评估

这个目录用于筛选可重构为 WolfLens SFT 样本的材料。目标是保留来源、规则评估结果和人工改写骨架，
不是把网页长文直接塞进训练集。

## 文件

- `sources.jsonl`：来源索引和许可备注。
- `raw_texts.jsonl`：人工导入或保守单 URL 抓取的原始材料。
- `assessed_texts.jsonl`：规则评估结果。
- `reconstruction_candidates.jsonl`：值得人工重构的材料。
- `rejected_texts.jsonl`：不适合继续处理的材料。
- `case_notes.jsonl`：case note 草稿或人工补全记录。
- `sft_candidate_audit.jsonl`：原始 30 条 SFT 候选的 A/B/C 审查结果。
- `case_notes_verified30.jsonl`：补齐完整隐藏真相后的 verified30 case notes。
- `../sft/wolflens_sft_candidates.jsonl`：训练用 JSONL，一行一条模板同构样本。
- `../sft/wolflens_sft_candidates.pretty.json`：人工核查用缩进 JSON array。
- `../sft/wolflens_sft_candidates_verified30.jsonl`：推理答案验证审核集。
- `../sft/wolflens_sft_candidates_verified30.pretty.json`：verified30 人工核查文件。

## 完整流程

```powershell
python tools/curate_werewolf_data.py init
python tools/curate_werewolf_data.py ingest-local --path data/curation/local_texts
python tools/curate_werewolf_data.py assess --input data/curation/raw_texts.jsonl
python tools/curate_werewolf_data.py build-case-note --input data/curation/reconstruction_candidates.jsonl
python tools/curate_werewolf_data.py case-to-sft --input data/curation/case_notes.jsonl
python tools/verify_werewolf_review_batch.py
python tools/curate_werewolf_data.py --self-test
```

## 合规边界

- 不默认批量爬取，不递归抓取，不绕过登录、验证码、反爬或付费墙。
- B站、知乎、豆瓣、节目视频等来源默认只记录索引，字幕或笔记由人工导入。
- 单 URL 抓取先检查 robots.txt。实现遵循 [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html)，并参考 [Google robots.txt 说明](https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt)。
- 真实节目或论坛材料不应直接作为最终 SFT 长文本。case note 只生成短摘要骨架，必须人工改写。
- `public_game_text` 只能保存公开信息。真实身份、狼人刀口和守卫守护对象只写入 `hidden_truth_for_dataset_construction`。
- `case-to-sft` 会拒绝公共文本中的明显隐藏信息模式，并优先使用人工填写的 `assistant_answer`。
- `case-to-sft` 不覆盖 `../sft/wolflens_sft_blank_template.jsonl`，只读取它的第一行做结构校验。

## 保留什么

优先保留：有玩家、白天发言、投票、出局或死亡、对跳或阵营思路的完整对局材料。
只有术语的内容放入术语参考；只有视频标题或简介的内容通常只做来源索引；没有具体对局过程的材料舍弃。

## 通用前置规则

每条 case note 必须独立填写 `win_condition` 和 `has_sheriff`。角色板子、胜利规则和警长环节分开记录，
不要从 6 人、9 人或 12 人自动推断规则。无警长样本不能出现警长专属话术。
第零夜死亡玩家如有遗言，公共文本必须包含遗言。死人后续不能继续发言。
发言顺序和隐藏夜间行动需要人工复核，脚本不会自动编造。

## 推理验证分级

- A 级：`complete / true / reasoning_verification`。板子、规则、全部玩家身份和隐藏真相可核验。
- B 级：`partial / false / style_alignment`。语言可用于风格对齐，但不能当作推理答案基准。
- C 级：`missing / false / reject`。只保留来源参考，不进入 verified30。

12 人 A 级样本必须写满 12 个玩家身份。`verified30` 是原创重构审核集，完整身份、狼刀、守护和药物信息只保存在隐藏字段中。
