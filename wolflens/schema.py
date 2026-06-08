from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


GameMode = Literal["player_view", "omniscient_replay"]
Language = Literal["zh", "en"]
WinCondition = Literal["kill_side", "kill_all"]


class GameConfig(BaseModel):
    players: list[str]
    roles: dict[str, int]
    mode: GameMode = "player_view"
    hidden_roles: dict[str, str] = Field(default_factory=dict)
    ruleset: str = "werewolf-lite"
    win_condition: WinCondition = "kill_side"
    has_sheriff: bool = False

    @field_validator("players")
    @classmethod
    def players_must_be_unique(cls, value: list[str]) -> list[str]:
        seen = set()
        duplicates = [p for p in value if p in seen or seen.add(p)]
        if duplicates:
            raise ValueError(f"duplicate players: {duplicates}")
        return value


class GameEvent(BaseModel):
    event_id: str
    round_id: int = 0
    phase: str
    actor: str | None = None
    target: str | None = None
    content: str = ""
    public: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)


class NormalizedInput(BaseModel):
    raw_text: str
    normalized_text: str
    detected_language: Language = "zh"
    player_aliases: dict[str, str] = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)


class ParseResult(BaseModel):
    config: GameConfig
    events: list[GameEvent]
    parse_confidence: float = 0.5
    parser_used: str = "rule_fallback"
    uncertain_fields: list[str] = Field(default_factory=list)


class Evidence(BaseModel):
    evidence_id: str
    event_id: str
    text: str
    weight: float = 1.0


class EvidenceCard(BaseModel):
    evidence_id: str
    source_event_id: str
    short_label: str
    source_text: str
    fact: str
    interpretation: str
    uncertainty: Literal["low", "medium", "high"] = "medium"
    affected_players: list[str] = Field(default_factory=list)
    supports: list[str] = Field(default_factory=list)
    weakens: list[str] = Field(default_factory=list)
    agent_source: str | list[str] = Field(default_factory=list)
    importance: Literal["core", "supporting", "minor"] = "supporting"
    display_order: int = 0


class RuleCheckResult(BaseModel):
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


class MissingInfoItem(BaseModel):
    category: Literal["blocking", "important", "optional"]
    code: str
    message: str
    impact: str
    suggestion: str | None = None


class MissingInfoReport(BaseModel):
    items: list[MissingInfoItem] = Field(default_factory=list)

    @property
    def blocking(self) -> list[MissingInfoItem]:
        return [item for item in self.items if item.category == "blocking"]

    @property
    def important(self) -> list[MissingInfoItem]:
        return [item for item in self.items if item.category == "important"]

    @property
    def optional(self) -> list[MissingInfoItem]:
        return [item for item in self.items if item.category == "optional"]


class Assumption(BaseModel):
    assumption_id: str
    text: str
    based_on_missing_codes: list[str] = Field(default_factory=list)


class AssumptionSet(BaseModel):
    assumptions: list[Assumption] = Field(default_factory=list)


class GameState(BaseModel):
    alive_players: list[str]
    dead_players: list[str] = Field(default_factory=list)
    claims: dict[str, list[str]] = Field(default_factory=dict)
    votes: dict[int, dict[str, str]] = Field(default_factory=dict)
    deaths: list[dict[str, Any]] = Field(default_factory=list)
    timeline: list[str] = Field(default_factory=list)
    event_index: dict[str, GameEvent] = Field(default_factory=dict)


class SocialSignal(BaseModel):
    signal_type: str
    player_id: str
    description: str
    confidence: float
    evidence_id: str
    event_id: str


class SpeechAnalysis(BaseModel):
    signals: list[SocialSignal] = Field(default_factory=list)
    used_llm: bool = False
    notes: list[str] = Field(default_factory=list)


class PlayerBelief(BaseModel):
    player_id: str
    role_probabilities: dict[str, float]
    suspicion_score: float = 0.5
    trust_score: float = 0.5
    evidence: list[Evidence] = Field(default_factory=list)
    suspicion_level: Literal["low", "medium", "high"] = "medium"
    trust_level: Literal["low", "medium", "high"] = "medium"
    confidence_level: Literal["low", "medium", "high"] = "medium"


class BeliefState(BaseModel):
    beliefs: dict[str, PlayerBelief]
    notes: list[str] = Field(default_factory=list)


