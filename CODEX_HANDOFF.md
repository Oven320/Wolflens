# WolfLens 接力记录

## 2026-06-08 C 线程：Demo 稳定化与提交前检查

本轮只做 demo 稳定化、README 检查、隐私文件检查和提交前验证。未改 parser、visible_events、核心推理事实、pipeline、memory_store 主逻辑或 UI 结构。

修改文件：

- `.gitignore`
- `README.md`
- `docs/demo_cases/phase_visibility_demo_case.md`
- `docs/demo_cases/evidence_bundle_demo_case.md`
- `docs/demo_cases/erpm_demo_case.md`
- `CODEX_HANDOFF.md`

### Demo 稳定化

补齐 3 个可复现 demo：

1. `docs/demo_cases/phase_visibility_demo_case.md`
   - 增加输入文本、操作步骤、预期输出和截图位置。
   - 展示阶段复盘不偷看未来。

2. `docs/demo_cases/evidence_bundle_demo_case.md`
   - 增加 9 人局输入文本、操作步骤、不同玩家预期建议和截图位置。
   - 展示个人建议来自玩家证据包，而不是换名模板。

3. `docs/demo_cases/erpm_demo_case.md`
   - 增加输入文本、输出页编辑步骤、ERPM 卡预期字段和截图位置。
   - 展示用户改写建议 -> Preference Reflection Card -> 后续表达适配。

### README 检查

README 当前已包含：

- 项目一句话介绍；
- 核心流程图；
- 快速运行；
- DeepSeek API 配置；
- 无 API key fallback；
- 核心亮点；
- 记忆库和 ERPM 说明；
- 测试命令；
- 隐私说明；
- 当前限制；
- 后续计划。

### 隐私文件检查

- `.claude/`：存在，已被 `.gitignore` 忽略，未被 Git 跟踪。
- `data/feedback_store.json`：当前不存在，已被 `.gitignore` 忽略。
- `data/memory_store.json`：当前存在且内容为空模板：

```json
{
  "version": 1,
  "games": [],
  "players": {}
}
```

本轮已把 `data/memory_store.json` 加入 `.gitignore`，但它当前仍是 Git 已跟踪文件。提交前建议执行：

```powershell
git rm --cached data/memory_store.json
```

这样能保留本地文件，同时避免后续真实记忆数据被提交。

API key 检查：

- 用 secret-like regex 搜索 `sk-...`、AWS key、Google key、明文 api_key：未发现真实密钥。
- `.env.example` 只有空占位符和公开 base URL / 模型名。

### 运行检查

- Streamlit 临时启动：`python -m streamlit run app.py --server.headless=true --server.port=8503`，HTTP 200。
- DeepSeek live smoke：`python scripts\smoke_deepseek_live.py` 输出 `status: no_api_key`，说明当前环境未配置 key；无 key fallback 仍可用。
- `pytest -q`：`178 passed, 3 warnings`。

### 下一步建议

- 若准备提交 GitHub，先处理 `data/memory_store.json` 已跟踪问题。
- 建议 commit message：

```text
Finalize WolfLens review agent demo and ERPM memory docs
```

- 后续进入截图和 demo 演示阶段，不建议继续新增复杂功能。

## 2026-06-08 C 线程：阶段性收尾材料与 demo 文档

本轮只做阶段性整理和项目材料化。未改 parser、visible_events、核心身份推理事实、event schema、pipeline 或 UI 交互逻辑。

修改/新增文件：

- `README.md`
- `docs/STAGE_SUMMARY.md`
- `docs/MODULE_HIGHLIGHTS.md`
- `docs/INNOVATION_AND_LIMITATIONS.md`
- `docs/RESUME_AND_INTERVIEW_MATERIALS.md`
- `docs/demo_cases/README.md`
- `docs/demo_cases/erpm_demo_case.md`
- `docs/demo_cases/phase_visibility_demo_case.md`
- `docs/demo_cases/evidence_bundle_demo_case.md`
- `CODEX_HANDOFF.md`

### 本轮定位

将 WolfLens 收束为：

> Human-in-the-loop Werewolf Review Agent

它不是自动狼人杀玩家，也不是普通文本总结器，而是面向狼人杀复盘的证据约束、人类可修正、偏好可记忆的复盘 Agent 原型。

主线写法：

```text
自然语言对局文本
  -> 阶段化事件解析
  -> visible_events 防偷看未来
  -> 可视化人工修正
  -> 玩家 Evidence Bundle
  -> DeepSeek 双 Agent 复盘建议
  -> 用户直接修改建议
  -> ERPM 偏好反思记忆
  -> 后续相似建议表达适配
  -> 记忆库与玩家游戏风格画像
```

### 文档内容

- `STAGE_SUMMARY.md`：总结当前完成度、三大成果、谨慎表述点和 P0/P1/P2 后续路线。
- `MODULE_HIGHLIGHTS.md`：逐模块记录解决问题、当前实现、亮点、方法来源、WolfLens 适配和边界。
- `INNOVATION_AND_LIMITATIONS.md`：区分 ReAct、Reflexion、MemGPT、Generative Agents、HITL、DPO/RLHF 等已有方法迁移与 WolfLens 场景适配。
- `RESUME_AND_INTERVIEW_MATERIALS.md`：生成简历一行版、两行版、项目经历版、1 分钟 / 3 分钟介绍，以及尖锐问题回答。
- `docs/demo_cases/`：整理 Phase Visibility、Player Evidence Bundle、ERPM 三个 demo case。
- `README.md`：补充一句话定位、截图占位、ERPM 亮点、当前项目材料、评估指标和当前限制。

### 论文边界

文档中明确：当前 WolfLens 是项目级创新亮点 / 本科研究原型 / workshop demo 潜力，还不是成熟论文贡献。若要发论文，需要补标准复盘数据集、baseline、消融实验、用户实验、长期反馈日志和真实 LLM 调用对比。

### 测试结果

- 本轮主要为 Markdown 文档收尾。
- `pytest -q`：`178 passed, 3 warnings`。

### 下一步建议

- 如果进入提交材料阶段，优先整理 3 张截图和 3 个 demo 输入。
- 如果继续开发，优先 P0：DeepSeek live smoke、输出页 trace、HTML 不裸露、主流程不崩、README 运行步骤可复现。
- 不建议继续堆新 agent；下一阶段更适合做减法、截图和 demo 稳定化。

## 2026-06-08 C 线程：ERPM 证据约束偏好反思记忆

本轮把原有 Preference Memory 升级为 ERPM：Evidence-grounded Reflective Preference Memory。未改 parser、身份推理事实、visible_events，也未允许用户偏好覆盖 `evidence_ids`、`risk_level` 或玩家画像事实。

修改/新增文件：

- `app.py`
- `wolflens/feedback_store.py`
- `wolflens/agent_harness.py`
- `wolflens/agents/preference_distiller.py`
- `wolflens/agents/preference_retriever.py`
- `wolflens/agents/preference_effect_tracker.py`
- `wolflens/evaluation_metrics.py`
- `tests/test_erpm_memory.py`
- `tests/test_feedback_store.py`
- `docs/MEMORY_ALIGNMENT_DESIGN.md`
- `docs/HUMAN_FEEDBACK_ALIGNMENT.md`
- `docs/PROJECT_POSITIONING.md`
- `docs/ARCHITECTURE_OVERVIEW.md`
- `docs/EVALUATION_PLAN.md`
- `CODEX_HANDOFF.md`

### 方法定位

ERPM 借鉴 Reflexion、MemGPT、Generative Agents、fine-grained feedback、DPO/RLHF 的思想，但不是直接照搬，也不训练模型参数。

WolfLens 的场景适配是：

- 从用户修改复盘建议中提炼偏好反思；
- 将记忆分成 Game Memory / Player Profile Memory / Preference Memory / Feedback Log；
- 推理时检索偏好卡作为 AlignmentAgent style hints；
- evidence guard 保证偏好只影响表达，不改变事实。

### 实现内容

- `feedback_store` 中 `preferences` 从简单 rule 扩展为 Preference Reflection Card：
  - `card_id`
  - `source_feedback_ids`
  - `context_signature`
  - `edit_delta`
  - `preference_rule`
  - `retrieval_keys`
  - `strength/use_count/success_count/failure_count`
  - `disabled`
- 新增 `PreferenceDistiller`：把 opt-in edit 提炼成 ERPM card。
- 新增 `PreferenceRetriever`：按 `focus_type` 和 context 检索最多 3 张 card，跳过 disabled card。
- 新增 `PreferenceEffectTracker`：记录 success/failure，并调整 `strength`。
- `AgentHarness` 现在记录 `card_ids_used`，并把 ERPM card 转成 Alignment style hints。
- 记忆库 UI 的“反馈偏好 / 表达记忆”改为“表达偏好 / ERPM”，展示 card_id、prefer/avoid、来源反馈、强度、use/success/failure、启用/禁用、删除。

### 评估

新增 `wolflens/evaluation_metrics.py`：

- `template_score`
- `diversity_score`
- `evidence_preservation_rate`
- `preference_hit_rate`
- `overfit_warning_count`

新增 `docs/EVALUATION_PLAN.md` 说明 ERPM 的最小评估闭环和后续论文/展示所需 baseline、用户实验、消融实验。

### 测试结果

- `pytest -q tests\test_erpm_memory.py tests\test_feedback_store.py tests\test_feedback_ui.py tests\test_feedback_style_hints.py tests\test_alignment_agent_no_new_facts.py`：`24 passed, 1 warning`。
- `python -m py_compile wolflens\feedback_store.py wolflens\agent_harness.py wolflens\agents\preference_distiller.py wolflens\agents\preference_retriever.py wolflens\agents\preference_effect_tracker.py wolflens\evaluation_metrics.py app.py`：通过。
- `pytest -q`：`178 passed, 3 warnings`。

### 论文边界

当前 ERPM 是项目级创新亮点 / 研究原型，不是成熟论文贡献。如果要发展成论文，需要补：

- 标注评测集；
- baseline：无记忆、固定 style guide、ERPM；
- 用户实验；
- 消融实验；
- 更严格的 evidence preservation 与 overfit 分析。

## 2026-06-08 C 线程：Inference-time Human Feedback Alignment

本轮实现“人类直接修改建议 → Preference Memory → Alignment Agent 检索偏好”的最小闭环。未改 parser、事件解析、核心推理事实、visible_events、memory_store 主结构或玩家画像逻辑。

修改/新增文件：

- `app.py`
- `wolflens/feedback_store.py`
- `wolflens/agent_harness.py`
- `tests/test_feedback_store.py`
- `tests/test_feedback_ui.py`
- `tests/test_feedback_style_hints.py`
- `tests/test_alignment_agent_no_new_facts.py`
- `docs/HUMAN_FEEDBACK_ALIGNMENT.md`
- `docs/ARCHITECTURE_OVERVIEW.md`
- `docs/PROJECT_POSITIONING.md`
- `CODEX_HANDOFF.md`

### 方法定位

WolfLens 当前不做训练式 RLHF，也不做 fine-tuning。采用的是 inference-time feedback memory：

```text
Human Edit
  -> Feedback Log
  -> PreferenceDistiller
  -> Preference Memory
  -> Retrieval
  -> AlignmentAgent style hints
  -> StyleCritic / DiversityCritic
```

偏好只影响表达，不改变 `evidence_ids`、`risk_level`、玩家身份判断、玩家画像或阶段可见事件。

### UI 改动

- 个人建议主卡片下方新增“编辑建议”入口。
- 点击后在原位置展开文本框，用户直接改建议文本。
- 保存后当前页立即显示用户版本。
- 使用范围：
  - 仅本局使用；
  - 记住这种改法；
  - 作为同类建议风格参考。
- 用户可选择原因：
  - 太模板化；
  - 太强硬；
  - 证据不足；
  - 不像我的复盘习惯；
  - 其他。
- 记忆库底部新增“反馈偏好 / 表达记忆”折叠区，可查看和删除 opt-in 生成的偏好规则。

### Feedback / Preference schema

`feedback_store.json` 现在包含两个列表：

- `feedback`：单次用户修改日志。
- `preferences`：由 opt-in 修改提炼出的弱偏好规则。

Feedback Record 新增字段：

- `player_id`
- `focus_type`
- `apply_scope: current_game / future_similar_cases / this_game_only / future_same_player / future_all_reports`
- `warnings`

Preference Rule 字段：

- `preference_id`
- `source_feedback_ids`
- `scope`
- `target_type`
- `focus_type`
- `avoid_patterns`
- `prefer_patterns`
- `example_revision`
- `reason`
- `strength`
- `evidence_constraints`
- `last_used`
- `created_at`

### Agent 接入

- `feedback_store.retrieve_preference_rules()` 按 `target_type` 和 `focus_type` 检索偏好。
- `AgentHarness._style_hints()` 每次最多注入 3 条 Preference Rule。
- 注入内容作为 Alignment Agent 的 style hints，不进入 ReasoningAgent，也不覆盖证据。
- `save_feedback_with_optional_preference()` 在 opt-in 时保存 Feedback Log，并调用 `distill_preference_rule()` 生成 Preference Rule。

### OverfitGuard

- 单次反馈默认只作用当前局。
- 只有 opt-in 才进入 Preference Memory。
- 每条偏好初始 `strength=1`，同类反馈重复才提升强度。
- 每次最多注入 3 条偏好。
- 用户可在记忆库删除偏好。
- 用户修改若含“铁狼 / 必狼 / 定狼”等强断言且没有 evidence，会记录 warning：“该修改可能缺少证据支撑，只作为表达偏好保存。”
- Alignment 仍过滤未知玩家和未知 evidence_id，不能改变 risk_level。

### 测试结果

- `pytest -q tests\test_feedback_store.py tests\test_feedback_ui.py tests\test_feedback_style_hints.py tests\test_alignment_agent_no_new_facts.py`：`18 passed, 1 warning`。
- `python -m py_compile wolflens\feedback_store.py wolflens\agent_harness.py wolflens\agents\alignment_agent.py app.py`：通过。
- `pytest -q`：`172 passed, 3 warnings`。

### 已知限制

- Preference retrieval 仍是规则匹配，不是向量检索。
- 偏好冲突解决只做了强度合并，没有完整冲突管理 UI。
- 主 UI 重点接入个人建议；团队建议和总结建议已有 schema/反馈控件，但“直接主卡编辑”后续可继续统一。
- 这不是模型参数训练，不能包装成 RLHF 成果。

## 2026-06-08 C 线程：个人建议去重与玩家证据包

本轮只修“个人建议高度重复”的问题。未改 parser、事件解析、memory_store 主结构或页面主流程。

修改文件：

- `app.py`
- `wolflens/agent_harness.py`
- `wolflens/agents/alignment_agent.py`
- `wolflens/agents/reasoning_agent.py`
- `tests/test_agent_harness_fallback.py`
- `tests/test_advice_diversity.py`
- `CODEX_HANDOFF.md`

### 根因

- 旧 `AgentHarness._local_structured_claims()` 给不同玩家传入的是同一批全局 evidence，缺少该玩家自己的发言、落票、受票、冲突和公开结果上下文。
- `StyleRealizer` 的本地 fallback 仍有通用句架，导致无 key 或 LLM 失败时会退回“存活玩家模板 / 死亡玩家模板”。
- `claims` 识别过宽：玩家只是在评论“预言家对跳”，也可能被当成身份声明玩家，导致 P2/P5 这类评价者进入身份链模板。
- `StyleCritic` 之前只查固定标题和新增事实，没有检查“去掉玩家名后的语义重复”。

### 修复

- `AgentHarness` 新增 `player_contexts` 构造：
  - `alive_status`
  - `key_speeches`
  - `vote_actions`
  - `received_votes`
  - `claims`
  - `pressure_events`
  - `alignment_shifts`
  - `conflicts`
  - `public_results_related`
  - `evidence_ids`
  - `counter_evidence_ids`
  - `focus_type`
  - `unresolved_question`
- 本地 fallback 也会先用 `player_context` 改写每个玩家建议；无 API key 时不再原样保留重复模板。
- `focus_type` 目前覆盖：
  - `identity_claim_conflict`
  - `speech_vote_gap`
  - `late_follow_vote`
  - `counter_push`
  - `pressure_response`
  - `night_death_info`
  - `public_result_exit`
  - `low_information`
  - `generic_review`
- 身份声明识别改为只识别“自己跳身份 / 自己报查验 / 自己报查杀金水银水”，不会把评论别人对跳的普通发言当成身份声明。
- 死亡玩家如果生前有身份声明或查验链，会优先按其生前证据复盘，不再统一套“倒牌模板”。
- `AlignmentAgent` payload 增加 `player_contexts`，prompt 要求围绕该玩家具体动作和 `focus_type` 写，不允许换名模板。
- `StyleCritic` 扩展为轻量 DiversityCritic：
  - 去掉 P 编号和数字后计算文本相似度；
  - 检查同一句式开头重复；
  - 检查同一 `focus_type` 过度重复；
  - 检查非低信息建议是否缺少玩家专属 evidence/action。
- 输出页“结构化依据”展开区增加：
  - 复查切入点 `focus_type`
  - 关键发言
  - 投票动作
  - 收到的票
  - 相关冲突
  - 相关公开结果
  - 待追问问题

### 验证

- `pytest -q tests\test_advice_diversity.py tests\test_agent_harness_fallback.py tests\test_output_advice_personalization.py tests\test_alignment_agent_no_new_facts.py`：`17 passed, 1 warning`。
- `python -m py_compile wolflens\agent_harness.py wolflens\agents\alignment_agent.py wolflens\agents\reasoning_agent.py app.py`：通过。
- `pytest -q`：`166 passed, 3 warnings`。

### 已知限制

- `focus_type` 仍是启发式规则，不是训练分类器；复杂话术可能仍需后续 eval cases 扩充。
- 如果多个玩家确实只有相同类型的低信息跟票，系统会保留相同 `focus_type`，但文案会尽量引用不同动作。
- ReasoningAgent 仍是可选 LLM 增强；无 key 时由本地 `player_context` 与 fallback 文案负责多样性。

## 2026-06-08 C 线程：DeepSeek 调用可观测性与人类复盘话术再收敛

本轮继续按用户要求，只处理两个问题：DeepSeek 是否真实调用，以及输出建议是否仍像模板报告。未改 parser、事件结构、memory_store 主结构、可视化修正流程或三步页面结构。

修改文件：

- `app.py`
- `wolflens/agent_harness.py`
- `wolflens/agents/alignment_agent.py`
- `wolflens/agents/reasoning_agent.py`
- `tests/test_agent_harness_fallback.py`
- `tests/test_alignment_agent_no_new_facts.py`
- `CODEX_HANDOFF.md`

### 本轮诊断

- 运行 `python scripts\smoke_deepseek_live.py` 后输出：

```text
provider: deepseek
base_url: https://api.deepseek.com
model: deepseek-v4-flash
status: no_api_key
```

- 结论：当前 Codex / PowerShell 环境没有读到 `DEEPSEEK_API_KEY`。因此 DeepSeek 平台没有调用记录和消费是合理现象；如果用户已在其他终端或网页设置 key，当前 Streamlit/Codex 进程仍然读不到。

### 本轮修复

- `AgentHarness` trace 新增：
  - `deepseek_called`：是否真的向远端发起过请求。区别于 `alignment_used/reasoning_used`，后两者表示“模型结果是否被成功采用”。
  - `style_critic_used`：Alignment 输出后是否经过 StyleCritic 自审。
  - `style_hints`：本轮注入的 opt-in 用户偏好提示，最多 5 条。
- 输出页诊断区改为使用 `deepseek_called` 判断 “DeepSeek：已调用 / 未调用”，避免把“请求失败但发出过”误写成未调用。
- 输出页主区域增加 fallback 提示：如果 `fallback_used=True`，会显示“当前为本地 fallback，建议可能更模板化”，并列出 `fallback_reason`。
- `AlignmentAgent` 现在读取 `docs/style_examples/wolflens_human_style_examples.md`，作为弱风格参考注入 prompt payload。它仍只影响表达，不允许新增玩家、事实或 evidence_id。
- `ReasoningAgent` prompt 增强为玩家级复盘任务：要求找出每个重要玩家“最值得复查的一条线”，包括发言和落票是否连得上、强推/跟票是否有第一理由、是否站边摇摆、夜晚结果是否改变回看重点等，减少泛泛而谈。

### 测试结果

- `python scripts\smoke_deepseek_live.py`：`status: no_api_key`，这是当前环境真实状态。
- `pytest -q tests\test_agent_harness_fallback.py tests\test_alignment_agent_no_new_facts.py tests\test_output_natural_card_ui.py tests\test_llm_client_fallback.py tests\test_feedback_style_hints.py`：`14 passed, 3 warnings`。
- `pytest -q`：`161 passed, 3 warnings`。

### 已知限制

- 本轮仍没有真实 API key，因此没有完成 DeepSeek 成功调用 smoke；只确认 no-key 路径会明确暴露。
- ReasoningAgent 仍是可配置增强，默认不强制开启。若要让 DeepSeek 同时参与推理与改写，需要在启动 Streamlit 的同一个 shell 设置：

```powershell
$env:DEEPSEEK_API_KEY="..."
$env:WOLFLENS_ENABLE_REASONING_AGENT="1"
streamlit run app.py
```

- opt-in feedback 当前作为语言偏好弱提示，不训练模型，也不覆盖 evidence_ids 或身份判断。

## 2026-06-08 C 线程：DeepSeek live-call 诊断与 Alignment 去模板化

本轮只解决用户指定的两个问题：DeepSeek API 看起来未真实调用，以及输出建议仍太模板化。未改 parser、事件结构、memory_store 主逻辑或可视化修正流程。

修改/新增文件：

- `.env.example`
- `README.md`
- `app.py`
- `wolflens/llm_client.py`
- `wolflens/agent_harness.py`
- `wolflens/agents/alignment_agent.py`
- `scripts/smoke_deepseek_live.py`
- `docs/agent_llm_usage.md`
- `docs/llm_selection.md`
- `docs/style_examples/wolflens_human_style_examples.md`
- `tests/test_agent_harness_fallback.py`
- `tests/test_alignment_agent_no_new_facts.py`
- `tests/test_output_natural_card_ui.py`
- `CODEX_HANDOFF.md`

### DeepSeek 未真实调用的根因

- 当前 Codex / PowerShell 环境没有配置 `DEEPSEEK_API_KEY`。
- 运行 `python scripts\smoke_deepseek_live.py` 输出：

```text
provider: deepseek
base_url: https://api.deepseek.com
model: deepseek-v4-flash
status: no_api_key
```

- 旧 `LLMClient` 会把 HTTP / JSON / timeout 错误吞成 `None`，页面只能看到 fallback 结果，用户无法知道到底是没 key、鉴权失败、模型名错误还是 JSON 解析失败。

### 修复内容

- `LLMClient` 增加 `last_call_info`，记录：
  - provider
  - base_url
  - model
  - called
  - status
  - error_type
  - latency_ms
  - token_usage
  - http_status
  - response_preview
- 错误分类包括：
  - `no_api_key`
  - `auth_failed`
  - `insufficient_balance`
  - `model_not_found`
  - `timeout`
  - `json_error`
  - `request_error`
- 新增 `scripts/smoke_deepseek_live.py`，从环境变量读取 `DEEPSEEK_API_KEY`，默认 base_url 为 `https://api.deepseek.com`，默认模型为 `deepseek-v4-flash`。脚本不会打印 API key。
- 输出页诊断区现在展示：
  - DeepSeek：已调用 / 未调用
  - fallback：是 / 否
  - fallback_reason
  - error_type
  - provider
  - latency_ms
  - token_usage

### Alignment 去模板化

- 默认改为 **Alignment Agent + StyleCritic**。Reasoning Agent 通过 `WOLFLENS_ENABLE_REASONING_AGENT=1` 显式启用。
- Alignment prompt 改为自然狼人杀复盘风格：
  - 主卡不用“现象 / 分析 / 建议”标题；
  - 每条建议 80-160 字；
  - 允许自然短段，包含判断和下一步追问；
  - 不每条都写收益/风险；
  - 不重复固定开头；
  - 不新增玩家、角色、死亡、票型或 evidence_id。
- 新增 `StyleCritic` 规则自评，返回：
  - `human_style_score`
  - `template_score`
  - `repetition_score`
  - `evidence_grounded`
  - `added_new_facts`
  - `too_rigid`
  - `issues`
  - `rewrite_needed`
- 触发重写条件：
  - human_style_score < 4
  - template_score > 2
  - repetition_score > 2
  - added_new_facts
  - evidence_grounded 为 false
- 最多重写 1 次，避免成本失控。
- 输出页三张建议卡默认显示自然建议段落；结构化“现象 / 分析 / 建议”只放进“查看结构化依据”展开区。

### 验证结果

- `python scripts\smoke_deepseek_live.py`：`status: no_api_key`，确认当前环境没有真实 key，因此不会产生 DeepSeek 平台消费。
- 本地样例 trace：`fallback_used=True`、`fallback_reason=no_api_key`、`alignment_used=False`。
- `pytest -q tests\test_llm_client_fallback.py tests\test_agent_harness_fallback.py tests\test_alignment_agent_no_new_facts.py tests\test_output_natural_card_ui.py tests\test_output_advice_personalization.py tests\test_llm_client_model_mode.py`：`15 passed, 3 warnings`。
- `python -m py_compile` 针对本轮新增/修改 Python 文件：通过。
- `pytest -q`：`159 passed, 3 warnings`。

### 已知边界

- 本轮没有真实 API key，因此没有完成真实 DeepSeek 成功调用 smoke；只确认 no-key 路径明确可诊断。
- 如果用户在启动 Streamlit 的 PowerShell 之外设置 key，Streamlit 进程仍读不到，需要在启动同一个 shell 里设置 `DEEPSEEK_API_KEY`。
- Reasoning Agent 默认关闭是为了降低成本和减少模型参数不兼容导致的 fallback；复杂局可显式开启。

## 2026-06-08 C 线程：DeepSeek 双 Agent 输出增强与 LLM 选型

本轮按用户粘贴任务完成“调研 + 比选 + 最小实现”。目标是把输出页从纯本地模板话术升级为可选 LLM 增强的双 Agent 复盘输出，同时保持 local-first、schema 校验和 fallback。未改 parser、事件结构、可视化修正流程或核心状态追踪。

修改/新增文件：

- `.env.example`
- `README.md`
- `app.py`
- `wolflens/llm_client.py`
- `wolflens/schema.py`
- `wolflens/pipeline.py`
- `wolflens/agent_harness.py`
- `wolflens/agents/__init__.py`
- `wolflens/agents/reasoning_agent.py`
- `wolflens/agents/alignment_agent.py`
- `wolflens/agents/review_agent.py`
- `tests/test_llm_client_fallback.py`
- `tests/test_reasoning_agent_schema.py`
- `tests/test_alignment_agent_no_new_facts.py`
- `tests/test_agent_harness_fallback.py`
- `tests/test_feedback_style_hints.py`
- `docs/agent_llm_usage.md`
- `docs/ARCHITECTURE_OVERVIEW.md`
- `docs/PROJECT_POSITIONING.md`
- `docs/ROADMAP_AND_REFACTOR_PLAN.md`
- `docs/llm_selection.md`
- `CODEX_HANDOFF.md`

### 调研与模型比选结论

- WolfLens 不适合把整份报告交给一个大模型直接写。那样证据边界难校验，容易新增事实，且成本高。
- 更稳的结构是 **ReviewAgent 主控 + Reasoning Agent + Alignment Agent**：
  - `ReasoningAgent`：只做证据约束推理，输入结构化事件、玩家状态和 `evidence_store`，输出 `player_claims` / `team_claims` / `summary_claim`，必须保留 evidence_ids、不确定性和反证。
  - `AlignmentAgent`：只改写表达，输入 Reasoning 结构化结论、本地 `styled_outputs` 和用户 opt-in feedback style hints，输出更自然的狼人杀复盘话术；不能新增玩家、不能新增 evidence_id。
- 默认推荐 DeepSeek OpenAI-compatible endpoint：
  - `WOLFLENS_LLM_MODEL=deepseek-v4-flash`
  - `WOLFLENS_REASONING_MODEL=deepseek-v4-flash`
  - `WOLFLENS_ALIGNMENT_MODEL=deepseek-v4-flash`
- 如果后续复杂局需要更强推理，只建议单独提高 `WOLFLENS_REASONING_MODEL`；Alignment 继续使用轻量模型以控制成本和延迟。

### 代码实现

- `LLMClient` 新增 DeepSeek 优先配置：
  - `DEEPSEEK_API_KEY`
  - `DEEPSEEK_BASE_URL`
  - `WOLFLENS_LLM_MODEL`
  - `WOLFLENS_REASONING_MODEL`
  - `WOLFLENS_ALIGNMENT_MODEL`
- 仍兼容原有 `OPENAI_API_KEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL`。
- `AgentHarness` 负责：
  1. 调用 Reasoning Agent；
  2. 校验 JSON 和 evidence/player 边界；
  3. 读取 opt-in feedback style hints；
  4. 调用 Alignment Agent；
  5. 任一步失败即保留本地 `StyleRealizer` 输出；
  6. 记录 `review_agent_trace`。
- `PipelineResult` 新增 `review_agent_trace` 字段，用于诊断区展示，不影响主流程。
- `pipeline.py` 在本地 `StyleRealizer.build_outputs()` 之后调用 harness，因此无 key 或失败时输出与原本一致。
- 输出页开发者诊断区增加 ReviewAgent Trace：模型、reasoning/alignment 是否启用、fallback、warnings、tool_steps。

### 用户反馈如何进入 Alignment Agent

