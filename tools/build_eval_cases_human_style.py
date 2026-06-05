from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "eval_cases_human_style_v1"
RAW_DIR = BASE / "raw_inputs"
REF_DIR = BASE / "reference_analysis"
REF_MD = REF_DIR / "wolflens_three_cases_analysis_advice.md"


CASE_META = {
    "case_6p_standard": {
        "doc_heading": "WolfLens 输入样例：6人标准局完整对局",
        "ref_heading": "## 一、6人标准局完整对局",
        "next_doc_heading": "WolfLens 输入样例：9人标准局完整对局",
        "next_ref_heading": "## 二、9人标准局完整对局",
        "board_config": "6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长。",
        "has_sheriff": False,
        "players": [f"P{i}" for i in range(1, 7)],
        "phase_order": ["N0", "D1", "VOTE_D1", "LW_P5", "N1", "D2", "VOTE_D2", "LW_P2", "END"],
        "final_winner": "good",
    },
    "case_9p_standard": {
        "doc_heading": "WolfLens 输入样例：9人标准局完整对局",
        "ref_heading": "## 二、9人标准局完整对局",
        "next_doc_heading": "WolfLens 输入样例：12人标准局完整对局",
        "next_ref_heading": "## 三、12人标准局完整对局",
        "board_config": "9人标准局：预言家、女巫、猎人、3狼人、3平民；屠边；有警长。",
        "has_sheriff": True,
        "players": [f"P{i}" for i in range(1, 10)],
        "phase_order": [
            "N0",
            "SHERIFF_D1",
            "D1",
            "VOTE_D1",
            "LW_P6",
            "N1",
            "D2",
            "VOTE_D2",
            "LW_P8",
            "N2",
            "D3",
            "VOTE_D3",
            "LW_P2",
            "N3",
            "D4",
            "VOTE_D4",
            "LW_P9",
            "END",
        ],
        "final_winner": "good",
    },
    "case_12p_standard": {
        "doc_heading": "WolfLens 输入样例：12人标准局完整对局",
        "ref_heading": "## 三、12人标准局完整对局",
        "next_doc_heading": "",
        "next_ref_heading": "",
        "board_config": "12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长。",
        "has_sheriff": True,
        "players": [f"P{i}" for i in range(1, 13)],
        "phase_order": [
            "N0",
            "SHERIFF_D1",
            "D1",
            "VOTE_D1",
            "LW_P12",
            "N1",
            "D2",
            "VOTE_D2",
            "LW_P2",
            "N2",
            "D3",
            "VOTE_D3",
            "LW_P10",
            "N3",
            "D4",
            "VOTE_D4",
            "LW_P6",
            "N4",
            "HUNTER_SHOT_P3_P7",
            "END",
        ],
        "final_winner": "good",
    },
}


