# WolfLens 架构总览

本文基于当前代码整理真实模块，不虚构未实现能力。当前 WolfLens 更适合被理解为 **LLM-assisted structured review pipeline**，而不是重型 autonomous multi-agent system。

## 当前模块图

```mermaid
flowchart TD
  A["输入层: 文本 / 文件 / 示例 / 板子"] --> B["解析层: parse_only / GameParser"]
  B --> C["阶段状态层: phase_normalizer / player_state / visible_events"]
  C --> D["可视化修正层: 阶段导航 / 圆环牌桌 / 编辑面板"]
  D --> E["修正后的 config + events"]
  E --> F["报告生成层: run_from_events / evidence / report_writer"]
  F --> K["ReviewAgent Harness: Reasoning -> Alignment -> fallback"]
  K --> G["输出 UI: 三张建议卡 / 详情 / 反馈修正 / 诊断"]
  G --> J["反馈层: 当前局覆盖 / opt-in Preference Memory"]
  J --> K
  F --> H["可选记忆层: 手动保存到本地"]
  H --> I["记忆库 UI: 历史对局 / 玩家游戏风格画像"]
```

## 1. 输入层

**主要文件**

- `app.py`
- `wolflens/example_inputs.py`
- `wolflens/ui_components.py`

**作用**

输入层负责接收用户对局文本、上传文件、示例数据和板子配置。当前 Streamlit 页面保持三步流程：输入、可视化修正、输出。

**输入**

- 自然语言对局文本；
- txt / csv / json / yaml / yml 文件；
- 项目内示例数据；
- 板子预设：标准 6 / 9 / 12 人局或自定义；
- 胜利规则、警长环节等前置规则。

**输出**

- `st.session_state.game_text`
- `st.session_state.input_format`
- 板子与规则相关 session state，例如 `board_preset`、`board_role_config`、`win_condition`、`has_sheriff`

**关键函数**

- `app._render_step_input`
- `app._load_next_dataset_example`
- `app._sync_board_settings`
- `app._parse_role_config`
- `app._selected_board_player_count`

**是否影响主流程**

影响。输入层决定 parser 接收的文本、格式和最终 `GameConfig` 的初始角色/人数配置。

**当前已知风险**

- 自定义板子配置仍是轻量解析，不是完整规则引擎。
- Streamlit UI 中部分视觉样式复杂，历史上出现过 HTML 裸露和滚动问题，需要继续用测试或人工检查守住。

## 2. 解析层

**主要文件**

- `wolflens/pipeline.py`
- `wolflens/parser.py`
- `wolflens/input_normalizer.py`
- `wolflens/phase_normalizer.py`
- `wolflens/schema.py`

**作用**

解析层把输入文本转为 `GameConfig` 和 `GameEvent`。`parse_only` 是可视化修正页的入口，不生成最终报告。

**输入**

- 原始文本；
- 输入格式：`text` / `yaml` / `csv`；
- 语言：`zh` / `en`。

**输出**

- `ParseResult`
- `GameConfig`
- `list[GameEvent]`
- `RuleCheckResult`
- `GameState`
- `TimelineFrame`

**关键函数**

- `WolfLensPipeline.parse_only`
- `GameParser.parse_result`
- `GameParser.parse_text_result`
- `GameParser.parse_yaml`
- `GameParser.parse_csv`
- `GameParser.detect_text_phases`
- `GameParser.detect_phases_from_events`
- `GameParser.build_timeline_frames`
- `phase_normalizer.detect_canonical_phases`
- `phase_normalizer.normalize_line_phase`

**Event schema**

当前核心事件结构在 `wolflens/schema.py`：

```text
GameEvent:
  event_id
  round_id
  phase
  actor
  target
  content
  public
  metadata
```

历史结构仍以 `round_id` + `phase` 为主，`phase_id` 多放在 `metadata` 中。`AGENTS.md` 已要求后续迁移必须小步兼容，不应再维护第二套含义相近的 event schema。

**是否影响主流程**

影响。解析结果是可视化修正和最终报告的基础。

**当前已知风险**

- 自然语言 parser 仍是规则 fallback 为主，边界词容易产生误解析，虽然已有非法 actor/target 容错。
- `phase_id / phase_index` 还未完全一等字段化，阶段契约需要后续收敛。
- LLM parser 可选，但无 API key 时必须 fallback。

## 3. 阶段状态层

**主要文件**