- `feedback_store.summarize_feedback_preferences()` 的 opt-in 反馈会作为弱 style hints 进入 `AgentHarness`。
- 单次反馈默认只作用当前局；只有用户勾选“记住这种改法”才进入长期偏好。
- 长期偏好只影响表达方式、建议排序和断言强度，不覆盖 evidence_ids，不训练模型参数。
- 每次最多注入 5 条 style hints，避免一次反馈让所有报告过拟合同一种说法。

### 防线

- 无 API key：`review_agent_trace.fallback_used=True`，保留本地输出。
- Reasoning JSON 无效：fallback。
- Alignment JSON 无效：fallback。
- Alignment 新增未知玩家或未知 evidence_id：忽略对应改写或过滤 ID。
- 仍不展示模型隐藏 chain-of-thought，只展示结构化 trace 和 warnings。

### 验证结果

- `pytest -q tests\test_llm_client_fallback.py tests\test_reasoning_agent_schema.py tests\test_alignment_agent_no_new_facts.py tests\test_agent_harness_fallback.py tests\test_feedback_style_hints.py tests\test_output_advice_personalization.py tests\test_llm_client_model_mode.py`：`15 passed, 1 warning`。
- `python -m py_compile` 针对新增/修改 Python 文件：通过。
- `pytest -q`：`155 passed, 3 warnings`。

### 已知风险

- 当前 `run_from_events` 仍默认接收整局修正事件。若未来要做“当时视角的阶段建议”，A 线程仍需把 `visible_events` 作为显式 pipeline 输入。
- 本轮没有真实调用 DeepSeek API，只实现 OpenAI-compatible 调用路径和无 key fallback；真实 key 下仍需人工 smoke。
- `deepseek-v4-flash/pro` 的模型名按本轮需求写入配置，具体可用性以后端服务实际 model list 为准。

### 下一步建议

1. 用真实 `DEEPSEEK_API_KEY` 跑 1-2 个短局 smoke，检查 JSON response_format、thinking 参数和模型名是否完全兼容。
2. 如果服务端模型名不同，只改 `.env.example` 和 `docs/llm_selection.md`，不要改 pipeline。
3. A 线程继续推进显式 `visible_events` pipeline 入口，避免阶段建议被全局事件污染。

## 2026-06-08 C 线程：圆环节点复用发言流头像

本轮只做最小 UI 修改，目标是修复可视化修正页圆环图玩家节点头像区域空白的问题。未改 pipeline、事件结构、session state 主逻辑、parser 或报告生成。

修改文件：

- `wolflens/ui_components.py`
- `CODEX_HANDOFF.md`

### 修改内容

- 新增 `svg_to_data_uri(svg)`，用于把现有 SVG 头像转成可嵌入 SVG `<image>` 的 base64 data URI。
- 圆环图 `generate_werewolf_circle_svg()` 中继续使用与发言流一致的 `get_avatar_by_player(player, size=avatar_size)`。
- 将原先“剥掉外层 `<svg>` 再把 inner SVG 塞进 clipPath”的不稳定做法，改为：

```text
get_avatar_by_player(player)
  -> svg_to_data_uri
  -> <image href="data:image/svg+xml;base64,...">
  -> clip-path 圆形裁剪
```

- 死亡玩家仍使用同一个头像，但保留 `style="filter:grayscale(1);opacity:.42;"`，并继续叠加红色斜杠和死亡标签。
- 未改变圆环布局尺寸、玩家名、存活/出局标签、发言胶囊、投票圆点或死亡状态逻辑。

### 验证结果

- `pytest -q tests\test_correction_ui_helpers.py tests\test_player_state.py tests\test_ring_player_count_stable.py tests\test_visual_phase_roundtrip.py`：`18 passed, 3 warnings`。
- `pytest -q`：`145 passed, 3 warnings`。
- 手动 SVG 检查：12 人局 `generate_werewolf_circle_svg()` 输出包含 12 个 `<image href="data:image/svg+xml;base64,...">` 头像。

### 已知边界

- Streamlit SVG 节点本身仍不可直接点击，仍依赖图下方/右侧的稳定编辑入口。
- 头像仍是本地 SVG/CSS 风格头像，不接外部头像 API。
- `python -m py_compile` 首次遇到 pycache 文件占用，使用 `PYTHONDONTWRITEBYTECODE=1` 后通过；这不影响运行和测试。

## 2026-06-07 C 线程：输出建议的人类反馈闭环

本轮按用户“Human Feedback Learning”补充要求，做了一个最小可用的人类反馈层。没有改 parser、phase normalizer、事件解析、`run_from_events` 主推理逻辑或 memory_store 主流程。反馈层位于报告生成之后：用户可以修正输出页建议，当前局立即使用修正版；只有勾选“记住这种改法”时，才写入本地反馈记忆。

修改/新增文件：

- `.gitignore`
- `app.py`
- `wolflens/feedback_store.py`
- `tests/test_feedback_store.py`
- `tests/test_feedback_ui.py`
- `docs/PROJECT_POSITIONING.md`
- `docs/ARCHITECTURE_OVERVIEW.md`
- `docs/ROADMAP_AND_REFACTOR_PLAN.md`
- `CODEX_HANDOFF.md`

### 功能实现

- 输出页三类建议卡现在在详情展开区提供轻量反馈入口：
  - `👍 有用`
  - `👎 不准`
  - `⚠️ 证据不足`
  - `✏️ 修改`
  - `📌 记住这种改法（写入本地反馈记忆）`
- 点击“修改”后出现编辑框；保存后写入 `st.session_state.feedback_overrides`，当前报告立即显示用户修正版。
- 当前局修正版会进入 `feedback_trace.user_modified_outputs`。
- 保存对局时会通过 `_result_with_feedback_overrides()` 把用户修正版套进 `styled_outputs`，因此本地记忆保存使用的是用户修正后的输出。
- 同一 `game_id` 再次生成报告时，会尝试从 `feedback_store` 加载 opt-in 修正版并覆盖展示。
- 开发者诊断的结构化数据中增加 `feedback_trace`：
  - `feedback_applied`
  - `feedback_warnings`
  - `user_modified_outputs`

### 新增反馈存储

`wolflens/feedback_store.py` 新增轻量本地 JSON store：

```text
data/feedback_store.json
```

`.gitignore` 已加入该文件，避免真实用户反馈被提交。

反馈记录字段：

- `feedback_id`
- `created_at`
- `game_id`
- `target_type`: `claim` / `evidence` / `advice` / `player_profile` / `risk`
- `target_id`
- `original_text`
- `user_action`: `accept` / `reject` / `edit` / `downscope` / `needs_evidence`
- `user_revision`
- `reason`
- `related_event_ids`
- `related_evidence_ids`
- `apply_scope`
- `opt_in_memory`

公开函数：

- `stable_game_id(...)`
- `make_feedback_record(...)`
- `save_feedback(...)`
- `list_feedback(...)`
- `latest_revisions_for_game(...)`
- `summarize_feedback_preferences(...)`

### 约束与边界

- 默认不保存完整原始对局文本；`game_id` 使用事件摘要和 raw hash 生成。
- 默认不写入长期反馈记忆，必须用户 opt-in。
- 反馈不是模型训练，不改变模型参数。
- 反馈只作为表达偏好和修正规则，不是事实真理。
- 反馈不能绕过 evidence_ids；缺少证据的反馈只能降低语气或提醒补证据，不能变成强身份判断。
- 记忆库仍不直接影响本局身份判断。

### 文档更新

- `docs/PROJECT_POSITIONING.md` 增加 Human Feedback Learning：用户修正建议，opt-in 后保存为本地反馈偏好，不做模型训练。
- `docs/ARCHITECTURE_OVERVIEW.md` 增加“人类反馈层”，说明输入、输出、schema、关键函数和接入位置。
- `docs/ROADMAP_AND_REFACTOR_PLAN.md` 增加反馈闭环边界、P0/P1/P2 与材料中推荐说法。

### 验证结果

- `python -m py_compile app.py wolflens\feedback_store.py`：通过。
- `pytest -q tests\test_feedback_store.py tests\test_feedback_ui.py tests\test_faction_advice_ui.py tests\test_memory_ui.py`：`8 passed, 3 warnings`。
- `pytest -q`：`145 passed, 3 warnings`。

### 已知限制

- 当前反馈入口主要接在三张建议卡：个人建议、阵营建议、复盘总结。
- 玩家风险、关键证据和玩家画像的精细反馈入口还未完全展开，但 schema 已支持 `risk`、`evidence`、`player_profile`。
- opt-in 反馈目前以“同局修正版”和“弱表达偏好”形式存在，尚未接入 report_writer 的 style hint。
- `data/feedback_store.json` 是本地文件；真实用户反馈不应提交仓库。

### 下一步建议

1. P1：把玩家风险卡、关键证据卡和玩家画像页接入同一套反馈控件。
2. P1：在报告生成前加载 opt-in 偏好作为 `style_hint`，但仍只影响表达，不影响身份判断。
3. P1：在记忆库页面增加“反馈记忆”只读入口，显示用户主动保存过的偏好规则。
4. P2：把多次 opt-in 反馈聚合成更稳定的偏好摘要，继续避免称为模型训练。

## 2026-06-07 C 线程：项目定位、架构审计与减法重构计划

本轮按用户要求只做项目包装与架构文档，不新增功能，不修改 pipeline、parser、UI、memory_store 或报告逻辑。目标是把 WolfLens 从“复杂 agent 展示”重新收敛为“狼人杀阶段化复盘工具 / LLM-assisted structured review pipeline”，并判断提交材料前是否需要减法。

修改/新增文件：

- `docs/PROJECT_POSITIONING.md`
- `docs/ARCHITECTURE_OVERVIEW.md`
- `docs/ROADMAP_AND_REFACTOR_PLAN.md`
- `CODEX_HANDOFF.md`

### 阅读范围

本轮阅读并审计了：

- `AGENTS.md`
- `CODEX_HANDOFF.md`
- `README.md`
- `app.py`
- `wolflens/pipeline.py`
- `wolflens/schema.py`
- `wolflens/parser.py`
- `wolflens/phase_normalizer.py`
- `wolflens/player_state.py`
- `wolflens/report_writer.py`
- `wolflens/ui_components.py`
- `wolflens/memory_store.py`
- `wolflens/player_memory_profile.py`
- `tests/` 下测试清单与关键回归测试
- `docs/` 现有文档清单

### 架构审计结论

当前真实主链路是：

```text
输入对局文本 / 文件 / 示例 / 板子
  -> WolfLensPipeline.parse_only
  -> InputNormalizer + GameParser + phase_normalizer
  -> GameConfig + GameEvent + TimelineFrame
  -> 可视化修正页按阶段使用 get_correction_phase_events
  -> 玩家改名 / 事件编辑 / 公开结果修正
  -> WolfLensPipeline.run_from_events(corrected_config, corrected_events)
  -> evidence / missing_info / state / report_writer / style_realizer
  -> 输出页三张建议卡 + 详情 + 可选本地记忆保存
```

项目已有阶段隔离、玩家改名、非法玩家引用、公开放逐、记忆库边界等测试防线。当前主要风险不是没有架构，而是 agent/analyzer 名称过多，材料中容易显得过度复杂。

建议提交材料时统一描述为：

```text
阶段化事件 -> visible_events -> 可视化修正 -> 证据链报告 -> 可选本地记忆库
```

ToM、策略生成、反事实、SFT 实验和 React 原型应作为辅助或后续扩展，不应压过主流程。

### 新文档内容摘要

- `docs/PROJECT_POSITIONING.md`：从狼人杀复盘真实痛点出发，说明项目解决文本碎片化、事后诸葛、缺少证据链、长期风格难沉淀和手动整理成本高的问题；明确 WolfLens 是阶段化复盘与策略辅助工具，不是自动对战平台。
- `docs/ARCHITECTURE_OVERVIEW.md`：按真实代码列出输入层、解析层、阶段状态层、可视化修正层、报告生成层、记忆层、UI 层；为每层写了作用、输入、输出、关键函数、是否影响主流程和已知风险。
- `docs/ROADMAP_AND_REFACTOR_PLAN.md`：明确当前存在 agent 架构叙事过度复杂的问题；建议做文档和默认界面的减法，不建议立刻删除大量代码；给出 P0/P1/P2 修复路线和 800 字以内夏令营老师版项目介绍。

### 测试结果

- 本轮只新增/更新文档，未运行 `pytest`。
- 未改 Python 代码、schema、pipeline、UI 或测试文件。
- 建议下一轮如果继续提交前整理，运行：

```powershell
pytest -q
```

### 已知风险

- `README.md` 仍偏 v0.3/v0.4 的 agent 展示风格，和本轮新文档的“减法叙事”还不完全一致。
- `pipeline.py` 仍串联较多 agent/analyzer 模块，产品材料里应谨慎称呼为“辅助分析器”，避免包装成重型 autonomous agent。
- `visible_events` 当前在 UI 层已有明确过滤，但全 pipeline 的“当时视角 vs 事后复盘”契约仍需要 A 线程进一步显式化。

### 下一步建议

1. P0：跑完整 `pytest -q`，确认近期 UI/解析回归没有破坏主流程。
2. P0：检查 Streamlit 三步流程，确保无 HTML 源码裸露、输出页无“分析失败”。
3. P1：按 `docs/ROADMAP_AND_REFACTOR_PLAN.md` 改写 README，让项目叙事从“多 agent 能力清单”收敛为“阶段化复盘工具”。
4. P1：准备一个 6/9 人局最小演示样例和截图说明，展示输入、修正、输出、证据详情和手动保存。

## 2026-06-06 C/A 线程：记忆库简洁可用版与画像误标修正

本轮目标是把上一轮完整记忆库闭环降噪成“简洁可用版”，并修复玩家画像把全局事件套到个人身上的问题。未改主 pipeline，历史画像仍不参与本局身份判断。

修改/新增文件：

- `app.py`
- `wolflens/memory_store.py`
- `wolflens/player_memory_profile.py`
- `tools/run_memory_smoke.py`
- `tests/test_memory_profiles.py`
- `tests/test_memory_ui.py`
- `runs/memory_store_smoke/memory_ui_simplify_report.md`
- `runs/memory_store_smoke/memory_ui_simplify_report.json`
- `CODEX_HANDOFF.md`

注意：工作区中 `data/examples_simulated_v1/example_cursor.json` 在本轮开始前已有未提交修改，本轮未触碰、未回退。

### UI 简化

- 记忆库顶部文案改为：这里只记录主动保存到本地的复盘；玩家画像只总结历史游戏风格，不代表现实人格，也不会直接影响本局身份判断。
- 空状态改为：保存一次复盘后，这里会出现历史对局和玩家特点总结。
- 历史对局默认只展示简洁卡片信息：
  - 标题 / `game_id`
  - 保存时间
  - 板子
  - 胜利规则
  - 是否有警长
  - 最终胜方
  - 玩家列表
  - 一句话主线摘要
  - 查看详情 / 删除对局
- 阶段摘要默认不展示，放进“展开阶段摘要”折叠区，并去重限量。
- 证据来源默认不展示，放进“调试信息 / 证据来源”折叠区，并只展示少量自然语言条目。
- 玩家画像默认不再展示行为概览 JSON、`observed_patterns` 长列表、`evidence_id` 长列表或重复来源对局。
- 玩家画像默认只展示：
  - 已记录对局数；
  - 样本较少提示；
  - 特点总结；
  - 常见倾向标签；
  - 可改进建议；
  - “查看依据”折叠区中最多 3 条代表性自然语言依据；
  - 来源对局列表。

### 画像提取修正

- `player_memory_profile.py` 不再把“事件内容里提到玩家名”默认视为该玩家证据。
- 标签只来自：
  - 该玩家作为 `actor` 的发言 / 投票 / 身份动作；
  - 该玩家作为 `target` 的被投、死亡、出局或被明确评价事件；
  - 明确评价该玩家行为的文本。
- `跳预言家` 改为严格声明匹配：`P1 跳预言家`、`P1 上警跳预言家`、`P1 上警对跳预言家`、`P1 自称/说自己是/认预言家`、`P1 ... 真预言家` 等。讨论别人对跳不会给自己打该标签。
- 移除了容易被讨论文本误触发的 `预言家对跳位`、`警长位`、`警徽流遗留位` 泛化标签。
- 样本少于 3 局时总标签限流，避免同时出现互相矛盾标签。
- 每个玩家保留少量代表性依据，按局去重限流，默认 UI 不展示底层 ID。

### 主线摘要修正

- 保存时的一句话主线摘要优先使用严格身份声明识别，不再直接沿用可能过度泛化的复盘 headline。
- 9 人标准局 smoke 当前主线为：`P7 和 P2 对跳预言家，P9、P5、P8 成为后续焦点。`
- 检查确认 P1/P9 没有被写进“身份对跳”。

### 验证结果

- `python -m py_compile wolflens\memory_store.py wolflens\player_memory_profile.py app.py tools\run_memory_smoke.py`：通过。
- `pytest -q tests\test_memory_profiles.py tests\test_memory_ui.py`：`8 passed`。
- `python tools\run_memory_smoke.py`：通过，使用 `data\eval_cases_human_style_v1\case_9p_standard\input.txt`。
- `pytest -q`：`140 passed, 3 warnings`。
- `git diff --check`：通过，仅提示若干文件下次 Git 触碰会 LF -> CRLF。

Smoke 输出：

- `runs/memory_store_smoke/memory_ui_simplify_report.md`
- `runs/memory_store_smoke/memory_ui_simplify_report.json`

Smoke 检查项全部为 true：

- 默认展示无 `evidence_id`；
- 默认展示无 JSON 行为概览；
- P1 未被标记为 `跳预言家`；
- 主线摘要未把 P1/P9 放进对跳；
- 删除对局后历史对局和画像均重建为空。

## 2026-06-06 C/A 线程：本地记忆库完整闭环

本轮完成用户要求的本地记忆库闭环：输出页主动保存当前复盘，记忆库查看历史对局，删除对局后重建玩家游戏风格 / 策略画像，同名玩家按显示名精确合并。未接云端，未改主 pipeline，历史画像不参与本局身份判断。

修改/新增文件：

- `.gitignore`
- `app.py`
- `wolflens/memory_store.py`
- `wolflens/player_memory_profile.py`
- `tools/run_memory_smoke.py`
- `tests/test_memory_profiles.py`
- `tests/test_memory_ui.py`
- `runs/memory_store_smoke/memory_smoke_report.md`
- `runs/memory_store_smoke/memory_smoke_report.json`
- `CODEX_HANDOFF.md`

注意：工作区中 `data/examples_simulated_v1/example_cursor.json` 在本轮开始前已有未提交修改，本轮未触碰、未回退。

### 功能实现

- 输出页按钮区现在为 `[保存对局] [导出报告] [分享]`，保存按钮位于导出报告左侧。
- 点击“保存对局”后调用 `save_current_game_memory()`，成功提示“已保存到本地记忆库”。
- 重复保存同一 `game_id` 或相同 `content_hash` 时抛出 `DuplicateMemoryError`，UI 提示“这局已经保存过”，不会静默追加重复记录。
- 保存失败会在 UI 显示明确错误。
- 记忆库页面读取新本地目录式存储，显示历史对局与玩家画像。
- 历史对局详情显示：标题 / `game_id`、保存时间、板子、玩家数、胜利规则、是否有警长、最终胜方、摘要、玩家、阶段摘要、证据来源。
- 删除对局需要勾选确认框；删除后调用 `delete_game_memory()` 并立即重建玩家画像。
- 玩家画像按同名玩家精确合并，展示参与局数、常见身份动作、发言风格、投票风格、常见风险、改进建议和来源对局。
- 少于 3 局时显示“样本较少，画像只作参考。”。
- UI 与保存记录均明确：“历史画像只用于复盘风格参考，不直接参与本局身份判断。”

### 本地存储

默认路径：

```text
data/memory/
  games/{game_id}.json
  player_profiles/{player_name}.json
  memory_index.json
```

`.gitignore` 已加入：

```text
data/memory/
```

保存记录版本为 `wolflens_memory_v1`。每局记录至少包含：

- `memory_version`
- `game_id`
- `saved_at`
- `title`
- `board_config`
- `player_count`
- `players`
- `win_condition`
- `has_sheriff`
- `final_winner`
- `raw_input_text`
- `phase_summary`
- `events`
- `votes`
- `deaths`
- `sheriff_events`
- `selected_player`
- `final_report`
- `selected_player_advice`
- `good_faction_advice`
- `wolf_faction_advice`
- `review_summary`
- `quality_flags`
- `content_hash`
- `memory_boundary_note`

缺失字段不阻断保存，会进入 `quality_flags`。

### 新增公开函数

`wolflens/memory_store.py` 新增：

- `save_current_game_memory(...)`
- `delete_game_memory(game_id)`
- `list_saved_games()`
- `load_game_memory(game_id)`
- `list_player_profiles()`
- `load_player_profile(player_name)`
- `rebuild_player_profiles()`

旧函数 `save_game_record()`、`load_game_records()`、`update_player_memory()`、`get_player_memory()`、`list_player_memories()` 保持兼容，已有测试继续通过。

`wolflens/player_memory_profile.py` 新增规则画像聚合器：

- 只从已保存对局重建；
- 按玩家显示名精确合并；
- 使用可解释关键词和事件统计生成标签；
- 不输出现实人格判断；
- 不向 pipeline 返回任何身份分数。

### 验证结果

- `python -m py_compile wolflens\memory_store.py wolflens\player_memory_profile.py app.py tools\run_memory_smoke.py`：通过。
- `pytest -q tests\test_memory_store.py tests\test_memory_profiles.py tests\test_memory_ui.py`：`11 passed`。
- `python tools\run_memory_smoke.py`：通过。
- `pytest -q`：`139 passed, 3 warnings`。
- `git diff --check`：通过，仅提示 `app.py` 与 `wolflens/memory_store.py` 下次 Git 触碰会 LF -> CRLF。

Smoke 输出：

- `runs/memory_store_smoke/memory_smoke_report.md`
- `runs/memory_store_smoke/memory_smoke_report.json`

Smoke 内容确认：使用 `data\eval_cases_human_style_v1\case_6p_standard\input.txt`，保存后出现 1 局和 6 个玩家画像；删除后历史对局与画像均恢复为空。

### 已知边界

- 玩家画像为规则聚合与关键词统计，适合作为本地复盘参考，不是稳定身份推断器。
- 最终胜方当前没有统一 pipeline 字段时保存为 `unknown`。
- 同名合并只按显示名完全一致，不做昵称、账号或身份识别。
- 默认 UI 使用 `data/memory/`；smoke 为避免污染用户本地记忆，使用 `runs/memory_store_smoke/local_memory`。

## 2026-06-05 B/C 线程：agent_v1 local_profile 产品路径与训练环境止损

本轮用户明确要求“先别跑 1.5B，做其他的”。因此本轮没有运行 `python tools\train_wolflens_sft.py --config configs\sft_agent_v1_smoke.json --train`，没有加载/训练 1.5B，也没有 fallback 0.5B。工作重点转为训练环境诊断、页面文件修复说明、agent_v1 local_profile smoke 和 UI 实验模式提示。

修改/新增文件：

- `tools/diagnose_training_memory.py`
- `tools/run_agent_v1_ui_smoke.py`
- `docs/windows_pagefile_training_fix.md`
- `configs/sft_agent_v1_smoke.json`
- `tools/train_wolflens_sft.py`
- `app.py`
- `runs/wolflens_agent_v1_sft/memory_diagnosis.json`
- `runs/wolflens_agent_v1_sft/memory_diagnosis.md`
- `runs/agent_v1_ui_smoke/case_6p_report.md`
- `runs/agent_v1_ui_smoke/case_9p_report.md`
- `runs/agent_v1_ui_smoke/case_12p_report.md`
- `runs/agent_v1_ui_smoke/ui_smoke_summary.json`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

训练环境止损：

- `tools/diagnose_training_memory.py` 默认不加载 1.5B 权重，避免再次触发 Windows 页面文件问题。
- 诊断内容包括 Python、package 版本、CUDA/GPU、系统内存、页面文件信息、1.5B config/tokenizer 可加载性和已知 `OSError 1455` 训练失败记录。
- 输出路径：
  - `runs/wolflens_agent_v1_sft/memory_diagnosis.json`
  - `runs/wolflens_agent_v1_sft/memory_diagnosis.md`
- `docs/windows_pagefile_training_fix.md` 已写明：
  - 这是 Windows 虚拟内存不足，不是数据问题。
  - 推荐页面文件初始 32768 MB，最大 65536 MB。
  - 操作路径：控制面板 -> 系统 -> 高级系统设置 -> 性能设置 -> 高级 -> 虚拟内存。
  - 若仍失败，建议 WSL2 / Linux CUDA / 云 GPU。

memory-safe 配置：

- `configs/sft_agent_v1_smoke.json` 新增：
  - `memory_safe_mode=true`
  - `torch_dtype=float16`
  - `low_cpu_mem_usage=true`
  - `gradient_checkpointing=true`
  - `dataloader_num_workers=0`
  - `max_seq_length_fallbacks=[1536,1024,768,512]`
  - `allow_cpu_offload=false`
  - `clear_cuda_cache_before_load=true`
- `tools/train_wolflens_sft.py` 已支持上述字段，并将 `OSError 1455 / 页面文件太小` 归类为内存/页面文件失败。

agent_v1 产品路径：

- 当前产品优先级建议：

```text
agent_v1 local_profile > profile_rule_v1 > 1.5B LoRA adapter
```

- Streamlit 诊断区在 `WOLFLENS_MODEL_MODE=agent_v1` 时显示：
  - `Agent v1 实验模式`
  - `当前使用：local_profile，本地结构化复盘，不依赖 LoRA`
- 若选择非 local_profile agent mode，会提示当前会回退本地结构化复盘；`agent_v1_sft` 尚未训练成功，不接管主推理。

agent_v1 UI smoke：

- 新增 `tools/run_agent_v1_ui_smoke.py`。
- 输入：
  - `data/eval_cases_human_style_v1/case_6p_standard/input.txt`
  - `data/eval_cases_human_style_v1/case_9p_standard/input.txt`
  - `data/eval_cases_human_style_v1/case_12p_standard/input.txt`
- 输出：
  - `runs/agent_v1_ui_smoke/case_6p_report.md`
  - `runs/agent_v1_ui_smoke/case_9p_report.md`
  - `runs/agent_v1_ui_smoke/case_12p_report.md`
  - `runs/agent_v1_ui_smoke/ui_smoke_summary.json`
- 结果：3 条标准局均通过。玩家数分别为 6/9/12；selected_player 全部合法；P7 人类复盘表达通过；死亡玩家无后续行动建议；好人/狼人建议不同；schema 正确。

验证结果：

- `python tools\diagnose_training_memory.py`：通过。
- `python tools\evaluate_agent_v1.py --cases data\eval_cases_human_style_v1 --out runs\agent_v1_eval`：通过。
- `python tools\run_agent_v1_ui_smoke.py`：通过。
- `python tools\validate_standard_v1_sft.py --input data\sft\exports\wolflens_sft_agent_v1.jsonl`：通过。
- `python tools\train_wolflens_sft.py --config configs\sft_agent_v1_smoke.json`：validate-only 通过，65 train / 16 eval；未运行 `--train`。

下一步建议：

1. 先按 `docs/windows_pagefile_training_fix.md` 增大页面文件或换 WSL2/Linux CUDA。
2. 页面文件修复后再运行 `python tools\diagnose_training_memory.py --attempt-model-load` 做显式加载验证。
3. 只有加载验证通过后，再运行 `python tools\train_wolflens_sft.py --config configs\sft_agent_v1_smoke.json --train`。
4. adapter 成功前，继续把 `agent_v1 local_profile` 作为实验模式推进，不接入默认 adapter。

## 2026-06-05 B 线程：agent_v1 扩写与本地 1.5B Smoke 尝试

本轮用户要求：agent_v1 已跑通但 P7 文案仍像证据拼接，先修自然语言质量，再扩写 60-100 条 AnalysisRecord，导出 agent_v1 SFT，并用本地 Qwen2.5-1.5B 跑 LoRA smoke；禁止 fallback 0.5B，禁止把 adapter 设默认。

修改/新增文件：

- `wolflens/advisor_agent_v1.py`
- `tools/evaluate_agent_v1.py`
- `tools/expand_agent_v1_analysis_records.py`
- `tools/validate_agent_v1_expansion.py`
- `tools/export_agent_v1_sft.py`
- `tools/validate_standard_v1_sft.py`
- `configs/sft_agent_v1_smoke.json`
- `data/agent_v1_expansion_v1/analysis_records.agent_v1_expanded.jsonl`
- `data/agent_v1_expansion_v1/analysis_records.agent_v1_expanded.approved.jsonl`
- `data/agent_v1_expansion_v1/manual_review_pack.md`
- `data/agent_v1_expansion_v1/expansion_report.json`
- `data/agent_v1_expansion_v1/validation_report.json`
- `data/sft/exports/wolflens_sft_agent_v1.jsonl`
- `data/sft/exports/wolflens_sft_agent_v1.pretty.json`
- `data/sft/exports/wolflens_sft_agent_v1_train.jsonl`
- `data/sft/exports/wolflens_sft_agent_v1_eval.jsonl`
- `data/sft/exports/wolflens_sft_agent_v1_split_report.json`
- `runs/agent_v1_eval/human_judge_sheet_v2.md`
- `runs/agent_v1_eval/manual_review_pack_v2.md`
- `runs/wolflens_agent_v1_sft/training_status.json`
- `runs/wolflens_agent_v1_sft/validation_status.json`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

agent_v1 文案修复：

