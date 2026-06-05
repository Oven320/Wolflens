import json
from pathlib import Path

from wolflens.schema import GameEvent, GoodSideAdvice, PlayerAdvice, WerewolfStrategyAnalysis
from wolflens.style_realizer import StyleRealizer


ROOT = Path(__file__).resolve().parents[1]
STYLE_DIR = ROOT / "data" / "style_corpus"
EXAMPLES_DIR = ROOT / "data" / "examples_human_style_v1"


def _bad_phrases() -> list[str]:
    return json.loads((STYLE_DIR / "bad_ai_phrases.json").read_text(encoding="utf-8-sig"))


def test_human_style_examples_do_not_use_bad_ai_phrases() -> None:
    text = "\n".join(path.read_text(encoding="utf-8-sig") for path in EXAMPLES_DIR.glob("*.json"))
    for phrase in _bad_phrases():
        assert phrase not in text


def test_player_advice_avoids_bad_ai_phrases() -> None:
    events = [
        GameEvent(event_id="S1", round_id=1, phase="speech", actor="P1", content="P1 表水后追问 P4 为什么不回应查杀。"),
        GameEvent(event_id="V1", round_id=1, phase="vote", actor="P1", target="P4", content="P1 投 P4"),
    ]
    result = StyleRealizer().build_outputs(
        {"P1": PlayerAdvice(player_id="P1")},
        GoodSideAdvice(),
        WerewolfStrategyAnalysis(),
        events=events,
        context={"has_sheriff": False, "win_condition": "kill_side"},
    )["players"]["P1"]
    joined = result["natural_text"] + str(result["detail_steps"]) + result["copyable_script"]

    for phrase in _bad_phrases():
        assert phrase not in joined
    assert "P1" in joined
    assert "P4" in joined
    assert "收益" in joined
    assert "风险" in joined