- `wolflens/player_state.py`
- `wolflens/state_tracker.py`
- `wolflens/rule_agent.py`
- `wolflens/ui_components.py`

**作用**

阶段状态层负责计算玩家存活/出局状态、死亡记录、公开放逐结果，以及 UI 当前阶段可见事件切片。

**输入**

- `GameConfig.players`
- `list[GameEvent]`
- 当前阶段 `phase`
- 阶段索引 `phase_idx`

**输出**

- 当前阶段可见事件；
- 当前阶段已死亡玩家集合；
- `GameState`：`alive_players`、`dead_players`、`claims`、`votes`、`deaths`、`timeline`、`event_index`

**关键函数**

- `compute_player_state_by_phase`
- `get_death_records`
- `death_display_phase`
- `StateTracker.track`
- `RuleAgent.validate`
- `ui_components.get_correction_phase_events`
- `ui_components._compute_alive_dead_for_phase`

**visible_events 机制**

当前 UI 层通过 `get_correction_phase_events(phase, all_events)` 过滤：

- 只取当前阶段事件；
- 只取 `public=True` 的事件；
- 夜晚阶段只展示死亡、system 或显式 public_result，不展示私人夜间行动；
- `_compute_alive_dead_for_phase` 只累积当前阶段及之前的可见事件计算死亡状态。

这已经是一个 UI 级 visible_events 防线，但还不是全 pipeline 的统一数据契约。后续建议由 A 线程把 `visible_events` 显式传入阶段分析器。

**是否影响主流程**

影响。阶段状态决定修正页展示和最终报告中存活/死亡、投票、死亡等基础事实。

**当前已知风险**

- UI 层已有 visible_events 过滤，但报告层 `run_from_events` 默认仍分析完整修正事件。最终完整复盘可以用 all_events，但需要在文案中区分“当时可见信息”和“事后复盘信息”。
- 部分状态计算依赖事件 phase 和 metadata 约定，schema 未完全收敛前仍有维护成本。

## 4. 可视化修正层

**主要文件**

- `app.py`
- `wolflens/ui_components.py`

**作用**

可视化修正层让用户按阶段检查 parser 抽取结果，并修正玩家名、发言、投票、公开关系和出局状态。

**输入**

- `parse_data`
- `corrected_config`
- `corrected_events`
- 阶段列表 `full_timeline_phases`
- 当前阶段索引 `current_phase_idx`

**输出**

- 用户修正后的 `corrected_config`
- 用户修正后的 `corrected_events`
- 可能更新后的玩家名、玩家状态、事件字段

**关键函数**

- `app._render_step_correction`
- `app.build_full_timeline_phases`
- `app.get_full_timeline_phases`
- `ui_components.render_phase_tabs`
- `ui_components.generate_werewolf_circle_svg`
- `ui_components.render_speech_stream`
- `ui_components.render_vote_cards`
- `ui_components.render_relation_cards`
- `ui_components.render_right_correction_panel`
- `ui_components.render_event_edit_form`
- `ui_components.rename_player_references`
- `ui_components.build_board_players`

**页面组成**

- 阶段导航；
- 左侧当前信息；
- 中间阶段牌桌图；
- 发言流；
- 投票区；
- 关系/公开结果；
- 右侧编辑面板；
- 高级表格编辑。

**玩家改名同步**

`rename_player_references` 会同步：

- `GameConfig.players`
- `GameConfig.hidden_roles`
- `GameEvent.actor`
- `GameEvent.target`

它不会改写 `content` 或 `metadata["source_text"]`，以保持证据原文不被污染。

**是否影响主流程**

影响。最终输出页调用 `run_from_events(corrected_config, corrected_events, ...)`，因此修正页数据会进入报告输入。

**当前已知风险**

- Streamlit SVG 元素不能稳定直接点击，目前通过贴近视觉元素的按钮/卡片触发编辑。
- UI 代码较长，视觉 CSS、事件编辑和状态管理集中在 `app.py` / `ui_components.py`，后续可以做组件减法，但不应先改 schema。

## 5. 报告生成层

**主要文件**

- `wolflens/pipeline.py`
- `wolflens/report_writer.py`
- `wolflens/evidence_builder.py`
- `wolflens/speech_analyst.py`
- `wolflens/belief_tracker.py`
- `wolflens/missing_info.py`
- `wolflens/assumption_manager.py`
- `wolflens/reviewer.py`
- `wolflens/style_realizer.py`
- `wolflens/coaching_agents.py`
- `wolflens/situation_router.py`
- `wolflens/tom_engine.py`
- `wolflens/strategy_generator.py`
- `wolflens/simulator.py`