- P7 9 人局 `phenomenon` 改为人类复盘描述：P7 是第一天拿到警徽的预言家对跳位，警上给 P3 金水，白天先走 P6 验 P2 查杀线；第一夜倒牌后警徽给 P3，把 P8 留成第二天处理位。
- P7 `analysis` 改为解释复盘逻辑：警徽流与倒牌信息能接上，但第一天出 P6 必须说清是验线，不是认 P2。
- P7 `advice` 改为复盘话术：不是看他下一轮怎么聊，而是看场上是否执行警徽流；建议生前话术补清 P6/P8/P2 的处理顺序。
- 一般死亡/出局玩家建议也改为“生前哪句话可以更清楚、后续玩家如何继承遗留信息”，避免写后续行动。

人工审核支持：

- `runs/agent_v1_eval/manual_review_pack_v2.md`：直接展示 6/9/12 三局每个玩家最终建议文本。
- `runs/agent_v1_eval/human_judge_sheet_v2.md`：每个玩家包含 Schema、事实对齐、玩家定位、语言自然度、个性化、是否证据堆叠、是否像人类复盘、主要问题、是否推荐进入 SFT。
- `tools/evaluate_agent_v1.py` 新增 `not_evidence_dump` 与 `human_review_like` 指标。

agent_v1 扩写：

- 输出目录：`data/agent_v1_expansion_v1/`
- 生成 81 条 AnalysisRecord，approved 81 条。
- 每个玩家 3 个任务视角：
  - `selected_player_advice`
  - `postgame_review`
  - `wolf_strategy_review`
- 覆盖：
  - `rs_seed_6p_standard`：18 条。
  - `rs_seed_9p_standard`：27 条。
  - `rs_seed_12p_standard`：36 条。
- 标记均为：
  - `source_level=human_supervised_seed`
  - `generated_by=agent_v1_local_profile`
  - `dataset_status=agent_v1_expansion_smoke`
  - `not_gold=true`
- `tools/validate_agent_v1_expansion.py` 结果：81 条，0 issues。

SFT 导出：

- `data/sft/exports/wolflens_sft_agent_v1.jsonl`：81 条。
- `data/sft/exports/wolflens_sft_agent_v1.pretty.json`
- `data/sft/exports/wolflens_sft_agent_v1_train.jsonl`：65 条。
- `data/sft/exports/wolflens_sft_agent_v1_eval.jsonl`：16 条。
- `data/sft/exports/wolflens_sft_agent_v1_split_report.json`
- `tools/validate_standard_v1_sft.py --input data/sft/exports/wolflens_sft_agent_v1.jsonl` 已通过。该校验器现支持 agent_v1 动态行数和对应 split 文件名。

1.5B 训练状态：

- 配置：`configs/sft_agent_v1_smoke.json`
- 本地模型：`D:/Github/wolflens/.hf-cache/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/989aa7980e4cf806f80c7fef2b1adb7bc71aa306`
- `fallback_base_models=[]`，本轮没有使用 0.5B。
- 训练未成功：
  - 2048 seq_len 训练入口在模型加载阶段退出。
  - 512 seq_len 训练入口仍在加载阶段退出。
  - 最小 `device_map=cuda` 加载测试报错：`OSError 1455: 页面文件太小，无法完成操作。`
- 状态文件：`runs/wolflens_agent_v1_sft/training_status.json`
- 因 adapter 未生成，按用户规则停止后续训练后 inference smoke 和 adapter 对比；未伪装成功。

验证结果：

- `python tools/evaluate_agent_v1.py --cases data/eval_cases_human_style_v1 --out runs/agent_v1_eval`：通过，local/style fallback/prompt-only 各项 27/27。
- `python tools/expand_agent_v1_analysis_records.py`：通过，81 条。
- `python tools/validate_agent_v1_expansion.py`：通过，0 issues。
- `python tools/export_agent_v1_sft.py`：通过，81 条 SFT。
- `python tools/validate_standard_v1_sft.py --input data/sft/exports/wolflens_sft_agent_v1.jsonl`：通过。
- `python tools/train_wolflens_sft.py --config configs/sft_agent_v1_smoke.json --train`：失败于本地 1.5B 加载，未 fallback 0.5B。
- `pytest -q`：`132 passed, 3 warnings`。
- `git diff --check`：通过，仅 LF/CRLF warning。

下一步建议：

1. 先人工审 `runs/agent_v1_eval/manual_review_pack_v2.md` 中 P7/P8/P5/P9 和 12 人 P4/P6/P7/P10。
2. 若继续本机 1.5B 训练，先增大 Windows 页面文件、关闭占内存应用，或换 WSL2/Linux CUDA/云 GPU。
3. adapter 未训练成功前，不接入 `agent_v1_sft`；默认仍保留 `agent_v1 local_profile` 或 `profile_rule_v1`。

## 2026-06-05 A/B/C 线程：agent_v1 事实优先 Advisor 止损

本轮用户要求：停止继续盲训 `standard_v1` 0.5B adapter，不把 adapter 设默认；先分析失败原因，并基于现有 6/9/12 标准局 seed 建一个面向玩家建议的 `agent_v1` 链路，重点解决事实对齐、个人画像、P7 特例、死亡遗留和模板腔。

修改/新增文件：

- `tools/analyze_standard_v1_inference_failures.py`
- `tools/evaluate_agent_v1.py`
- `wolflens/player_profile_v2.py`
- `wolflens/review_planner.py`
- `wolflens/advisor_agent_v1.py`
- `wolflens/schema_repair.py`
- `configs/prompts/agent_v1/generator_prompt_zh.md`
- `configs/prompts/agent_v1/critic_prompt_zh.md`
- `configs/prompts/agent_v1/refiner_prompt_zh.md`
- `configs/prompts/agent_v1/style_rewriter_prompt_zh.md`
- `configs/prompts/agent_v1/schema_repair_prompt_zh.md`
- `data/style_corpus/bad_ai_phrases.json`
- `tools/audit_analysis_template_errors.py`
- `wolflens/llm_client.py`
- `app.py`
- `tests/test_player_profile_v2_9p_p7.py`
- `tests/test_player_profile_v2_vote_types.py`
- `tests/test_player_profile_v2_death_legacy.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

关键结论：

- `standard_v1` adapter smoke 不适合推理输出：adapter 3 条样本中出现字段缺失、阵营建议相似、JSON 不可解析和重复输出；P7 样本尤其不稳定。
- 当前不建议继续用 0.5B adapter 做完整复盘推理。若后续使用 adapter，只能放在“短输入风格改写器”位置，并强制走 schema repair 与 fallback。
- `profile_rule_v1` 仍是默认稳定输出；`agent_v1` 只是可选实验模式。

PlayerProfile v2：

- 输出玩家级结构：`role_claims`、`sheriff_status`、`speech_profile`、`vote_profile`、`pressure_profile`、`death_or_exit`、`legacy_info`、`style_tags`、`core_conflicts`、`good_perspective_read`、`wolf_perspective_value`、`review_focus`、`evidence_refs`。
- 明确区分 `sheriff_vote` 和 `exile_vote`，警长支持票不会再被写成放逐压力票。
- 对 9 人标准局 P7 做规则修复：P7 是警长位/预言家对跳位/第一夜死亡信息位/警徽流遗留位；警徽给 P3，警徽流指向 P8；不得写 P3/P5 给 P7 压力票。
- 对死亡/出局玩家，建议重点转为遗留信息、警徽流、遗言、身份声明和投票继承，不再写“下一轮怎么聊”。

ReviewPlan 与 SchemaRepair：

- `review_planner.py` 在输出前生成 `must_mention` / `must_not_mention` / 阵营关注点 / 风格约束。
- `schema_repair.py` 支持解析字符串 JSON、补齐 `selected_player_advice` / `good_faction_advice` / `wolf_faction_advice` / `review_summary`、删除 `cause`，并阻断 selected_player 不一致、模板句、死亡玩家后续行动建议。
- 修复了内部 `profile/review_plan` 被误当用户输出审查的问题：最终 agent_v1 输出只保留用户可见四块建议和 `quality_flags/status`。

Agent v1 模式：

- `WOLFLENS_MODEL_MODE=agent_v1`
- `WOLFLENS_AGENT_MODE=local_profile|llm_prompt_only|llm_critic_refine|style_rewriter_adapter`
- `local_profile`：本地事实画像 + planner + repair，当前主测模式。
- `llm_prompt_only`：只生成 prompt 到 `runs/agent_v1_prompts/`，不调用外部模型。
- `llm_critic_refine`：无 provider 时 fallback 到本地输出。
- `style_rewriter_adapter`：当前不让 0.5B adapter 承担推理，只 fallback 到本地输出并打 `style_rewriter_adapter_fallback_local_profile`。

评估结果：

- `python tools\analyze_standard_v1_inference_failures.py` 输出 `runs/wolflens_standard_v1_sft/failure_analysis.json/md`。
- `python tools\evaluate_agent_v1.py --cases data\eval_cases_human_style_v1 --out runs\agent_v1_eval` 输出：
  - `runs/agent_v1_eval/eval_report.json`
  - `runs/agent_v1_eval/eval_compare_report.md`
  - `runs/agent_v1_eval/p7_case_detail.md`
  - `runs/agent_v1_eval/human_judge_sheet.md`
- agent_v1 三种模式均为：
  - schema_pass: 27/27
  - selected_player_specificity: 27/27
  - no_template_phrases: 27/27
  - death_legacy_correctness: 27/27
  - p7_special_case_correctness: 27/27
  - human_tone: 27/27

测试结果：

- `python tools\audit_analysis_template_errors.py --input data\real_standard_games_v1\analysis_drafts\analysis_records.standard_v1.approved.jsonl --out data\real_standard_games_v1\audits\standard_v1_template_audit_after_agent.json`：27/27 通过。
- `python tools\verify_full_game_records.py --games-dir data\games_bootstrap_v2 --examples-dir data\examples_bootstrap_v2 --require-balanced-winners`：通过，10 局，good=5 / wolf=5。
- `pytest -q`：`132 passed, 3 warnings`。

已知边界：

- agent_v1 仍是规则/画像驱动，不等价于强模型复盘；它解决的是事实约束、玩家粒度和模板腔止损，不负责开放式创造性复盘。
- `style_rewriter_adapter` 目前没有真实调用 adapter，因为 standard_v1 smoke 已证明原始 adapter 输出不稳定。后续若使用，必须只输入结构化短摘要，并经过 repair。
- 评估集目前覆盖 3 个标准 seed 的 27 个玩家视角；下一步应扩到 60-100 条前先做人工 judge sheet 审核。

下一步建议：

1. 人工先审 `runs/agent_v1_eval/p7_case_detail.md` 和 `runs/agent_v1_eval/human_judge_sheet.md`。
2. 若要接强模型，先实现 `llm_critic_refine` 的真实 provider 配置和调用日志，不直接写入训练集。
3. 扩展 6/9/12 标准局到更多完整 GameRecord，再生成 AnalysisRecord；不要用 0.5B adapter 替代事实 planner。

## 2026-06-05 B/C 线程：standard_v1 SFT Smoke 与可选 Adapter

本轮用户要求：不要再因为外部 A0 真实来源不足卡住，先基于 3 条 human-supervised seed 和 27 条 pretrain candidates，审查修正语言，生成 `standard_v1` 可训练小数据集，导出 SFT，跑一次 LoRA smoke，并做 base/profile_rule/bootstrap_v2/standard_v1 对比。必须如实标注 `source_level=human_supervised_seed`、`dataset_status=standard_v1_smoke`、`not_gold=true`。

修改/新增文件：

- `tools/build_standard_v1_dataset.py`
- `tools/validate_standard_v1_sft.py`
- `tools/compare_standard_v1_outputs.py`
- `tools/train_wolflens_sft.py`
- `configs/sft_standard_v1_smoke.json`
- `docs/standard_v1_training_decision.md`
- `wolflens/llm_client.py`
- `data/real_standard_games_v1/analysis_drafts/analysis_drafts.standard_v1.reviewed.jsonl`
- `data/real_standard_games_v1/analysis_drafts/analysis_records.standard_v1.approved.jsonl`
- `data/real_standard_games_v1/audits/standard_v1_review_report.json`
- `data/real_standard_games_v1/audits/standard_v1_review_report.md`
- `data/real_standard_games_v1/audits/standard_v1_template_audit.json`
- `data/sft/exports/wolflens_sft_standard_v1.jsonl`
- `data/sft/exports/wolflens_sft_standard_v1.pretty.json`
- `data/sft/exports/wolflens_sft_standard_v1_train.jsonl`
- `data/sft/exports/wolflens_sft_standard_v1_eval.jsonl`
- `data/sft/exports/wolflens_sft_standard_v1_split_report.json`
- `models/wolflens_standard_v1_lora/`
- `runs/wolflens_standard_v1_sft/`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

数据审查结果：

- 输入候选：27 条。
- approved AnalysisRecord：27 条。
- blocked：0 条。
- 覆盖：
  - `rs_seed_6p_standard`：6 条。
  - `rs_seed_9p_standard`：9 条。
  - `rs_seed_12p_standard`：12 条。
- 所有 approved record：
  - `human_reviewed=true`
  - `usable_for_sft=true`
  - `review_source=chatgpt_user_supervised_style`
  - `source_level=human_supervised_seed`
  - `dataset_status=standard_v1_smoke`
  - `not_gold=true`
  - `truth_completeness=partial`

重点修正：

- 9 人 P7：写成警上对跳预言家、警长、夜死信息位、警徽给 P3、警徽流压 P8；不再写后续发言，不把 P3/P5 投 P7 当放逐压力。
- 9 人 P8：强调被 P7 警徽流打到、D2 被放逐、遗言反打 P5/P9。
- 9 人 P2：强调对跳预言家、P6 查杀、后续 P5 查杀、P7 夜死后的压力。
- 9 人 P5/P9：围绕决赛圈互打、踩队友做身份/倒钩补票。
- 12 人 P4：接 P8 金水和警徽，多轮归票，需要解释优先级。
- 12 人 P6/P7：多轮互打、P6 避开主线、P7 被猎人带走。
- 12 人 P10：长期替 P2 留活口，D3 被放逐。

SFT 输出：

- `wolflens_sft_standard_v1.jsonl`：27 条。
- `wolflens_sft_standard_v1.pretty.json`：人工查看。
- Split：
  - train=21
  - eval=6
- Split 是 smoke split，不是可靠泛化评测。

训练：

- 命令：`python tools\train_wolflens_sft.py --config configs\sft_standard_v1_smoke.json --train`
- 实际完成 fallback LoRA smoke。
- 1.5B：
  - `Qwen/Qwen2.5-1.5B-Instruct` 未本地缓存，且本轮配置 `local_files_only=true`，所以所有 1.5B 尝试失败。
- 0.5B：
  - `Qwen/Qwen2.5-0.5B-Instruct` 本地可用。
  - 2048/1536/1024/768 均 OOM。
  - 512 seq_len 训练成功。
- Adapter 路径：`models/wolflens_standard_v1_lora/`
- final_train_loss=1.6330465806855097
- final_eval_loss=0.8651794791221619
- bitsandbytes 不可用，但本轮未作为必要依赖。

推理 smoke：

- 命令：`python tools\run_bootstrap_inference_smoke.py --config configs\sft_standard_v1_smoke.json`
- 结果：status=failed。
- base：
  - rows=3
  - passed=2
- standard_v1 adapter：
  - rows=3
  - passed=0
  - P7 样例出现重复文本，未形成可用严格 JSON。

对比：

- `python tools\compare_standard_v1_outputs.py` 已运行。
- 输出：
  - `runs/wolflens_standard_v1_sft/eval_report_base.json`
  - `runs/wolflens_standard_v1_sft/eval_report_profile_rule.json`
  - `runs/wolflens_standard_v1_sft/eval_report_bootstrap_v2.json`
  - `runs/wolflens_standard_v1_sft/eval_report_standard_v1.json`
  - `runs/wolflens_standard_v1_sft/eval_compare_report.md`
- 结论：
  - `standard_v1` adapter 可以保留为可选实验模式。
  - 不建议设为默认。
  - 默认仍应是 `profile_rule_v1`。
  - P7 在 SFT target 中更合理，但 adapter 自由生成没有学稳，不能替代规则/结构化 pipeline。

应用接入：

- `wolflens/llm_client.py` 已支持：

```powershell
$env:WOLFLENS_MODEL_MODE="standard_v1_sft"
$env:WOLFLENS_ADAPTER_PATH="models/wolflens_standard_v1_lora"
```

- 没有设为默认。

验证：

```powershell
python tools\audit_analysis_template_errors.py --input data\real_standard_games_v1\analysis_drafts\analysis_drafts.standard_v1.reviewed.jsonl --out data\real_standard_games_v1\audits\standard_v1_template_audit.json
# ok, 27 passed

python tools\validate_standard_v1_sft.py --input data\sft\exports\wolflens_sft_standard_v1.jsonl
# ok, rows=27

python tools\train_wolflens_sft.py --config configs\sft_standard_v1_smoke.json --train
# fallback_trained, Qwen2.5-0.5B, seq_len=512

python tools\run_bootstrap_inference_smoke.py --config configs\sft_standard_v1_smoke.json
# failed, adapter passed=0/3

python tools\compare_standard_v1_outputs.py
# ok

pytest -q
# 129 passed, 3 warnings

git diff --check
# only CRLF/LF warnings
```

已知风险：

- 27 条数据太少，且均来自 human-supervised seed，不是 full gold。
- 512 seq_len 会截断长 prompt/answer，训练成功只说明链路跑通，不说明模型可用。
- Adapter 自由生成明显不稳，尤其 P7 仍会重复/失真。
- `run_bootstrap_inference_smoke.py` 仍会触发 HuggingFace HEAD 重试 warning；训练脚本已支持 `local_files_only`，推理脚本后续也建议补同样选项以减少等待。

下一步建议：

1. 不接默认，继续让产品用 `profile_rule_v1`。
2. 如果继续训练，优先扩到 60-100 条人工审核 standard 数据，并减少 prompt 长度或使用结构化短输入。
3. 更推荐先接强模型 critic/refine，对 `profile_rule_v1` 输出做人工监督润色，再决定是否训练。

## 2026-06-05 B 线程：Real Standard Games Pretrain Check 止损链路

本轮用户要求：基于现有 3 条人工监督标准局 seed，建立真实/可信 6/9/12 标准局来源收集、GameRecord 构建、AnalysisDraft 审计与 pretrain 人工审核候选链路；不训练、不正式导出 SFT、不把未验证外部来源伪装成 gold。

修改/新增文件：

- `tools/collect_real_standard_sources.py`
- `tools/build_real_standard_game_records.py`
- `tools/audit_real_standard_games.py`
- `tools/audit_analysis_template_errors.py`
- `tools/validate_pretrain_dataset.py`
- `data/real_standard_games_v1/sources/sources_real_standard_v1.jsonl`
- `data/real_standard_games_v1/raw_notes/source_collection_notes.md`
- `data/real_standard_games_v1/seed_cases/`
- `data/real_standard_games_v1/game_records/`
- `data/real_standard_games_v1/analysis_drafts/analysis_drafts.jsonl`
- `data/real_standard_games_v1/audits/source_audit_report.json`
- `data/real_standard_games_v1/audits/game_audit_report.json`
- `data/real_standard_games_v1/audits/analysis_template_audit.json`
- `data/real_standard_games_v1/exports_pretrain_check/pretrain_candidates.jsonl`
- `data/real_standard_games_v1/exports_pretrain_check/pretrain_check_report.json`
- `data/real_standard_games_v1/exports_pretrain_check/blocked_records.jsonl`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

本轮边界：

- 没有启动训练。
- 没有导出正式 SFT。
- 没有把 `data/games_bootstrap_v2` 或旧 simulated/manual draft 当成真实来源。
- 没有复制外部版权长文。
- 外部 B站/知乎/豆瓣/贴吧/研究页等只进入 source lead，未人工抽取完整身份、票型、夜间行动、死亡、遗言、胜负前一律 blocked。

输出结构：

- `sources_real_standard_v1.jsonl`：18 条来源索引。
  - 3 条 local human-supervised seed。
  - 15 条 external lead / rules or research reference，均 `usable_for_candidate=false`。
- `seed_cases/`：保留并复制/索引：
  - `case_6p_standard`
  - `case_9p_standard`
  - `case_12p_standard`
- `game_records/`：生成 3 条 seed GameRecord：
  - `rs_seed_6p_standard.json`
  - `rs_seed_9p_standard.json`
  - `rs_seed_12p_standard.json`
- `analysis_drafts/analysis_drafts.jsonl`：27 条 `ReferenceAnalysisDraft`。
  - 每名玩家一条。
  - `human_reviewed=false`。
  - `usable_for_sft=false`。
  - `usable_for_pretrain_check=true`。
- `exports_pretrain_check/pretrain_candidates.jsonl`：27 条玩家级 pretrain 人工审核候选。
  - 全部 `candidate_status=needs_human_review`。
  - 全部 `truth_completeness=partial`。
  - 全部 `usable_for_sft=false`。
- `exports_pretrain_check/blocked_records.jsonl`：15 条 blocked external lead。

审计结果：

- `source_audit_report.json`
  - total_sources=18
  - human_supervised_seed=3
  - external_lead_unverified=15
  - usable_for_candidate=3
  - blocked_or_needs_manual_verification=15
- `game_audit_report.json`
  - total_games=3
  - passed_games=3
  - failed_games=0
  - 每条均 warning：`hidden_truth_incomplete_not_full_gold`
- `analysis_template_audit.json`
  - total_rows=27
  - passed_rows=27
  - blocked_rows=0
  - 未命中已知模板句。
- `pretrain_check_report.json`
  - pretrain_candidates=27
  - candidate_games=3
  - enough_for_human_review=true
  - enough_for_training=false

重要口径：

- 这 3 条 seed “接入了”，但不是 full gold。它们适合检查产品输出和玩家级建议风格，不适合直接训练推理答案。
- 新搜集外部来源目前只是索引线索，0 条被提升为新可用 GameRecord。原因是没有人工验证完整公开流程、身份表、夜间行动和票型。
- `analysis_drafts` 不是最终答案；后续必须经过人工审核才能改 `human_reviewed=true` 或进入任何导出脚本。

验证：

```powershell
python tools\collect_real_standard_sources.py
# ok, total_sources=18

python tools\build_real_standard_game_records.py
# ok, game_records=3, analysis_drafts=27, blocked_records=15

python tools\audit_real_standard_games.py --root data\real_standard_games_v1 --out data\real_standard_games_v1\audits\game_audit_report.json
# ok, passed_games=3

python tools\audit_analysis_template_errors.py --input data\real_standard_games_v1\analysis_drafts\analysis_drafts.jsonl --out data\real_standard_games_v1\audits\analysis_template_audit.json
# ok, passed_rows=27

python tools\validate_pretrain_dataset.py --root data\real_standard_games_v1 --out data\real_standard_games_v1\exports_pretrain_check\pretrain_check_report.json
# ok, pretrain_candidates=27, enough_for_training=false

python tools\verify_full_game_records.py --games-dir data\games_bootstrap_v2 --examples-dir data\examples_bootstrap_v2 --require-balanced-winners
# ok, games=10, good=5, wolf=5

pytest -q
# 129 passed, 3 warnings
```

下一步建议：

1. 人工先审 `data/real_standard_games_v1/exports_pretrain_check/pretrain_candidates.jsonl` 中每个 board 的 2-3 个玩家候选，重点看语言是否仍有模板感。
2. 从 `data/real_standard_games_v1/sources/sources_real_standard_v1.jsonl` 里挑 6p/9p/12p 各 2 条 source lead，人工打开并只抽取结构化事实，避免复制长文。
3. 抽取后再新增 `source_level=real_extracted_candidate` GameRecord，并补全 hidden truth；通过 audit 后才允许进入 AnalysisRecord 或正式 SFT 导出。

## 2026-06-05 A/B 线程：Human Style Eval Cases 与 Workflow 方案选择

本轮用户要求：读取三条人工监督输入样例和参考分析建议，构建 evaluation cases；先做评测与方案选择，不盲目训练。

修改/新增文件：

- `tools/build_eval_cases_human_style.py`
- `tools/build_expected_player_focus.py`
- `tools/run_workflow_compare.py`
- `tools/evaluate_wolflens_workflows.py`
- `docs/wolflens_method_selection_report.md`
- `data/eval_cases_human_style_v1/case_6p_standard/`
- `data/eval_cases_human_style_v1/case_9p_standard/`
- `data/eval_cases_human_style_v1/case_12p_standard/`
- `experiments/workflow_compare_v1/README.md`
- `runs/workflow_compare_v1/`
- `wolflens/player_profile.py`
- `wolflens/style_realizer.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

输入读取：

- 成功读取 `data/eval_cases_human_style_v1/raw_inputs/WolfLens 输入样例.docx`。
- 本机没有 `python-docx`，脚本使用 Python 标准库 `zipfile + xml.etree.ElementTree` 读取 docx。
- 成功读取 `data/eval_cases_human_style_v1/reference_analysis/wolflens_three_cases_analysis_advice.md`。

输出结构：

- 每条 case 均生成：
  - `input.txt`
  - `expected_key_facts.json`
  - `reference_analysis.md`
  - `expected_player_focus.json`
- 三条 case：
  - `case_6p_standard`：6 玩家，9 个 phase_order 节点。
  - `case_9p_standard`：9 玩家，18 个 phase_order 节点。
  - `case_12p_standard`：12 玩家，20 个 phase_order 节点。
- 每局每个玩家均有 `expected_player_focus`，包含 `focus_type`、`core_actions`、`good_points`、`risks`、`should_not_say`、`advice_focus`、`human_tone_reference`。

P7 特检：

- 9 人局 P7 的正确口径写入 `expected_player_focus.json` 和 `runs/workflow_compare_v1/p7_focus_audit.md`：
  - P7 是预言家对跳位、警长位、第一夜死亡位、警徽流遗留信息位。
  - P3/P5 投 P7 是警长支持票，不是压力票。
  - P7 夜死后不得写“下一轮怎么说”。
  - 建议必须围绕 P3、P8、P6、P2、警徽流、夜死。
- 本轮同步修复 `wolflens/player_profile.py`：
  - 警长投票不计入 `votes_received` / 票压。
  - 有死亡记录的玩家优先输出“倒牌后怎么复盘”口径。
- `wolflens/style_realizer.py`：
  - 允许 profile plan 覆盖标题，夜死玩家标题不再固定为“下一轮怎么说”。
  - 清理禁句“你先说站边的第一理由”。

workflow 对比：

- `profile_rule_v1`：实际运行本地 parser + player_profile + style_realizer，27 个玩家输出。
- `sft_adapter_v2`：检测到 adapter 但不调用；状态为 `skipped_no_cached_base_model_or_reliable_free_generation`。原因：此前 smoke 已证明 0.5B adapter 自由生成 JSON 不稳定，不适合作默认。
- `structured_prompt_v1`：无外部 provider，生成 prompt 后标记 `skipped_no_provider`。
- `critic_refine_prompt_v1`：无外部 provider，生成 generator/critic/refiner prompt 后标记 `skipped_no_provider`。

评测输出：

- `runs/workflow_compare_v1/eval_report.json`
- `runs/workflow_compare_v1/eval_compare_report.md`
- `runs/workflow_compare_v1/human_judge_sheet.md`
- `runs/workflow_compare_v1/p7_focus_audit.md`

聚合结果：

- `profile_rule_v1`：
  - rows=27, active_rows=27
  - overall=0.905
  - schema=1.0
  - selected_player=1.0
  - sheriff_vote=1.0
  - death_exile=1.0
  - identity_action=0.611
  - grounding=0.533
  - human_tone=1.0
  - night_dead_no_next_round=1.0
- `sft_adapter_v2`：
  - skipped；不建议默认。
- `structured_prompt_v1` / `critic_refine_prompt_v1`：
  - prompt 已生成，等待强模型 provider。

方法选择结论：

- 产品默认方案：`profile_rule_v1`。
- 标注/高质量输出方案：强模型 generator + critic/refiner + schema repair + human_review。
- 训练方案：暂缓。当前数据量不足，不应用微调替代推理；以后训练目标应限定为格式稳定与话术风格，而不是事实推理。

验证：

```powershell
python tools/build_eval_cases_human_style.py
# ok, 3 cases

python tools/build_expected_player_focus.py
# ok, 3 expected_player_focus files

python tools/run_workflow_compare.py --cases data/eval_cases_human_style_v1
# ok, profile_rule_v1_rows=27, sft_adapter_v2_rows=27, prompt_rows=6

python tools/evaluate_wolflens_workflows.py --runs runs/workflow_compare_v1
# ok, rows=60

python tools/verify_full_game_records.py --games-dir data/games_bootstrap_v2 --examples-dir data/examples_bootstrap_v2 --require-balanced-winners
# status=ok, games=10, good=5, wolf=5

pytest -q
# 129 passed, 3 warnings
```

下一步建议：

1. 人工先审 `runs/workflow_compare_v1/human_judge_sheet.md` 中的 9 人 P7、12 人 P4/P6/P7。
2. 若要接强模型，先填 provider 并只运行 structured prompt / critic refine，不直接写 gold。
3. 扩到至少 30 条人工监督 eval/reference 后，再考虑 LoRA/QLoRA smoke。

## 2026-06-05 C 线程：非法 actor/target 导致输出页失败回归修复

本轮范围：只修复进入输出页显示 `分析失败：昨天外置位` 的回归 BUG。未改 UI 美化、未改 memory_store、未改报告核心逻辑。

根因：

- 上一轮收窄 parser 后，部分来自 UI 修正表或旧解析结果的非法结构字段仍可能进入 `run_from_events()`，例如 `actor="昨天外置位"` 或 `target="今天号"`。
- `wolflens/belief_tracker.py` 在多人投同一目标时会访问 `beliefs[event.actor]`。当 actor 不是真实玩家时，会触发 `KeyError("昨天外置位")`，app 输出页捕获后显示“分析失败：昨天外置位”。
- 另外，非法 death target 之前会进入 `state.dead_players`，污染状态和报告，虽然不一定抛异常。

