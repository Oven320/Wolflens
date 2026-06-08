# WolfLens LLM 选型与接入说明

本轮目标不是把 WolfLens 改成重型 autonomous agent，而是给输出层加一个可控的 LLM 增强层：结构化推理和自然话术分离，失败时仍回退本地输出。

## 任务拆分

WolfLens 的 LLM 任务分成两类：

1. **Reasoning Agent**
   - 负责：证据约束下的复盘判断。
   - 输入：`visible_events` / 调用方传入的结构化事件、玩家状态、`evidence_store`。
   - 输出：`player_claims`、`team_claims`、`summary_claim`。
   - 约束：必须引用 evidence_ids；保留不确定性；不得新增玩家；不得定罪。

2. **Alignment Agent**
   - 负责：把结构化结论改写成自然狼人杀复盘话术。
   - 输入：Reasoning Agent 结构化结论、本地 `styled_outputs`、用户 opt-in 反馈偏好。
   - 输出：更短、更自然、更少模板味的建议卡。
   - 约束：不能新增事实、玩家或 evidence_id；不能把“复查”写成“定狼”。

## 为什么推荐 DeepSeek

DeepSeek 提供 OpenAI-compatible Chat Completions 接口，适合直接复用现有 `LLMClient`，不需要重依赖。对 WolfLens 来说，关键优势是：

- 成本和延迟适合互动式复盘；
- 可通过同一接口区分 reasoning 和 non-thinking 写作任务；
- JSON output 适合 schema 校验；
- 无 key 时可以自然 fallback 到本地规则。

## 默认模型配置

默认推荐：

```powershell
$env:DEEPSEEK_API_KEY="你的key"
$env:WOLFLENS_LLM_MODEL="deepseek-v4-flash"
$env:WOLFLENS_REASONING_MODEL="deepseek-v4-flash"
$env:WOLFLENS_ALIGNMENT_MODEL="deepseek-v4-flash"
$env:WOLFLENS_ENABLE_REASONING_AGENT="0"
```

理由：

- WolfLens 的核心事实来自 parser、state tracker 和 evidence builder，不应完全依赖模型“想出来”。
- 大多数互动场景更看重响应速度和成本。
- Alignment Agent 只是改写表达，使用 flash 更合理。
- 复杂局面可以只把 Reasoning Agent 切到更高质量模型，Alignment 仍使用 flash。
- 默认只调用 Alignment Agent + StyleCritic。Reasoning Agent 通过 `WOLFLENS_ENABLE_REASONING_AGENT=1` 显式开启。

## 官方参数摘要（2026-06-08 调研）

DeepSeek 官方 API 文档当前列出的可用模型是：

- `deepseek-v4-flash`
- `deepseek-v4-pro`

两者均支持：

- OpenAI Chat Completions：`https://api.deepseek.com`
- JSON Output：`response_format={"type": "json_object"}`
- Thinking / Non-thinking 双模式
- 1M context

价格和并发上，flash 更适合 WolfLens 的默认交互：

| 模型 | 输入缓存未命中 | 输出 | 并发限制 | 适合任务 |
|---|---:|---:|---:|---|
| `deepseek-v4-flash` | $0.14 / 1M tokens | $0.28 / 1M tokens | 2500 | 默认复盘、话术改写、轻量推理 |
| `deepseek-v4-pro` | $0.435 / 1M tokens | $0.87 / 1M tokens | 500 | 复杂局证据推理、长上下文高质量审查 |

`deepseek-chat` 和 `deepseek-reasoner` 当前只是兼容名，分别路由到 `deepseek-v4-flash` 的非思考/思考模式，并计划退役。因此 WolfLens 不把它们作为默认模型名。

## 比选结论

| 方案 | 优点 | 缺点 | WolfLens 选择 |
|---|---|---|---|
| 单一大模型直接写报告 | 实现简单，语言自然 | 证据边界难校验，容易新增事实，成本高 | 不采用 |
| 本地规则 + StyleRealizer | 稳定、可测、local-first | 文案容易模板化 | 保留为 fallback |
| Reasoning + Alignment 双 Agent | 推理和表达分离，便于校验和接反馈 | 需要 JSON 校验和 trace | 当前推荐 |
| 多玩家 LLM 自由辩论 | 看起来像多智能体 | 成本高、不可控、难评测，容易表演化 | 不采用 |

## 用户反馈如何进入 LLM

`feedback_store` 中 opt-in 的反馈会变成弱 style hints：

- “不要直接定狼，改成当前证据下偏像。”
- “先给追问问题，再给身份倾向。”
- “建议短一点，少用报告词。”

这些偏好只进入 Alignment Agent，不覆盖 evidence_ids，也不训练模型参数。单次反馈默认只作用当前局；只有用户勾选“记住这种改法”才会进入长期偏好。

## Fallback 策略

以下情况都不会让页面崩：

- 没有 `DEEPSEEK_API_KEY` / `OPENAI_API_KEY`；
- LLM 请求失败；
- Reasoning Agent JSON 无效；
- Alignment Agent 新增了未知玩家或未知 evidence_id；
- 用户偏好和证据冲突。

fallback 输出为现有 `StyleRealizer` 和 `ReportWriterAgent` 的本地结果。

## Live smoke

```powershell
python scripts/smoke_deepseek_live.py
```

输出字段包括 provider、base_url、model、status、latency_ms、response_text 前 80 字和 usage tokens。它不会打印 API key。当前 Codex 环境未配置 `DEEPSEEK_API_KEY` 时，脚本应显示：

```text
status: no_api_key
```

## 当前限制

- 当前 `run_from_events` 仍默认接收整局修正事件。后续若要做“当时视角建议”，A 线程需要把 `visible_events` 作为显式 pipeline 输入。
- ReviewAgent 不展示模型隐藏思维链，只展示结构化 trace 和 warnings。
- 选型文档是工程取舍，不宣称模型被训练或自动学会玩家风格。
