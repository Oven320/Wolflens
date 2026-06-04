from wolflens.parser import GameParser


def test_inline_day_speech_annotation_keeps_real_actor_only() -> None:
    text = "9人局。P2在第1天补充表水：先表水自己的上一票，昨天投P4是因为他被查杀后没有回应。"
    events = GameParser().parse_text_result(text).events
    speeches = [event for event in events if event.phase == "speech"]

    assert len(speeches) == 1
    assert speeches[0].actor == "P2"
    assert "先表水自己的上一票" in speeches[0].content
    assert speeches[0].metadata["speech_function"] == "补充表水"
    assert all(event.actor != "第1天补充" for event in events)
    assert all(event.content not in {"P2在", "P2 在"} for event in events)


def test_inline_day_direct_speech_annotation_is_one_clean_speech() -> None:
    text = "P4 第1天直接表水：我是平民，先问P2为什么跟票。P6在第二天补充说我昨天投P3是因为他没给理由。"
    events = GameParser().parse_text_result(text).events
    speeches = [event for event in events if event.phase == "speech"]

    assert [(event.actor, event.metadata.get("phase_id")) for event in speeches] == [("P4", "D1"), ("P6", "D2")]
    assert "直接表水" in speeches[0].content
    assert "补充说" in speeches[1].content
    assert all("第1天直接表水" != event.actor for event in events)