修改文件：

- `wolflens/pipeline.py`
  - 新增 `_sanitize_events()` 与 `_sanitize_player_ref()`。
  - `run()` 和 `run_from_events()` 在进入 MissingInfo/RuleAgent/StateTracker/BeliefTracker 前统一清洗事件。
  - actor/target 只接受当前 `config.players` 中的合法玩家名；非法值置为 `None`。
  - 原始非法值保留在 metadata：`raw_actor` / `raw_target`。
  - 标记 `metadata["needs_review"] = True` 与 `metadata["invalid_player_fields"]`，供 UI 后续提示人工修正。
  - metadata 中的非法 `death_records` 会移到 `raw_death_records`，避免自然语言片段进入死亡状态。
- `tests/test_pipeline_invalid_player_refs.py`
  - 新增 5 个回归测试：
    - 非法 vote actor 不再让 `run_from_events()` 崩溃；
    - 非法 vote target 被清空并标记 needs_review；
    - 非法 death target 不进入 dead_players；
    - 包含“昨天外置位/抗推位/包装干净”的自然语言不会导致分析失败；
    - 合法 `P2 被放逐` 仍会更新 P2 出局。
- `CODEX_HANDOFF.md`
  - 记录本轮根因、容错策略和测试结果。

容错策略：

- 非法 actor/target 不 raise，不进入强关系判断。
- 保留原始 `content` 和 raw 字段，后续 UI 可以提示“需要人工修正”。
- unknown 结构字段用 `None` 表达；metadata 记录 `needs_review=True`。
- 合法公开放逐事件仍保留 target，并继续更新玩家出局状态。

测试结果：

- `pytest -q tests/test_pipeline_invalid_player_refs.py`：5 passed。
- `pytest -q`：129 passed，3 个第三方包 deprecation warnings。

影响范围：

- Pipeline：增加入口级事件清洗，不改变 pipeline 阶段顺序。
- UI：没有改 UI；输出页不应再因为非法玩家片段显示“分析失败”。
- visible_events：未改阶段切片逻辑，不引入未来信息。

下一步建议：

1. C 线程在可视化修正页读取 `metadata.needs_review`，对这些事件显示“需要人工修正”。
2. A 线程抽象统一别名/座位号 normalizer，支持“3号/三号/P3/昵称”映射到同一玩家。
3. B 线程补评测：非法 actor、非法 target、非法 death_records 经过 UI 编辑后是否仍能正确输出。

## 2026-06-05 C 线程：公开结果/发言误判最小诊断与修复

本轮范围：只定位并最小修复“普通发言被画成出局 / 异常 actor-target / 放逐状态未显示”的通用边界问题。未改 pipeline 数据流，未改报告核心逻辑，未新增玩家画像。

诊断结论：

- 不是第三天特有 BUG。第一天和第三天的明确公开结果句（如 `P4 被放逐`、`P2 被放逐`）都能进入出局状态。
- 核心根因有两类：
  - `wolflens/parser.py` 的死亡兜底正则过宽，会把 `P8快出局的时候...` 这类普通发言误解析成 `death`，甚至把“的时候会给好人留一个新的抗推位”当 target。
  - `wolflens/player_registry.py` 允许 `第三号`、`今天`、`自己`、`票` 等非玩家词通过合法玩家校验，导致兜底 vote/关系解析有机会生成异常 actor/target。
- UI 侧还有一个相关风险：`wolflens/ui_components.py::_get_arrow_type()` 原本会从 speech 内容关键词推断 vote/death/protect/check，导致普通发言中的“出局/投票/归票”可能被画成结构关系。本轮已改为：`phase="speech"` 不参与结构箭头/状态关系推断。

修改文件：

- `wolflens/parser.py`
  - 增加玩家发言行判断：`P\d+说/觉得/认为/...` 与 `P\d+：...` 优先视为 speech，不进入明确放逐/死亡分支。
  - 收窄兜底 vote 解析：actor/target 必须通过 `is_valid_player_label()`，否则不生成结构 vote。
  - 收窄 generic death：中文/英文 death 兜底目标必须是 `P\d+`。
  - 收窄 embedded death：只有“最后/最终/公开结果/投票结果/票型/被放逐/被投出”等明确结果语境才补 death；以 `P\d+说/觉得/认为/...` 开头的发言不再补 embedded death。
- `wolflens/player_registry.py`
  - 将 `今天`、`自己`、`票`、`号票` 加入非玩家标签。
  - 拒绝 `第X号` 形式作为玩家标签，避免自然语言序数被当成 actor/target。
- `wolflens/ui_components.py`
  - `_get_arrow_type()` 对 `phase="speech"` 直接返回 `None`，避免发言文本关键词被画成结构关系。
- `tests/test_parser_public_result_regression.py`
  - 新增 7 个回归测试，覆盖普通发言误判、第一/二/三天普通发言不生成出局、第一/三天公开放逐、非法玩家词、当前阶段不读取未来放逐。
- `CODEX_HANDOFF.md`
  - 记录本轮诊断、影响范围、测试结果和下一步建议。

测试结果：

- `pytest -q tests/test_parser_public_result_regression.py`：7 passed。
- `pytest -q`：124 passed，3 个第三方包 deprecation warnings。

影响范围：

- 解析层：只收窄过宽兜底规则，不改变主 pipeline 调用链。
- UI 层：只改变结构关系类型推断，避免 speech 被关系图消费；不改变可视化布局或 session_state 结构。
- 阶段隔离：新增测试确认早期阶段不会因为未来 `P2 被放逐` 显示死亡。

已知边界：

- “最高票为 P2”“P2 被投出”等更多中文公开结果表达目前已有部分支持，但还没有系统覆盖所有主持人口播变体。
- 自定义中文昵称投票仍依赖 `is_valid_player_label()`；如果用户使用真实昵称且与普通词冲突，后续最好由 A 线程提供统一玩家别名表/adapter。
- embedded death 现在更保守，可能漏掉没有“公开结果/最后/最终”等上下文的简写结果，需要后续用评测集补充。

下一步建议：

1. A 线程补一个统一 `normalize_event_actor_target(event, known_players, aliases)`，把“3号/P3/三号玩家/昵称”统一映射，未知则保留待修正。
2. B 线程扩充公开结果表达评测：`最高票为 X`、`X 被投出`、`X 出局进入遗言`、`平票 PK`。
3. C 线程在可视化详情栏显示解析 warning，提示用户修正未知 actor/target，而不是悄悄画错关系。

更新时间：2026-06-04
当前线程：A，推理架构。
本轮范围：bootstrap_v1 离线标注闭环。旧 simulated_v1 manual draft 已审计废弃，bootstrap GameRecord 已生成并通过校验；annotation packs 的人工/ChatGPT 网页结果已导入并通过 critic，已生成 30 条 approved AnalysisRecord 和 30 条 bootstrap SFT。训练仍未实际执行，因为配置默认关闭且本机 `bitsandbytes=false`。

## 2026-06-04 Human Style Corpus / Rewrite Module

本轮用户要求：不要训练、不要扩 SFT；建立“狼人杀自然表达语料库”和“人类话感改写模块”，用于优化输入样例、发言流、复盘建议和后续 SFT 数据。

修改/新增文件：

- `data/style_corpus/sources_style_index.jsonl`
- `data/style_corpus/werewolf_terms.json`
- `data/style_corpus/natural_phrase_bank.json`
- `data/style_corpus/bad_ai_phrases.json`
- `data/style_corpus/rewrite_examples.jsonl`
- `data/examples_human_style_v1/*.json`
- `data/examples_human_style_v1/example_6p_standard_full_game.txt`
- `tools/collect_werewolf_style_sources.py`
- `tools/build_werewolf_phrase_bank.py`
- `tools/rewrite_examples_human_style.py`
- `wolflens/example_inputs.py`
- `wolflens/player_profile.py`
- `wolflens/style_realizer.py`
- `tests/test_style_corpus_exists.py`
- `tests/test_human_style_rewrite_preserves_facts.py`
- `tests/test_human_style_no_ai_phrases.py`
- `tests/test_human_style_phrase_diversity.py`
- `tests/test_advice_human_tone_v4.py`
- `tests/test_advice_not_evidence_dump.py`
- `tests/test_data_architecture.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

语料库结果：

- style sources：15 条。只记录 URL、标题、平台、用途、版权备注；不复制帖子长文、视频字幕或受限内容。
- terms：22 个。
- phrase bank：15 个场景、60 条原创短语。
- rewrite examples：6 条。
- human style examples：10 条 public-only ExampleInput。

重要设计：

- `data/style_corpus/bad_ai_phrases.json` 是人工监督的主入口。
  - 如果网页或报告里出现不合适的话，先把原句加入 bad list。
  - 再在 `data/style_corpus/rewrite_examples.jsonl` 添加一条 bad -> good 对照。
  - 如果是某个场景长期缺表达，补到 `data/style_corpus/natural_phrase_bank.json` 对应 scene。
  - 运行 `python tools/build_werewolf_phrase_bank.py` 固化语料，再跑测试。
- `tools/rewrite_examples_human_style.py` 只从 GameRecord 正向生成 ExampleInput。
  - 只改 `public_text` 中公开发言表达。
  - 不改变身份、阶段、投票、死亡、遗言、胜负。
  - 输出不包含 `hidden_truth`、`assistant_answer` 或 `messages`。
- `wolflens/example_inputs.py` 现在优先读取 `data/examples_human_style_v1/`。
  - 仍不读取 SFT。
  - `_clean_example()` 继续拒绝 hidden truth 和 assistant answer。

个人建议话术变化：

- 清理旧模板：
  - “做得好的地方是/在于”
  - “风险是”
  - “稳妥选择是”
  - “公开记录是”
  - “他至少说过”
  - “看票型” 这类空泛建议
- 建议现在尽量落到：
  - 该玩家自己的发言；
  - 该玩家投了谁 / 被谁投；
  - 被谁点名；
  - 下一轮先回应什么；
  - 更稳一手和主动压迫分别有什么收益与风险。

人工审核流程建议：

1. 先打开 `data/examples_human_style_v1/example_6p_standard_full_game.txt`，复制到 Streamlit 输入框试跑。
2. 如果看到某句不像玩家话，记录三项：
   - 原句；
   - 位置：输入样例 / 个人建议 / 好人建议 / 狼人建议 / 总结；
   - 理想改写。
3. 把原句或关键词加入 `data/style_corpus/bad_ai_phrases.json`。
4. 把 “原句 -> 理想改写” 追加到 `data/style_corpus/rewrite_examples.jsonl`。
5. 如需系统性补风格，把短句补进 `natural_phrase_bank.json` 对应 scene；没有 scene 就新增 scene。
6. 重新运行：

```powershell
python tools/build_werewolf_phrase_bank.py
python tools/rewrite_examples_human_style.py
pytest -q tests/test_human_style_no_ai_phrases.py tests/test_human_style_phrase_diversity.py tests/test_advice_human_tone_v4.py
```

验证：

```powershell
python tools/collect_werewolf_style_sources.py
# status=ok, sources=15

python tools/build_werewolf_phrase_bank.py
# status=ok, terms=22, scenes=15, phrases=60, rewrite_examples=6

python tools/rewrite_examples_human_style.py
# status=ok, examples=10

python tools/verify_full_game_records.py --games-dir data/games_bootstrap_v2 --examples-dir data/examples_bootstrap_v2 --require-balanced-winners
# status=ok, games=10, good=5, wolf=5

pytest -q
# 117 passed, 3 warnings
```

已知风险：

- human style v1 是规则改写，不是 LLM 风格模型。它能显著减少模板腔，但还不能保证每个复杂板子都像真实逐字转写。
- 10 条 human style examples 来源仍是 bootstrap_v2 规则模拟 GameRecord，不是 A0 真实 gold。
- 后续如果要把 human style 纳入 SFT，必须先经过 AnalysisRecord / critic / human_reviewed 流程，不要直接从 ExampleInput 导出 SFT。

## 2026-06-04 Speech Parser / Authoritative Players / Advice v3

本轮用户要求：不要训练、不要扩数据、不要改 SFT；继续修复产品 BUG，让输入解析、可视化和个人建议更可信。

修改文件：

- `wolflens/player_registry.py`
- `wolflens/parser.py`
- `wolflens/pipeline.py`
- `wolflens/ui_components.py`
- `wolflens/player_profile.py`
- `wolflens/style_realizer.py`
- `app.py`
- `tests/test_speech_parser_no_fake_actor.py`
- `tests/test_selected_players_no_fake_labels.py`
- `tests/test_ring_player_count_stable.py`
- `tests/test_advice_no_template_phrases_v3.py`
- `tests/test_advice_uses_clean_speech.py`
- `tests/test_advice_player_specific_v3.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

问题根因：

- `parser._sentence_split_text()` 会在句中 `第1天` 前插入换行，把 `P2在第1天补充表水：...` 切成残片。
- 冒号 speech 正则过宽，允许中文 actor，于是 `第1天补充` 被当成假玩家。
- app 确认流程时曾把 corrected_events 里的 actor/target 追加进 config.players，导致 selected_player 混入阶段标签。
- 圆环虽然已有 player_count 参数，但没有把权威玩家列表固定进 session state，后续流程仍可能受事件列表影响。
- player_profile / style_realizer 曾把残片 related_event_text 重新贴回建议，造成 “P1在”“公开记录是” 一类调试感输出。

本轮修复：

- 新增 `wolflens.player_registry.get_authoritative_players()`：
  - 过滤假标签：`第1天补充`、`第1天直接表水`、`第2天补充`、`遗言`、`投票时` 等。
  - 支持显式中文玩家名并补齐座位。
  - 标准/自定义人数优先，不从当前阶段事件重建圆环人数。
- `build_board_players()` 内部改用 authoritative players。
- `pipeline.run()` parse 后会清洗 `config.players`，后续 state/report/style 共享同一玩家列表。
- `app.py`：
  - parse 后写入 `st.session_state.authoritative_players` 和 `authoritative_player_count`。
  - 修正页点击阶段不改变玩家列表。
  - 确认流程不再把任意 event actor/target 追加为玩家。
- `parser.py`：
  - 归一化内嵌阶段发言：
    - `P2在第1天补充表水：...` -> actor=`P2`，speech_function=`补充表水`。
    - `P4 第1天直接表水：...` -> actor=`P4`。
    - `P6在第二天补充说...` -> actor=`P6`。
  - 冒号发言 actor 限制为 `P数字`。
  - 残片 speech 标记 `parse_warning=fragment_speech`、`exclude_from_advice=true`。
- `player_profile.py`：
  - 新增 `clean_speeches`。
  - 残片不进入 `good_points`、`risks`、`next_options` 或个人建议。
  - 被抗推位、反打位、收束位、早死信息位等有不同 `style_tags` 和建议写法。
- `style_realizer.py`：
  - `_player_context()` 过滤 `exclude_from_advice` 和 `fragment_speech`。
  - 计划中暴露 `strategy_profile.style_tags` 与 `clean_speeches`。

本轮禁用/回避模板句：

- “他至少说过”
- “公开记录是”
- “直接相关记录是”
- “这局不是单纯旁观位”
- “D1首置位表达位”
- “做得好的地方是有主动表达”
- “稳妥选择是先回应点到自己的人”

验证：

```powershell
python tools/verify_full_game_records.py --games-dir data/games_bootstrap_v2 --examples-dir data/examples_bootstrap_v2 --require-balanced-winners
# status=ok, games=10, good=5, wolf=5

python tools/test_bootstrap_v1_app_outputs.py --model-mode base --out runs/wolflens_parser_advice_fix_eval_base.json
# status=ok, checked_games=5

pytest -q
# 111 passed, 3 warnings
```

已知风险：

- 文本 parser 当前仍以 `P数字` 为主；用户自定义中文玩家名更适合通过 YAML/修正页改名进入 pipeline。
- `speech_function` 是轻量规则，不等同完整语义解析；复杂话术还需要后续 AnalysisRecord 或更细粒度 speech schema。
- 本轮未启动 Streamlit 手动 smoke；自动测试覆盖了 parser、selected_player、圆环人数、个人建议禁句与差异化。

## 2026-06-04 Canonical Phase / Advice Quality Fix

本轮用户要求：暂停训练、暂停扩数据，优先修复两个核心问题：

1. 时间线阶段理解错误，尤其是开局“第一夜”应显示为第零夜、后续阶段应按 `N0 -> D1 -> N1 -> D2 -> N2` 排列。
2. 个人建议仍像证据拼接，需要改成自然的人类复盘教练语言。

修改文件：

- `wolflens/phase_normalizer.py`
- `wolflens/parser.py`
- `wolflens/player_state.py`
- `wolflens/player_profile.py`
- `wolflens/style_realizer.py`
- `app.py`
- `tests/test_phase_assignment_v2.py`
- `tests/test_event_phase_bucket.py`
- `tests/test_advice_not_evidence_dump.py`
- `tests/test_advice_player_specific_options.py`
- `tests/test_strategy_profile_tags.py`
- `tests/test_visual_phase_roundtrip.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

阶段规范：

- 新增 `wolflens.phase_normalizer`。
- canonical phase：
  - `N0 = 第零夜`
  - `D1 = 第一天`
  - `N1 = 第一夜`
  - `D2 = 第二天`
  - `N2 = 第二夜`
- 若用户在全文开头写“第一夜”，且之前没有任何白天阶段，则映射为 `N0`。
- parse 每一行前先调用 `normalize_line_phase()` 更新阶段游标。
- 事件 metadata 现在会写入：
  - `phase_id`: `N0/D1/N1...`
  - `bucket_phase`: `night/day`
- `detect_text_phases()` 和 `detect_phases_from_events()` 现在通过 canonical phase 列表生成阶段 tab。
- `app.py::build_full_timeline_phases()` 使用 `phase_normalizer.sort_phase_key`，阶段顺序固定为 `N0 -> D1 -> N1...`。

事件归属：

- 夜间事件归夜晚：
  - 夜死、查验、守护、救药、狼刀等。
  - 查验/守护/救药/狼刀为轻量解析事件，默认 `public=False`，不作为公开 UI 结论展示。
- 白天事件归白天：
  - 发言、投票、放逐、遗言、白狼王自爆、猎人开枪。
- `player_state._record()` 的 death record `phase_id` 改成 canonical phase id。
- 投票 actor 规范化：类似“P4也说先投P3”只把 actor 识别为 `P4`，避免中文粘连成假玩家。

个人建议改动：

- `wolflens/player_profile.py` 保持 local-first 规则画像，不推断现实人格。
- 画像字段：
  - `phase_roles`
  - `speech_actions`
  - `vote_actions`
  - `pressure_received`
  - `death_or_exit`
  - `style_tags`
  - `good_points`
  - `risks`
  - `next_options`
  - 兼容字段：`speeches`、`votes_cast`、`votes_received`、`mentions_by_others`、`deaths`、`evidence_refs`
- `summarize_player_profile()` 现在生成复盘教练语言：
  - 做得好的地方；
  - 当前风险；
  - 可能被狼队/好人利用的点；
  - 具体下一轮动作；
  - 稳妥/进攻选择及收益风险。
- 禁止 evidence dump 句式：
  - “他至少说过”
  - “公开记录是”
  - “和 P1 直接相关”
  - “和P1直接相关”

验证：

```powershell
python tools/verify_full_game_records.py --games-dir data/games_bootstrap_v2 --examples-dir data/examples_bootstrap_v2 --require-balanced-winners
# status=ok, games=10, good=5, wolf=5

python tools/test_bootstrap_v1_app_outputs.py --model-mode base --out runs/wolflens_phase_advice_fix_eval_base.json
# status=ok, checked_games=5

pytest -q
# 103 passed, 3 warnings
```

已知风险：

- 目前 `phase_id` 仍在 `metadata` 中，核心 `GameEvent` schema 尚未新增正式字段；这是有意的小步兼容，避免一次性迁移 schema/pipeline/UI。
- 夜间技能解析是轻量规则，只保证归属正确；复杂角色技能仍需要后续 schema 化动作类型。
- Streamlit 页面未在本轮自动化启动做人工截图核验；已用 parser/UI helper tests 覆盖阶段 roundtrip。

## 2026-06-04 Product Bugfix Stopgap

本轮用户要求：停止训练与数据扩写，优先修正应用实际逻辑问题：阶段 tab 缩水、白天/技能死亡状态、个人建议重复、可视化玩家状态来源。

修改文件：

- `app.py`
- `wolflens/player_state.py`
- `wolflens/parser.py`
- `wolflens/ui_components.py`
- `wolflens/style_realizer.py`
- `wolflens/player_profile.py`
- `tests/test_phase_tabs_do_not_shrink.py`
- `tests/test_single_day_single_exile.py`
- `tests/test_player_advice_personalization_v2.py`
- `tests/test_no_template_advice.py`
- `tests/test_no_sheriff_terms_in_no_sheriff_game.py`
- `tests/test_player_state.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

核心变化：

- 阶段 tab 的 source of truth 改为 `parse_data["full_timeline_phases"]`。
  - 首次 parse 后由 `build_full_timeline_phases()` 保存完整阶段列表。
  - 后续编辑通过 `_rebuild_frames()` 只合并新增阶段，不从当前可见事件切片重建并缩短列表。
  - 点击阶段只改变 `st.session_state.current_phase_idx`。
- 死亡状态继续集中在 `wolflens/player_state.py::compute_player_state_by_phase()`。
  - 显式 `death` 事件优先。
  - 白天放逐/投出：`day_exile`。
  - 夜晚死亡：`night_kill`。
  - 白狼王自爆本人：`wolf_king_explode`。
  - 白狼王带走目标：`wolf_king_take`。
  - 猎人开枪：`hunter_shot`。
  - 女巫毒：`poison`。
  - 若某天没有明确放逐事件，可从 vote 事件推定唯一最高票放逐；平票或不唯一只给 warning，不制造多名出局。
- `ui_components._compute_alive_dead_for_phase()` 新增可选 `players` 参数。
  - 修正页传入当前板子权威玩家列表，避免事件中额外玩家编号影响圆环人数或状态。
- 新增 `wolflens/player_profile.py`。
  - 只汇总本局可见行为：发言、投票、被投、被点名、死亡/出局。
  - 不做现实人格推断。
  - `StyleRealizer` 现在优先用 selected_player 自己的证据生成建议。
  - 如果证据不足，输出专属“发言/行动信息不足，信息量不足”建议，不复用全局复盘总结。

测试结果：

```powershell
python tools/verify_full_game_records.py --games-dir data/games_bootstrap_v2 --examples-dir data/examples_bootstrap_v2 --require-balanced-winners
# status=ok, games=10, good=5, wolf=5

python tools/test_bootstrap_v1_app_outputs.py --model-mode base --out runs/wolflens_bugfix_eval_base.json
# status=ok, checked_games=5

pytest -q
# 95 passed, 3 warnings
```

已知风险：

- 票型推定放逐是保守兜底：真实面杀若存在特殊规则或弃票/PK 台未完整记录，仍需要显式事件或用户修正来确认。
- `full_timeline_phases` 解决修正页 tab 缩水，但完整阶段化分析仍需要后续 `visible_events` 契约把早期阶段建议和最终复盘严格分开。
- 个人画像只覆盖轻量文本规则，后续 AnalysisRecord/SFT 可继续增强证据字段，但不要把 SFT 样本直接当 UI 输入来源。

## 2026-06-04 Bootstrap v2 Pre-Annotation Gate

本轮用户要求：停止微调，不导出 SFT，不自动生成 AnalysisRecord；先基于 full GameRecord 源质量完成 bootstrap_v2 的来源索引、S0 GameRecord、人工真实感审计和 annotation packs 007-012。

新增/更新：

- `tools/collect_trusted_sources.py`
- `tools/build_bootstrap_v2_records.py`
- `tools/audit_game_human_realism.py`
- `tools/build_annotation_packs.py`
- `data/curation/trusted_data_sources_v2.jsonl`
- `data/curation/bootstrap_v2_game_realism_audit.jsonl`
- `data/games_bootstrap_v2/`
- `data/examples_bootstrap_v2/`
- `data/analysis_bootstrap_v2/annotation_packs/`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

来源索引：

- `python tools/collect_trusted_sources.py`
- v1 兼容输出：`data/curation/trusted_data_sources_v1.jsonl`
- v2 新输出：`data/curation/trusted_data_sources_v2.jsonl`
- v2 sources=18，其中 `usable_for_a1=true` 为 6 条。
- 平台来源只记录 URL、标题、完整性字段、usage_note 和 copyright_note；不抓正文、不复制版权长文。

bootstrap_v2 GameRecord：

- `python tools/build_bootstrap_v2_records.py`
- 输出 GameRecord：`data/games_bootstrap_v2/`，10 条。
- 输出 UI ExampleInput：`data/examples_bootstrap_v2/`，10 条。
- 好人胜 5 条，狼人胜 5 条。
- 全部继续标记为：
  - `source_truth_level=rule_simulated_full_game`
  - `source_type=rule_simulated_full_game`
  - `is_real_game=false`
  - `is_rule_simulated=true`
  - `simulation_policy` 非空
- 重要：这些是 S0 规则模拟完整局，只用于人工标注上下文准备；不要称为 A0/A1 真实 gold。

人类真实感审计：

- `python tools/audit_game_human_realism.py --games-dir data/games_bootstrap_v2 --out data/curation/bootstrap_v2_game_realism_audit.jsonl`
- 结果：
  - games=10
  - usable_for_annotation=10
  - grades=`S0_high: 10`
- 审计字段：
  - `speech_natural`
  - `speech_non_template`
  - `phase_logic_valid`
  - `vote_logic_valid`
  - `win_condition_valid`
  - `hidden_truth_complete`
  - `public_hidden_separated`
  - `usable_for_annotation`

full-game verifier：

```powershell
python tools/verify_full_game_records.py --games-dir data/games_bootstrap_v2 --examples-dir data/examples_bootstrap_v2 --require-balanced-winners
```

结果：

- status=ok
- games=10
- winner_counts：good=5，wolf=5
- 10/10：
  - reached_game_end=true
  - hidden_truth_complete=true
  - win_condition_valid=true
  - speech_order_valid=true
  - speech_causality_valid=true

annotation packs：

```powershell
python tools/build_annotation_packs.py --games-dir data/games_bootstrap_v2 --out data/analysis_bootstrap_v2/annotation_packs --start-index 7 --pack-size 5 --num-packs 6
```

结果：

- tasks=30
- packs=6
- 输出：
  - `annotation_pack_007.md/.jsonl`
  - `annotation_pack_008.md/.jsonl`
  - `annotation_pack_009.md/.jsonl`
  - `annotation_pack_010.md/.jsonl`
  - `annotation_pack_011.md/.jsonl`
  - `annotation_pack_012.md/.jsonl`
- selected_player 覆盖：P1、P2、P3、P4、P5、P6、P7、P8、P9、P12。
- 每个任务只包含公开上下文、phase_summary、selected_player 相关 speech/vote/death/exile evidence_refs，以及 hidden_truth 禁用提示。

本轮明确没有做：

- 没有启动微调。
- 没有导出 SFT。
- 没有生成或批准新的 AnalysisRecord。
- 没有把 S0 称为真实 A0/A1 gold。
- 没有修改 UI 或训练配置。

下一步建议：

1. 人工审阅 `data/analysis_bootstrap_v2/annotation_packs/annotation_pack_007.md` 和 `annotation_pack_008.md`，确认 v2 发言是否足够像玩家复盘上下文。
2. 若认可，再用网页/人工标注 007-012，保存为 `data/analysis_bootstrap_v2/annotation_results/`。
3. 后续单独一轮再导入、critic、人工 approve，并在通过后导出 bootstrap_v2 SFT。

## 2026-06-04 Bootstrap v2 Annotation Import / SFT / Smoke Training

用户已提供 v2 annotation results：

- `data/analysis_bootstrap_v2/annotation_results/annotation_pack_007_result.jsonl`
- `data/analysis_bootstrap_v2/annotation_results/annotation_pack_008_result.jsonl`
- `data/analysis_bootstrap_v2/annotation_results/annotation_pack_009_result.jsonl`
- `data/analysis_bootstrap_v2/annotation_results/annotation_pack_010_result.jsonl`
- `data/analysis_bootstrap_v2/annotation_results/annotation_pack_011_result.jsonl`
- `data/analysis_bootstrap_v2/annotation_results/annotation_pack_012_result.jsonl`

已执行：

```powershell
python tools/import_annotation_results.py --input data/analysis_bootstrap_v2/annotation_results --out data/analysis_bootstrap_v2/analysis_records.jsonl
python tools/critic_analysis_records.py --analysis data/analysis_bootstrap_v2/analysis_records.jsonl --games-dir data/games_bootstrap_v2 --out data/analysis_bootstrap_v2/analysis_records.critic.jsonl
python tools/approve_analysis_records.py --input data/analysis_bootstrap_v2/analysis_records.critic.jsonl --out data/analysis_bootstrap_v2/analysis_records.approved.jsonl --approve-all-critic-passed
python tools/export_bootstrap_v2_sft.py --out data/sft/exports/wolflens_sft_bootstrap_v2.jsonl
python tools/validate_bootstrap_sft.py --input data/sft/exports/wolflens_sft_bootstrap_v2.jsonl
python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v2_smoke.json --train
python tools/run_bootstrap_inference_smoke.py --config configs/sft_bootstrap_v2_smoke.json
python tools/test_bootstrap_v1_app_outputs.py --model-mode base --out runs/wolflens_bootstrap_v2_sft/eval_report_base.json
python tools/test_bootstrap_v1_app_outputs.py --model-mode bootstrap_v1_sft --adapter-path models/wolflens_bootstrap_v1_lora --out runs/wolflens_bootstrap_v2_sft/eval_report_v1.json
python tools/test_bootstrap_v1_app_outputs.py --model-mode bootstrap_v2_sft --adapter-path models/wolflens_bootstrap_v2_lora --out runs/wolflens_bootstrap_v2_sft/eval_report_v2.json
```