**作用**

报告生成层从修正后的结构化事件出发，生成缺失信息、假设、规则校验、公共状态、发言信号、身份倾向、证据卡、局面识别、玩家建议、阵营建议、反事实和最终报告。

**输入**

- `GameConfig`
- `list[GameEvent]`
- 语言；
- 可选 focus player；
- 可选 ToM level overrides；
- 可选 UserPerspective。

**输出**

- `PipelineResult`
- `CompactReport`
- `DetailedReport`
- `HumanReport`
- `evidence_store`
- `player_public_states`
- `player_advices`
- `styled_outputs`

**关键函数**

- `WolfLensPipeline.run_from_events`
- `WolfLensPipeline.run`
- `WolfLensPipeline._sanitize_events`
- `EvidenceBuilder.build_store`
- `ReportWriterAgent.write`
- `ReportWriterAgent.write_compact_and_detailed`
- `StyleRealizer.build_outputs`
- `MetaReviewerAgent.review`

**容错机制**

`WolfLensPipeline._sanitize_events` 会把非法 actor / target 置为 `None`，并在 metadata 中保留：

- `raw_actor`
- `raw_target`
- `invalid_player_fields`
- `needs_review=True`
- `parse_warning=invalid_actor_or_target`

这样自然语言片段如“昨天外置位”“今天号”“自己”“票”等不会导致整个输出页分析失败。

**是否影响主流程**

影响。输出页直接消费 `PipelineResult`。

**当前已知风险**

- 当前分析层命名包含较多 agent/analyzer，材料呈现时容易显得过度复杂。
- 报告层默认从完整修正事件生成完整复盘，需要更清晰地区分“当时视角”和“事后完整复盘”。
- 部分策略/ToM/反事实仍偏规则模板，不能包装成成熟智能体博弈系统。

## 6. 人类反馈层

**主要文件**

- `app.py`
- `wolflens/feedback_store.py`
- `tests/test_feedback_store.py`
- `tests/test_feedback_ui.py`

**作用**

反馈层把 WolfLens 从“一次性输出报告”推进为“可修正建议的复盘 Agent”。用户不仅可以修正事件，也可以直接改写输出页建议。反馈默认只作用当前局；只有用户勾选“记住这种改法”或“作为同类建议风格参考”时，才写入本地 Preference Memory。

**用户可以修正的对象**

- 一眼结论：认可、不认可、太强硬、证据不足、表述不自然、手动改写。
- 玩家风险/状态：调整风险或说明判断不合理。
- 关键证据：删除无关证据、补充 evidence_id、标记证据被误解。
- 下一步建议：编辑建议内容、标记有用性、补充更符合自己复盘风格的话术。
- 玩家游戏风格/策略画像：标记过度推断，改写成更克制的行为描述，并选择是否写入长期记忆。

**反馈 schema**

`wolflens/feedback_store.py` 使用轻量 JSON 结构：

```text
feedback_id
created_at
game_id
target_type: claim / evidence / advice / personal_advice / team_advice / summary_advice / player_profile / risk
target_id
player_id
original_text
user_action: accept / reject / edit / downscope / needs_evidence
user_revision
reason
related_event_ids
related_evidence_ids
focus_type
apply_scope: current_game / future_similar_cases / this_game_only / future_same_player / future_all_reports
opt_in_memory
```

opt-in edit 会额外提炼成 Preference Rule：

```text
preference_id
source_feedback_ids
scope: personal_advice / team_advice / summary_advice
target_type
focus_type
avoid_patterns
prefer_patterns
strength
evidence_constraints
last_used
created_at
```

**输入**

- 输出页建议卡中的用户反馈按钮；
- 用户改写文本；
- 当前 `PipelineResult` 的 `game_id`、事件 ID、证据 ID；
- opt-in 选择。

**输出**

- 当前局即时覆盖：`st.session_state.feedback_overrides`
- Agent trace：`feedback_applied`、`feedback_warnings`、`user_modified_outputs`
- 可选本地文件：`data/feedback_store.json`

**关键函数**

