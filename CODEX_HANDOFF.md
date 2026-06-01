# WolfLens 接力记录

更新时间：2026-06-01  
当前线程：C，全栈产品与 UI。  
本轮范围：将“对局校准台”从关系网络图改为阶段牌桌图。未修改 pipeline、memory store、核心 schema 或报告推理。

## 0. C 线程本轮交接：阶段牌桌图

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

## 1. C 线程上一轮交接：HTML 稳定渲染、板子同步与画布交互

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

## 2. C 线程更早交接：可视化修正页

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

## 3. C 线程更早交接：记忆库只读 UI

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

## 4. B 线程上一轮交接：玩家游戏风格 / 策略画像规范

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

## 5. A 线程上一轮交接：本地记忆旁路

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

## 6. 当前项目状态

WolfLens 当前同时保留两套界面：

- `app.py`：Streamlit 主应用，已经接入 Python pipeline，可完成输入、解析、可视化修正和输出。
- `frontend/`：React + Vite + TypeScript 原型，视觉结构更接近三页产品稿，但当前仍使用 `frontend/src/mockData.ts`，尚未接入 Python pipeline。

Python 核心已经包含自然语言解析、规则校验、状态追踪、证据卡、发言分析、信念估计、局面路由、ToM、策略生成、反事实和报告生成。当前仍缺少真正的“按阶段切片后再分析”的统一入口。

## 7. 当前 Pipeline 调用链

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

## 8. 模块位置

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

## 8.1 按职责划分的文件地图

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

## 9. 当前 Schema 审计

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

## 10. 未来信息污染风险

当前最大风险不是圆环图，而是分析入口：

1. `WolfLensPipeline.run_from_events` 会把整局 `events` 传给状态追踪、发言分析、信念估计、路由、ToM、策略和报告。若未来输出“第 1 天当时建议”，后续夜死和后续发言会污染当时结论。
2. `StateTracker.track` 会累计传入列表中的全部死亡、声明和投票。它本身没有阶段上限参数。
3. `BeliefTrackerAgent.estimate`、`SituationRouter.route`、`ConflictFrameAgent.frame`、`StanceInterpreterAgent.interpret`、`ToMEngine.update_mind_states_from_events`、`CounterfactualSimulator.simulate` 都默认读取传入的整局事件。
4. Streamlit 可视化修正页已经按阶段筛选圆环和事件卡，但确认后输出页仍对 `corrected_events` 全量运行分析。当前 UI 的“阶段查看”和 pipeline 的“阶段分析”尚未统一。
5. `ui_components.py::_get_phase_events` 会把 `death` 默认归入夜晚。白天放逐和夜间死亡尚未通过统一 event type / phase schema 明确区分，可能导致阶段显示偏移。
6. React 原型直接展示 `mockData.ts` 中的未来死亡和总结，不具备阶段隔离能力。

## 11. UI 与 Pipeline 是否脱节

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

## 12. 最小改动路线

后续建议严格按以下四步推进，每步单独提交和测试：

1. **定义阶段切片契约**  
   不改全部分析器。先在 schema / pipeline 层设计 `all_events`、`visible_events`、`current_phase` 的兼容接口，并增加只验证切片行为的测试。

2. **统一 event 兼容字段**  
   为 Python `GameEvent` 增加兼容字段或 adapter：`phase_id` / `phase_index`、`type`、`source_text` / `evidence_span`。明确白天放逐与夜间死亡，不一次性删除旧字段。

3. **让阶段输出走 visible_events**  
   新增阶段化分析入口，将状态、belief、route、ToM、报告全部限制在 `visible_events`。最终完整复盘保留 `all_events`，并明确标注事后信息。

4. **连接 React 原型**  
   设计单一 JSON adapter，让 React 的玩家、事件、阶段、箭头和报告来自 Python 导出数据。移除运行时 mock 结论；无数据时显示空状态。

## 13. 三线程协作边界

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

## 14. C 线程架构审计结论

- Streamlit 主流程已基本接入真实 pipeline，可以继续作为当前可运行版本。
- React 原型视觉较完整，但仍是静态 demo，不能作为真实分析入口。
- 当前最重要的产品风险仍是阶段隔离缺失，而不是界面细节：用户查看早期阶段时，后续事件可能影响建议。
- 在 A 线程完成阶段切片契约前，C 线程不应继续堆叠阶段化报告 UI。

## 15. 上一轮 C 线程文档修改记录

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