v2 import / critic / approve：

- imported=30
- critic_passed=30
- approved=30
- blocked=0

SFT：

- 新增脚本：`tools/export_bootstrap_v2_sft.py`
- 输出：
  - `data/sft/exports/wolflens_sft_bootstrap_v2.jsonl`
  - `data/sft/exports/wolflens_sft_bootstrap_v2.pretty.json`
  - `data/sft/exports/wolflens_sft_bootstrap_v2_train.jsonl`
  - `data/sft/exports/wolflens_sft_bootstrap_v2_eval.jsonl`
  - `data/sft/exports/wolflens_sft_bootstrap_v2_split_report.json`
- rows=60
- train=48
- eval=12
- eval games：
  - `boot_v1_001_6p_standard_good_win`
  - `boot_v1_004_9p_standard_wolf_win`
  - `boot_v1_005_12p_standard_good_win`
  - `boot_v1_010_10p_kill_all_wolf_win`
- `python tools/validate_bootstrap_sft.py --input data/sft/exports/wolflens_sft_bootstrap_v2.jsonl`：ok，rows=60，selected_player_count=10，winners=good/wolf。

Training：

- 配置：`configs/sft_bootstrap_v2_smoke.json`
- output_dir：`models/wolflens_bootstrap_v2_lora`
- run_dir：`runs/wolflens_bootstrap_v2_sft`
- 1.5B attempts failed because Hugging Face network was blocked and model was not cached.
- fallback model trained：`Qwen/Qwen2.5-0.5B-Instruct`
- status=`fallback_trained`
- adapter exists:
  - `models/wolflens_bootstrap_v2_lora/adapter_config.json`
  - `models/wolflens_bootstrap_v2_lora/adapter_model.safetensors`
- final_train_loss=`1.9786718156602647`
- final_eval_loss=`1.4907063245773315`

Inference smoke：

- `python tools/run_bootstrap_inference_smoke.py --config configs/sft_bootstrap_v2_smoke.json`
- status=failed
- base pass=`0/3`
- adapter pass=`0/3`
- Outputs exist:
  - `runs/wolflens_bootstrap_v2_sft/inference_base_samples.jsonl`
  - `runs/wolflens_bootstrap_v2_sft/inference_adapter_samples.jsonl`
  - `runs/wolflens_bootstrap_v2_sft/inference_smoke_report.json`
- Conclusion: adapter exists and training completed, but free generation still fails strict WolfLens JSON schema. Do not make bootstrap_v2_sft the default product model.

App/data readiness:

- base report：`runs/wolflens_bootstrap_v2_sft/eval_report_base.json` status ok。
- v1 report：`runs/wolflens_bootstrap_v2_sft/eval_report_v1.json` status ok。
- v2 report：`runs/wolflens_bootstrap_v2_sft/eval_report_v2.json` status ok。
- compare report：`runs/wolflens_bootstrap_v2_sft/eval_compare_report.md`。

Application mode:

- `wolflens/llm_client.py` now supports `WOLFLENS_MODEL_MODE=bootstrap_v2_sft`.
- Default adapter path: `models/wolflens_bootstrap_v2_lora`.
- Adapter missing falls back as before.

Next recommendation:

1. Do not expand blindly to 100 yet.
2. First fix free-generation constraints: shorter assistant JSON, stricter prompt, possibly response repair/validation loop, and a smaller output schema for training.
3. Keep v2 adapter as smoke artifact, not default.

## 2026-06-04 Bootstrap v1 LoRA Smoke Training

本轮已经实际完成小规模 LoRA 训练闭环。

新增：

- `configs/sft_bootstrap_v1_smoke.json`
- `tools/run_bootstrap_inference_smoke.py`
- `runs/wolflens_bootstrap_v1_sft/eval_compare_report.md`

更新：

- `tools/train_wolflens_sft.py`
- `tools/test_bootstrap_v1_app_outputs.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

训练配置：

- smoke config：`configs/sft_bootstrap_v1_smoke.json`
- 首选 base_model：`Qwen/Qwen2.5-1.5B-Instruct`
- fallback：`Qwen/Qwen2.5-0.5B-Instruct`
- `use_4bit=false`
- `use_8bit=false`
- `use_lora=true`
- `fp16=true`
- `max_seq_length=2048`
- `gradient_accumulation_steps=8`
- `num_train_epochs=3`

训练结果：

- 实际使用模型：`Qwen/Qwen2.5-0.5B-Instruct`
- 状态：`fallback_trained`
- 1.5B 未训练，原因是 HuggingFace 网络被阻断且本地没有 1.5B 缓存。
- 未发生 OOM。
- 未降 seq_len。
- max_seq_length_used=2048。
- train_samples=24。
- eval_samples=6。
- final_train_loss=2.2168328364690146。
- final_eval_loss=2.1648714542388916。
- 状态文件：`runs/wolflens_bootstrap_v1_sft/training_status.json`

adapter：

- 路径：`models/wolflens_bootstrap_v1_lora/`
- 已确认存在：
  - `adapter_config.json`
  - `adapter_model.safetensors`
  - tokenizer 文件

训练脚本改动要点：

- fallback 尝试顺序：
  1. 1.5B / 2048
  2. 1.5B / 1536
  3. 1.5B / 1024
  4. 0.5B / 2048
  5. 0.5B / 1536
  6. 0.5B / 1024
- 当前第 4 步成功。
- SFT 训练 labels 已改为只监督 assistant 部分。

Inference smoke：

```powershell
python tools/run_bootstrap_inference_smoke.py --config configs/sft_bootstrap_v1_smoke.json
```

- status=ok
- base_model=`Qwen/Qwen2.5-0.5B-Instruct`
- base pass=1/3
- adapter pass=2/3
- 输出：
  - `runs/wolflens_bootstrap_v1_sft/inference_base_samples.jsonl`
  - `runs/wolflens_bootstrap_v1_sft/inference_adapter_samples.jsonl`
  - `runs/wolflens_bootstrap_v1_sft/inference_smoke_report.json`

应用测试：

```powershell
python tools/test_bootstrap_v1_app_outputs.py --model-mode base --out runs/wolflens_bootstrap_v1_sft/eval_report_base.json
python tools/test_bootstrap_v1_app_outputs.py --model-mode bootstrap_v1_sft --adapter-path models/wolflens_bootstrap_v1_lora --out runs/wolflens_bootstrap_v1_sft/eval_report_after_train.json
```

- 两者均 status=ok。
- adapter_exists=true。
- 注意：该测试主要是 data/advice readiness，不是完整自由生成质量评测。

对比报告：

- `runs/wolflens_bootstrap_v1_sft/eval_compare_report.md`
- 结论：
  - adapter schema pass 从 1/3 提升到 2/3；
  - 有轻微提升；
  - 但 30 条 + 0.5B 仍不足以产品化；
  - 需要扩到 60 条，最好缓存或联网使用 1.5B 后再训。

必跑验证：

- `python tools/validate_bootstrap_sft.py`：ok。
- `python tools/check_training_env.py --config configs/sft_bootstrap_v1_smoke.json`：ready。
- `python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v1_smoke.json --train`：fallback_trained。
- `python tools/run_bootstrap_inference_smoke.py --config configs/sft_bootstrap_v1_smoke.json`：ok。
- `pytest -q`：87 passed，3 warnings。
- `git diff --check`：通过，仅 LF/CRLF warning。

下一步建议：

1. 不要把当前 0.5B smoke adapter 当最终模型。
2. 继续标注 pack 007-012，把数据扩到 60 条。
3. 准备可联网或本地缓存的 `Qwen/Qwen2.5-1.5B-Instruct`。
4. 用同一 smoke 配置复训 1.5B，再比较 schema pass、模板句和 selected_player 个性化。

## 2026-06-04 Bootstrap v1 Pretrain Gate

本轮目标：不要盲训，先完成人工审核支持、train/eval 划分、训练环境检查和 validate-only 训练入口。

新增：

- `tools/prepare_bootstrap_training_assets.py`
- `tools/check_training_env.py`

更新：

- `configs/sft_bootstrap_v1.json`
- `tools/train_wolflens_sft.py`
- `tools/test_bootstrap_v1_app_outputs.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

人工审核辅助文件：

- `data/sft/exports/wolflens_sft_bootstrap_v1_review_checklist.md`

清单摘要：

- 总条数：30
- 覆盖 game_id：10
- 覆盖 selected_player：7
- 好人胜：15
- 狼人胜：15
- 无警长禁用词问题：0
- 每条含人工勾选项：
  - 个人建议是否个性化
  - 是否引用玩家自己的发言/投票/被投/死亡/出局
  - 好人建议和狼人建议是否明显不同
  - 是否存在模板句
  - 是否适合训练

数据划分：

- 原始 SFT 保持不变：`data/sft/exports/wolflens_sft_bootstrap_v1.jsonl`
- train：`data/sft/exports/wolflens_sft_bootstrap_v1_train.jsonl`
- eval：`data/sft/exports/wolflens_sft_bootstrap_v1_eval.jsonl`
- split report：`data/sft/exports/wolflens_sft_bootstrap_v1_split_report.json`

划分策略：

- 按 game_id 分组，避免同一局拆到 train/eval。
- train=24
- eval=6
- eval games：
  - `boot_v1_009_8p_kill_all_good_win`
  - `boot_v1_010_10p_kill_all_wolf_win`

训练配置：

- `training_enabled=false` 仍保持关闭。
- `train_file=data/sft/exports/wolflens_sft_bootstrap_v1_train.jsonl`
- `eval_file=data/sft/exports/wolflens_sft_bootstrap_v1_eval.jsonl`
- `output_dir=models/wolflens_bootstrap_v1_lora`
- `run_dir=runs/wolflens_bootstrap_v1_sft`
- `base_model=Qwen/Qwen2.5-7B-Instruct`
- `lora_r=8`
- `lora_alpha=16`
- `learning_rate=0.0002`
- `num_train_epochs=1`
- `max_seq_length=4096`
- `gradient_accumulation_steps=8`

训练环境报告：

- `runs/wolflens_bootstrap_v1_sft/training_env_report.json`
- status=not_ready
- CUDA 可用
- GPU：NVIDIA GeForce RTX 4060 Laptop GPU，8GB
- transformers / datasets / peft / trl / accelerate 可用
- bitsandbytes=false
- Windows + bitsandbytes 不可用；建议 WSL2 / Linux CUDA / 云 GPU。

训练入口：

```powershell
python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v1.json
```

- validate-only 成功。
- validated_rows=24
- validated_eval_rows=6
- status=validated_not_trained

如用户确认要实际训练，需先人工审核 checklist，再把 `configs/sft_bootstrap_v1.json` 的 `training_enabled` 改为 true，然后运行：

```powershell
python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v1.json --train
```

若要强制覆盖配置门禁，需要显式：

```powershell
python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v1.json --train --force-train
```

当前不建议在 Windows 原生环境直接 QLoRA，因为 `bitsandbytes=false`。

应用测试：

- base 对照报告：`runs/wolflens_bootstrap_v1_sft/eval_report_base.json`
- adapter 不存在，因此没有生成 after_train adapter 报告。

验证：

- `python tools/validate_bootstrap_sft.py`：ok，rows=30。
- `python tools/check_training_env.py`：not_ready，仅 bitsandbytes 缺失。
- `python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v1.json`：validated_not_trained。
- `pytest -q`：87 passed，3 warnings。
- `git diff --check`：通过，仅 LF/CRLF warning。

下一步：

1. 人工审核 `data/sft/exports/wolflens_sft_bootstrap_v1_review_checklist.md`。
2. 若希望更稳，继续标注 pack 007-012，把 bootstrap 数据扩到 60 条再训。
3. 若希望先试跑，使用 WSL2/Linux CUDA 或云 GPU，并处理 bitsandbytes。

## 2026-06-04 Bootstrap v1 Annotation Results

用户已提供 6 个标注结果文件，位置正确：

- `data/analysis_bootstrap_v1/annotation_results/annotation_pack_001_result.jsonl`
- `data/analysis_bootstrap_v1/annotation_results/annotation_pack_002_result.jsonl`
- `data/analysis_bootstrap_v1/annotation_results/annotation_pack_003_result.jsonl`
- `data/analysis_bootstrap_v1/annotation_results/annotation_pack_004_result.jsonl`
- `data/analysis_bootstrap_v1/annotation_results/annotation_pack_005_result.jsonl`
- `data/analysis_bootstrap_v1/annotation_results/annotation_pack_006_result.jsonl`

执行命令与结果：

```powershell
python tools/import_annotation_results.py --input data/analysis_bootstrap_v1/annotation_results --out data/analysis_bootstrap_v1/analysis_records.jsonl
```

- files=6
- rows=30
- 输出：`data/analysis_bootstrap_v1/analysis_records.jsonl`

```powershell
python tools/critic_analysis_records.py --analysis data/analysis_bootstrap_v1/analysis_records.jsonl --games-dir data/games_bootstrap_v1 --out data/analysis_bootstrap_v1/analysis_records.critic.jsonl
```

- rows=30
- critic_passed=30
- 输出：`data/analysis_bootstrap_v1/analysis_records.critic.jsonl`
- 没有生成失败项；当前无需用户重修 pack。

```powershell
python tools/approve_analysis_records.py --input data/analysis_bootstrap_v1/analysis_records.critic.jsonl --out data/analysis_bootstrap_v1/analysis_records.approved.jsonl --approve-all-critic-passed
```

- approved=30
- blocked=0
- 输出：`data/analysis_bootstrap_v1/analysis_records.approved.jsonl`

```powershell
python tools/export_sft_from_records.py --games-dir data/games_bootstrap_v1 --analysis-dir data/analysis_bootstrap_v1 --out data/sft/exports/wolflens_sft_bootstrap_v1.jsonl --allow-approved-bootstrap
```

- rows=30
- JSONL：`data/sft/exports/wolflens_sft_bootstrap_v1.jsonl`
- pretty：`data/sft/exports/wolflens_sft_bootstrap_v1.pretty.json`

SFT 校验：

```powershell
python tools/validate_bootstrap_sft.py --path data/sft/exports/wolflens_sft_bootstrap_v1.jsonl
```

- status=ok
- rows=30
- selected_player_count=7
- winners=good,wolf
- issues=[]

训练状态：

```powershell
python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v1.json
python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v1.json --train
```

- 未实际微调。
- `validation_status.json`：validated_not_trained。
- `train_status.json`：training_disabled。
- 原因：`configs/sft_bootstrap_v1.json` 中 `training_enabled=false`，并且 `bitsandbytes=false`。
- adapter 路径预留：`models/wolflens_bootstrap_v1_lora/`
- 当前 adapter 不存在。

应用数据级测试：

```powershell
python tools/test_bootstrap_v1_app_outputs.py
```

- status=ok
- checked_games=5
- adapter_exists=false
- 覆盖：
  - `boot_v1_001_6p_standard_good_win`
  - `boot_v1_004_9p_standard_wolf_win`
  - `boot_v1_005_12p_standard_good_win`
  - `boot_v1_007_12p_white_wolf_king_good_win`
  - `boot_v1_010_10p_kill_all_wolf_win`
- 每条均检查：
  - player_count_ok
  - day speech coverage
  - vote coverage
  - approved_analysis_records >= 3
  - personal advice mentions selected_player
  - faction advice distinct
  - no cause
  - no-sheriff terms ok

全仓验证：

- `pytest -q`：87 passed，3 warnings。
- `git diff --check`：通过，仅 LF/CRLF warning。

下一步建议：

1. 人工抽查 `data/sft/exports/wolflens_sft_bootstrap_v1.pretty.json` 的 30 条输出质量。
2. 若确认可以试跑训练，把 `configs/sft_bootstrap_v1.json` 的 `training_enabled` 改为 true，并安装/确认 QLoRA 依赖；当前 `bitsandbytes=false`。
3. 再执行 `python tools/train_wolflens_sft.py --config configs/sft_bootstrap_v1.json --train --force-train`。

## Offline Annotation Gate

新增：

- `tools/build_annotation_packs.py`
- `tools/import_annotation_results.py`
- `tools/critic_analysis_records.py`
- `tools/approve_analysis_records.py`

已生成：

- `data/analysis_bootstrap_v1/annotation_packs/annotation_pack_001.md`
- `data/analysis_bootstrap_v1/annotation_packs/annotation_pack_002.md`
- `data/analysis_bootstrap_v1/annotation_packs/annotation_pack_003.md`
- `data/analysis_bootstrap_v1/annotation_packs/annotation_pack_004.md`
- `data/analysis_bootstrap_v1/annotation_packs/annotation_pack_005.md`
- `data/analysis_bootstrap_v1/annotation_packs/annotation_pack_006.md`
- 对应 `.jsonl` 上下文包也已生成。

生成结果：

- pending tasks：30
- packs：6
- missing_games：0

标注包内容：

- `task_id`
- `game_id`
- `selected_player`
- `board_config`
- `win_condition`
- `has_sheriff`
- `visible_until_phase`
- `selected_player_speeches`
- `selected_player_votes`
- `votes_against_selected_player`
- `identity_claims_involving_selected_player`
- `deaths_or_exiles_involving_selected_player`
- `phase_summary`
- `key_public_events`
- `evidence_refs`
- `public_text_summary`
- hidden truth 禁用提示

下一步人工流程：

1. 打开 `data/analysis_bootstrap_v1/annotation_packs/annotation_pack_001.md`。
2. 将整包复制到 ChatGPT 网页或人工标注器。
3. 要求输出 JSONL，一行一个 `AnalysisRecord`。
4. 将结果保存到 `data/analysis_bootstrap_v1/annotation_results/*.jsonl`。
5. 运行：

```powershell
python tools/import_annotation_results.py
python tools/critic_analysis_records.py
python tools/approve_analysis_records.py --approve-all-critic-passed
python tools/export_sft_from_records.py --games-dir data/games_bootstrap_v1 --analysis-dir data/analysis_bootstrap_v1 --out data/sft/exports/wolflens_sft_bootstrap_v1.jsonl --allow-approved-bootstrap
```

当前门禁：

- `tools/import_annotation_results.py` 导入后不会自动批准；
- `tools/critic_analysis_records.py` 只做机器 critic；
- `tools/approve_analysis_records.py` 必须人工确认后显式 `--approve-all-critic-passed`；
- `tools/export_sft_from_records.py --allow-approved-bootstrap` 只接受：
  - `human_reviewed=true`
  - `critic_passed=true`
  - `bootstrap_usable_for_sft=true`
  - 至少 30 条。

本轮验证：

- `python tools/build_annotation_packs.py --input data/analysis_bootstrap_v1/pending_annotation_tasks.jsonl --games-dir data/games_bootstrap_v1 --out data/analysis_bootstrap_v1/annotation_packs --pack-size 5`：通过，生成 6 包。
- `python tools/verify_analysis_records.py --analysis-dir data/analysis_bootstrap_v1 --games-dir data/games_bootstrap_v1`：通过，analysis_records=0。
- `python tools/export_sft_from_records.py --games-dir data/games_bootstrap_v1 --analysis-dir data/analysis_bootstrap_v1 --out data/sft/exports/wolflens_sft_bootstrap_v1.jsonl --allow-approved-bootstrap`：正确阻断，eligible rows=0。

模型模式：

- `wolflens/llm_client.py` 新增 `WOLFLENS_MODEL_MODE=bootstrap_v1_sft`。
- 默认 adapter 路径：`models/wolflens_bootstrap_v1_lora/`。
- 当前 adapter 不存在，会回退 base / rule fallback。

## Bootstrap v1 重建状态

### 旧 Draft 审计

新增：

- `tools/audit_simulated_v1_analysis.py`
- `data/curation/simulated_v1_analysis_quality_audit.jsonl`

结果：

- audited：30
- reject_for_sft：30

原因：

- `manual_draft_analysis.jsonl` 不是 teacher 输出；
- `human_reviewed=false`
- `usable_for_sft=false`
- 存在同局建议相似 / 通用建议问题。

### 可信来源索引

新增：

- `tools/collect_trusted_sources.py`
- `data/curation/trusted_data_sources_v1.jsonl`

结果：

- 来源：10
- direct_download_available：5
- 本轮未下载外部数据，未绕过平台限制。
- 来源只作锚点 / license 待审，未直接进入训练。

### Bootstrap GameRecord

新增：

- `tools/build_bootstrap_records.py`
- `data/games_bootstrap_v1/`
- `data/examples_bootstrap_v1/`

结果：

- GameRecord：10
- 好人胜：5
- 狼人胜：5
- `source_truth_level=rule_simulated_full_game_with_real_speech_style`

改进：

- 发言改为玩家功能型表达：
  - 身份/站边；
  - 追问；
  - 表水；
  - 狼坑判断；
  - 技能是否该跳；
  - 末置位收束；
  - 倒钩 / 集体施压风险。
- 不再使用 simulated_v1 里的旧模板句。
- 通过 `speech_causality_check`。

### Teacher / Critic

新增：

- `tools/generate_teacher_analysis.py`
- `data/analysis_bootstrap_v1/teacher_prompts.jsonl`
- `data/analysis_bootstrap_v1/pending_annotation_tasks.jsonl`

当前：

- teacher_available=false
- teacher_generated=false
- prompts=30
- pending_tasks=30
- teacher_reviewed=true：0
- critic_passed=true：0
- bootstrap_usable_for_sft=true：0

说明：

- 没有配置 `WOLFLENS_TEACHER_PROVIDER`
- 没有配置 `WOLFLENS_TEACHER_MODEL`
- 没有可用 teacher API key
- 因此没有生成可训练 AnalysisRecord。

### SFT / 训练

Bootstrap SFT 导出命令已运行并阻断：

```powershell
python tools\export_sft_from_records.py --games-dir data\games_bootstrap_v1 --analysis-dir data\analysis_bootstrap_v1 --out data\sft\exports\wolflens_sft_bootstrap_v1.jsonl --allow-bootstrap-reviewed
```

结果：

- `data/sft/exports/wolflens_sft_bootstrap_v1.jsonl` 不存在；
- `data/sft/exports/wolflens_sft_bootstrap_v1.jsonl.blocked.json` 已写入；
- 原因：eligible rows = 0。

训练命令已运行并阻断：

```powershell
python tools\train_wolflens_sft.py --config configs\sft_bootstrap_v1.json
```

结果：

- 未训练；
- 未生成 adapter；
- `models/wolflens_bootstrap_v1_lora/` 不存在；
- `runs/wolflens_bootstrap_v1_sft/validation_status.json` 记录缺少 SFT JSONL；
- `bitsandbytes=false`。

### 应用数据级测试

新增：

- `tools/test_bootstrap_v1_app_outputs.py`
- `runs/wolflens_bootstrap_v1_sft/eval_report.json`

结果：

- 5 条通过；
- 覆盖 6人、9人狼胜、12人标准、白狼王、屠城；
- 仅数据级检查，没有 adapter 推理。

### 下一步唯一有效路径

1. 配置 teacher：
   - `WOLFLENS_TEACHER_PROVIDER`
   - `WOLFLENS_TEACHER_MODEL`
   - API key
2. 基于 `teacher_prompts.jsonl` 真实生成 AnalysisRecord；
3. 运行 critic；
4. 只有通过后设置：
   - `teacher_reviewed=true`
   - `critic_passed=true`
   - `bootstrap_usable_for_sft=true`
5. 再导出 SFT 和训练。

不要手动把 pending tasks 硬改成 usable。

## S0 规则模拟闭环状态

### 新增分级

- A0：`real_full_game`
- A1：`real_inspired_verified_completion`
- S0：`rule_simulated_full_game`
- B：`style_reference`
- C：`reject`

### S0 数据

新增：

- `tools/generate_rule_simulated_games.py`
- `data/games_simulated_v1/`
- `data/examples_simulated_v1/`

结果：

- S0 GameRecord：10
- 好人胜：5
- 狼人胜：5
- 每条均：
  - `source_truth_level=rule_simulated_full_game`
  - `is_real_game=false`
  - `is_rule_simulated=true`
  - `simulation_policy` 非空

### AnalysisRecord 草稿

新增：

- `data/analysis_simulated_v1/manual_draft_analysis.jsonl`
- `data/analysis_simulated_v1/teacher_prompts.jsonl`
- `tools/verify_analysis_records.py`

结果：

- AnalysisRecord draft：30
- `teacher_generated=false`
- `human_reviewed=0`
- `usable_for_sft=0`

说明：

- 本轮没有可用 teacher API 环境变量。
- 未调用强 teacher model。
- 未声称 teacher 生成。

### SFT 导出状态

新增：

- `tools/export_sft_from_records.py`
- `data/sft/exports/wolflens_sft_simulated_v1.jsonl.blocked.json`

导出命令已运行但阻断：

```powershell
python tools\export_sft_from_records.py --games-dir data\games_simulated_v1 --analysis-dir data\analysis_simulated_v1 --out data\sft\exports\wolflens_sft_simulated_v1.jsonl
```

原因：

- 需要至少 30 条 eligible SFT rows；
- 当前 `human_reviewed=true && usable_for_sft=true` 的 AnalysisRecord 为 0；
- 因此没有生成 `wolflens_sft_simulated_v1.jsonl`。

### 训练状态

新增：

- `configs/sft_simulated_v1.json`

训练命令已运行但阻断：

```powershell
python tools\train_wolflens_sft.py --config configs\sft_simulated_v1.json
```

原因：

- SFT JSONL 没有生成；
- `data/sft/exports/wolflens_sft_simulated_v1.jsonl` 不存在；
- 未训练，未生成 adapter。

### 应用接入

`wolflens/llm_client.py` 支持：

- `WOLFLENS_MODEL_MODE=base`
- `WOLFLENS_MODEL_MODE=sft_verified30`
- `WOLFLENS_MODEL_MODE=simulated_v1_sft`

adapter 路径：

- `WOLFLENS_ADAPTER_PATH=models/wolflens_simulated_v1_lora/`

adapter 不存在时自动回退 base。

UI example 优先级：

- `data/examples_simulated_v1/`
- `data/examples_gold_v1/`
- `data/examples_full_v2/`
- `data/examples_full/`
- `data/examples/`

### 应用数据级测试

新增：

- `tools/test_simulated_v1_app_outputs.py`
- `runs/wolflens_simulated_v1_sft/eval_report.json`

覆盖 5 条：

- 6 人局；
- 9 人狼胜局；
- 12 人标准局；
- 白狼王局；
- 屠城局。

测试通过，但这是数据级 readiness check，没有运行 adapter 推理。

### 下一步

要继续导出 SFT 和训练，必须先做其中之一：

1. 人工审核 `manual_draft_analysis.jsonl`，将合格条目改为：
   - `human_reviewed=true`
   - `usable_for_sft=true`
2. 或配置 teacher API，真实生成 AnalysisRecord 草稿并记录 provider/model/timestamp/prompt/output，再人工审核。

否则继续阻断，不应训练。

## Gold 闭环审核结果：阻断

### 新增文件

- `tools/audit_gold_v1_records.py`
- `data/curation/gold_v1_human_review.jsonl`

### 审核范围

- `data/games_gold_v1/*.json`
- `data/examples_gold_v1/*.json`

### 审核结果

- A0：0
- A1：0
- B：20
- C：0

### 结论

- 当前没有可进入 AnalysisRecord 的 A0/A1 GameRecord。
- 当前 10 条 `games_gold_v1` 是结构完整、可跑 UI / pipeline 的 seed，但来源仍是：
  - `manual_test_case`
  - 泛索引启发的 `real_inspired_rewrite`
- 它们不是可追溯真实完整全量局，也没有足够真实来源证据支撑 `gold_train`。
- 当前 10 条 `examples_gold_v1` 是 public-only ExampleInput，只能用于网页输入测试，不能作为 gold。

### 已阻止的后续步骤

由于缺少 A0/A1 GameRecord，以下步骤未执行：

- 未生成 `data/analysis_gold_v1/`
- 未生成 AnalysisRecord
- 未运行 `tools/verify_analysis_records.py`
- 未导出 `data/sft/exports/wolflens_sft_gold_v1.jsonl`
- 未运行 gold_v1 微调
- 未生成 adapter

### 当前可用内容

- `data/games_gold_v1/`：10 条结构完整 GameRecord seed，只能 UI / pipeline 测试。
- `data/examples_gold_v1/`：10 条从 GameRecord 正向导出的 UI 输入样例。
- `configs/teacher_labeling.json`：teacher 标注入口配置，默认 `enabled=false`。
- `data/curation/real_full_game_sources.jsonl`：13 条来源检索入口，当前 `usable_for_gold=false`。

### 下一步硬要求

要继续闭环，必须先补齐：

- 至少 10 条 A0/A1 GameRecord；
- 至少 5 条好人胜、5 条狼人胜；
- 来源必须是：
  - 真实完整全量局，或
  - 可人工核验的真实局势 + 合理补全；
- 每条必须有人类审核确认 `dataset_use=gold_train`。

满足后再进入：

1. 生成 AnalysisRecord；
2. `verify_analysis_records.py`；
3. export SFT；
4. LoRA/QLoRA 试跑。

## Gold GameRecord v1 重置

### 禁止事项

- 不训练。
- 不导出 SFT。
- 不启动 LoRA / QLoRA。
- 不把 ExampleInput 当 gold。
- 不从 public_text 直接生成 SFT。

### v2 审计

审计文件：