KEY_FACTS = {
    "case_6p_standard": {
        "sheriff_election": {},
        "sheriff_transfers": [],
        "prophet_claims": [{"player": "P1", "check": {"target": "P5", "result": "wolf"}, "phase": "D1"}],
        "exiles": [
            {"phase": "D1", "player": "P5", "death_type": "day_exile"},
            {"phase": "D2", "player": "P2", "death_type": "day_exile"},
        ],
        "deaths": [{"phase": "N1", "player": "P1", "death_type": "night_kill"}],
        "hunter_shots": [],
        "key_votes": [
            {"phase": "D1", "votes": {"P1": "P5", "P2": "P1", "P3": "P5", "P4": "P5", "P5": "P1", "P6": "P5"}},
            {"phase": "D2", "votes": {"P2": "P6", "P3": "P2", "P4": "P2", "P6": "P2"}},
        ],
        "selected_player_focus": {"P1": ["单边预言家位", "第一夜死亡位"], "P2": ["反投预言家位", "第二天抗推位"]},
    },
    "case_9p_standard": {
        "sheriff_election": {"winner": "P7", "votes": {"P3": "P7", "P5": "P7", "P1": "P2"}},
        "sheriff_transfers": [{"phase": "N1", "from": "P7", "to": "P3"}, {"phase": "N2", "from": "P3", "to": "P4"}, {"phase": "N3", "from": "P4", "to": "P1"}],
        "prophet_claims": [
            {"player": "P7", "check": {"target": "P3", "result": "good"}, "phase": "SHERIFF_D1", "badge_flow": ["P8"]},
            {"player": "P2", "check": {"target": "P6", "result": "wolf"}, "phase": "SHERIFF_D1", "badge_flow": ["P5", "P4"]},
            {"player": "P2", "check": {"target": "P5", "result": "wolf"}, "phase": "D2"},
        ],
        "exiles": [
            {"phase": "D1", "player": "P6", "death_type": "day_exile"},
            {"phase": "D2", "player": "P8", "death_type": "day_exile"},
            {"phase": "D3", "player": "P2", "death_type": "day_exile"},
            {"phase": "D4", "player": "P9", "death_type": "day_exile"},
        ],
        "deaths": [
            {"phase": "N1", "player": "P7", "death_type": "night_kill"},
            {"phase": "N2", "player": "P3", "death_type": "night_kill"},
            {"phase": "N3", "player": "P4", "death_type": "night_kill"},
        ],
        "hunter_shots": [],
        "key_votes": [
            {"phase": "D1", "exile": "P6"},
            {"phase": "D2", "exile": "P8"},
            {"phase": "D3", "exile": "P2"},
            {"phase": "D4", "exile": "P9"},
        ],
        "selected_player_focus": {
            "P7": ["预言家对跳位", "警长位", "夜死信息位", "警徽流遗留位"],
            "P8": ["被警徽流打到位", "第二天放逐位"],
            "P9": ["退水位", "后期倒钩嫌疑位", "最终放逐位"],
        },
    },
    "case_12p_standard": {
        "sheriff_election": {"winner": "P8", "votes": {"P1": "P8", "P4": "P8", "P5": "P8", "P7": "P8", "P9": "P2", "P10": "P2", "P12": "P2"}},
        "sheriff_transfers": [{"phase": "N1", "from": "P8", "to": "P4"}],
        "prophet_claims": [
            {"player": "P2", "check": {"target": "P9", "result": "good"}, "phase": "SHERIFF_D1", "badge_flow": ["P6", "P11"]},
            {"player": "P8", "check": {"target": "P4", "result": "good"}, "phase": "SHERIFF_D1", "badge_flow": ["P2", "P10"]},
            {"player": "P2", "check": {"target": "P6", "result": "good"}, "phase": "D2"},
        ],
        "exiles": [
            {"phase": "D1", "player": "P12", "death_type": "day_exile"},
            {"phase": "D2", "player": "P2", "death_type": "day_exile"},
            {"phase": "D3", "player": "P10", "death_type": "day_exile"},
            {"phase": "D4", "player": "P6", "death_type": "day_exile"},
        ],
        "deaths": [
            {"phase": "N1", "player": "P8", "death_type": "night_kill"},
            {"phase": "N2", "player": "P5", "death_type": "night_kill"},
            {"phase": "N3", "player": "P11", "death_type": "night_kill"},
            {"phase": "N4", "player": "P3", "death_type": "night_kill"},
        ],
        "hunter_shots": [{"phase": "N4", "hunter": "P3", "target": "P7", "death_type": "hunter_shot"}],
        "key_votes": [
            {"phase": "D1", "exile": "P12"},
            {"phase": "D2", "exile": "P2"},
            {"phase": "D3", "exile": "P10"},
            {"phase": "D4", "exile": "P6"},
        ],
        "selected_player_focus": {
            "P8": ["预言家对跳位", "第一任警长", "夜死信息位"],
            "P4": ["金水接警徽位", "连续归票警长位"],
            "P6": ["长期单点互打位", "避开主线票位"],
            "P7": ["长期单点互打位", "猎人带走位"],
        },
    },
}


def _read_docx_text() -> str:
    candidates = [p for p in RAW_DIR.glob("*.docx") if not p.name.startswith("~$")]
    if not candidates:
        candidates = [p for p in ROOT.glob("*.docx") if not p.name.startswith("~$")]
    if not candidates:
        raise FileNotFoundError("WolfLens 输入样例.docx not found")
    with ZipFile(candidates[0]) as archive:
        xml = archive.read("word/document.xml")
    root = ET.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: list[str] = []
    for para in root.findall(".//w:p", ns):
        text = "".join(node.text or "" for node in para.findall(".//w:t", ns)).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs)


def _slice(text: str, start: str, end: str = "") -> str:
    start_idx = text.index(start)
    end_idx = text.index(end, start_idx + len(start)) if end and end in text[start_idx + len(start) :] else len(text)
    return text[start_idx:end_idx].strip()


def _read_reference() -> str:
    return REF_MD.read_text(encoding="utf-8-sig")


def _key_facts(case_id: str, meta: dict[str, object]) -> dict[str, object]:
    facts = {
        "case_id": case_id,
        "board_config": meta["board_config"],
        "win_condition": "kill_side",
        "has_sheriff": meta["has_sheriff"],
        "players": meta["players"],
        "phase_order": meta["phase_order"],
        "final_winner": meta["final_winner"],
    }
    facts.update(KEY_FACTS[case_id])
    return facts


def main() -> None:
    doc_text = _read_docx_text()
    ref_text = _read_reference()
    generated = []
    for case_id, meta in CASE_META.items():
        out_dir = BASE / case_id
        out_dir.mkdir(parents=True, exist_ok=True)
        input_text = _slice(doc_text, str(meta["doc_heading"]), str(meta.get("next_doc_heading") or ""))
        ref_slice = _slice(ref_text, str(meta["ref_heading"]), str(meta.get("next_ref_heading") or ""))
        facts = _key_facts(case_id, meta)
        (out_dir / "input.txt").write_text(input_text + "\n", encoding="utf-8")
        (out_dir / "reference_analysis.md").write_text(ref_slice + "\n", encoding="utf-8")
        (out_dir / "expected_key_facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        generated.append(case_id)
    print(json.dumps({"status": "ok", "cases": generated, "base": str(BASE)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