class GoodSideAdvice(BaseModel):
    next_vote_suggestions: list[dict[str, Any]] = Field(default_factory=list)
    information_gain_actions: list[dict[str, Any]] = Field(default_factory=list)
    risks: list[dict[str, Any]] = Field(default_factory=list)


class WerewolfStrategyAnalysis(BaseModel):
    wolf_strategy_options: list[dict[str, Any]] = Field(default_factory=list)
    expected_risk: list[dict[str, Any]] = Field(default_factory=list)
    countermeasures_for_good_side: list[dict[str, Any]] = Field(default_factory=list)
    safety_note: str = "Analysis is limited to fictional social deduction games."


class CounterfactualScenario(BaseModel):
    description: str
    replace_event_id: str | None = None
    new_actor: str | None = None
    new_target: str | None = None
    new_content: str | None = None


class CounterfactualRoute(BaseModel):
    route: str
    qualitative_likelihood: Literal["low", "medium", "high"]
    rationale: str
    evidence_ids: list[str] = Field(default_factory=list)


class CounterfactualResult(BaseModel):
    scenario: str
    routes: list[CounterfactualRoute]
    limitations: list[str] = Field(default_factory=list)


class PlayerMindState(BaseModel):
    player_id: str
    reasoning_level: int = Field(default=1, ge=0, le=3)
    aggression: float = 0.5
    risk_tolerance: float = 0.5
    social_influence: float = 0.5
    trust_scores: dict[str, float] = Field(default_factory=dict)
    suspicion_scores: dict[str, float] = Field(default_factory=dict)
    current_beliefs: list[str] = Field(default_factory=list)
    likely_intents: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class ToMEvaluation(BaseModel):
    candidate_action: str
    target_players: list[str] = Field(default_factory=list)
    expected_interpretations: dict[str, list[str]] = Field(default_factory=dict)
    persuasion_score: float = 0.5
    exposure_risk: float = 0.5
    misunderstanding_risk: float = 0.5
    vote_impact: str = ""
    recommended_adjustment: str = ""
    evidence_refs: list[str] = Field(default_factory=list)
    explanation: str = ""
    rank_score: float = 0.5


class RoutingDecision(BaseModel):
    situation_type: str = "generic_review"
    confidence: float = 0.5
    selected_analyzers: list[str] = Field(default_factory=list)
    requires_tom: bool = True
    requires_counterfactual: bool = False
    missing_info_flags: list[str] = Field(default_factory=list)
    reason: str = ""


class CandidateStrategy(BaseModel):
    action: str
    intended_goal: str
    benefit: str
    risk: str
    speech_template: str | None = None
    suitable_when: str = ""
    not_suitable_when: str = ""
    target_players: list[str] = Field(default_factory=list)
    analyzer_source: str = "StrategyGenerator"


class KnownRole(BaseModel):
    player_id: str
    role: str = "unknown"
    certainty: Literal["confirmed", "inferred", "uncertain"] = "uncertain"
    note: str = ""


class UserPerspective(BaseModel):
    self_player_id: str | None = None
    self_camp: str = "public"
    self_role: str = "unknown"
    known_allies: list[KnownRole] = Field(default_factory=list)
    known_enemies: list[KnownRole] = Field(default_factory=list)
    known_confirmed_good: list[str] = Field(default_factory=list)
    known_confirmed_bad: list[str] = Field(default_factory=list)
    uncertainty_notes: list[str] = Field(default_factory=list)


class PlayerPublicState(BaseModel):
    player_id: str
    alive_status: Literal["alive", "eliminated", "unknown"] = "unknown"
    stance: str = "unknown"
    action_tags: list[str] = Field(default_factory=list)
    attention_reason: str = ""
    suggested_question: str = ""
    confidence: float = 0.5
    evidence_ids: list[str] = Field(default_factory=list)


class ConflictFrame(BaseModel):
    conflict_type: str = "other"
    side_a_label: str = ""
    side_b_label: str = ""
    side_a_players: list[str] = Field(default_factory=list)
    side_b_players: list[str] = Field(default_factory=list)
    neutral_players: list[str] = Field(default_factory=list)
    review_priority_players: list[str] = Field(default_factory=list)
    explanation: str = ""
    confidence: float = 0.5
    evidence_ids: list[str] = Field(default_factory=list)