- `data/curation/full_v2_human_realism_audit.jsonl`

审计范围：

- `data/games_full_v2/*.json`
- `data/examples_full_v2/*.json`

结果：

- A0：0
- A1：0
- B：0
- C：20

关键原因：

- ExampleInput 只有 public_text，不能当 gold GameRecord。
- v2 发言仍有重复模板句：
  - “前面几个人的打点里...”
  - “提醒大家别急着裸推...”
  - “更关注谁在顺着场上压力走...”
  - “对关键追问没有给出可验证的回答...”
- `v2_full_004_9p_standard_wolf_win`：
  - 用户上传的是 ExampleInput，不含 hidden_truth / night_actions / phase-level facts；
  - v2 GameRecord 也因模板句降 C；
  - 原用户核查版本存在警徽移交流程和 P6 自归票问题。
- `v2_full_007_12p_white_wolf_king_good_win`：
  - 用户上传的是 ExampleInput，不含 hidden_truth / night_actions / phase-level facts；
  - v2 GameRecord 也因模板句和白狼王“放逐后带人”口径降 C。

### 新 gold 数据

生成脚本：

- `tools/build_gold_v1_records.py`

新增目录：

- `data/games_gold_v1/`
- `data/examples_gold_v1/`

数量：

- GameRecord：10
- ExampleInput：10
- 好人胜：5
- 狼人胜：5

覆盖：

- 6 人标准局：好人胜 / 狼人胜
- 9 人预女猎：好人胜 / 狼人胜
- 12 人标准局：好人胜 / 狼人胜
- 12 人白狼王守卫：好人胜 / 狼人胜
- 8 人屠城娱乐局：好人胜
- 10 人屠城娱乐局：狼人胜

gold_v1 规则：

- GameRecord 是唯一 gold 数据源。
- ExampleInput 只由 GameRecord 正向导出，用于网页输入测试。
- 任何训练前必须走：
  - GameRecord
  - `verify_full_game_records.py`
  - AnalysisRecord
  - `verify_analysis_records.py`
  - `human_reviewed=true`
  - `usable_for_sft=true`
  - export SFT

### 白狼王规则

gold_v1 统一写入：

```json
{
  "white_wolf_king": {
    "can_take_on_self_explode": true,
    "can_take_when_exiled": false
  }
}
```

- public_text 会说明本局白狼王只能自爆带人，被放逐不能带人。
- 不再允许“被放逐后发动技能带走”进入 gold。

### 真实来源索引

新增：

- `data/curation/real_full_game_sources.jsonl`

当前共 10 条来源方向，均只作为来源索引 / 人工核查入口：

- PandaKill / GodLie / LyingMan 公开索引；
- B站专栏搜索入口；
- 知乎 / 贴吧完整复盘搜索入口；
- 京城大师赛视频搜索入口；
- 规则 / 白狼王规则核对入口。

当前 `usable_for_gold=false`，没有把来源长文复制进数据。

### Teacher 标注配置

新增：

- `configs/teacher_labeling.json`

状态：

- `enabled=false`
- 不硬编码 teacher model；
- 只允许生成 AnalysisRecord 草稿；
- 不直接写 gold；
- 不直接导出 SFT；
- 只有 `verify_full_game_records.py`、`verify_analysis_records.py`、`human_reviewed=true`、`usable_for_sft=true` 后才能 export SFT。

### 校验强化

`tools/verify_full_game_records.py` 新增 / 强化：

- ExampleInput 不能通过 gold 校验；
- hidden_truth identities 覆盖所有 players；
- night_actions 覆盖每个 night phase；
- 预言家每夜验人；
- 女巫救 / 毒 / no_action；
- 守卫守护；
- 猎人状态；
- 白狼王规则和事件一致；
- 狼人胜局符合屠边 / 屠城；
- 好人胜局符合狼人全出局；
- repeated_speech_template 命中直接失败；
- speech_causality_check；
- public_text 不泄露 hidden_truth；
- `--require-balanced-winners` 要求 good/wolf 均不少于 5。

### 验证结果

已通过：

```powershell
python tools\verify_full_game_records.py --games-dir data\games_gold_v1 --examples-dir data\examples_gold_v1 --require-balanced-winners
```

摘要：

- games：10
- winner_counts：good=5, wolf=5
- 每条均：
  - `record_type=GameRecord`
  - `hidden_truth_complete=true`
  - `speech_causality_valid=true`
  - `win_condition_valid=true`
  - `simulated_speech_ratio=0.0`

### 下一步

先人工审：

- `data/games_gold_v1/gold_v1_004_9p_standard_wolf_win.json`
  - 检查警徽移交和狼人胜局平民边清空是否真实顺畅。
- `data/games_gold_v1/gold_v1_007_12p_white_wolf_king_good_win.json`
  - 检查白狼王自爆带人规则、public_text 说明和后续发言连贯性。

人工确认前不要生成 AnalysisRecord，不要导 SFT。

## Full Game v2 数据基线

### 本轮结论

- 当前不训练、不导出 SFT、不扩写 70 条数据。
- 旧 `data/games_full/*.json` 保留，但不再当作 gold full game。
- 新基准为：
  - `data/games_full_v2/`
  - `data/examples_full_v2/`
- UI 输入样例优先从 `data/examples_full_v2/` 读取，然后 fallback 到 `data/examples_full/`、`data/examples/`。

### 旧数据审计

审计文件：

- `data/curation/full_game_human_audit.jsonl`

旧 5 条结果：

- A0：0
- A1：0
- B：5
- C：0

降级原因：

- `hidden_truth.night_actions` 不完整或使用 legacy 字段；
- 缺少 `board_rule_notes`；
- manual test case 不能自动标为真实完整 A0；
- 只适合作 UI / pipeline 流程测试，不适合作后续推理验证 gold 数据。

### v2 新数据

生成脚本：

- `tools/build_full_game_v2_records.py`

新增 10 条 GameRecord：

- `data/games_full_v2/v2_full_001_6p_standard_good_win.json`
- `data/games_full_v2/v2_full_002_6p_standard_wolf_win.json`
- `data/games_full_v2/v2_full_003_9p_standard_good_win.json`
- `data/games_full_v2/v2_full_004_9p_standard_wolf_win.json`
- `data/games_full_v2/v2_full_005_12p_standard_good_win.json`
- `data/games_full_v2/v2_full_006_12p_standard_wolf_win.json`
- `data/games_full_v2/v2_full_007_12p_white_wolf_king_good_win.json`
- `data/games_full_v2/v2_full_008_12p_white_wolf_king_wolf_win.json`
- `data/games_full_v2/v2_full_009_8p_kill_all_good_win.json`
- `data/games_full_v2/v2_full_010_10p_kill_all_wolf_win.json`

新增 10 条网页 ExampleInput：

- `data/examples_full_v2/*.json`

覆盖板子：

- 6 人标准局：好人胜 / 狼人胜；
- 9 人预女猎：好人胜 / 狼人胜；
- 12 人标准局：好人胜 / 狼人胜；
- 12 人白狼王守卫：好人胜 / 狼人胜；
- 8 人屠城娱乐局：好人胜；
- 10 人屠城娱乐局：狼人胜。

胜负分布：

- 好人胜：5
- 狼人胜：5

### v2 字段要求

每条 v2 GameRecord 包含：

- `board_config`
- `board_rule_notes`
- `win_condition`
- `has_sheriff`
- `players`
- `hidden_truth.identities`
- `hidden_truth.night_actions`
- `hidden_truth.hunter_state`
- 白狼王局的 `white_wolf_king_rule`
- 完整 `phases`
- `public_text`
- `game_result`

隐藏动作补全：

- 6 人标准局：`wolf_kill`、`seer_check`、`guard_protect`、`night_result_public`
- 9 人预女猎：`wolf_kill`、`seer_check`、`witch_action`、`hunter_state`、警徽移交
- 12 人标准局：`wolf_kill`、`seer_check`、`witch_action`、`guard_protect`、`hunter_state`
- 白狼王守卫：明确 `can_take_on_self_explode` 与 `can_take_when_exiled`

### 校验增强

`tools/verify_full_game_records.py` 现在支持：

- `--games-dir`
- `--examples-dir`
- `--require-balanced-winners`

新增 / 强化检查：

- 到 `game_end`
- player count 与 `board_config`
- hidden identities 完整
- 每夜关键动作覆盖
- 每个白天存活玩家都有发言
- 发言顺序
- `speech_causality_check`
- votes 只包含存活玩家
- 死人不再发言 / 投票
- 合理 `death_type`
- 白狼王规则与事件一致
- public_text 不泄露 hidden truth
- winner 与 win_condition 一致
- 好人胜 / 狼人胜均不少于 5
- 重复模板发言阈值

### 验证结果

已通过：

```powershell
python tools\verify_full_game_records.py --games-dir data\games_full_v2 --examples-dir data\examples_full_v2 --require-balanced-winners
```

结果摘要：

- games：10
- winner_counts：good=5, wolf=5
- 每条均：
  - `reached_game_end=true`
  - `hidden_truth_complete=true`
  - `win_condition_valid=true`
  - `speech_order_valid=true`
  - `speech_causality_valid=true`
  - `simulated_speech_ratio=0.0`

### 下一步建议

先人工审：

- `data/games_full_v2/v2_full_007_12p_white_wolf_king_good_win.json`
  - 检查白狼王“被放逐可带人”的项目规则是否符合产品口径。
- `data/games_full_v2/v2_full_006_12p_standard_wolf_win.json`
  - 检查狼人胜局的清神胜负条件和中后期发言是否像真实玩家。

确认后再考虑 AnalysisRecord；仍不要直接进 SFT。

## 完整局发言因果一致性修复

### 问题

- 之前 `speech_order_valid=true` 只说明座次顺序正确，不代表发言内容可知。
- 典型错误：`full_001_6p_standard_good_win` 的 D1 顺序为 `P3,P4,P5,P6,P1,P2`，但 P3 首位发言提到“两边预言家”，提前引用了后面 P4/P1 才会公开的信息。

### 修复规则

- `tools/verify_full_game_records.py` 新增 `speech_causality_check`。
- 每条普通白天发言只能引用：
  - 前一夜公开结果；
  - 该 day phase 的 `public_events`；
  - 自己正在发出的身份声明 / 验人 / 表水；
  - 同阶段此前已发言玩家说过的内容；
  - 过去阶段已公开的信息。
- 禁止引用：
  - 后置玩家身份声明；
  - 后置玩家发言；
  - 后置归票 / 当前轮投票结果 / 当前轮出局 / 当前轮遗言；
  - 夜间隐藏行动；
  - hidden_truth 中真实身份。

### 校验项

- “对跳 / 两边预言家 / 双预 / 另一边预言家”要求此前已有两个公开预言家声明，或当前发言者是第二个起跳者。
- “P? 跳预言家 / 查杀 / 发金水”要求 P? 的相关声明已公开，除非 actor 就是 P?。
- 投票前普通发言不能引用当前投票、当前出局、当前遗言；允许“之后回头看票型 / 昨天票型”等历史或泛化表述。
- 发言中出现狼刀、守护、女巫救毒、真实身份等 hidden_truth 信息直接报错。
- 输出格式包含：
  - `game_id`
  - `phase_id`
  - `actor`
  - `issue`
  - `text`
  - `known_before_speech`

### 数据修正

- `tools/build_full_game_seed_records.py` 重写逐步公开内容，并重新生成：
  - `data/games_full/*.json`
  - `data/examples_full/*.json`
- 有警长样本的 D1 `public_events` 显式记录警上公开信息，例如谁起跳、谁对跳、警徽流和谁当选警长；警下发言才允许引用这些内容。
- `full_001` 无警长 D1 修正为：
  - P3：只基于平安夜，提醒先听身份和发言；
  - P4：首个跳预言家给 P2 金水；
  - P5：只追问 P4；
  - P6：只回应 P4/P5；
  - P1：后置位对跳查杀 P4；
  - P2：最后回应自己接金水和 P1/P4 对跳。

### D1 发言顺序

- `full_001_6p_standard_good_win`: `P3,P4,P5,P6,P1,P2`
- `full_002_9p_sheriff_good_win`: `P2,P3,P4,P5,P6,P7,P8,P9,P1`
- `full_003_12p_standard_good_win`: `P3,P4,P5,P6,P7,P8,P9,P10,P11,P12,P1,P2`
- `full_004_12p_white_wolf_king_good_win`: `P4,P5,P6,P7,P8,P9,P10,P11,P12,P1,P2,P3`
- `full_005_8p_kill_all_good_win`: `P1,P2,P3,P4,P5,P6,P7,P8`

### 验证

- `python tools/verify_full_game_records.py`：通过，5 条均：
  - `reached_game_end=true`
  - `speech_order_valid=true`
  - `speech_causality_valid=true`
  - `simulated_speech_ratio=0.0`
- `python tools/verify_data_architecture.py`：通过。
- `pytest -q`：`86 passed, 3 warnings`。
- `git diff --check`：通过，仅 Windows LF/CRLF 提示。

### 下一步

- 继续暂停 SFT 和训练。
- 先用 `data/examples_full/full_001_6p_standard_good_win.json` 测 UI 完整局回放；重点看 D1 发言框是否按 `P3 -> P4 -> P5 -> P6 -> P1 -> P2` 展示，并且没有前文引用后文。

## 完整 GameRecord 与发言顺序校验

### 旧 5 条处理

- `data/games/` 下旧 5 条保留，但全部标记：
  - `dataset_status: partial_legacy`
  - `completeness_grade: B`
- 它们只覆盖第零夜 / 第一白天 / 第一夜，不再作为完整局训练或推理验证基准。

### 完整局 schema

- `wolflens/data_records.py::GameRecord` 增加完整局字段：
  - 来源：`source_url`、`source_title`、`source_platform`、`source_completeness`、`copyright_note`
  - 完整结果：`game_result`
  - 模拟补全：`simulated_completion_fields`
- `phases[*]` 标准字段：
  - `phase_id`
  - `phase_type`: `night | sheriff_election | day | vote | last_words | game_end`
  - `alive_players_before`
  - `speech_order_rule`
  - `speech_start_player`
  - `speech_direction`
  - `sheriff_last_speech`
  - `speeches`
  - `votes`
  - `public_events`
  - `public_deaths`
  - `exile`
  - `last_words`
  - `alive_players_after`

### 发言顺序规则

- 无警长：
  - 前一夜平安夜：`speech_start_player` 可为任一存活玩家，然后顺时针发言。
  - 前一夜有死亡：从死亡玩家中序号最大者的顺时针下一位存活玩家开始，顺时针发言。
  - 死人不能发言或投票。
- 有警长：
  - 必须记录 `sheriff_player`、`speech_start_player`、`speech_direction`、`sheriff_last_speech=true`。
  - 校验器按方向计算发言顺序，并强制警长最后发言。

### 新完整局

- `data/games_full/full_001_6p_standard_good_win.json`
- `data/games_full/full_002_9p_sheriff_good_win.json`
- `data/games_full/full_003_12p_standard_good_win.json`
- `data/games_full/full_004_12p_white_wolf_king_good_win.json`
- `data/games_full/full_005_8p_kill_all_good_win.json`

覆盖：

- 6 人标准局，无警长，屠边，完整到好人胜利。
- 9 人预女猎，有警长，屠边，完整到好人胜利。
- 12 人标准局，有警长，屠边，完整到好人胜利。
- 12 人白狼王守卫，有警长，屠边，完整到好人胜利。
- 8 人屠城娱乐局，无警长，完整到好人胜利。

### 新网页样例

- `data/examples_full/full_001_6p_standard_good_win.json`
- `data/examples_full/full_002_9p_sheriff_good_win.json`
- `data/examples_full/full_003_12p_standard_good_win.json`
- `data/examples_full/full_004_12p_white_wolf_king_good_win.json`
- `data/examples_full/full_005_8p_kill_all_good_win.json`

`wolflens/example_inputs.py` 现在先读取 `data/examples_full/`；只有 full examples 不存在或损坏时才 fallback 到 `data/examples/`。浏览器烟测显示 `样例 2 / 5`，确认没有混入旧 partial examples。

### 校验工具

- 新增 `tools/build_full_game_seed_records.py`：
  - 生成 `games_full` 和 `examples_full`。
- 新增 `tools/verify_full_game_records.py`：
  - 到 `game_end` 检查。
  - 发言顺序检查。
  - 发言覆盖、投票覆盖检查。
  - 死人不再发言 / 投票。
  - death_type 检查。
  - 胜负与 `win_condition` / hidden_truth 一致性检查。
  - public_text 隐藏信息泄露检查。
  - player_count 与 board_config 一致性检查。
  - simulated speech ratio <= 40%。

### 验证

- `python tools/build_full_game_seed_records.py`：生成 5 条 full GameRecord 和 5 条 full ExampleInput。
- `python tools/verify_full_game_records.py`：通过；5 条均：
  - `reached_game_end=true`
  - `speech_order_valid=true`
  - `simulated_speech_ratio=0.0`
- `python tools/verify_data_architecture.py`：通过。
- `pytest -q`：`86 passed, 3 warnings`。
- `python tools/curate_werewolf_data.py --self-test`：通过。
- `git diff --check`：通过，仅 Windows LF/CRLF 提示。

### 下一步

- 先用 `data/examples_full/full_001_6p_standard_good_win.json` 做 UI 手测：输入完整局 -> 可视化阶段切换 -> 死亡状态 -> 发言框 -> 投票 -> 胜负。
- 暂停 SFT 导出和训练，直到完整局可视化链路稳定。

## 数据架构止损

### 数据目录边界

- `data/games/`：真实或人工整理的对局事实 `GameRecord`。
  - 可包含 `hidden_truth`。
  - `public_text` 与 `phases[*].public_events` 只能包含玩家可见信息。
- `data/analysis/`：人工或 teacher model 生成的复盘 `AnalysisRecord`。
  - 不作为 UI 输入。
  - 后续与 GameRecord 配对后再导出 SFT。
- `data/sft/exports/`：由 GameRecord + AnalysisRecord 导出的 `SFTExport`。
  - 不作为 UI 输入样例。
- `data/examples/`：网页输入样例 `ExampleInput`。
  - 只含公共对局文本、板子、规则、玩家和 selected_player。
  - 禁止 `hidden_truth`、`assistant_answer`、SFT `messages`。

### Schema

- 新增 `wolflens/data_records.py`：
  - `GameRecord`
  - `AnalysisRecord`
  - `ExampleInput`
  - `SFTExport`

### UI 示例来源

- 新增 `wolflens/example_inputs.py`。
- `app.py` 现在调用 `load_example_inputs()`，只读取 `data/examples/*.json` / `*.jsonl`。
- `wolflens/sft_examples.py` 仅保留兼容 wrapper；默认不再从 `data/sft` 读取网页样例。
- 示例游标迁到 `data/examples/example_cursor.json`。

### legacy SFT

- `verified30_v3` 保留，但降级为 legacy：
  - `data/sft/legacy_sft_experiment.json`
- `configs/sft_verified30.json` 新增：
  - `training_enabled: false`
  - `dataset_status: legacy_sft_experiment`
- `tools/train_wolflens_sft.py --train` 默认不会训练；必须显式开启配置并传 `--force-train`。
- 当前不要继续生成 70 条，不要继续微调。

### 5 条 GameRecord

- `data/games/game_001_6p_day_exile.json`
- `data/games/game_002_9p_sheriff_vote.json`
- `data/games/game_003_12p_standard_counterclaim.json`
- `data/games/game_004_12p_white_wolf_king.json`
- `data/games/game_005_8p_kill_all_no_sheriff.json`

覆盖：

- 6 人标准局，无警长，屠边，白天放逐。
- 9 人标准局，有警长，屠边，警长归票。
- 12 人标准局，有警长，屠边，对跳查杀。
- 12 人白狼王守卫，有警长，白狼王带走。
- 8 人自定义局，无警长，屠城，抗推节奏。

### 5 条 UI ExampleInput

- `data/examples/game_001_6p_day_exile.json`
- `data/examples/game_002_9p_sheriff_vote.json`
- `data/examples/game_003_12p_standard_counterclaim.json`
- `data/examples/game_004_12p_white_wolf_king.json`
- `data/examples/game_005_8p_kill_all_no_sheriff.json`

这些文件由 `tools/verify_data_architecture.py --generate-examples` 从 GameRecord 派生。

### 质量检查

- 新增 `tools/verify_data_architecture.py`：
  - `public_text` 不泄露狼刀、守护、毒救、真实身份等隐藏信息。
  - 每个白天存活玩家发言覆盖率 >= 80%。
  - 白天投票覆盖当时所有存活玩家。
  - 死亡目标必须存在，不能重复死亡；白天出局必须有遗言。
  - `public_text` 不得引用玩家列表之外的 P 编号。
  - UI examples 不得包含 `hidden_truth`、`assistant_answer`、`messages`。

### 修改文件

- `app.py`
- `wolflens/data_records.py`
- `wolflens/example_inputs.py`
- `wolflens/sft_examples.py`
- `tools/verify_data_architecture.py`
- `tools/train_wolflens_sft.py`
- `configs/sft_verified30.json`
- `README.md`
- `tests/test_data_architecture.py`
- `tests/test_sft_examples.py`
- `data/games/*.json`
- `data/examples/*.json`
- `data/analysis/README.md`
- `data/sft/exports/README.md`
- `data/sft/legacy_sft_experiment.json`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

### 验证

- `python tools/verify_data_architecture.py --generate-examples`：生成 5 条 examples 并通过。
- `python tools/verify_data_architecture.py`：通过。
- `python tools/train_wolflens_sft.py`：只校验，状态 `validated_not_trained`。
- `pytest -q`：`85 passed, 3 warnings`。
- `python tools/curate_werewolf_data.py --self-test`：通过。
- `git diff --check`：通过，仅有 Windows LF/CRLF 提示。

### 下一步

- 后续若要继续数据建设，先补 `data/analysis/` 中人工审核的 AnalysisRecord，再由 `data/games + data/analysis` 导出到 `data/sft/exports/`。
- 不要从 `data/sft/*.jsonl` 直接给网页输入样例。
- 不要继续训练 legacy verified30，除非用户明确恢复微调。

## verified30_v3 真实来源筛选与质量审计

### 低质审计

- 新增 `tools/build_verified30_v3.py`，先审计：
  - `data/sft/wolflens_sft_candidates_verified30.jsonl`
  - `data/sft/wolflens_sft_candidates_verified30_v2.jsonl`
- 审计输出：`data/curation/verified30_quality_audit.jsonl`。
- 当前审计结果：
  - 原 verified30：30 条均降为 `C / reject`，主因是 `not_real_game_record`，只可作为历史构造样本参考。
  - verified30_v2：30 条均降为 `C / reject`，其中 28 条命中 `template_speech` / `repeated_speech`。
- v2 保留文件但不再作为 UI 样例 fallback。`wolflens/sft_examples.py` 现优先读取 v3，随后回退原 verified30 / candidates，不再读取 v2。

### 深搜来源索引

- 新增：
  - `data/curation/sources_deep_search.jsonl`
  - `data/curation/raw_texts_deep_search.jsonl`
  - `data/curation/assessed_texts_deep_search.jsonl`
- 本轮来源共 20 条：
  - 豆瓣 6 条：PandaKill / GodLie 全剧透复盘索引，标为 `full_game_record`。
  - B站专栏 3 条：文字复盘 / 联合狩猎 / JY 复盘索引，标为 `human_review` 或 `partial_game_record`。
  - 知乎 2 条：倒钩、一日死三神等复盘风格索引。
  - 贴吧 1 条：文字复盘搜索索引。
  - 狼人杀规则站 7 条：6/9/12、白狼王守卫、狼美人骑士、石像鬼守墓人、熊局规则；只做规则校验。
  - 论文/数据集 1 条：只做研究结构参考。
- `raw_texts_deep_search.jsonl` 写入 15 条人工短备注，不复制版权长文。

### v3 样本

- 新增：
  - `data/curation/case_notes_verified30_v3.jsonl`
  - `data/sft/wolflens_sft_candidates_verified30_v3.jsonl`
  - `data/sft/wolflens_sft_candidates_verified30_v3.pretty.json`
- v3 共 30 条 SFT 样本：
  - A 级 `reasoning_verification`：20 条。
  - B 级 `style_alignment`：10 条。
  - C 级：0 条进入最终 SFT。
- 覆盖板子：
  - 6 人标准局
  - 9 人标准局
  - 12 人标准局
  - 12 人白狼王守卫
  - 12 人狼美人骑士
  - 12 人石像鬼守墓人
  - 9 人熊局
  - 10 人野孩子
  - 12 人联合狩猎
  - 8 人面杀风格样本
- v3 12 人 A 级样本构建器校验通过：12 条均有完整 12 人身份表。
- v3 不使用“先听完前面的发言，暂时保留站边，会结合票型再调整”这类模板补句；质量检测会拒绝同条样本中超过 3 次重复或高度近似发言。

### 质量检测

- `tools/build_verified30_v3.py::validate_v3_files()` 检查：
  - JSONL / pretty 同构；
  - assistant.content 可解析；
  - 禁止 `cause`；
  - 禁止 C 级进入 v3；
  - 禁止模板发言重复；
  - 禁止 public_game_text 泄露明显隐藏夜间动作；
  - 无警长样本禁用警徽流 / 上警 / 警下 / 警长归票；
  - selected_player 建议必须提到本人，evidence_refs 至少一条引用本人；
  - 12 人 A 级必须有 12 个身份。
- 新增测试覆盖：
  - `tests/test_curate_werewolf_data.py`
  - `tests/test_sft_examples.py`

### 验证

- `python tools/build_verified30_v3.py`：生成 30 条，`A=20`、`B=10`、`12p_A=12`。
- `pytest -q`：`82 passed, 3 warnings`。
- `python tools/curate_werewolf_data.py --self-test`：通过。
- `git diff --check`：通过，仅有 Windows LF/CRLF 提示。

### 已知边界

- deep_search 的网页资料本轮只记录公开索引和短备注，没有自动抓取全文，也没有复制长文。
- v3 A 样本是“真实来源结构参考 + 原创公共局势重构”，仍需要人工审核后再决定是否扩到 100。
- B 样本明确为风格对齐，不用于推理答案验证。

## 自定义板子、样例 v2 与阵营建议切换

### 自定义板子输入

- `app.py::_selected_board_player_count()` 对自定义板子改为只读取 `st.session_state.board_custom_player_count`，不再用角色合计覆盖手动人数。
- 自定义板子切换时会清理标准 6/9/12 人残留角色文本；若角色配置解析不到数量，输入区显示“角色配置待识别/未完整识别”。
- `_parse_role_config()` 继续支持自然语言角色配置，例如 `预言家、女巫、猎人、3狼人、3平民`。

### 圆环人数

- `wolflens/ui_components.py::build_board_players()` 不再返回“识别到超出当前板子玩家引用” warning。
- 圆环只按当前人数生成：
  - 显式自定义名字存在且未越界时保留；
  - 否则按 `P1..Pn` 渲染；
  - 文本里的 `P13/P14` 不加入 12 人圆环，也不弹提示。

### verified30_v2

- `tools/curate_werewolf_data.py` 新增：
  - `ensure_day_speech_coverage()`
  - `build-verified30-v2`
- 新增输出：
  - `data/curation/case_notes_verified30_v2.jsonl`
  - `data/sft/wolflens_sft_candidates_verified30_v2.jsonl`
  - `data/sft/wolflens_sft_candidates_verified30_v2.pretty.json`
- v2 生成 30 条 SFT 样本，原 `verified30` JSONL/pretty 未覆盖。
- `wolflens/sft_examples.py` 样例加载优先读取 v2 pretty/jsonl，再回退旧 verified30。

### 阵营建议 UI

- `app.py::_render_module_faction()` 新增横向阵营选择：
  - 好人阵营
  - 狼人阵营
- 默认好人阵营；用户切换后使用同一个 `faction_advice_choice` session state 保持选择。
- `app.py::_faction_card_payload()` 负责安全读取 `styled_outputs["factions"]["good"|"wolf"]`；缺失时显示“暂无该阵营建议”。

### 修改文件

- `app.py`
- `wolflens/ui_components.py`
- `wolflens/sft_examples.py`
- `tools/curate_werewolf_data.py`
- `tests/test_player_state.py`
- `tests/test_sft_examples.py`
- `tests/test_curate_werewolf_data.py`
- `tests/test_faction_advice_ui.py`
- `data/curation/case_notes_verified30_v2.jsonl`
- `data/sft/wolflens_sft_candidates_verified30_v2.jsonl`
- `data/sft/wolflens_sft_candidates_verified30_v2.pretty.json`
- `CODEX_HANDOFF.md`

### 验证

- `pytest -q`：`78 passed, 3 warnings`。
- `python tools/curate_werewolf_data.py --self-test`：通过。
- `git diff --check`：通过，仅有现有 Windows LF/CRLF 提示。
- 浏览器烟测：输入区切换到自定义后显示“玩家数量”输入框；标准 6 人角色配置残留被清空；角色配置合计显示待识别。

### 已知边界

- v2 补发言是面向公开文本的保守短摘要，确保 UI 有玩家白天发言可展示；它不改隐藏真相，也不覆盖原 verified30。
- 自定义板若用户填写真实姓名而非 P 编号，会保留显式姓名并按手动人数补齐缺口。

## 公开死亡状态与人数一致性修复

## 公开死亡状态与人数一致性修复

### 状态契约

- 新增 `wolflens/player_state.py`，集中提供：
  - `get_death_records(event)`：把历史单目标 `death` 事件和新版多死亡技能事件统一成可追溯死亡记录。
  - `death_display_phase(event)`：决定公开死亡应落在白天或夜晚画布。
  - `compute_player_state_by_phase(events, players, phase_id)`：只消费调用方已切片的公开事件，输出 `alive_players`、`dead_players` 和 `death_records`。
