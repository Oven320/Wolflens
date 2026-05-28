from wolflens.pipeline import WolfLensPipeline
from wolflens.ui_components import render_evidence_chip


def test_evidence_id_maps_to_short_label() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    assert "B-E3-1" in result.evidence_store
    card = result.evidence_store["B-E3-1"]
    assert card.short_label
    assert "P2" in card.short_label
    assert card.source_text
    assert card.interpretation


def test_unknown_evidence_has_graceful_fallback() -> None:
    label = render_evidence_chip("B-UNKNOWN-1", {}, "zh")
    assert "未知证据" in label


def test_evidence_card_contains_drilldown_fields() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    card = next(iter(result.evidence_store.values()))
    assert card.short_label
    assert card.source_text
    assert card.interpretation
    assert card.agent_source