class PlayerAdvice(BaseModel):
    player_id: str
    current_position: str = ""
    best_next_sentence: str = ""
    avoid_sentence: str = ""
    strategies: list[CandidateStrategy] = Field(default_factory=list)
    tom_effects: list[str] = Field(default_factory=list)
    confidence: float = 0.5


class AnalysisReport(BaseModel):
    summary: str
    timeline: list[str]
    role_inference: dict[str, Any]
    key_conflicts: list[dict[str, Any]]
    strategic_advice: dict[str, Any]
    counterfactuals: list[dict[str, Any]]
    turning_points: list[dict[str, Any]]
    research_notes: list[str]
    warnings: list[str] = Field(default_factory=list)


class HumanReport(BaseModel):
    language: Language
    title: str
    overview: list[str] = Field(default_factory=list)
    information_completeness: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    timeline: list[str] = Field(default_factory=list)
    belief_table: list[dict[str, str]] = Field(default_factory=list)
    key_conflicts: list[str] = Field(default_factory=list)
    next_steps: dict[str, list[str]] = Field(default_factory=dict)
    counterfactuals: list[str] = Field(default_factory=list)
    conclusion: list[str] = Field(default_factory=list)
    evidence_cards: list[dict[str, str]] = Field(default_factory=list)
    reviewer_warnings: list[str] = Field(default_factory=list)


class CompactReport(BaseModel):
    language: Language
    headline: str
    key_takeaways: list[str] = Field(default_factory=list)
    player_risk_cards: list[dict[str, Any]] = Field(default_factory=list)
    top_evidence: list[dict[str, Any]] = Field(default_factory=list)
    next_actions: dict[str, list[str]] = Field(default_factory=dict)
    confidence_note: str = ""
    section_titles: dict[str, str] = Field(default_factory=dict)


class DetailedReport(BaseModel):
    language: Language
    full_timeline: list[str] = Field(default_factory=list)
    missing_info: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    belief_analysis: list[dict[str, str]] = Field(default_factory=list)
    speech_signals: list[dict[str, str]] = Field(default_factory=list)
    faction_strategies: dict[str, list[str]] = Field(default_factory=dict)
    counterfactuals: list[str] = Field(default_factory=list)
    reviewer_notes: list[str] = Field(default_factory=list)
    evidence_cards: list[EvidenceCard] = Field(default_factory=list)


class TimelineFrame(BaseModel):
    """A single Day or Night frame in the step-by-step timeline visualization."""

    frame_id: int
    round_id: int
    phase: str  # "day" or "night"
    label: str  # e.g. "Day 1", "Night 1"
    events: list[GameEvent] = Field(default_factory=list)
    summary: str = ""
    key_actions: list[str] = Field(default_factory=list)
    alive_players: list[str] = Field(default_factory=list)
    dead_players: list[str] = Field(default_factory=list)


class PipelineResult(BaseModel):
    normalized_input: NormalizedInput | None = None
    parse_result: ParseResult | None = None
    config: GameConfig
    events: list[GameEvent]
    missing_info: MissingInfoReport | None = None
    assumptions: AssumptionSet | None = None
    rule_check: RuleCheckResult
    state: GameState
    speech_analysis: SpeechAnalysis
    belief_state: BeliefState
    good_advice: GoodSideAdvice
    wolf_analysis: WerewolfStrategyAnalysis
    counterfactuals: list[CounterfactualResult]
    report: AnalysisReport
    human_report: HumanReport | None = None
    compact_report: CompactReport | None = None
    detailed_report: DetailedReport | None = None
    evidence_cards: list[EvidenceCard] = Field(default_factory=list)
    evidence_store: dict[str, EvidenceCard] = Field(default_factory=dict)
    routing_decision: RoutingDecision | None = None
    mind_states: dict[str, PlayerMindState] = Field(default_factory=dict)
    candidate_strategies: list[CandidateStrategy] = Field(default_factory=list)
    tom_evaluations: list[ToMEvaluation] = Field(default_factory=list)
    user_perspective: UserPerspective | None = None
    conflict_frame: ConflictFrame | None = None
    player_public_states: list[PlayerPublicState] = Field(default_factory=list)
    player_advices: dict[str, PlayerAdvice] = Field(default_factory=dict)
    critic_notes: list[str] = Field(default_factory=list)
    llm_agent_usage: dict[str, bool] = Field(default_factory=dict)
    styled_outputs: dict[str, Any] = Field(default_factory=dict)
    review_agent_trace: dict[str, Any] = Field(default_factory=dict)