- 死亡记录保留 `death_type`、`source_event_id`、`round_id`、`phase_id` 和展示 `label`，兼容旧事件结构。
- `StateTracker`、timeline frame、修正页阶段状态、证据卡和规则校验均读取同一死亡记录解释器。

### 识别规则

- `P1白天被投出`、放逐、公投出局、投票出局：`day_exile`，立即进入白天死亡状态，展示“放逐”。
- `夜里P5死亡`：`night_kill`，展示“夜死”。
- `P4白狼王自爆带走P8`：同一事件生成 `P4=other/自爆` 与 `P8=wolf_king_take/带走` 两条记录。
- `猎人P6开枪带走P2`：`P2=shot/枪杀`。
- `女巫毒死P7`：`P7=poison/毒死`。

### 圆环人数

- `build_board_players()` 不再合并配置玩家和事件玩家后无限扩圈。
- 权威顺序：已配置玩家列表；标准板人数占位；自定义板事件推断。
- 超出板子人数的事件玩家只触发 validation warning，不加入圆环。
- `_rebuild_frames()` 也复用相同构造函数，避免编辑后旧样例玩家残留重新扩圈。

### 个人建议

- `StyleRealizer._player_context()` 继续按 `actor`、`target`、证据受影响玩家筛选，并补充文本中明确提到 selected player 的事件。
- 建议分析优先附带该玩家直接相关的公开证据摘要。
- 信息不足玩家使用带玩家编号的专属建议，例如：`P3 这轮聊得少，后面至少要说清楚自己认哪边、为什么投这个票`。

### 修改文件

- `app.py`
- `wolflens/player_state.py`
- `wolflens/parser.py`
- `wolflens/state_tracker.py`
- `wolflens/rule_agent.py`
- `wolflens/evidence_builder.py`
- `wolflens/ui_components.py`
- `wolflens/style_realizer.py`
- `tests/test_player_state.py`
- `tests/test_output_advice_personalization.py`
- `CODEX_HANDOFF.md`

### 验证

- `pytest -q`：`71 passed, 3 warnings`。
- `python tools/curate_werewolf_data.py --self-test`：通过。
- `git diff --check`：通过，仅有现有 Windows LF/CRLF 提示。
- Streamlit 烟测：12 人板子混入 `P13` 时只渲染 12 个圆圈并告警；第一天立即显示 `P1、P4、P8 出局`；输出页从 `P1` 切换到 `P3` 后展示 `P3` 专属信息不足建议。
- 已知边界：当前技能识别覆盖公开文本中的常见中文表达；更口语化别名仍可能需要后续以小样本补规则。

## verified30 LoRA 试跑与应用预览

### 实际训练

- 训练数据：`data/sft/wolflens_sft_candidates_verified30.jsonl`
- 校验：30 条 JSONL 全部通过；30 条均 `verification_ready=true`。
- 基座：`Qwen/Qwen2.5-0.5B-Instruct`
- 方式：FP16 LoRA，1 epoch，rank 8，learning rate `1e-4`，不做全参训练。
- adapter：`models/wolflens_sft_verified30_lora/`
- 配置：`configs/sft_verified30.json`
- 入口：`tools/train_wolflens_sft.py`
- 日志：`runs/sft_verified30/train_status.json`
- 仅校验日志：`runs/sft_verified30/validation_status.json`
- 实际完成：是。最终 train loss 约 `3.2441`。
- 当前未安装 `bitsandbytes`，因此本轮是 FP16 LoRA，不是 QLoRA。

### 输出评测

- 脚本：`tools/test_sft_model_outputs.py`
- 报告：`runs/sft_verified30/eval_report.json`
- 固定抽查 5 条：base 模式因未配置 `OPENAI_API_KEY` 标记为 unavailable；本地 adapter 5 条都能返回可解析 JSON。
- 质量边界：adapter 的 `0/5` 输出完整通过 WolfLens 四块 schema。当前小样本只能证明训练、加载、推理链路跑通，不足以替代稳定 pipeline。
- 应用策略：本地 adapter 只用于“整份复盘预览”，不注入 schema 不同的内部 LLM agent。预览 schema 不合格时不覆盖主报告。

### 应用切换

- `wolflens/llm_client.py` 新增：
  - `WOLFLENS_MODEL_MODE=base | sft_verified30`
  - `WOLFLENS_MODEL_ADAPTER_PATH=models/wolflens_sft_verified30_lora`
- `base` 保持原 OpenAI-compatible 行为。
- `sft_verified30` 懒加载本地 PEFT adapter；adapter 不存在时回退 OpenAI-compatible 或规则 fallback，并在诊断区提示。
- 输出页开发者诊断区新增“运行微调 adapter 预览”按钮。预览输入来自 pipeline 已解析的公开事件，不读取隐藏真相。

### 输入样例轮换

- 新增 `wolflens/sft_examples.py`。
- 输入页“示例数据 / 使用示例”替换为“换一个输入样例 / 下一条样例”。
- 优先级：
  1. `data/sft/wolflens_sft_candidates_verified30.pretty.json`
  2. `data/sft/wolflens_sft_candidates_verified30.jsonl`
  3. `data/sft/wolflens_sft_candidates.pretty.json`
  4. 内置 demo
- verified30 中每局有两个 selected-player 变体；加载器按公共对局文本去重后动态轮换 `15` 局，不硬编码数量。
- 样例同步：`board_config`、`win_condition`、`has_sheriff`、`players`、`selected_player`。
- 游标优先保存在 `st.session_state.example_cursor`，同时写入 `data/curation/example_cursor.json`；文件损坏或不可写时安全回退。

### 修改文件