- `stable_game_id`
- `make_feedback_record`
- `save_feedback`
- `save_feedback_with_optional_preference`
- `distill_preference_rule`
- `retrieve_preference_rules`
- `delete_preference_rule`
- `list_feedback`
- `latest_revisions_for_game`
- `summarize_feedback_preferences`
- `app._render_inline_advice_editor`
- `app._render_feedback_controls`
- `app._apply_feedback_override_to_styled`
- `app._result_with_feedback_overrides`

**是否影响主流程**

不影响 parser、phase normalizer、event correction 或 `run_from_events`。反馈层位于报告生成之后：

```text
raw_input
  -> parse_tool
  -> validation_tool
  -> UI event correction
  -> report_tool
  -> user_feedback_tool
  -> PreferenceDistiller
  -> Preference Memory
  -> AlignmentAgent retrieval on future runs
  -> revised_report
  -> optional feedback_memory
```

**当前使用方式**

- 用户在个人建议主卡点击“编辑建议”后，可直接在原位置改文本；保存后当前输出卡立即使用用户版本。
- 保存本地记忆时，会使用套用反馈后的 `styled_outputs`。
- 同一 `game_id` 再次生成报告时，会尝试加载本地 opt-in 修正版。
- opt-in 反馈会被蒸馏成弱偏好规则；AlignmentAgent 每次最多检索 3 条相关偏好作为 style hints。
- opt-in 反馈只作为偏好和修正规则，不会训练模型参数，也不会改变 evidence_ids、risk_level 或玩家身份判断。

**当前已知风险**

- 反馈现在主要接入输出页建议卡，玩家风险、单条证据和玩家画像的精细编辑入口仍需后续扩展。
- `data/feedback_store.json` 是本地文件，应避免提交真实用户反馈。
- 反馈不能绕过 evidence_ids；缺少证据的反馈只能作为表达偏好，不能变成强事实。
- Preference Memory 与 Player Profile Memory 分离。前者记录用户希望系统如何表达建议，后者只记录玩家本局/跨局可见行为。

## 6.1 ReviewAgent 双 Agent 输出层

**主要文件**

- `wolflens/agent_harness.py`
- `wolflens/agents/reasoning_agent.py`
- `wolflens/agents/alignment_agent.py`
- `wolflens/agents/review_agent.py`
- `wolflens/llm_client.py`

**作用**

这一层把原先的本地 `StyleRealizer` 输出升级为可选 LLM 增强输出，但不替代 parser、状态追踪或证据构建。它是一个 controlled review-agent harness，不是开放式 autonomous agent 系统。

**为什么拆成两个 Agent**

- `ReasoningAgent` 只做证据约束推理：输入是结构化事件、玩家状态和 evidence cards；输出必须包含 evidence_ids、uncertainty、counter_evidence_ids 和 suggested_questions。
- `AlignmentAgent` 只做语言改写：输入是 Reasoning Agent 的结构化结论、现有 styled outputs 和用户反馈 style hints；输出更自然的狼人杀复盘话术，但不能新增玩家、不能新增 evidence_id、不能把“复查”写成“定狼”。

这样比让一个大模型直接写完整报告更容易校验：推理负责事实边界，表达负责人类语言。

**输入**

- `GameConfig`
- 调用方传入的 `events`，后续若传入 `visible_events`，该层不会自行读取未来事件；
- `GameState`
- `evidence_store`
- 本地 `styled_outputs`
- opt-in feedback style hints。

**输出**

- 增强后的 `styled_outputs`
- `review_agent_trace`
- 可选 `structured_claims`

**关键函数**

- `AgentHarness.run`
- `ReasoningAgent.run`
- `ReasoningAgent.validate`
- `AlignmentAgent.run`
- `AlignmentAgent.validate_and_apply`

**fallback**

无 `DEEPSEEK_API_KEY` / `OPENAI_API_KEY`、LLM 调用失败、JSON 无效、出现未知玩家或未知 evidence_id 时，都回退到本地 `StyleRealizer` 输出。输出页只在开发者诊断中展示 trace，不影响普通用户主界面。

**当前已知风险**

- 当前 pipeline 的完整输出仍传入整局事件；阶段化建议若要严格“当时视角”，仍需要 A 线程把 `visible_events` 作为显式 pipeline 入口。
- DeepSeek / OpenAI-compatible 调用只做 JSON schema 防线，不展示模型隐藏思维链。

## 7. 记忆层

**主要文件**

