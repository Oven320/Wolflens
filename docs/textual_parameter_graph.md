# WolfLens Textual Parameter Graph

本文件借鉴 arXiv:2604.20714v1 **Learning to Evolve: A Self-Improving Framework for Multi-Agent Systems via Textual Parameter Graph Optimization** 的 TPGO / Textual Parameter Graph 思路，但不复现完整算法。

## TPG 基本思想

TPG 把多智能体系统拆成可优化的文本参数节点：

- Agent prompt
- 规则和启发式
- 工具选择策略
- 输入输出 schema
- 报告模板
- UI 展示策略
- Meta-review checklist

节点之间的边表示：

- 数据流
- 控制流
- 审查流
- 反馈流

当执行失败时，可以从结构化轨迹中提取 textual gradients，例如：

- parser_prompt 没有正确处理“P2和P6投P1”；
- evidence_label_policy 把“P5谨慎听对跳”误标为高风险；
- counterfactual_policy 没有识别实际出局玩家；
- compact_report_template 输出太长；
- meta_review_checklist 没检查中英文混杂。

这些 textual gradients 指向具体节点，而不是笼统地说“模型不好”。

## WolfLens TPG

```mermaid
graph TD
  U["Data: UserGameLog"] --> IN["Agent: InputNormalizer"]
  IN --> GP["Agent: GameParserAgent"]
  GP --> PE["Data: ParsedEvents"]
  GP --> PC["Data: ParseConfidence"]

  PE --> MI["Agent: MissingInfoAgent"]
  MI --> MIL["Data: MissingInfoList"]
  MIL --> AM["Agent: AssumptionManager"]
  AM --> AS["Data: Assumptions"]

  PE --> RA["Agent: RuleAgent"]
  PE --> ST["Agent: StateTracker"]
  ST --> GS0["Data: GameState"]

  GS0 --> EB["Agent: EvidenceBuilder"]
  PE --> EB
  EB --> ES["Data: EvidenceStore"]

  ES --> SA["Agent: SpeechSignalAgent"]
  PE --> SA
  SA --> SS["Data: SpeechSignals"]

  ES --> BT["Agent: BeliefTrackerAgent"]
  SS --> BT
  GS0 --> BT
  BT --> BS["Data: BeliefState"]

  BS --> GSS["Agent: GoodSideStrategist"]
  BS --> WSS["Agent: WerewolfSideStrategist"]
  GSS --> SG["Data: StrategySuggestions"]
  WSS --> SG

  GS0 --> CFS["Agent: CounterfactualSimulator"]
  CFS --> CFR["Data: CounterfactualRoutes"]

  ES --> CRW["Agent: CompactReportWriter"]
  BS --> CRW
  MIL --> CRW
  CRW --> CR["Data: CompactReport"]

  ES --> DRW["Agent: DetailedReportWriter"]
  AS --> DRW
  SS --> DRW
  CFR --> DRW
  DRW --> DR["Data: DetailedReport"]

  CR --> MR["Agent: MetaReviewer"]
  DR --> MR
  MIL --> MR
  MR --> UI["Tool: StreamlitRenderer"]
```

## Textual Parameter Nodes

```mermaid
graph LR
  pp["parser_prompt"] --> GP["GameParserAgent"]
  stx["speech_signal_taxonomy"] --> SA["SpeechSignalAgent"]
  bhr["belief_heuristic_rules"] --> BT["BeliefTrackerAgent"]
  rlm["risk_level_mapping"] --> BT
  mip["missing_info_policy"] --> MI["MissingInfoAgent"]
  ap["assumption_policy"] --> AM["AssumptionManager"]
  cfp["counterfactual_policy"] --> CFS["CounterfactualSimulator"]
  crt["compact_report_template"] --> CRW["CompactReportWriter"]
  drt["detailed_report_template"] --> DRW["DetailedReportWriter"]
  i18n["i18n_dictionary"] --> UI["StreamlitRenderer"]
  elp["evidence_label_policy"] --> EB["EvidenceBuilder"]
  mrc["meta_review_checklist"] --> MR["MetaReviewer"]
```

## Tool Nodes

```mermaid
graph TD
  LLM["Tool: LLMClient"] --> GP["GameParserAgent"]
  LLM --> SA["SpeechSignalAgent"]
  YAML["Tool: YAMLParser"] --> GP
  Regex["Tool: RegexParser"] --> GP
  Eval["Tool: EvaluationRunner"] --> TG["Textual Gradients"]
  UI["Tool: StreamlitRenderer"] --> FEEDBACK["User Feedback"]
  FEEDBACK --> TG
  TG --> pp["parser_prompt"]
  TG --> stx["speech_signal_taxonomy"]
  TG --> bhr["belief_heuristic_rules"]
  TG --> elp["evidence_label_policy"]
  TG --> cfp["counterfactual_policy"]
  TG --> crt["compact_report_template"]
```

## 当前可优化节点

1. `parser_prompt` / RegexParser：提升长文本和复杂票型解析。
2. `speech_signal_taxonomy`：细分“查杀声明”和“普通强推”。
3. `belief_heuristic_rules`：防止谨慎玩家被误判高风险。
4. `counterfactual_policy`：确保反事实方向不与真实出局矛盾。
5. `evidence_label_policy`：把内部 ID 映射为稳定短标签。
6. `compact_report_template`：控制默认报告长度。
7. `meta_review_checklist`：自动检查语言混杂、裸 ID、过度断言。

## 不展示隐藏思维链

TPG 里的“轨迹”指结构化执行轨迹，包括事件、证据卡、Agent 摘要、评测失败项和 textual gradients。WolfLens 不展示模型隐藏 chain-of-thought。
