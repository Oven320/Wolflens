from __future__ import annotations

import re

from .agent_harness import AgentHarness
from .assumption_manager import AssumptionManager
from .belief_tracker import BeliefTrackerAgent
from .coaching_agents import (
    AdviceWriterAgent,
    ConflictFrameAgent,
    ConsistencyCriticAgent,
    QuestionGeneratorAgent,
    StanceInterpreterAgent,
)
from .evidence_builder import EvidenceBuilder
from .input_normalizer import InputNormalizer
from .missing_info import MissingInfoAgent
from .parser import GameParser
from .player_registry import get_authoritative_players, is_valid_player_label
from .report_writer import ReportWriterAgent
from .reviewer import MetaReviewerAgent
from .rule_agent import RuleAgent
from .schema import CounterfactualScenario, GameConfig, GameEvent, Language, PipelineResult, TimelineFrame
from .schema import UserPerspective
from .simulator import CounterfactualSimulator
from .situation_router import SituationRouter
from .speech_analyst import SpeechAnalystAgent
from .state_tracker import StateTracker
from .strategy_generator import CandidateStrategyGenerator
from .strategist import GoodStrategistAgent, WerewolfStrategistAgent
from .style_realizer import StyleRealizer
from .tom_engine import ToMEngine


class WolfLensPipeline:
    """Orchestrates the uncertainty-aware multi-agent replay architecture."""

    def __init__(self) -> None:
        self.input_normalizer = InputNormalizer()
        self.parser = GameParser()
        self.missing_info_agent = MissingInfoAgent()
        self.assumption_manager = AssumptionManager()
        self.rule_agent = RuleAgent()
        self.state_tracker = StateTracker()
        self.evidence_builder = EvidenceBuilder()
        self.conflict_frame_agent = ConflictFrameAgent()
        self.stance_interpreter = StanceInterpreterAgent()
        self.question_generator = QuestionGeneratorAgent()
        self.situation_router = SituationRouter()
        self.speech_analyst = SpeechAnalystAgent()
        self.belief_tracker = BeliefTrackerAgent()
        self.good_strategist = GoodStrategistAgent()
        self.wolf_strategist = WerewolfStrategistAgent()
        self.strategy_generator = CandidateStrategyGenerator()
        self.tom_engine = ToMEngine()
        self.advice_writer = AdviceWriterAgent()
        self.consistency_critic = ConsistencyCriticAgent()
        self.style_realizer = StyleRealizer()
        self.review_agent_harness = AgentHarness()
        self.simulator = CounterfactualSimulator()
        self.report_writer = ReportWriterAgent()
        self.reviewer = MetaReviewerAgent()

    def parse_only(
        self,
        text: str,
        input_format: str = "text",
        language: Language = "zh",
    ) -> dict:
        """Run only the parse + state-tracking phase.

        Returns a dict with parse_result, config, events, state, and timeline_frames
        suitable for the timeline visualization and correction UI.
        """
        normalized = self.input_normalizer.normalize(text, preferred_language=language)
        parse_text = normalized.raw_text if input_format == "yaml" else normalized.normalized_text
        parse_result = self.parser.parse_result(parse_text, input_format=input_format)
        config, events = parse_result.config, parse_result.events
        rule_check = self.rule_agent.validate(config, events)
        state = self.state_tracker.track(config, events)
        timeline_frames = self.parser.build_timeline_frames(events, config.players)
        return {
            "parse_result": parse_result,
            "config": config,
            "events": events,
            "rule_check": rule_check,
            "state": state,
            "timeline_frames": timeline_frames,
        }

    def run_from_events(
        self,
        config: GameConfig,
        events: list[GameEvent],
        language: Language = "zh",
        scenarios: list[CounterfactualScenario] | None = None,
        focus_player: str | None = None,
        tom_level_overrides: dict[str, int] | None = None,
        user_perspective: UserPerspective | None = None,
    ) -> PipelineResult:
        """Run the full analysis pipeline starting from already-parsed config + events.

        This skips the InputNormalizer and GameParser steps, using the provided
        (possibly user-corrected) events directly.
        """
        events = self._sanitize_events(config, events)
        missing_info = self.missing_info_agent.inspect_from_config_and_events(config, events)
        assumptions = self.assumption_manager.build(missing_info, language=language)
        rule_check = self.rule_agent.validate(config, events)
        state = self.state_tracker.track(config, events)
        speech = self.speech_analyst.analyze(events)
        belief_state = self.belief_tracker.estimate(config, events, state, speech)
        evidence_store = self.evidence_builder.build_store(events, state, speech, belief_state, config=config)
        evidence_cards = list(evidence_store.values())
        routing_decision = self.situation_router.route(events, state, speech, missing_info, focus_player=focus_player)
        conflict_frame = self.conflict_frame_agent.frame(events, state, speech, config.players)
        player_public_states = self.stance_interpreter.interpret(config.players, events, state, speech, belief_state, conflict_frame, config=config)
        player_public_states = self.question_generator.improve(player_public_states, conflict_frame, events, config=config)
        good_advice = self.good_strategist.advise(config, state, belief_state)
        wolf_analysis = self.wolf_strategist.analyze(config, state, belief_state)
        counterfactuals = self.simulator.simulate(events, state, scenarios=scenarios)
        candidate_strategies = self.strategy_generator.generate(routing_decision, state, focus_player=focus_player, config=config)
        mind_states = self.tom_engine.build_default_mind_states(config.players, level_overrides=tom_level_overrides, events=events)
        mind_states = self.tom_engine.update_mind_states_from_events(mind_states, state, events)
        tom_evaluations = [
            self.tom_engine.evaluate_candidate_action(strategy, state, mind_states)
            for strategy in candidate_strategies
        ]
        tom_evaluations = self.tom_engine.rank_evaluations(tom_evaluations)
        player_advices = self.advice_writer.build_advices(config.players, player_public_states, candidate_strategies, mind_states, user_perspective, config=config)
        styled_outputs = self.style_realizer.build_outputs(
            player_advices,
            good_advice,
            wolf_analysis,
            context=self._style_context(conflict_frame, routing_decision, config),
            player_states=player_public_states,
            events=events,
            evidence_store=evidence_store,
            conflict_frame=conflict_frame,
        )
        review_agent_output = self.review_agent_harness.run(
            config=config,
            events=events,
            state=state,
            evidence_store=evidence_store,
            styled_outputs=styled_outputs,
            language=language,
        )
        styled_outputs = review_agent_output.styled_outputs
        report = self.reviewer.review(
            config=config,
            rule_check=rule_check,
            state=state,
            speech=speech,
            beliefs=belief_state,
            good_advice=good_advice,
            wolf_analysis=wolf_analysis,
            counterfactuals=counterfactuals,
        )
        human_report = self.report_writer.write(
            language=language,
            config=config,
            events=events,
            state=state,
            missing=missing_info,
            assumptions=assumptions,
            speech=speech,
            beliefs=belief_state,
            good_advice=good_advice,
            wolf_analysis=wolf_analysis,
            counterfactuals=counterfactuals,
            parse_confidence=0.9,
        )
        compact_report, detailed_report = self.report_writer.write_compact_and_detailed(
            language=language,
            config=config,
            events=events,
            state=state,
            missing=missing_info,
            assumptions=assumptions,
            speech=speech,
            beliefs=belief_state,
            good_advice=good_advice,
            wolf_analysis=wolf_analysis,
            counterfactuals=counterfactuals,
            evidence_cards=evidence_cards,
            evidence_store=evidence_store,
            parse_confidence=0.9,
        )
        human_report.reviewer_warnings = self.reviewer.audit_human_report(human_report, missing_info, language)
        critic_notes = self.consistency_critic.audit(compact_report.key_takeaways, player_public_states, player_advices)
        llm_agent_usage = {
            "GameParserAgent": False,
            "SpeechSignalAgent": speech.used_llm,
            "ConflictFrameAgent": self.conflict_frame_agent.used_llm,
            "StanceInterpreterAgent": self.stance_interpreter.used_llm,
            "QuestionGeneratorAgent": self.question_generator.used_llm,
            "ToMEvaluatorAgent": False,
            "AdviceWriterAgent": self.advice_writer.used_llm,
            "ConsistencyCriticAgent": self.consistency_critic.used_llm,
            "ReasoningAgent": bool(review_agent_output.trace.get("reasoning_used")),
            "AlignmentAgent": bool(review_agent_output.trace.get("alignment_used")),
        }
        return PipelineResult(
            normalized_input=None,
            parse_result=None,
            config=config,
            events=events,
            missing_info=missing_info,
            assumptions=assumptions,
            rule_check=rule_check,
            state=state,
            speech_analysis=speech,
            belief_state=belief_state,
            good_advice=good_advice,
            wolf_analysis=wolf_analysis,
            counterfactuals=counterfactuals,
            report=report,
            human_report=human_report,
            compact_report=compact_report,
            detailed_report=detailed_report,
            evidence_cards=evidence_cards,
            evidence_store=evidence_store,
            routing_decision=routing_decision,
            mind_states=mind_states,
            candidate_strategies=candidate_strategies,
            tom_evaluations=tom_evaluations,
            user_perspective=user_perspective,
            conflict_frame=conflict_frame,
            player_public_states=player_public_states,
            player_advices=player_advices,
            critic_notes=critic_notes,
            llm_agent_usage=llm_agent_usage,
            styled_outputs=styled_outputs,
            review_agent_trace=review_agent_output.trace,
        )

    def run(
        self,
        text: str,
        input_format: str = "yaml",
        language: Language = "zh",
        scenarios: list[CounterfactualScenario] | None = None,
        focus_player: str | None = None,
        tom_level_overrides: dict[str, int] | None = None,
        user_perspective: UserPerspective | None = None,
    ) -> PipelineResult:
        normalized = self.input_normalizer.normalize(text, preferred_language=language)
        parse_text = normalized.raw_text if input_format == "yaml" else normalized.normalized_text
        parse_result = self.parser.parse_result(parse_text, input_format=input_format)
        config, events = parse_result.config, parse_result.events
        authoritative = get_authoritative_players(config, events, player_count=len(config.players) or None)
        if authoritative["players"] != config.players:
            config = config.model_copy(update={"players": authoritative["players"]})
            parse_result.config = config
        events = self._sanitize_events(config, events)
        parse_result.events = events
        missing_info = self.missing_info_agent.inspect(parse_result)
        assumptions = self.assumption_manager.build(missing_info, language=language)
        rule_check = self.rule_agent.validate(config, events)
        state = self.state_tracker.track(config, events)
        speech = self.speech_analyst.analyze(events)
        belief_state = self.belief_tracker.estimate(config, events, state, speech)
        evidence_store = self.evidence_builder.build_store(events, state, speech, belief_state, config=config)
        evidence_cards = list(evidence_store.values())
        routing_decision = self.situation_router.route(events, state, speech, missing_info, focus_player=focus_player)
        conflict_frame = self.conflict_frame_agent.frame(events, state, speech, config.players)
        player_public_states = self.stance_interpreter.interpret(config.players, events, state, speech, belief_state, conflict_frame, config=config)
        player_public_states = self.question_generator.improve(player_public_states, conflict_frame, events, config=config)
        good_advice = self.good_strategist.advise(config, state, belief_state)
        wolf_analysis = self.wolf_strategist.analyze(config, state, belief_state)
        counterfactuals = self.simulator.simulate(events, state, scenarios=scenarios)
        candidate_strategies = self.strategy_generator.generate(routing_decision, state, focus_player=focus_player, config=config)
        mind_states = self.tom_engine.build_default_mind_states(config.players, level_overrides=tom_level_overrides, events=events)
        mind_states = self.tom_engine.update_mind_states_from_events(mind_states, state, events)
        tom_evaluations = [
            self.tom_engine.evaluate_candidate_action(strategy, state, mind_states)
            for strategy in candidate_strategies
        ]
        tom_evaluations = self.tom_engine.rank_evaluations(tom_evaluations)
        player_advices = self.advice_writer.build_advices(config.players, player_public_states, candidate_strategies, mind_states, user_perspective, config=config)
        styled_outputs = self.style_realizer.build_outputs(
            player_advices,
            good_advice,
            wolf_analysis,
            context=self._style_context(conflict_frame, routing_decision, config),
            player_states=player_public_states,
            events=events,
            evidence_store=evidence_store,
            conflict_frame=conflict_frame,
        )
        review_agent_output = self.review_agent_harness.run(
            config=config,
            events=events,
            state=state,
            evidence_store=evidence_store,
            styled_outputs=styled_outputs,
            language=language,
        )
        styled_outputs = review_agent_output.styled_outputs
        report = self.reviewer.review(
            config=config,
            rule_check=rule_check,
            state=state,
            speech=speech,
            beliefs=belief_state,
            good_advice=good_advice,
            wolf_analysis=wolf_analysis,
            counterfactuals=counterfactuals,
        )
        human_report = self.report_writer.write(
            language=language,
            config=config,
            events=events,
            state=state,
            missing=missing_info,
            assumptions=assumptions,
            speech=speech,
            beliefs=belief_state,
            good_advice=good_advice,
            wolf_analysis=wolf_analysis,
            counterfactuals=counterfactuals,
            parse_confidence=parse_result.parse_confidence,
        )
        compact_report, detailed_report = self.report_writer.write_compact_and_detailed(
            language=language,
            config=config,
            events=events,
            state=state,
            missing=missing_info,
            assumptions=assumptions,
            speech=speech,
            beliefs=belief_state,
            good_advice=good_advice,
            wolf_analysis=wolf_analysis,
            counterfactuals=counterfactuals,
            evidence_cards=evidence_cards,
            evidence_store=evidence_store,
            parse_confidence=parse_result.parse_confidence,
        )
        human_report.reviewer_warnings = self.reviewer.audit_human_report(human_report, missing_info, language)
        critic_notes = self.consistency_critic.audit(compact_report.key_takeaways, player_public_states, player_advices)
        llm_agent_usage = {
            "GameParserAgent": parse_result.parser_used == "llm",
            "SpeechSignalAgent": speech.used_llm,
            "ConflictFrameAgent": self.conflict_frame_agent.used_llm,
            "StanceInterpreterAgent": self.stance_interpreter.used_llm,
            "QuestionGeneratorAgent": self.question_generator.used_llm,
            "ToMEvaluatorAgent": False,
            "AdviceWriterAgent": self.advice_writer.used_llm,
            "ConsistencyCriticAgent": self.consistency_critic.used_llm,
            "ReasoningAgent": bool(review_agent_output.trace.get("reasoning_used")),
            "AlignmentAgent": bool(review_agent_output.trace.get("alignment_used")),
        }
        return PipelineResult(
            normalized_input=normalized,
            parse_result=parse_result,
            config=config,
            events=events,
            missing_info=missing_info,
            assumptions=assumptions,
            rule_check=rule_check,
            state=state,
            speech_analysis=speech,
            belief_state=belief_state,
            good_advice=good_advice,
            wolf_analysis=wolf_analysis,
            counterfactuals=counterfactuals,
            report=report,
            human_report=human_report,
            compact_report=compact_report,
            detailed_report=detailed_report,
            evidence_cards=evidence_cards,
            evidence_store=evidence_store,
            routing_decision=routing_decision,
            mind_states=mind_states,
            candidate_strategies=candidate_strategies,
            tom_evaluations=tom_evaluations,
            user_perspective=user_perspective,
            conflict_frame=conflict_frame,
            player_public_states=player_public_states,
            player_advices=player_advices,
            critic_notes=critic_notes,
            llm_agent_usage=llm_agent_usage,
            styled_outputs=styled_outputs,
            review_agent_trace=review_agent_output.trace,
        )

    def _style_context(self, conflict_frame, routing_decision, config: GameConfig) -> dict:
        main_conflict = ""
        if conflict_frame:
            if conflict_frame.side_a_label and conflict_frame.side_b_label:
                side_a = self._natural_conflict_label(conflict_frame.side_a_label)
                side_b = self._natural_conflict_label(conflict_frame.side_b_label)
                main_conflict = f"{side_a} vs {side_b}"
            else:
                main_conflict = conflict_frame.explanation
        return {
            "main_conflict": main_conflict or "白天票型",
            "situation_type": routing_decision.situation_type if routing_decision else "generic_review",
            "win_condition": config.win_condition,
            "has_sheriff": config.has_sheriff,
        }

    def _sanitize_events(self, config: GameConfig, events: list[GameEvent]) -> list[GameEvent]:
        """Null invalid actor/target values while keeping raw text for review."""
        known_players = {str(player) for player in config.players}
        sanitized: list[GameEvent] = []
        for event in events:
            updates: dict = {}
            metadata = dict(event.metadata or {})
            invalid_fields = list(metadata.get("invalid_player_fields") or [])

            actor = self._sanitize_player_ref(event.actor, known_players)
            if event.actor and actor is None:
                updates["actor"] = None
                metadata.setdefault("raw_actor", event.actor)
                invalid_fields.append("actor")

            target = self._sanitize_player_ref(event.target, known_players)
            if event.target and target is None:
                updates["target"] = None
                metadata.setdefault("raw_target", event.target)
                invalid_fields.append("target")

            death_records = metadata.get("death_records")
            if isinstance(death_records, list):
                clean_records = []
                raw_records = []
                for record in death_records:
                    if not isinstance(record, dict):
                        continue
                    player = self._sanitize_player_ref(record.get("player"), known_players)
                    if player is None:
                        raw_records.append(record)
                        continue
                    clean_record = dict(record)
                    clean_record["player"] = player
                    clean_records.append(clean_record)
                if raw_records:
                    metadata["death_records"] = clean_records
                    metadata["raw_death_records"] = raw_records
                    invalid_fields.append("death_records")

            if invalid_fields:
                metadata["invalid_player_fields"] = list(dict.fromkeys(invalid_fields))
                metadata["needs_review"] = True
                metadata.setdefault("parse_warning", "invalid_actor_or_target")
                updates["metadata"] = metadata

            sanitized.append(event.model_copy(update=updates) if updates else event)
        return sanitized

    def _sanitize_player_ref(self, value: str | None, known_players: set[str]) -> str | None:
        if not value:
            return None
        text = str(value).strip()
        if text in known_players and is_valid_player_label(text):
            return text
        normalized = text.upper()
        if normalized in known_players and is_valid_player_label(normalized):
            return normalized
        return None

    @staticmethod
    def _natural_conflict_label(label: str) -> str:
        match = re.fullmatch(r"\s*(P\d+)\s*(票)?线\s*", label)
        if not match:
            return label
        return f"投 {match.group(1)} 的人" if match.group(2) else f"认 {match.group(1)} 的人"
