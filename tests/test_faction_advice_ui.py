from types import SimpleNamespace

from app import _faction_card_payload


def test_faction_card_payload_supports_good_and_wolf() -> None:
    result = SimpleNamespace(
        styled_outputs={
            "factions": {
                "good": {"short_chain": ["好人现象", "好人分析", "好人建议"]},
                "wolf": {"short_chain": ["狼人现象", "狼人分析", "狼人建议"]},
            }
        }
    )

    assert _faction_card_payload(result, "good")["short_chain"][0] == "好人现象"
    assert _faction_card_payload(result, "wolf")["short_chain"][0] == "狼人现象"
    assert _faction_card_payload(result, "missing") == {}
