import re

from wolflens.pipeline import WolfLensPipeline


RAW_ID = re.compile(r"\b[BS]-E\d+-\d+\b|\bS-E\d+-[A-Za-z_]+\b")


def test_compact_report_default_text_has_no_raw_internal_ids() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    compact = result.compact_report
    visible_parts: list[str] = []
    visible_parts.extend(compact.key_takeaways)
    for row in compact.player_risk_cards:
        visible_parts.extend(str(v) for k, v in row.items() if k != "evidence_ids")
    for row in compact.top_evidence:
        visible_parts.extend(str(v) for k, v in row.items() if k != "evidence_id")
    visible_parts.extend(item for lines in compact.next_actions.values() for item in lines)
    joined = "\n".join(visible_parts)
    assert not RAW_ID.search(joined)
    assert "P2 强推 P1" in joined or "P1 跳预言家" in joined


def test_internal_ids_remain_available_in_evidence_store() -> None:
    text = open("examples/sample_game_6p_cn.txt", encoding="utf-8").read()
    result = WolfLensPipeline().run(text, input_format="text", language="zh")
    assert any(RAW_ID.search(key) for key in result.evidence_store)