- `.env.example`
- `.gitignore`
- `app.py`
- `wolflens/llm_client.py`
- `wolflens/sft_examples.py`
- `wolflens/sft_review_adapter.py`
- `wolflens/pipeline.py`
- `tools/train_wolflens_sft.py`
- `tools/test_sft_model_outputs.py`
- `configs/sft_verified30.json`
- `runs/sft_verified30/README.md`
- `runs/sft_verified30/train_status.json`
- `runs/sft_verified30/validation_status.json`
- `runs/sft_verified30/eval_report.json`
- `tests/test_sft_examples.py`
- `tests/test_sft_review_adapter.py`
- `tests/test_llm_client_model_mode.py`
- `tests/test_game_rules_config.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

### 验证

- `python tools/curate_werewolf_data.py --self-test`：通过。
- `python tools/test_sft_model_outputs.py`：通过；报告已写入，adapter `0/5` 质量通过。
- `pytest -q`：`66 passed, 3 warnings`。
- `git diff --check`：通过，仅有现有 Windows LF/CRLF 提示。
- 浏览器烟测：verified30 按 15 个不同公共对局轮换；刷新后从样例 3 继续到样例 4，再到样例 5；规则随样例同步；样例 5 可完整走通输入、可视化修正、输出三步，并保持“屠城 + 无警长”约束。
- 下一步：人工审核 adapter 预览质量和 verified30 数据，再决定是否扩写剩余 70 条。

## verified30 推理验证审核集

### 数据契约

- 新 case note 与 SFT `meta` 新增：
  - `truth_completeness`: `complete | partial | missing`
  - `verification_ready`: `true | false`
  - `dataset_use`: `reasoning_verification | style_alignment | reject`
- 三个字段必须成组对应：
  - A 级：`complete / true / reasoning_verification`
  - B 级：`partial / false / style_alignment`
  - C 级：`missing / false / reject`
- `data/sft/wolflens_sft_blank_template.jsonl` 仍只读。当前 exporter 校验基础结构一致，并允许五个声明过的 meta 扩展字段：规则字段两个、验证字段三个。

### 原始 30 条审查

- 审查文件：`data/curation/sft_candidate_audit.jsonl`
- 结果：`A=12`、`B=18`、`C=0`
- 前 6 个 case 的完整身份表可用于推理验证，共 12 条 A 级玩家视角样本。
- 原始 12 人与娱乐板 case 只写了部分身份，因此共 18 条降为 B 级，只适合风格对齐。

### verified30

- 构建脚本：`tools/verify_werewolf_review_batch.py`
- 完整 case notes：`data/curation/case_notes_verified30.jsonl`
- 训练 JSONL：`data/sft/wolflens_sft_candidates_verified30.jsonl`
- 人工核查 pretty JSON：`data/sft/wolflens_sft_candidates_verified30.pretty.json`
- 结果：`30` 条，全部为 A 级 `reasoning_verification` 样本。
- 其中 12 人 A 级样本 `12` 条，全部写满 12 个玩家身份。
- verified30 保留原创公共局势重构；完整身份、狼刀、守护和药物动作只写在 `hidden_truth_for_dataset_construction`。
- 原始 `data/sft/wolflens_sft_candidates.jsonl` 与 pretty JSON 未覆盖。

### 来源增量

- 新增 8 条公开页面索引，重点记录 Pandakill 全剧透复盘页、B站公开专栏索引和术语参考页。
- 只保留 URL、标题与人工短备注，不抓取或复制长文。
- 当前累计：sources `30`、raw `23`、assessed `23`、reconstruction candidates `15`。

### 修改文件

- `tools/curate_werewolf_data.py`
- `tools/verify_werewolf_review_batch.py`
- `tests/test_curate_werewolf_data.py`
- `data/curation/README.md`
- `data/curation/sources.jsonl`
- `data/curation/raw_texts.jsonl`
- `data/curation/assessed_texts.jsonl`
- `data/curation/reconstruction_candidates.jsonl`
- `data/curation/sft_candidate_audit.jsonl`
- `data/curation/case_notes_verified30.jsonl`
- `data/sft/README.md`
- `data/sft/wolflens_output_schema_v0.json`
- `data/sft/wolflens_sft_candidates_verified30.jsonl`
- `data/sft/wolflens_sft_candidates_verified30.pretty.json`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

### 验证

- `python tools/curate_werewolf_data.py --self-test`：通过。
- `pytest -q`：`58 passed, 3 warnings`。
- `git diff --check`：通过，仅有现有 Windows LF/CRLF 提示。
- 独立质量审计：verified30 每行合法 JSON；`assistant.content` 可解析；无 `cause`；30 条均 `verification_ready=true`；12 条 12 人 A 级身份完整；公共文本无明显隐藏信息；无警长样本无警长专属术语；第零夜死人有遗言；死人后续未继续发言；固定随机抽查 5 条四个建议块均有实质内容。
- 下一步：人工审核 verified30 后，再扩写剩余 70 条。

## 0. 通用规则与 30 条 SFT 审核批次

### 0.1 通用规则契约

- `wolflens/schema.py::GameConfig` 新增：
  - `win_condition: Literal["kill_side", "kill_all"] = "kill_side"`
  - `has_sheriff: bool = False`
- 两个字段是通用前置限定条件，与 6 人、9 人、12 人或自定义板子分离。
- `app.py` 输入页新增两组横向选择：
  - 胜利规则：屠边 / 屠城
  - 警长环节：有警长 / 无警长
- UI 选项保存在 `st.session_state.win_condition` 和 `st.session_state.has_sheriff`，解析后写入 `corrected_config`。
- parser 会从 YAML 字段或自然语言中的“屠城、屠边、有警长、无警长、上警、警下、警徽”等词推断规则；UI 显式选择会覆盖 parser 推断。
- pipeline 会把 `GameConfig` 传给 evidence、好人策略、狼人策略、候选策略、coaching agent 和 style realizer。

### 0.2 分析行为

- `win_condition="kill_side"`：证据卡和建议关注神职边、平民边、身份暴露与单边被清空风险。
- `win_condition="kill_all"`：证据卡和建议关注总人数、剩余轮次、抗推成本和刀口节奏。
- `has_sheriff=true`：允许上警、警下、警徽流、警徽归属和警长归票。
- `has_sheriff=false`：本地 fallback 不生成警长专属话术；SFT 导出也会拒绝公共文本或 assistant 答案中的警长专属术语。

### 0.3 SFT 兼容扩展

- `messages[1].content` 新增：
  - `【win_condition】屠边/屠城`
  - `【has_sheriff】有/无`
- `meta` 新增：
  - `"win_condition": "kill_side" | "kill_all"`
  - `"has_sheriff": true | false`
- `board_config` 仍保留自然语言描述，但程序不依赖它解析规则。
- `data/sft/wolflens_sft_blank_template.jsonl` 保持只读。由于 blank template 是上一版基础结构，当前 candidates 校验规则为：基础结构完全一致，meta 仅允许新增 `win_condition` 和 `has_sheriff` 两个必需字段。

### 0.4 数据批次

- 新增 `tools/seed_werewolf_review_batch.py`，写入可复现的 15 条原创公共局势 case notes；每局配置 2 个不同 `selected_player`，由现有 `case-to-sft` 展开为 30 条候选。
- 累计来源：22 条。
- 累计 raw：15 条。
- 累计 reconstruction candidates：15 条。
- 累计 case notes：15 条。
- 累计 SFT：30 条。
- 覆盖板子：
  - 6 人标准局：屠边无警长、屠城无警长。
  - 6 人自定义局：屠边有警长。
  - 9 人标准局：屠边有警长、屠边无警长、屠城无警长。
  - 12 人标准局：屠边有警长、屠城有警长、屠城无警长。
  - 12 人白狼王守卫局。
  - 12 人狼美人骑士局。
  - 12 人石像鬼守墓人局。
  - 9 人熊局。
  - 10 人野孩子局。
  - 8 人自定义娱乐局。
- 训练 JSONL：`data/sft/wolflens_sft_candidates.jsonl`。
- 人工核查 pretty JSON：`data/sft/wolflens_sft_candidates.pretty.json`。
- 下一步：先人工审核当前 30 条，再扩写剩余 70 条。

### 0.5 修改文件

- `app.py`
- `wolflens/schema.py`
- `wolflens/parser.py`
- `wolflens/pipeline.py`
- `wolflens/evidence_builder.py`
- `wolflens/strategist.py`
- `wolflens/strategy_generator.py`
- `wolflens/coaching_agents.py`
- `wolflens/style_realizer.py`
- `wolflens/report_writer.py`
- `tools/curate_werewolf_data.py`
- `tools/seed_werewolf_review_batch.py`
- `data/curation/README.md`
- `data/curation/*.jsonl`
- `data/sft/README.md`
- `data/sft/wolflens_output_schema_v0.json`
- `data/sft/wolflens_sft_candidates.jsonl`
- `data/sft/wolflens_sft_candidates.pretty.json`
- `tests/test_game_rules_config.py`
- `tests/test_curate_werewolf_data.py`
- `tests/test_style_realizer.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

### 0.6 验证

- `python tools/curate_werewolf_data.py --self-test`：通过。
- `pytest -q`：`57 passed, 3 warnings`。
- `git diff --check`：通过，仅有现有 Windows LF/CRLF 提示。
- 额外检查：30 条 JSONL 与 pretty JSON 一致；`assistant.content` 均可解析；无 `cause`；公共文本无明显隐藏信息；无警长样本无警长专属术语；user content 与 meta 均有独立规则字段；固定随机抽查 5 条均非空壳且四块建议都有证据引用。
- blank template SHA-256 未变化：`958B04C761852A2D17B98DFC20FC1412BE3E703C33166D5EE3710A973BD8C82C`。
- 浏览器烟测：本地 Streamlit 页面选择“屠城 + 有警长”后可完整走通输入、可视化修正、输出三步；阵营建议与总结读取到两个规则字段。展示上下文将旧式 `P1 线 vs P4 线` 改为 `认 P1 的人 vs 认 P4 的人`。

## 0. B 线程本轮交接：数据收集与重构评估

### 0.0 实际闭环批次

- 收录 12 条来源记录：公开规则页、术语索引、B站公开视频页、知乎公开问答页、arXiv 论文摘要页和 AAAI 论文页。
- 写入 8 条短材料：4 条原创公共局势重构草稿、1 条术语短摘要、1 条视频页人工备注、1 条论坛页人工备注、1 条论文页人工备注。
- 规则评估筛出 4 条 `reconstruction_candidates`，并完成人工核对后的 4 条 `case_notes`。
- 生成 4 条最终 SFT 候选，覆盖：
  - 6 人标准板：预言家、守卫、2狼人、2平民；无警长；默认屠边。
  - 9 人标准板：预言家、女巫、猎人、3狼人、3平民；有警长。
  - 12 人标准板：预言家、女巫、猎人、守卫、4狼人、4平民；有警长。
  - 12 人白狼王守卫板：3普通狼人、白狼王、预言家、女巫、猎人、守卫、4平民；有警长。
- 最终训练文件：`data/sft/wolflens_sft_candidates.jsonl`。
- 人工核查文件：`data/sft/wolflens_sft_candidates.pretty.json`。
- `data/sft/wolflens_sft_blank_template.jsonl` 只读，未覆盖。

### 0.1 修改文件

- `tools/curate_werewolf_data.py`
- `data/curation/README.md`
- `data/curation/sources.jsonl`
- `data/curation/raw_texts.jsonl`
- `data/curation/assessed_texts.jsonl`
- `data/curation/reconstruction_candidates.jsonl`
- `data/curation/rejected_texts.jsonl`
- `data/curation/case_notes.jsonl`
- `data/sft/wolflens_sft_candidates.jsonl`
- `data/sft/wolflens_output_schema_v0.json`
- `data/sft/README.md`
- `tests/test_curate_werewolf_data.py`
- `VERSION_LOG.md`
- `CODEX_HANDOFF.md`

### 0.2 功能范围

- `init`：创建简单 curation 目录和空 JSONL 文件，并写入 4 类来源索引种子。
- `add-source`：追加单个来源记录。
- `ingest-local`：递归导入本地 `.txt` / `.md`。
- `fetch-url`：仅抓取单 URL 正文片段；先检查 robots.txt；拒绝 `manual_only` / `no` 来源；不下载视频、字幕，不绕过登录或反爬。
- `assess`：不调用 LLM，使用规则评分并输出 assessed、candidate 和 rejected JSONL。
- `build-case-note`：生成短公共信息骨架，不自动编造隐藏身份、刀口或守护对象。
- `case-to-sft`：默认输出 `data/sft/wolflens_sft_candidates.jsonl` 和 `data/sft/wolflens_sft_candidates.pretty.json`；优先使用 case note 中人工填写的 `assistant_answer`，缺少时仍生成可人工填写的 SFT 空壳。
- `case-to-sft`：导出前拒绝 `public_game_text` 中明显混入的狼人刀口、守卫守护对象或真实身份提示。
- JSONL 读取兼容 Windows UTF-8 BOM。
- `--self-test`：在临时目录执行完整流程并校验 JSONL。

### 0.3 SFT 模板契约

- `case-to-sft` 读取 `data/sft/wolflens_sft_blank_template.jsonl` 第一行作为结构基准，不覆盖该模板。
- 每条 JSONL 样本只含 `messages` 和 `meta`。
- `messages` 固定依次为 `system`、`user`、`assistant`。
- `assistant.content` 是字符串化 JSON，并可被 `json.loads()` 解析。
- assistant JSON 固定包含：
  - `schema_version`
  - `selected_player_advice`
  - `good_faction_advice`
  - `wolf_faction_advice`
  - `review_summary`
  - `quality_flags`
- 禁止生成 `cause` 字段。
- `meta` 保留项目、任务类型、game_id、selected_player、schema_version、board_config 和 `hidden_truth_for_dataset_construction`。
- 原有 `data/sft/wolflens_output_schema_v0.json` 已补齐 `good_faction_advice`，与现有 blank template 对齐。

### 0.4 合规边界

- 默认只做来源索引和人工导入，不做批量递归爬取。
- 单 URL 抓取通过标准库检查 robots.txt，参考 RFC 9309 和 Google robots.txt 文档。
- 真实节目、论坛和视频材料只生成来源记录与短改写骨架，不直接复制版权长文作为最终训练样本。
- `public_game_text` 只保存公开信息；隐藏真相只进入 `hidden_truth_for_dataset_construction`。
- 6 人标准板、屠边、死人遗言和发言顺序规则写入 README，case note 仍需人工核对。

### 0.5 测试结果

- `python -m py_compile tools/curate_werewolf_data.py`：通过。
- `python tools/curate_werewolf_data.py --self-test`：通过。
- 额外数据检查：4 条 SFT JSONL 均可解析；`assistant.content` 均可被 `json.loads()` 解析；无 `cause` 字段；结构与 blank template 同构；pretty JSON 可解析；公共文本未发现明显隐藏信息模式。
- `pytest -q tests/test_curate_werewolf_data.py`：`3 passed`。
- `pytest -q`：`52 passed, 3 warnings`。
- `git diff --check`：通过，仅有现有 Windows 换行提示。

### 0.6 已知边界

- `fetch-url` 保守处理 robots.txt：无法确认允许抓取时不抓取，并记录错误原因。
- `public_game_text` 的自动骨架不替代人工改写和阶段隔离复核；本批次 4 条 case note 已人工补全。
- 暂不自动转写视频，不调用 LLM，不自动生成完整 SFT 答案。

## 0A. A 线程上一轮交接：复盘输出按玩家区分

### 0.1 Bug 根因

- 输出页选择玩家后只改变渲染键，`selected_player` 没有同步回 session state。
- `StyleRealizer.build_outputs()` 只拿到通用策略和少量玩家标签，没有事件、证据仓或主冲突，因此不能按玩家筛选证据。
- 表达层曾序列化整份 `PlayerAdvice` 提取关键词；无定向策略会回退为通用策略，导致其他玩家误吃到“预言家 / 查杀”等关键词。
- 输出页阵营卡固定读取 `styled_outputs["factions"]["good"]`，页面默认展示好人提醒，而不是狼人如何利用局势。
- 用户可见卡片、可靠性说明和风险卡仍保留“原因”字段。

### 0.2 修改文件

- `app.py`
- `wolflens/pipeline.py`
- `wolflens/style_realizer.py`
- `wolflens/report_writer.py`
- `wolflens/ui_components.py`
- `wolflens/i18n.py`
- `tests/test_output_advice_personalization.py`
- `tests/test_style_realizer.py`
- `tests/test_player_risk_evidence_mapping.py`
- `CODEX_HANDOFF.md`

### 0.3 行为变化

- 输出页会把 selectbox 当前值同步到 `st.session_state.selected_player`。
- pipeline 会把 `events`、`evidence_store` 和 `conflict_frame` 传给表达层。
- 玩家建议优先匹配：
  - `event.actor == player`
  - `event.target` 包含 player
  - `EvidenceCard.affected_players` 包含 player；该字段承担当前 schema 下的 evidence subject 语义
  - 玩家位于主冲突时，与主冲突相连的 evidence
- 玩家相关信息不足时，输出专属的“发言/行动信息不足”建议，不复用通用站边模板。
- 普通投票与强推冲票拆开表达，避免把一张票写成强推。
- 当前阵营卡固定展示 `factions["wolf"]`，标题为“狼人阵营建议”，只解释狼人阵营可利用的公开分歧与暴露风险。
- 复盘总结保持全局视角。
- 用户可见三段结构统一为“现象 / 分析 / 建议”；风险卡字段从 `主要原因` 改为 `主要分析`。

### 0.4 测试结果

- `python -m py_compile app.py wolflens/style_realizer.py wolflens/pipeline.py wolflens/report_writer.py wolflens/ui_components.py`：通过。
- `pytest -q tests/test_output_advice_personalization.py tests/test_style_realizer.py tests/test_player_risk_evidence_mapping.py tests/test_pipeline.py`：`11 passed, 1 warning`。
- `pytest -q`：`49 passed, 3 warnings`。
- 生产代码检索 `原因：`、`"原因"`：无匹配。

### 0.5 已知边界

- `evidence_builder.py` 已检查，无需改 schema：现有 `EvidenceCard.affected_players` 已覆盖 actor、target 和文本中提及玩家，可作为当前 evidence subject adapter。
- 本轮只修输出逻辑。未来如果核心 schema 新增显式 `evidence.subject`，应由 A 线程统一迁移，不在 UI 中另建字段。
- 当前仍未实现统一阶段切片契约；阶段化页面继续必须遵守 `visible_events` 边界。

## 0A. C 线程上一轮交接：宽屏布局与圆环放大

### 0.1 修改文件

- `app.py`
- `wolflens/ui_components.py`
- `CODEX_HANDOFF.md`

### 0.2 尺寸调整

- 保留 `st.set_page_config(..., layout="wide")`。
- 两处 `.block-container` 限宽从 `1120px` 调整为：
  - `width: 96vw`；
  - `max-width: 1680px`；
  - 左右 padding 各 `1.5rem`。
- 该容器覆盖输入页、对局校准页和复盘结果页。
- 校准页三栏比例从 `[1, 2.35, 1.15]` 调整为 `[1.05, 2.8, 1.05]`。
- 阶段牌桌 SVG 默认尺寸从 `660 x 560` 调整为 `900 x 760`。
- SVG 根节点增加 `width="100%" height="100%"` 和 `preserveAspectRatio="xMidYMid meet"`。
- iframe 高度从 `590` 调整为 `790`，内部画布高度为 `760px`，并保留 `overflow:hidden` 防止横向滚动。

### 0.3 测试结果

- `python -m py_compile app.py wolflens/ui_components.py`：通过。
- `pytest -q`：`47 passed, 3 warnings`。
- Streamlit AppTest：
  - 输入页：`EXCEPTIONS 0`、`RAW_BLOCKS 0`；
  - 中文示例校准页：`EXCEPTIONS 0`、`RAW_BLOCKS 0`。
- `http://localhost:8501`：`HTTP 200`，PID `26540`。

### 0.4 影响范围

- 只调整页面宽度、列比例和 SVG 尺寸。
- 未修改 pipeline、事件结构、解析逻辑、session state 或报告生成。

## 1. C 线程上一轮交接：阶段牌桌图

### 0.1 修改文件

- `app.py`
- `wolflens/ui_components.py`
- `tests/test_correction_ui_helpers.py`
- `CODEX_HANDOFF.md`

### 0.2 阶段牌桌表达规则

- 白天公开发言不再只显示事件 ID：头像旁展示短胶囊摘要，例如“跳预言家”“强推归票”“暂不站边”。
- 白天投票不再画箭头：票点排列在被投玩家头像外圈，票点内优先显示座位编号。例如 `P2 -> P4` 会在 P4 外圈显示 `2`。
- 多人投同一玩家时，同一头像外圈排列多个票点；最高票玩家增加轻量橙色描边。
- 夜晚死亡不再画箭头：死亡头像置灰、降低透明度，并叠加红色斜杠和“夜死”标识。
- 白天公开保护 / 查验等低优先级关系仅在显式关系事件中保留细箭头。普通发言中的口头声明优先显示为发言胶囊，不自动铺满关系箭头。
- 圆心图例改为：发言摘要、投票圆点、公开关系、死亡状态。
- 图下方新增当前阶段公开结果摘要：
  - 夜晚有死亡：`第一夜公开结果：P1 死亡`；
  - 夜晚无死亡：`第一夜公开结果：平安夜`；
  - 白天有投票：展示最高票目标和票数。

### 0.3 详情与编辑联动

- Streamlit SVG 节点仍不承担直接点击回传。
- 图下方原生入口与图中元素对应：
  - 发言流按钮：查看 / 编辑完整发言、actor、phase、source text 和 visibility；
  - 投票区按钮：查看 / 编辑票点 actor、target、phase 和 visibility；
  - 关系与公开结果按钮：查看 / 编辑死亡、查验和其他公开关系。
- 右侧继续复用已有事件编辑表单，保存后更新 `corrected_events`、timeline frames 和最终报告输入。

### 0.4 阶段隔离

- `get_correction_phase_events()` 仍只返回当前阶段公开可见事件。
- 夜晚切片进一步收紧：普通复盘画布只展示公开 `death`、`system` 或显式 `metadata.public_result=True` 事件。
- 即使 parser 将狼人刀人误标成 `public=True`，夜晚校准台也不会展示该私有行动。
- 未修改 pipeline；pipeline 级 `visible_events` / `all_events` 契约仍等待 A 线程提供。

### 0.5 测试结果

- `python -m py_compile app.py wolflens/ui_components.py tests/test_correction_ui_helpers.py`：通过。
- `pytest -q tests/test_correction_ui_helpers.py`：`8 passed`。
- `pytest -q`：`47 passed, 3 warnings`。
- Streamlit AppTest：
  - 输入页：`EXCEPTIONS 0`、`RAW_BLOCKS 0`；
  - 中文示例校准页：`EXCEPTIONS 0`、`RAW_BLOCKS 0`。
- `http://localhost:8501`：`HTTP 200`，PID `26540`。

### 0.6 新增回归覆盖

- 公共夜晚切片隐藏狼人刀人等私有行动，即使错误标为 `public=True`；
- 发言胶囊使用短摘要；
- P2 投 P4 时，P4 外圈生成带 `2` 的票点；
- SVG 不再包含 `arr_vote`；
- 夜晚死亡使用置灰头像、红色斜杠和“夜死”标识；
- SVG 不再包含 `arr_death`；
- 公开阶段摘要可生成“第一夜公开结果：P1 死亡”。

### 0.7 已知限制

- SVG 中的胶囊、票点和死亡标识是视觉层；点击详情使用图下贴近语义的原生按钮联动。
- 关系箭头目前只区分公开保护和公开查验；更多声明类型应由 A 线程统一事件 taxonomy 后再扩展。
- 当前普通复盘画布不会展示夜间私有动作。未来阵营视角展示必须依赖统一 visibility scope，不在 UI 内自行推断。

## 2. C 线程更早交接：HTML 稳定渲染、板子同步与画布交互

### 0.1 修改文件

- `app.py`
- `wolflens/ui_components.py`
- `tests/test_correction_ui_helpers.py`
- `CODEX_HANDOFF.md`

### 0.2 HTML 原文外露修复

- 根因：顶部品牌头与三步流程条使用多行 HTML 字符串；内部存在缩进和多段拼接，Markdown 解析在部分布局路径下可能把片段按普通文本或代码块展示。
- `render_brand_header()` 已改为原生列布局、Markdown 标题和单一 base64 mascot 图片。
- `render_step_indicator()` 已改为三个禁用的原生胶囊按钮。
- 输入页上传卡、就绪检查和解析预览改为原生容器。
- 修正页“快速修正”和“显示”标题改为原生 caption，顶部 HTML spacer 已删除。
- AppTest 对输入页和修正页扫描：`RAW_BLOCKS 0`。

### 0.3 输入页板子设置

- 删除三张无用统计卡：当前游戏、玩家数、昼夜识别。
- 板子设置提供标准版 6 / 9 / 12 人局和自定义。
- 标准预设自动写入角色配置，角色文本框锁定；选择自定义后开放人数和角色配置编辑。
- 新增 `_format_role_config()`、`_parse_role_config()`、`_sync_board_settings()`、`_selected_board_roles()` 和 `_selected_board_player_count()`。
- 修正页初始化把所选板子的角色配置和人数同步到 `corrected_config`；圆环座位数与板子一致。
- AppTest 验证 12 人预设：`BOARD 12`、`COUNT 12`，角色配置合计 12，标准配置不可编辑。

### 0.4 修正页交互补强

- 圆环节点内直接显示 chibi 头像、玩家名和存活 / 出局 / 未知状态。
- 圆环 SVG 对公开发言显示贴近玩家的事件 ID 小徽标；投票、查验、保护、出局箭头显示事件 ID 标签。
- 圆环下方只保留稳定的“改名 · 玩家”入口，不重复渲染一排头像。
- 玩家编辑支持修改名字和状态：
  - 标记出局时新增一条带 `ui_correction` 的公开出局事件；
  - 改回存活或未知时将对应公开出局事件标记为非公开，保留原事件和修正备注；
  - 不重写原始 `content` 或 `metadata["source_text"]`。
- 使用 `selected_element`、`current_phase_idx` 和 `scroll_anchor` 保存 UI 状态。
- 点击玩家或事件时不再额外调用 `st.rerun()`；保存、删除、阶段切换等需要刷新画布的动作才触发 rerun。

### 0.5 Pipeline 与阶段隔离

- 未修改 pipeline。
- 修正页继续统一使用 `get_correction_phase_events(current_phase, corrected_events)`。
- 当前阶段圆环、发言流、投票区和关系卡只显示当前阶段公开事件，不展示未来或私有事件。
- pipeline 级 `visible_events` / `all_events` 契约仍需 A 线程后续提供。

### 0.6 测试结果

- `python -m py_compile app.py wolflens/ui_components.py tests/test_correction_ui_helpers.py`：通过。
- `pytest -q tests/test_correction_ui_helpers.py`：`6 passed`。
- `pytest -q`：`45 passed, 3 warnings`。
- Streamlit AppTest：
  - 输入页：`EXCEPTIONS 0`、`RAW_BLOCKS 0`；
  - 中文示例修正页：`EXCEPTIONS 0`、`RAW_BLOCKS 0`；
  - 12 人板子切换：人数、角色配置和禁用状态同步正确。
- `http://localhost:8501`：`HTTP 200`，PID `26540`。

### 0.7 已知限制

- Streamlit 内嵌 SVG 不能原生回传节点点击事件，所以采用“圆环贴近标签 + 下方稳定编辑入口 + 分区事件卡”的半交互方案。
- 夜间阵营视角可见的私有信息仍等待 A 线程统一契约；当前普通复盘画布只显示公开结果。
- 状态修正通过保留事件并调整 `public` 实现，不删除原始事件，以保证证据可追溯。

## 3. C 线程更早交接：可视化修正页

### 0.1 修改文件

- `app.py`
- `wolflens/ui_components.py`
- `tests/test_correction_ui_helpers.py`
- `CODEX_HANDOFF.md`

### 0.2 已实现

- 修正页顶部阶段导航改为稳定的 Streamlit 原生按钮，不再拼接阶段导航 HTML。
- 左侧“记录信息”改为原生容器和短字段，不再渲染大段内联 HTML。
- 圆环 SVG 继续使用 `components.html(...)` 单独渲染；修复 chibi 头像嵌入尺寸不一致，避免人物只显示局部。
- 圆环玩家节点标签使用转义后的当前名字，SVG clip id 不再使用用户输入名字。
- 新增 UI 级公开阶段过滤：`get_correction_phase_events()` 只返回当前选中阶段的公开事件，不展示未来阶段或私有事件。
- 白天阶段拆成三个区：
  - 发言流；
  - 投票区；
  - 关系与公开结果。
- 夜晚阶段只显示公开死亡、出局和公开结果，并展示可见性提示。
- 右侧编辑面板默认展示操作指引；点击玩家进入改名，点击发言、票卡或关系记录进入事件编辑。
- 事件编辑支持：轮次、事件类型、actor、target、内容、是否公开可见、原始证据片段。
- 新增事件支持相同字段。
- 高级表格编辑保留，并补充 `public` 与 `source_text`。
- 玩家改名通过 `rename_player_references()` 同步更新：
  - `corrected_config.players`；
  - `corrected_config.hidden_roles`；
  - 所有事件的 `actor`；
  - 所有事件的 `target`；
  - `parse_data["config"]`；
  - timeline frames；
  - 后续最终报告输入。
- 原始事件 `content` 和 `metadata["source_text"]` 不会因改名被重写，保留证据可追溯性。

### 0.3 阶段隔离说明

- 本轮没有实现或修改 pipeline 级 `visible_events` 契约。
- 修正页使用 UI 级 `get_correction_phase_events(current_phase, corrected_events)`，仅展示当前阶段公开事件。
- 圆环、发言流、投票区和关系记录都消费同一个当前阶段公开切片。
- `_compute_alive_dead_for_phase()` 只累计当前阶段及之前公开可见的出局事件，不读取未来阶段。
- 本轮 UI 过滤是过渡保护。A 线程后续仍应提供 pipeline 级 `visible_events` / `all_events` 契约。

### 0.4 测试结果

- `python -m py_compile app.py wolflens/ui_components.py tests/test_correction_ui_helpers.py`：通过。
- `pytest -q tests/test_correction_ui_helpers.py`：`5 passed`。
- `pytest -q`：`44 passed, 3 warnings`。
- `streamlit run app.py --server.port 8501 --server.headless true`：已启动，`http://localhost:8501` 返回 `HTTP 200`，当前 PID 为 `26540`。
- Streamlit `AppTest`：
  - 首页：`EXCEPTIONS 0`；
  - 中文示例直接进入第二步修正页：`EXCEPTIONS 0`。
- warnings 来自现有依赖弃用提示，本轮未新增运行时告警。

### 0.5 新增回归覆盖

- 当前阶段隐藏未来事件和私有事件；
- 改名同步 config、hidden roles、actor 和 target；
- 改名保留原始证据文本；
- 板子玩家列表保留用户修改后的名字和 silent players；
- 圆环 SVG 嵌入 chibi 头像并展示当前名字；
- 白天事件正确拆分为发言、投票和其他关系。

### 0.6 已知限制与下一步

- SVG 圆环本身仍不是直接可点击画布；当前使用圆环下方玩家按钮和事件卡作为稳定的半交互入口。
- UI 级阶段过滤只覆盖公开可见事件。阵营视角和角色视角允许看到的夜间私有信息仍需等待 A 线程定义统一 `visible_events` 契约。
- 当前改名不重写原始发言内容中的旧名字，这是为了保留证据原文；后续可在详情区同时展示“当前名字”和“原文名字”。
- 建议 A 线程下一步提供统一阶段切片接口，C 线程再把修正页从 UI 级过滤切换到 pipeline 输出。

## 4. C 线程更早交接：记忆库只读 UI

### 1.1 修改文件

- `app.py`
- `AGENTS.md`
- `CODEX_HANDOFF.md`

### 1.2 已实现

- 顶部新增“记忆库”入口按钮；进入记忆库后可返回原有复盘流程。
- 原有三步流程不变，仍为输入 -> 可视化修正 -> 输出。
- 记忆库直接调用 `wolflens.memory_store.load_game_records()` 和 `list_player_memories()`，没有复制存储逻辑。
- 页面支持：
  - 历史对局列表；
  - 玩家名字列表；
  - 点击玩家后展示跨局“游戏风格 / 策略画像”；
  - 点击某局后展示该局摘要、阶段摘要、关键判断和证据来源；
  - 展示 `game_id`、`evidence_ids`、`visibility_scope` 和 `visible_through_phase`；
  - `appearances < 3` 时显示“样本不足，暂不形成稳定画像。”；
  - 本地 store 为空时显示空状态。
- 没有新增保存按钮，没有默认写入行为，没有硬编码样例对局或玩家画像。

### 1.3 UI 约束

- 历史画像只用于浏览，不能直接改变当前局身份判断、风险颜色或 ToM 等级。
- 只使用“游戏风格 / 策略画像”措辞，不使用“性格画像”。
- 记忆库与三步复盘流程是平行入口，不插入新的流程步骤。

### 1.4 测试结果

- `python -m py_compile app.py wolflens/memory_store.py`：通过。
- `pytest -q tests/test_memory_store.py`：`4 passed`。
- `pytest -q`：`39 passed, 3 warnings`。
- `streamlit run app.py`：已重新启动，`http://localhost:8501` 返回 `HTTP 200`，当前 PID 为 `5012`。
- warnings 来自现有依赖弃用提示，本轮未新增运行时告警。

### 1.5 下一步

- 如需增加“主动保存到本地记忆”，单独开一轮实现：必须明确用户 opt-in，默认关闭，不保存完整原文。
- 阶段切片契约仍应优先由 A 线程完成；C 线程不在 UI 内自行实现替代规则。

## 5. B 线程上一轮交接：玩家游戏风格 / 策略画像规范

### 0.1 修改文件

- `docs/player_style_memory_spec.md`
- `CODEX_HANDOFF.md`

### 0.2 本轮结论

新增完整设计规范，覆盖：

- 单局画像 schema：七个固定维度、证据引用、可见范围、样本状态、建议和不确定性；
- 长期画像 schema：出现局数、有效画像局数、稳定模式、近期变化、冲突模式、面对该玩家的策略建议、支撑局和更新时间；
- 新证据更新规则：同方向累积、反例降置信度、近期变化单独记录、上下文拆分、证据撤回后重算、同一 `game_id` 幂等；
- 不确定性表达：`profiled_game_count < 3` 时固定输出“样本不足，暂不形成稳定画像”；
- 过度推断禁用词表：现实人格、道德评价、智力本质化、心理诊断、身份定罪、决定论和操控性建议；
- 中文输出模板、好坏示例、A 线程与 C 线程接口建议。

### 0.3 核心对齐规则

- 只能称为“游戏风格 / 策略画像”，不能称为“性格画像”。
- 只能描述已记录狼人杀对局中的可观察行为。统一使用“在已记录对局中，某玩家更常表现为……”。
- 每个非空画像判断必须引用具体 `game_id` 和至少一个 `evidence_id`。
- “没有观察到”不等于“不会这样做”。证据不足时维度使用 `unknown`。
- 阶段画像只能使用 `visible_events` 并记录 `visible_through_phase`；完整复盘使用 `all_events` 时必须明确标注为事后信息。
- 长期画像不能直接改变玩家身份风险分数，也不能自动推断 ToM `reasoning_level`、现实能力或心理状态。
- 用户未明确选择本地保存时，不写入长期画像。

### 0.4 对 A 线程的接口需求

建议 A 线程后续小步定义：

- `EvidenceRef`
- `StyleDimensionObservation`
- `PerGamePlayerStyleProfile`
- `StablePattern`
- `ChangingPattern`
- `LongTermPlayerStyleProfile`

当前 `wolflens/memory_store.py` 的 `style_summary`、`observed_patterns` 和 `evidence_ids` 可继续作为 v1 兼容字段。迁移时应增加 adapter，不一次性替换存储结构。聚合器按 `dimension + value + applicable_contexts` 合并，保留支持证据和反例，不能用最新摘要覆盖历史。

### 0.5 对 C 线程的接口需求

- 单局画像与长期画像明确分区。
- 样本不足时显示固定空状态：“样本不足，暂不形成稳定画像。”
- 默认展示样本数、不确定性和少量摘要；内部 ID 放进可展开的“证据详情”。
- `visible_events` 与 `all_events` 分别标注“仅使用当时可见信息”和“事后完整复盘信息”。
- 不用历史画像给玩家增加“狼面”颜色、风险徽标或身份概率。
- 保存入口必须明确表示“主动保存到本地记忆”，默认关闭。

### 0.6 测试结果

- 本轮仅修改 Markdown 文档，未运行代码测试。
- 已人工检查规范与 A 线程现有本地记忆旁路兼容：现有实现已保留 `game_id`、`evidence_ids`、`visibility_scope` 和 `visible_through_phase`，但尚未实现本规范的完整结构化画像与重算规则。

### 0.7 已知风险与下一步

- 当前 v1 聚合会用最新 `style_summary` 覆盖顶层摘要；完整长期画像需要 A 线程增加结构化 pattern 聚合和反例保留。
- 当前 v1 `observed_patterns` 仍是自由文本；后续应使用受控维度和值，并保留兼容 adapter。
- `docs/tom_design.md` 仍包含较粗粒度的 ToM 默认画像。长期策略画像与 ToM 的连接必须经过显式 adapter，不能直接自动推断 `reasoning_level`。
- 建议下一轮由 A 线程只做画像领域 schema / adapter 和验证测试，不同时改 UI 或存储版本。

## 6. A 线程上一轮交接：本地记忆旁路

### 1.1 修改文件

- `wolflens/memory_store.py`
- `data/memory_store.json`
- `tests/test_memory_store.py`
- `CODEX_HANDOFF.md`

### 1.2 数据结构

默认本地文件为 `data/memory_store.json`，初始结构：

```json
{
  "version": 1,
  "games": [],
  "players": {}
}
```

`games` 中每局记录包含：

- `game_id`
- `created_at`
- `raw_text_summary`
- `players`
- `phases`
- `key_claims`

`games[].players[]` 可保存单局策略画像，包括 `player_name`、`style_summary`、`observed_patterns`、`evidence_ids`、`visibility_scope` 和 `visible_through_phase`。`key_claims[]` 同样保留 `game_id`、`evidence_ids`、`visibility_scope` 和 `visible_through_phase`。

`players` 按 `player_name` 精确匹配聚合。每个长期记忆包含：

- `player_name`
- `appearances`
- `game_ids`
- `style_summary`
- `style_history`
- `observed_patterns`
- `evidence_refs`
- `last_updated`

长期画像只表示狼人杀对局中的“游戏风格 / 策略画像”。禁止用于推断现实身份、现实人格、智商、恶意或心理动机。

### 1.3 公开函数

- `save_game_record()`：在用户明确选择本地保存后，保存一局摘要、玩家、阶段和关键判断。函数不接受完整 `raw_text` 参数，避免默认保存原始对局文本。
- `load_game_records()`：读取已保存的本地对局摘要列表。
- `update_player_memory()`：显式累计某个已保存对局中的同名玩家画像。只按 `player_name` 精确匹配，不做模糊合并。
- `get_player_memory(player_name)`：读取单个精确名称的长期玩家画像；不存在时返回 `None`。
- `list_player_memories()`：按玩家名排序列出全部长期玩家画像。

### 1.4 对主流程的影响

- `wolflens/pipeline.py` 未修改。
- `parse_only()`、`run_from_events()` 和 `run()` 均不导入、不调用记忆模块。
- 保存对局与累计画像是两个分离的显式动作。保存对局不会暗中更新画像。
- 没有 `data/memory_store.json` 时，读取函数返回空结构；主流程不依赖该文件存在。
- 当前未接 UI。后续如由 C 线程增加入口，必须明确标注为用户主动本地保存。

### 1.5 阶段隔离与证据追踪

- 记忆模块不读取 pipeline 的全量事件列表，只接受调用方显式传入的摘要、观察项和证据 ID。
- 单局或长期 `style_summary` 必须带 `evidence_ids`。
- 每条 `observed_pattern` 必须带 `evidence_ids`。
- 每条 `key_claim` 必须带 `evidence_ids`。
- 长期画像保留 `game_ids`、`style_history` 和 `evidence_refs`。
- 默认 `visibility_scope` 为 `visible_events`。此时画像观察必须记录 `visible_through_phase`，防止后续把事后信息误标成当时可见行为。
- 完整复盘若需写入记忆，调用方必须显式使用 `visibility_scope="all_events"`；该记录仍保留来源 `game_id` 与 `evidence_ids`。

### 1.6 测试结果

- `pytest -q tests/test_memory_store.py`：`4 passed`
- `python -m py_compile wolflens/memory_store.py`：通过
- `pytest -q`：`39 passed, 3 warnings`

覆盖范围：

- 本地保存只落摘要，不落完整原文；
- 同名玩家精确匹配，`Alice` 与 `alice` 不自动合并；
- 多局画像累计保留 `game_ids` 与 `evidence_ids`；
- 缺少证据、可见阶段或使用非法可见范围时拒绝写入关键判断与画像；
- 玩家画像只能引用已保存对局中的已记录玩家。

### 1.7 已知风险与下一步

- 当前 `phases` 是旁路存储的摘要载荷，尚未绑定未来统一的 `phase_id` / `phase_index` schema。后续接入时应由 A 线程定义 adapter，不要让 UI 自行发明字段。
- 当前 JSON 写入适合本地单进程使用，未实现并发写锁。若未来出现后台任务并发写入，再补文件锁。
- 下一步仍建议优先完成阶段切片契约。C 线程若增加“保存到本地记忆”入口，应单独成轮，并保持默认不保存。

## 7. 当前项目状态

WolfLens 当前同时保留两套界面：

- `app.py`：Streamlit 主应用，已经接入 Python pipeline，可完成输入、解析、可视化修正和输出。
- `frontend/`：React + Vite + TypeScript 原型，视觉结构更接近三页产品稿，但当前仍使用 `frontend/src/mockData.ts`，尚未接入 Python pipeline。

Python 核心已经包含自然语言解析、规则校验、状态追踪、证据卡、发言分析、信念估计、局面路由、ToM、策略生成、反事实和报告生成。当前仍缺少真正的“按阶段切片后再分析”的统一入口。

## 8. 当前 Pipeline 调用链

### 4.1 Streamlit 三步主流程

```text
输入页 app.py::_render_step_input
  -> 用户粘贴文本 / 上传文件 / 加载示例
  -> 可视化修正页 app.py::_render_step_correction
  -> WolfLensPipeline.parse_only
  -> InputNormalizer.normalize
  -> GameParser.parse_result
  -> RuleAgent.validate
  -> StateTracker.track
  -> GameParser.build_timeline_frames
  -> app.py 保存 corrected_events
  -> ui_components.py 按阶段筛选并渲染圆环图、事件卡和编辑表单
  -> 用户确认流程
  -> 输出页 app.py::_render_step_output
  -> WolfLensPipeline.run_from_events(config, corrected_events)
  -> 全量分析器运行
  -> ReportWriterAgent + MetaReviewerAgent + StyleRealizer
  -> app.py 渲染三张逻辑链卡片和折叠诊断信息
```

### 4.2 完整分析链

`wolflens/pipeline.py::WolfLensPipeline.run_from_events` 当前调用顺序：

```text
MissingInfoAgent
  -> AssumptionManager
  -> RuleAgent
  -> StateTracker
  -> SpeechAnalystAgent
  -> BeliefTrackerAgent
  -> EvidenceBuilder
  -> SituationRouter
  -> ConflictFrameAgent
  -> StanceInterpreterAgent
  -> QuestionGeneratorAgent
  -> GoodStrategistAgent + WerewolfStrategistAgent
  -> CounterfactualSimulator
  -> CandidateStrategyGenerator
  -> ToMEngine
  -> AdviceWriterAgent
  -> StyleRealizer
  -> MetaReviewerAgent
  -> ReportWriterAgent
```

重要：`run_from_events` 当前接收的是整局 `events`。尚未实现 `visible_events`。

## 9. 模块位置

| 关注点 | 当前文件 | 说明 |
|---|---|---|
| 输入归一化 | `wolflens/input_normalizer.py` | 清理文本与语言识别 |
| 事件解析 | `wolflens/parser.py` | YAML / CSV / 文本解析，LLM 可选，规则 fallback |
| 核心 event schema | `wolflens/schema.py::GameEvent` | 当前字段为 `event_id`、`round_id`、`phase`、`actor`、`target`、`content`、`public`、`metadata` |
| 阶段识别 | `wolflens/parser.py` | `detect_text_phases`、`detect_phases_from_events`、`merge_phases`、`build_timeline_frames` |
| 公共状态 | `wolflens/state_tracker.py` | 从传入事件累计存活、死亡、声明、投票和时间线 |
| 阶段筛选 | `wolflens/ui_components.py` | `_get_phase_events`、`_compute_alive_dead_for_phase` |
| Streamlit 页面 | `app.py` | 三步流程、session state、调用 pipeline、渲染报告 |
| Streamlit 可视化组件 | `wolflens/ui_components.py` | 圆环 SVG、阶段 tabs、事件编辑、证据组件 |
| 证据卡 | `wolflens/evidence_builder.py` | event / signal / belief 到可追溯证据卡 |
| 报告生成 | `wolflens/report_writer.py` | compact / detailed / human report |
| 报告审查 | `wolflens/reviewer.py` | 汇总结构化结论与报告审计 |
| 自然话术层 | `wolflens/style_realizer.py` | 把结构化建议转为狼人杀常用表达 |
| React 原型入口 | `frontend/src/App.tsx` | 三页切换 |
| React 原型数据 | `frontend/src/mockData.ts` | 当前为静态 mock 玩家、事件和建议 |

## 9.1 按职责划分的文件地图

### 推理架构

- `wolflens/schema.py`
- `wolflens/pipeline.py`
- `wolflens/input_normalizer.py`
- `wolflens/parser.py`
- `wolflens/rule_agent.py`
- `wolflens/state_tracker.py`
- `wolflens/missing_info.py`
- `wolflens/assumption_manager.py`
- `wolflens/evidence_builder.py`
- `wolflens/speech_analyst.py`
- `wolflens/belief_tracker.py`
- `wolflens/situation_router.py`
- `wolflens/coaching_agents.py`
- `wolflens/strategist.py`
- `wolflens/strategy_generator.py`
- `wolflens/tom_engine.py`
- `wolflens/simulator.py`
- `wolflens/llm_client.py`

### 报告输出

- `wolflens/report_writer.py`
- `wolflens/reviewer.py`
- `wolflens/style_realizer.py`
- `wolflens/i18n.py`

### UI 渲染

- `app.py`
- `wolflens/ui_components.py`
- `frontend/src/App.tsx`
- `frontend/src/pages/`
- `frontend/src/components/`
- `frontend/src/index.css`
- `frontend/src/types.ts`
- `frontend/src/mockData.ts`

说明：`frontend/src/types.ts` 当前只是 React 原型类型，不是核心 schema。后续必须通过 adapter 对齐 `wolflens/schema.py`，不能独立演化成第二套业务模型。

### 测试 / Demo / 数据准备

- `tests/`
- `examples/`
- `scripts/evaluate_cases.py`
- `scripts/download_or_prepare_public_data.py`
- `docs/evaluation_*.md`
- `docs/public_datasets.md`
- `docs/data_plan.md`
- `pictures/`

## 10. 当前 Schema 审计

现有 `GameEvent`：

```python
class GameEvent(BaseModel):
    event_id: str
    round_id: int = 0
    phase: str
    actor: str | None = None
    target: str | None = None
    content: str = ""
    public: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)
```

与目标统一 schema 相比，当前缺口：

- 缺少稳定的 `phase_id` 或 `phase_index`。
- 缺少显式 `type`。当前大量逻辑把 `phase` 同时当作事件类型使用，例如 `speech`、`vote`、`death`。
- 缺少显式 `source_text` 或 `evidence_span`。目前通常复用 `content`，证据来源粒度不够清楚。
- React 原型另有 `frontend/src/types.ts::GameEvent`，字段是 `id`、`type`、`phase` 等，与 Python 核心 schema 不一致。

后续不要一次性替换。建议先定义兼容迁移方案和 adapter，再逐步更新。

## 11. 未来信息污染风险

当前最大风险不是圆环图，而是分析入口：

1. `WolfLensPipeline.run_from_events` 会把整局 `events` 传给状态追踪、发言分析、信念估计、路由、ToM、策略和报告。若未来输出“第 1 天当时建议”，后续夜死和后续发言会污染当时结论。
2. `StateTracker.track` 会累计传入列表中的全部死亡、声明和投票。它本身没有阶段上限参数。
3. `BeliefTrackerAgent.estimate`、`SituationRouter.route`、`ConflictFrameAgent.frame`、`StanceInterpreterAgent.interpret`、`ToMEngine.update_mind_states_from_events`、`CounterfactualSimulator.simulate` 都默认读取传入的整局事件。
4. Streamlit 可视化修正页已经按阶段筛选圆环和事件卡，但确认后输出页仍对 `corrected_events` 全量运行分析。当前 UI 的“阶段查看”和 pipeline 的“阶段分析”尚未统一。
5. `ui_components.py::_get_phase_events` 会把 `death` 默认归入夜晚。白天放逐和夜间死亡尚未通过统一 event type / phase schema 明确区分，可能导致阶段显示偏移。
6. React 原型直接展示 `mockData.ts` 中的未来死亡和总结，不具备阶段隔离能力。

## 12. UI 与 Pipeline 是否脱节

结论：部分脱节。

### 已连接部分

- Streamlit 输入页会进入 `WolfLensPipeline.parse_only`。
- Streamlit 修正页圆环图、事件卡和右侧编辑表单来自解析后的 `corrected_events`。
- Streamlit 输出页通过 `WolfLensPipeline.run_from_events` 使用用户修正后的事件生成报告。

### 脱节或占位部分

- Streamlit 输入页的快速预览使用 UI 内 regex，不是 parser 结果。
- Streamlit 输入页无法识别玩家时会回退到默认 `P1` 至 `P6`。
- Streamlit 圆环玩家不足时会按板子补齐占位玩家；这适合视觉占位，但不能成为分析事实。
- React 原型的玩家、箭头、事件和报告全部来自 `frontend/src/mockData.ts`，尚未接 pipeline。
- React 输入页目前 `ready = hasText || true`，因此即使没有输入也会显示准备解析。

## 13. 最小改动路线

后续建议严格按以下四步推进，每步单独提交和测试：

1. **定义阶段切片契约**  
   不改全部分析器。先在 schema / pipeline 层设计 `all_events`、`visible_events`、`current_phase` 的兼容接口，并增加只验证切片行为的测试。

2. **统一 event 兼容字段**  
   为 Python `GameEvent` 增加兼容字段或 adapter：`phase_id` / `phase_index`、`type`、`source_text` / `evidence_span`。明确白天放逐与夜间死亡，不一次性删除旧字段。

3. **让阶段输出走 visible_events**  
   新增阶段化分析入口，将状态、belief、route、ToM、报告全部限制在 `visible_events`。最终完整复盘保留 `all_events`，并明确标注事后信息。

4. **连接 React 原型**  
   设计单一 JSON adapter，让 React 的玩家、事件、阶段、箭头和报告来自 Python 导出数据。移除运行时 mock 结论；无数据时显示空状态。

## 14. 三线程协作边界

### A. 推理架构线程

负责 `wolflens/schema.py`、`wolflens/pipeline.py` 和分析器。下一轮最优先任务是定义阶段切片契约。C 线程不应在 UI 内自行实现 `visible_events` 规则来替代后端契约。

### B. 数据与评测线程

负责 `examples/`、`tests/`、`scripts/evaluate_cases.py` 和数据集准备。阶段切片契约确定后，应补充“未来死亡、未来投票、未来发言不能污染早期页面”的回归用例。

### C. 全栈产品与 UI 线程

负责 `app.py`、`wolflens/ui_components.py` 和 `frontend/`。只消费 pipeline 和 adapter 提供的数据；没有数据时显示空状态。当前 React 原型的 mock 必须保持“仅原型演示”定位。

### 跨线程交接规则

- A 线程新增字段时，在本文件记录字段、原因、兼容性和影响范围。
- B 线程用测试固定行为，不通过 UI 硬编码提高评测结果。
- C 线程发现 UI 缺字段时，先提出 adapter 或 schema 需求，不直接在页面里伪造结论。
- 共享文档由最后完成任务的线程更新。

## 15. C 线程架构审计结论

- Streamlit 主流程已基本接入真实 pipeline，可以继续作为当前可运行版本。
- React 原型视觉较完整，但仍是静态 demo，不能作为真实分析入口。
- 当前最重要的产品风险仍是阶段隔离缺失，而不是界面细节：用户查看早期阶段时，后续事件可能影响建议。
- 在 A 线程完成阶段切片契约前，C 线程不应继续堆叠阶段化报告 UI。

## 16. 上一轮 C 线程文档修改记录

更新文件：

- `AGENTS.md`
- `CODEX_HANDOFF.md`

影响范围：

- 仅文档。
- 未修改核心代码、schema、pipeline、UI 或测试。
- 新增三线程协作边界和按职责划分的文件地图。

测试结果：

- 本轮仅修改 Markdown 文档。
- 上一轮回归结果：`pytest -q` 为 `35 passed, 3 warnings`。

下一步建议：

- 交给 A 线程只做第 1 步：定义阶段切片契约与测试，不要同时迁移 schema 或改 UI。
