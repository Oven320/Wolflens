import json
from difflib import SequenceMatcher
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "data" / "examples_human_style_v1" / "boot_v2_001_6p_standard_good_win.json"


def _speech_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip().startswith("P") and "：" in line]


def test_human_style_speeches_are_not_all_the_same_shape() -> None:
    payload = json.loads(EXAMPLE.read_text(encoding="utf-8-sig"))
    speeches = _speech_lines(payload["public_text"])

    assert len(speeches) >= 8
    assert any("打太极" in line for line in speeches)
    assert any("先别急着跟票" in line for line in speeches)
    assert any("表水" in line for line in speeches)
    assert any("末置位" in line for line in speeches)

    ratios = [
        SequenceMatcher(None, left, right).ratio()
        for index, left in enumerate(speeches)
        for right in speeches[index + 1 :]
    ]
    assert max(ratios) < 0.82