- `wolflens/memory_store.py`
- `wolflens/player_memory_profile.py`
- `app.py`
- `tests/test_memory_store.py`
- `tests/test_memory_profiles.py`
- `tests/test_memory_ui.py`

**作用**

记忆层用于本地、主动保存复盘结果，并从保存过的历史对局中生成玩家游戏风格/策略画像。它不参与当前局身份判断。

**输入**

- 用户点击“保存对局”；
- 当前 raw_input_text；
- `GameConfig`
- `events`
- `PipelineResult`
- selected player；
- board config。

**输出**

本地目录：

```text
data/memory/
  games/{game_id}.json
  player_profiles/{player_name}.json
  memory_index.json
```

**关键函数**

- `save_current_game_memory`
- `delete_game_memory`
- `list_saved_games`
- `load_game_memory`
- `list_player_profiles`
- `load_player_profile`
- `rebuild_player_profiles`
- `rebuild_profiles_from_games`

**是否影响主流程**

默认不影响。只有用户主动保存后，记忆库才会出现历史对局和玩家游戏风格/策略画像。历史画像不直接改变本局身份概率、风险颜色或定罪结论。

**当前已知风险**

- 玩家画像为规则聚合与关键词统计，只适合作为复盘参考。
- 同名合并按显示名精确匹配，不处理昵称、账号或身份识别。
- 画像证据默认应限制为来源事件和保存对局，不得推断现实人格。

## 8. UI 层

**主要文件**

- `app.py`
- `wolflens/ui_components.py`
- `frontend/`（React 原型，不是当前主运行入口）

**作用**

UI 层负责三步流程、记忆库入口、输入状态、可视化修正、输出建议卡、证据详情、反馈修正入口、诊断折叠区和本地保存入口。

输出页还负责承接轻量人类反馈：当前局修正版即时覆盖展示，opt-in 后写入本地反馈记忆。

**输入**

- session state；
- pipeline parse result；
- corrected events/config；
- pipeline analysis result；
- memory store records。

**输出**

- Streamlit 页面；
- 用户修正后的 session state；
- 可选本地记忆文件。

**关键函数**

- `app.main`
- `app._render_step_input`
- `app._render_step_correction`
- `app._render_step_output`
- `app._render_memory_library`
- `ui_components` 中的渲染和编辑组件。

**是否影响主流程**

影响。UI 负责把 parser 输出交给用户修正，再把 corrected 数据交给 `run_from_events`。

**当前已知风险**

- `app.py` 和 `ui_components.py` 体量偏大，承担了页面结构、session state、样式和编辑表单等多种职责。
- React 前端原型目前仍是未来接入方向，正式主流程仍是 Streamlit。
- UI 必须继续避免硬编码样例结论；无数据时必须显示空状态。

## 当前调用链

### 输入到修正页

```text
app._render_step_input
  -> 用户提交文本/文件/示例/板子
  -> app._render_step_correction
  -> WolfLensPipeline.parse_only
  -> InputNormalizer.normalize
  -> GameParser.parse_result
  -> RuleAgent.validate
  -> StateTracker.track
  -> GameParser.build_timeline_frames
  -> UI 保存 parse_data / corrected_config / corrected_events
```

### 修正页到输出页

```text
app._render_step_correction
  -> get_correction_phase_events
  -> _compute_alive_dead_for_phase
  -> generate_werewolf_circle_svg
  -> render_speech_stream / render_vote_cards / render_relation_cards
  -> render_right_correction_panel / rename_player_references
  -> 用户确认流程
  -> app._render_step_output
  -> WolfLensPipeline.run_from_events(corrected_config, corrected_events)
```

### 输出页到记忆库

```text
app._render_step_output
  -> PipelineResult
  -> 三张输出卡 / 详情面板 / 诊断折叠区
  -> 用户点击保存对局
  -> save_current_game_memory
  -> rebuild_player_profiles
  -> app._render_memory_library
```

## 架构审计小结

当前项目已经形成了一个可运行的阶段化复盘工具雏形：输入、解析、修正、报告、记忆库都有对应代码和测试。主要风险不是“完全没有架构”，而是“展示层和分析层概念太多”，容易让项目材料显得像复杂 agent 堆叠。

建议提交材料时只突出主链路：

```text
阶段化事件 -> visible_events -> 可视化修正 -> 证据链报告 -> 可选本地记忆库
```

ToM、策略生成、反事实和 agent 命名可以作为后续扩展或辅助分析层，不应压过主流程。
