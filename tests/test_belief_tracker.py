from wolflens.belief_tracker import BeliefTrackerAgent
from wolflens.parser import GameParser
from wolflens.speech_analyst import SpeechAnalystAgent
from wolflens.state_tracker import StateTracker


def test_belief_tracker_produces_evidence_backed_scores() -> None:
    text = open("examples/sample_game_6p.yaml", encoding="utf-8").read()
    config, events = GameParser().parse_yaml(text)
    state = StateTracker().track(config, events)
    speech = SpeechAnalystAgent().analyze(events)
    beliefs = BeliefTrackerAgent().estimate(config, events, state, speech)
    assert set(beliefs.beliefs) == set(config.players)
    assert beliefs.beliefs["P4"].evidence
    assert 0 <= beliefs.beliefs["P4"].suspicion_score <= 1
