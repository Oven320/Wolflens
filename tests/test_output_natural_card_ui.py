from app import _natural_advice_card_html


def test_natural_advice_card_does_not_show_fixed_three_part_labels() -> None:
    html = _natural_advice_card_html(
        "个人建议",
        "<svg></svg>",
        "2号这轮先把第一理由补清楚，别急着把自己站死。",
        "#8f6bff",
        "#f4f0ff",
        "查看结构化依据",
    )

    assert "现象：" not in html
    assert "分析：" not in html
    assert "建议：" not in html
    assert "2号这轮" in html
