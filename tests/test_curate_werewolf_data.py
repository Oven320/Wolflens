import argparse
import json

import pytest

from tools.curate_werewolf_data import (
    SFT_TEMPLATE,
    assess_one,
    assistant_shell,
    case_to_sft,
    ensure_day_speech_coverage,
    load_template_row,
    read_jsonl,
    run_self_test,
    structural_signature,
    validate_public_game_text,
    validate_sft_row,
    write_jsonl,
)
from tools.build_verified30_v3 import (
    ASSESSED_OUT,
    AUDIT_OUT,
    PRETTY_OUT,
    RAW_OUT,
    SFT_OUT,
    SOURCES_OUT,
    repeated_speech_issues,
    validate_v3_files,
)

def test_data_curation_self_test() -> None:
    run_self_test()


def test_case_to_sft_uses_manual_answer_and_writes_pretty_json(tmp_path) -> None:
    answer = assistant_shell("P2")
    answer["selected_player_advice"]["analysis"] = "人工核对后的分析"
    answer["quality_flags"] = []
    cases = tmp_path / "case_notes.jsonl"
    output = tmp_path / "candidates.jsonl"
    pretty = tmp_path / "candidates.pretty.json"
    write_jsonl(
        cases,
        [
            {
                "case_id": "case_manual",
                "board_config": "6人标准板",
                "players": ["P1", "P2", "P3", "P4", "P5", "P6"],
                "selected_player": "P2",
                "current_phase": "第一天结束",
                "public_game_text": "第零夜平安夜。第一天 P1、P2 发言，投票时 P2 出局。",
                "hidden_truth_for_dataset_construction": {"identities": {"P2": "狼人"}},
                "assistant_answer": answer,
            }
        ],
    )

    case_to_sft(
        argparse.Namespace(
            input=str(cases),
            out=str(output),
            pretty_out=str(pretty),
            template=str(SFT_TEMPLATE),
        )
    )

    rows = read_jsonl(output)
    assistant = json.loads(rows[0]["messages"][2]["content"])
    assert assistant["selected_player_advice"]["analysis"] == "人工核对后的分析"
    assert rows[0]["meta"]["win_condition"] == "kill_side"
    assert rows[0]["meta"]["has_sheriff"] is False
    assert rows[0]["meta"]["truth_completeness"] == "partial"
    assert rows[0]["meta"]["verification_ready"] is False
    assert rows[0]["meta"]["dataset_use"] == "style_alignment"
    assert "【win_condition】屠边" in rows[0]["messages"][1]["content"]
    assert "【has_sheriff】无" in rows[0]["messages"][1]["content"]
    assert json.loads(pretty.read_text(encoding="utf-8")) == rows


def test_public_game_text_rejects_hidden_night_action() -> None:
    with pytest.raises(ValueError, match="hidden information"):
        validate_public_game_text("第零夜狼人刀 P6，守卫守 P6。")


def test_source_index_note_is_style_reference() -> None:
    assessed = assess_one(
        {
            "raw_id": "verify_ref_001",
            "source_type": "source_index_note",
            "text": "公开复盘索引：按夜晚、白天、票型和出局顺序整理，仅做人工结构参考。",
        }
    )

    assert assessed["decision"] == "style_reference"


def test_ensure_day_speech_coverage_adds_alive_missing_players() -> None:
    text = "第零夜P6死亡。第一天 P1说先看票型。投票时 P1 投 P2，P2 出局。"

    updated = ensure_day_speech_coverage(text, ["P1", "P2", "P3", "P4", "P5", "P6"])

    assert "P2说先听完前面的发言" in updated
    assert "P5说先听完前面的发言" in updated
    assert "P6说先听完前面的发言" not in updated
    assert updated.index("P5说") < updated.index("投票时")


def test_verified30_v2_files_are_parseable_and_template_aligned() -> None:
    v2_jsonl = SFT_TEMPLATE.parent / "wolflens_sft_candidates_verified30_v2.jsonl"
    v2_pretty = SFT_TEMPLATE.parent / "wolflens_sft_candidates_verified30_v2.pretty.json"
    original_jsonl = SFT_TEMPLATE.parent / "wolflens_sft_candidates_verified30.jsonl"
    assert original_jsonl.exists()
    assert v2_jsonl.exists()
    assert v2_pretty.exists()

    rows = read_jsonl(v2_jsonl)
    pretty = json.loads(v2_pretty.read_text(encoding="utf-8"))
    signature = structural_signature(load_template_row())

    assert len(rows) == 30
    assert pretty == rows
    for row in rows:
        validate_sft_row(row, signature)


def test_verified30_v2_12p_samples_cover_day_speeches() -> None:
    v2_jsonl = SFT_TEMPLATE.parent / "wolflens_sft_candidates_verified30_v2.jsonl"
    rows = read_jsonl(v2_jsonl)
    checked = 0
    for row in rows:
        players = str(row["messages"][1]["content"]).split("【players】", 1)[1].splitlines()[0].split(",")
        if len(players) != 12:
            continue
        public_text = str(row["messages"][1]["content"]).split("【对局文本】\n", 1)[1]
        before_vote = public_text.split("投票时", 1)[0]
        dead_prefix = public_text.split("第一天", 1)[0]
        for player in players:
            if f"{player}死亡" in dead_prefix:
                continue
            assert any(
                f"{player}{verb}" in before_vote or f"{player} {verb}" in before_vote
                for verb in ("说", "认为", "提醒", "表示", "回应", "质疑", "跳", "退水", "表水", "归票")
            )
        checked += 1
    assert checked >= 1


def test_verified30_quality_audit_marks_low_quality_rows() -> None:
    rows = read_jsonl(AUDIT_OUT)
    assert rows
    assert any("template_speech" in row["main_issues"] for row in rows)
    assert all(row["audit_grade"] == "C" for row in rows if row["input_file"].endswith("v2.jsonl"))
    assert all(row["dataset_use"] == "reject" for row in rows if row["audit_grade"] == "C")


def test_verified30_v3_files_are_quality_checked() -> None:
    stats = validate_v3_files()
    assert stats["rows"] == 30
    assert stats["a_count"] >= 20
    assert stats["b_count"] == 10
    assert stats["twelve_a"] >= 10

    rows = read_jsonl(SFT_OUT)
    pretty = json.loads(PRETTY_OUT.read_text(encoding="utf-8"))
    assert pretty == rows
    for row in rows:
        public_text = str(row["messages"][1]["content"]).split("【对局文本】\n", 1)[1]
        assert not repeated_speech_issues(public_text)
        assert row["meta"]["dataset_use"] != "reject"


def test_deep_search_source_files_have_required_minimums() -> None:
    sources = read_jsonl(SOURCES_OUT)
    raws = read_jsonl(RAW_OUT)
    assessed = read_jsonl(ASSESSED_OUT)

    assert len(sources) >= 20
    assert len(raws) >= 10
    assert len(assessed) >= 10
    assert sum(1 for row in sources if row["source_value"] == "full_game_record") >= 6
    assert all("source_usage_note" in row for row in sources)
