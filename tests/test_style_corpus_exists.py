import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STYLE_DIR = ROOT / "data" / "style_corpus"


def test_style_corpus_files_exist_and_have_content() -> None:
    sources = STYLE_DIR / "sources_style_index.jsonl"
    terms = STYLE_DIR / "werewolf_terms.json"
    phrase_bank = STYLE_DIR / "natural_phrase_bank.json"
    bad_phrases = STYLE_DIR / "bad_ai_phrases.json"
    rewrites = STYLE_DIR / "rewrite_examples.jsonl"

    for path in (sources, terms, phrase_bank, bad_phrases, rewrites):
        assert path.exists(), path
        assert path.read_text(encoding="utf-8-sig").strip()

    source_rows = [json.loads(line) for line in sources.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    term_rows = json.loads(terms.read_text(encoding="utf-8-sig"))
    phrase_rows = json.loads(phrase_bank.read_text(encoding="utf-8-sig"))
    rewrite_rows = [json.loads(line) for line in rewrites.read_text(encoding="utf-8-sig").splitlines() if line.strip()]

    assert len(source_rows) >= 10
    assert len(term_rows) >= 20
    assert len(phrase_rows["scenes"]) >= 10
    assert sum(len(scene["phrases"]) for scene in phrase_rows["scenes"]) >= 40
    assert len(rewrite_rows) >= 5

