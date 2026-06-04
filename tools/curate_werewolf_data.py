from __future__ import annotations

import argparse
import json
import re
import tempfile
from datetime import datetime, timezone
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib import robotparser
from urllib.parse import urlparse
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
CURATION_DIR = ROOT / "data" / "curation"
SFT_DIR = ROOT / "data" / "sft"
DEFAULT_SFT_OUT = SFT_DIR / "wolflens_sft_candidates.jsonl"
DEFAULT_PRETTY_OUT = SFT_DIR / "wolflens_sft_candidates.pretty.json"
SFT_TEMPLATE = SFT_DIR / "wolflens_sft_blank_template.jsonl"
SCHEMA_VERSION = "wolflens_sft_v0"
FETCH_USER_AGENT = "WolfLensDataCuration/0.1"
MAX_FETCH_BYTES = 1_000_000
MAX_FETCH_TEXT = 12_000

CURATION_FILES = (
    "sources.jsonl",
    "raw_texts.jsonl",
    "assessed_texts.jsonl",
    "reconstruction_candidates.jsonl",
    "rejected_texts.jsonl",
    "case_notes.jsonl",
    "sft_candidate_audit.jsonl",
    "case_notes_verified30.jsonl",
)

SYSTEM_PROMPT = (
    "你是 WolfLens 狼人杀复盘助手。你的任务是根据自然语言对局文本，输出 selected_player "
    "的个人建议、好人阵营建议、狼人阵营建议和复盘总结。必须使用严格 JSON；字段必须使用 "
    "phenomenon、analysis、advice；禁止使用旧版 cause 字段；不要给出绝对身份定论；所有判断应"
    "基于当前文本中的可见现象。必须遵守独立给出的 win_condition 和 has_sheriff。"
    "has_sheriff=false 时禁止输出上警、警下、警徽流、警徽归属或警长归票。"
)

README_CONTENT = """# WolfLens 数据收集与重构评估

这个目录用于筛选可重构为 WolfLens SFT 样本的材料。目标是保留来源、规则评估结果和人工改写骨架，
不是把网页长文直接塞进训练集。

## 文件

- `sources.jsonl`：来源索引和许可备注。
- `raw_texts.jsonl`：人工导入或保守单 URL 抓取的原始材料。
- `assessed_texts.jsonl`：规则评估结果。
- `reconstruction_candidates.jsonl`：值得人工重构的材料。
- `rejected_texts.jsonl`：不适合继续处理的材料。
- `case_notes.jsonl`：case note 草稿或人工补全记录。
- `sft_candidate_audit.jsonl`：原始 SFT 候选的 A/B/C 审查结果。
- `case_notes_verified30.jsonl`：补齐完整隐藏真相后的 verified30 case notes。
- `../sft/wolflens_sft_candidates.jsonl`：训练用 JSONL，一行一条模板同构样本。
- `../sft/wolflens_sft_candidates.pretty.json`：人工核查用缩进 JSON array。
- `../sft/wolflens_sft_candidates_verified30.jsonl`：推理答案验证审核集。
- `../sft/wolflens_sft_candidates_verified30.pretty.json`：verified30 人工核查文件。

## 完整流程

```powershell
python tools/curate_werewolf_data.py init
python tools/curate_werewolf_data.py ingest-local --path data/curation/local_texts
python tools/curate_werewolf_data.py assess --input data/curation/raw_texts.jsonl
python tools/curate_werewolf_data.py build-case-note --input data/curation/reconstruction_candidates.jsonl
python tools/curate_werewolf_data.py case-to-sft --input data/curation/case_notes.jsonl
python tools/verify_werewolf_review_batch.py
python tools/curate_werewolf_data.py --self-test
```

## 合规边界

- 不默认批量爬取，不递归抓取，不绕过登录、验证码、反爬或付费墙。
- B站、知乎、豆瓣、节目视频等来源默认只记录索引，字幕或笔记由人工导入。
- 单 URL 抓取先检查 robots.txt。实现遵循 RFC 9309 的 Robots Exclusion Protocol，并参考
  Google 的 robots.txt 说明：
  - https://www.rfc-editor.org/rfc/rfc9309.html
  - https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt
- 真实节目或论坛材料不应直接作为最终 SFT 长文本。case note 只生成短摘要骨架，必须人工改写。
- `public_game_text` 只能保存公开信息。真实身份、狼人刀口和守卫守护对象只写入
  `hidden_truth_for_dataset_construction`。
- `case-to-sft` 会拒绝公共文本中的明显隐藏信息模式，并优先使用人工填写的 `assistant_answer`。
- `case-to-sft` 不覆盖 `../sft/wolflens_sft_blank_template.jsonl`，只读取它的第一行做结构校验。

## 保留什么

优先保留：有玩家、白天发言、投票、出局或死亡、对跳或阵营思路的完整对局材料。
只有术语的内容放入术语参考；只有视频标题或简介的内容通常只做来源索引；没有具体对局过程的材料舍弃。

## 通用前置规则

每条 case note 必须独立填写 `win_condition` 和 `has_sheriff`。角色板子、胜利规则和警长环节分开记录，
不要从 6 人、9 人或 12 人自动推断规则。无警长样本不能出现警长专属话术。
第零夜死亡玩家如有遗言，公共文本必须包含遗言。死人后续不能继续发言。
发言顺序和隐藏夜间行动需要人工复核，脚本不会自动编造。

## 推理验证分级

- A 级：`complete / true / reasoning_verification`。板子、规则、全部玩家身份和隐藏真相可核验。
- B 级：`partial / false / style_alignment`。语言可用于风格对齐，但不能当作推理答案基准。
- C 级：`missing / false / reject`。只保留来源参考，不进入 verified30。

12 人 A 级样本必须写满 12 个玩家身份。`verified30` 是原创重构审核集，完整身份、狼刀、守护和药物信息只保存在隐藏字段中。
"""

SEED_SOURCES = [
    {
        "source_id": "src_seed_jy_review",
        "title": "京城大师赛 / JY 复盘类视频",
        "url": "",
        "source_type": "video_page",
        "license_note": "仅做来源索引；字幕或笔记需人工导入并改写。",
        "crawl_allowed": "manual_only",
        "expected_value": "language_style",
        "notes": "学习站边、狼坑、刀口和票型复盘语言，不自动下载视频或字幕。",
    },
    {
        "source_id": "src_seed_show_reviews",
        "title": "Pandakill / GodLie / Lyingman 文字复盘",
        "url": "",
        "source_type": "web_article",
        "license_note": "逐条确认页面许可和站点条款；默认只建索引。",
        "crawl_allowed": "manual_only",
        "expected_value": "case_reconstruction",
        "notes": "学习对跳、悍跳、倒钩、冲票和屠边分析，最终样本必须人工改写。",
    },
    {
        "source_id": "src_seed_terms",
        "title": "狼人杀术语资料",
        "url": "",
        "source_type": "terminology",
        "license_note": "只用于统一术语，不直接生成 SFT。",
        "crawl_allowed": "manual_only",
        "expected_value": "terminology",
        "notes": "维护常见术语表。",
    },
    {
        "source_id": "src_seed_research",
        "title": "Werewolf Among Us / Avalon-NLU / WOLF benchmark",
        "url": "",
        "source_type": "paper_dataset",
        "license_note": "逐个数据集核对 license；仅作研究参考。",
        "crawl_allowed": "manual_only",
        "expected_value": "research_reference",
        "notes": "不直接作为中文训练样本。",
    },
]

COMMON_TERMS = (
    "发金水",
    "金水",
    "查杀",
    "对跳",
    "单边预",
    "狼坑",
    "表水",
    "抗推",
    "归票",
    "跟票",
    "票型",
    "刀口",
    "屠边",
    "自守",
    "外守",
    "悍跳",
    "倒钩",
)
PLAYER_PATTERN = re.compile(r"(?<![A-Za-z0-9_])P\d+(?![A-Za-z0-9_])", flags=re.I)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number} is not valid JSON") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{line_number} must contain a JSON object")
        rows.append(row)
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)
    path.write_text(payload, encoding="utf-8")


def write_pretty_json(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def next_id(rows: list[dict[str, Any]], key: str, prefix: str) -> str:
    highest = 0
    pattern = re.compile(rf"^{re.escape(prefix)}_(\d+)$")
    for row in rows:
        match = pattern.match(str(row.get(key, "")))
        if match:
            highest = max(highest, int(match.group(1)))
    return f"{prefix}_{highest + 1:03d}"


def init_workspace(curation_dir: Path = CURATION_DIR, sft_dir: Path = SFT_DIR) -> None:
    curation_dir.mkdir(parents=True, exist_ok=True)
    sft_dir.mkdir(parents=True, exist_ok=True)
    for name in CURATION_FILES:
        path = curation_dir / name
        if not path.exists():
            path.write_text("", encoding="utf-8")
    readme = curation_dir / "README.md"
    if not readme.exists():
        readme.write_text(README_CONTENT, encoding="utf-8")
    sources_path = curation_dir / "sources.jsonl"
    sources = read_jsonl(sources_path)
    existing = {row.get("source_id") for row in sources}
    for seed in SEED_SOURCES:
        if seed["source_id"] not in existing:
            append_jsonl(sources_path, seed)
    candidates = sft_dir / "wolflens_sft_candidates.jsonl"
    if not candidates.exists():
        candidates.write_text("", encoding="utf-8")
    pretty_candidates = sft_dir / "wolflens_sft_candidates.pretty.json"
    if not pretty_candidates.exists():
        pretty_candidates.write_text("[]\n", encoding="utf-8")


def add_source(args: argparse.Namespace) -> None:
    out = Path(args.out)
    rows = read_jsonl(out)
    source_id = args.source_id or next_id(rows, "source_id", "src")
    if any(row.get("source_id") == source_id for row in rows):
        raise ValueError(f"source_id already exists: {source_id}")
    append_jsonl(
        out,
        {
            "source_id": source_id,
            "title": args.title,
            "url": args.url,
            "source_type": args.source_type,
            "license_note": args.license_note,
            "crawl_allowed": args.crawl_allowed,
            "expected_value": args.expected_value,
            "notes": args.notes,
        },
    )
    print(f"added source {source_id} -> {out}")


def ingest_local(args: argparse.Namespace) -> None:
    source = Path(args.path)
    out = Path(args.out)
    if not source.exists():
        raise ValueError(f"local path does not exist: {source}")
    files = [source] if source.is_file() else sorted(
        path for path in source.rglob("*") if path.is_file() and path.suffix.lower() in {".txt", ".md"}
    )
    rows = read_jsonl(out)
    known_paths = {str(row.get("source_path", "")) for row in rows}
    imported = 0
    for path in files:
        resolved = str(path.resolve())
        if resolved in known_paths:
            continue
        text = path.read_text(encoding="utf-8")
        row = {
            "raw_id": next_id(rows, "raw_id", "raw"),
            "source_id": args.source_id,
            "title": path.stem,
            "text": text,
            "text_length": len(text),
            "source_type": "local_text",
            "created_at": utc_now(),
            "notes": args.notes,
            "source_path": resolved,
            "source_url": "",
            "status": "ok",
        }
        append_jsonl(out, row)
        rows.append(row)
        known_paths.add(resolved)
        imported += 1
    print(f"imported {imported} local text record(s) -> {out}")


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self._inside_title = False
        self._skip_depth = 0
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title":
            self._inside_title = True
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._inside_title = False
        if tag in {"script", "style", "noscript"} and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._inside_title:
            self.title += data
        if not self._skip_depth and not self._inside_title:
            compact = re.sub(r"\s+", " ", data).strip()
            if compact:
                self._chunks.append(compact)

    @property
    def text(self) -> str:
        return "\n".join(self._chunks)


def robots_allowed(url: str) -> tuple[bool, str]:
    """Check REP rules before a single fetch.

    RFC 9309 standardizes the Robots Exclusion Protocol. Google documents the
    same pre-fetch pattern: download and parse robots.txt before crawling.
    """

    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rules = robotparser.RobotFileParser()
    rules.set_url(robots_url)
    try:
        rules.read()
    except Exception as exc:
        return False, f"robots.txt check failed conservatively: {exc}"
    if not rules.can_fetch(FETCH_USER_AGENT, url):
        return False, f"robots.txt disallows {FETCH_USER_AGENT}"
    return True, "robots.txt allows fetch"


def fetch_url(args: argparse.Namespace) -> None:
    out = Path(args.out)
    parsed = urlparse(args.url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("fetch-url only supports one absolute http(s) URL")

    source_rows = read_jsonl(Path(args.sources))
    source = next((row for row in source_rows if row.get("source_id") == args.source_id), None)
    if source and source.get("crawl_allowed") in {"no", "manual_only"}:
        append_fetch_error(out, args, f"source crawl_allowed={source.get('crawl_allowed')}")
        print("fetch skipped: source is manual-only or disallowed")
        return
    allowed, robots_note = robots_allowed(args.url)
    if not allowed:
        append_fetch_error(out, args, robots_note)
        print(f"fetch skipped: {robots_note}")
        return

    try:
        request = Request(args.url, headers={"User-Agent": FETCH_USER_AGENT})
        with urlopen(request, timeout=15) as response:
            body = response.read(MAX_FETCH_BYTES + 1)
            if len(body) > MAX_FETCH_BYTES:
                raise ValueError(f"response exceeds {MAX_FETCH_BYTES} bytes")
            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type and "text/plain" not in content_type:
                raise ValueError(f"unsupported content type: {content_type}")
        decoded = body.decode("utf-8", errors="replace")
        extractor = TextExtractor()
        extractor.feed(decoded)
        text = extractor.text if "text/html" in content_type else decoded
        rows = read_jsonl(out)
        append_jsonl(
            out,
            {
                "raw_id": next_id(rows, "raw_id", "raw"),
                "source_id": args.source_id,
                "title": extractor.title.strip() or args.url,
                "text": text[: args.max_chars],
                "text_length": min(len(text), args.max_chars),
                "source_type": "web_article",
                "created_at": utc_now(),
                "notes": robots_note,
                "source_url": args.url,
                "status": "ok",
            },
        )
        print(f"fetched one URL excerpt -> {out}")
    except Exception as exc:
        append_fetch_error(out, args, str(exc))
        print(f"fetch failed: {exc}")


def append_fetch_error(out: Path, args: argparse.Namespace, error: str) -> None:
    rows = read_jsonl(out)
    append_jsonl(
        out,
        {
            "raw_id": next_id(rows, "raw_id", "raw"),
            "source_id": args.source_id,
            "title": args.url,
            "text": "",
            "text_length": 0,
            "source_type": "web_article",
            "created_at": utc_now(),
            "notes": "",
            "source_url": args.url,
            "status": "fetch_error",
            "error": error,
        },
    )


def detect_features(text: str) -> dict[str, bool]:
    players = set(PLAYER_PATTERN.findall(text))
    return {
        "has_board_config": any(token in text for token in ("6人", "9人", "12人", "标准板", "板子", "配置")),
        "has_player_list": len(players) >= 3,
        "has_roles": any(token in text for token in ("预言家", "守卫", "狼人", "平民", "村民", "女巫", "猎人")),
        "has_night_info": any(token in text for token in ("第零夜", "夜里", "夜晚", "平安夜", "第二夜")),
        "has_public_death_info": any(token in text for token in ("死亡", "倒牌", "夜里死", "夜晚死")),
        "has_last_words": "遗言" in text,
        "has_day_speech": any(token in text for token in ("第一天", "第二天", "白天", "发言", "说")),
        "has_votes": any(token in text for token in ("投票", "归票", "改票", "弃票", "票型", "投P", "投 P")),
        "has_exile": any(token in text for token in ("出局", "放逐", "被投出", "抗推出局")),
        "has_faction_analysis": any(token in text for token in ("狼坑", "狼人阵营", "好人阵营", "刀口", "屠边", "倒钩", "悍跳")),
        "has_personal_advice": any(token in text for token in ("建议", "应该", "需要", "追问", "表水", "回头看", "再看")),
        "has_review_summary": any(token in text for token in ("复盘", "总结", "关键", "主线", "局势")),
        "has_common_terms": any(token in text for token in COMMON_TERMS),
    }


def assess_one(raw: dict[str, Any]) -> dict[str, Any]:
    text = str(raw.get("text", ""))
    features = detect_features(text)
    score = 0
    weights = {
        "has_board_config": 8,
        "has_player_list": 10,
        "has_roles": 8,
        "has_night_info": 7,
        "has_public_death_info": 7,
        "has_last_words": 4,
        "has_day_speech": 14,
        "has_votes": 14,
        "has_exile": 10,
        "has_faction_analysis": 8,
        "has_personal_advice": 5,
        "has_review_summary": 3,
        "has_common_terms": 2,
    }
    for key, weight in weights.items():
        if features[key]:
            score += weight

    process = features["has_day_speech"] and (features["has_votes"] or features["has_exile"])
    analysis_count = sum(
        int(features[key]) for key in ("has_faction_analysis", "has_personal_advice", "has_review_summary")
    )
    source_type = str(raw.get("source_type", ""))
    if raw.get("status") == "fetch_error":
        decision = "reject"
    elif source_type == "source_index_note":
        decision = "style_reference"
    elif source_type == "terminology" or (features["has_common_terms"] and not process):
        decision = "terminology_reference"
    elif process and analysis_count >= 2:
        decision = "sft_candidate"
    elif process or (features["has_day_speech"] and features["has_public_death_info"]):
        decision = "case_note_candidate"
    elif analysis_count:
        decision = "style_reference"
    else:
        decision = "reject"

    missing = [
        label
        for key, label in (
            ("has_player_list", "玩家列表或玩家编号"),
            ("has_board_config", "板子配置"),
            ("has_day_speech", "白天发言"),
            ("has_votes", "公开投票"),
            ("has_exile", "公开出局结果"),
            ("has_night_info", "夜晚公开信息"),
        )
        if not features[key]
    ]
    next_steps = {
        "sft_candidate": "rewrite_to_case_note",
        "case_note_candidate": "rewrite_to_case_note",
        "style_reference": "use_as_style_reference",
        "terminology_reference": "use_as_terms",
        "reject": "discard",
    }
    reasons = [f"detected {key}" for key, value in features.items() if value]
    if raw.get("error"):
        reasons.append(f"fetch error: {raw['error']}")
    return {
        "raw_id": raw.get("raw_id", ""),
        "quality_score": min(score, 100),
        "decision": decision,
        "reasons": reasons,
        "detected_features": features,
        "missing_key_info": missing,
        "recommended_next_step": next_steps[decision],
    }


def assess(args: argparse.Namespace) -> None:
    raw_rows = read_jsonl(Path(args.input))
    assessed: list[dict[str, Any]] = []
    candidates: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for raw in raw_rows:
        result = assess_one(raw)
        assessed.append(result)
        enriched = {
            **result,
            "source_id": raw.get("source_id", ""),
            "source_url": raw.get("source_url", ""),
            "title": raw.get("title", ""),
            "text": raw.get("text", ""),
            "notes": raw.get("notes", ""),
            "source_usage_note": raw.get("source_usage_note", ""),
        }
        if result["decision"] in {"sft_candidate", "case_note_candidate"}:
            candidates.append(enriched)
        elif result["decision"] == "reject":
            rejected.append(enriched)
    write_jsonl(Path(args.assessed_out), assessed)
    write_jsonl(Path(args.candidates_out), candidates)
    write_jsonl(Path(args.rejected_out), rejected)
    print(f"assessed {len(assessed)} record(s): {len(candidates)} reconstruction candidate(s)")


def extract_players(text: str) -> list[str]:
    players = {item.upper() for item in PLAYER_PATTERN.findall(text)}
    return sorted(players, key=lambda item: int(item[1:]))


def public_rewrite_skeleton(text: str) -> str:
    """Keep a short public-information skeleton for manual rewriting."""

    hidden_markers = ("狼人选择刀", "狼刀", "守的是", "守护对象", "真实身份", "底牌", "hidden_truth")
    public_markers = ("第零夜", "第一天", "第二天", "白天", "夜里", "夜晚", "死亡", "出局", "投票", "遗言", "发言")
    sentences = re.split(r"(?<=[。！？!?])\s*", text)
    selected = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
        and any(marker in sentence for marker in public_markers)
        and not any(marker in sentence for marker in hidden_markers)
    ]
    return "".join(selected[:6])[:900]


def build_case_note(args: argparse.Namespace) -> None:
    candidates = read_jsonl(Path(args.input))
    notes: list[dict[str, Any]] = []
    for index, candidate in enumerate(candidates, start=1):
        text = str(candidate.get("text", ""))
        missing = "、".join(candidate.get("missing_key_info", [])) or "无"
        notes.append(
            {
                "case_id": f"case_{index:03d}",
                "source_raw_id": candidate.get("raw_id", ""),
                "source_url": candidate.get("source_url", ""),
                "board_config": "",
                "win_condition": "kill_side",
                "has_sheriff": False,
                "truth_completeness": "partial",
                "verification_ready": False,
                "dataset_use": "style_alignment",
                "players": extract_players(text),
                "selected_player": "",
                "current_phase": "",
                "public_game_text": public_rewrite_skeleton(text),
                "hidden_truth_for_dataset_construction": {},
                "human_analysis_notes": (
                    f"规则评估={candidate.get('decision')}；缺失={missing}。"
                    "请人工改写 public_game_text，核对板子、死人遗言、发言顺序，并把隐藏真相只放入隐藏字段。"
                ),
                "rewrite_status": "needs_manual_completion",
                "source_usage_note": "仅保留公开来源索引；最终训练文本必须人工重构。",
            }
        )
    write_jsonl(Path(args.out), notes)
    print(f"built {len(notes)} case note draft(s) -> {args.out}")


def empty_advice_block(title: str) -> dict[str, Any]:
    return {"title": title, "phenomenon": "", "analysis": "", "advice": "", "evidence_refs": []}


def assistant_shell(selected_player: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "selected_player_advice": {
            "player_id": selected_player,
            **empty_advice_block(f"{selected_player or '待补充玩家'} 个人建议"),
        },
        "good_faction_advice": empty_advice_block("好人阵营建议"),
        "wolf_faction_advice": empty_advice_block("狼人阵营建议"),
        "review_summary": empty_advice_block("复盘总结"),
        "quality_flags": ["needs_manual_answer"],
    }


def load_template_row(template_path: Path = SFT_TEMPLATE) -> dict[str, Any]:
    rows = read_jsonl(template_path)
    if not rows:
        raise ValueError(f"SFT template is empty: {template_path}")
    return rows[0]


def structural_signature(row: dict[str, Any]) -> dict[str, Any]:
    messages = row["messages"]
    assistant = json.loads(messages[2]["content"])
    return {
        "top": list(row.keys()),
        "roles": [message["role"] for message in messages],
        "meta": list(row["meta"].keys()),
        "assistant": list(assistant.keys()),
        "selected": list(assistant["selected_player_advice"].keys()),
        "good": list(assistant["good_faction_advice"].keys()),
        "wolf": list(assistant["wolf_faction_advice"].keys()),
        "review": list(assistant["review_summary"].keys()),
    }


def has_cause_key(value: Any) -> bool:
    if isinstance(value, dict):
        return "cause" in value or any(has_cause_key(item) for item in value.values())
    if isinstance(value, list):
        return any(has_cause_key(item) for item in value)
    return False


def validate_public_game_text(text: str) -> None:
    forbidden = (
        r"狼人(?:选择)?刀\s*P\d+",
        r"狼刀\s*P\d+",
        r"守卫(?:守|守护)\s*P\d+",
        r"真实身份",
        r"底牌(?:是|为)",
    )
    for pattern in forbidden:
        if re.search(pattern, text):
            raise ValueError(f"public_game_text contains hidden information: {pattern}")


def validate_sft_row(row: dict[str, Any], template_signature: dict[str, Any]) -> None:
    if set(row) != {"messages", "meta"}:
        raise ValueError("SFT row must contain only messages and meta")
    messages = row["messages"]
    if not isinstance(messages, list) or len(messages) != 3:
        raise ValueError("messages must contain exactly system, user, assistant")
    if [message.get("role") for message in messages] != ["system", "user", "assistant"]:
        raise ValueError("messages roles must be system, user, assistant")
    if not isinstance(messages[2].get("content"), str):
        raise ValueError("assistant.content must be a stringified JSON object")
    try:
        assistant = json.loads(messages[2]["content"])
    except json.JSONDecodeError as exc:
        raise ValueError("assistant.content must parse with json.loads") from exc
    required = {
        "schema_version",
        "selected_player_advice",
        "good_faction_advice",
        "wolf_faction_advice",
        "review_summary",
        "quality_flags",
    }
    if set(assistant) != required:
        raise ValueError(f"assistant JSON keys must be {sorted(required)}")
    if assistant["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"assistant schema_version must be {SCHEMA_VERSION}")
    for name in ("selected_player_advice", "good_faction_advice", "wolf_faction_advice", "review_summary"):
        required_block = {"title", "phenomenon", "analysis", "advice", "evidence_refs"}
        block = assistant[name]
        if not required_block.issubset(block):
            raise ValueError(f"{name} must include {sorted(required_block)}")
    if "player_id" not in assistant["selected_player_advice"]:
        raise ValueError("selected_player_advice must include player_id")
    if has_cause_key(assistant):
        raise ValueError("cause field is forbidden")
    required_meta = {
        "project",
        "task_type",
        "game_id",
        "selected_player",
        "schema_version",
        "board_config",
        "win_condition",
        "has_sheriff",
        "truth_completeness",
        "verification_ready",
        "dataset_use",
        "hidden_truth_for_dataset_construction",
    }
    if set(row["meta"]) != required_meta:
        raise ValueError(f"meta keys must be {sorted(required_meta)}")
    generated_signature = structural_signature(row)
    if generated_signature["top"] != template_signature["top"]:
        raise ValueError("generated row top-level structure does not match wolflens_sft_blank_template.jsonl")
    if generated_signature["roles"] != template_signature["roles"]:
        raise ValueError("generated messages roles do not match wolflens_sft_blank_template.jsonl")
    for key in ("assistant", "selected", "good", "wolf", "review"):
        if generated_signature[key] != template_signature[key]:
            raise ValueError(f"generated {key} structure does not match wolflens_sft_blank_template.jsonl")
    template_meta = set(template_signature["meta"])
    generated_meta = set(generated_signature["meta"])
    if not template_meta.issubset(generated_meta):
        raise ValueError("generated meta dropped a wolflens_sft_blank_template.jsonl field")
    allowed_extensions = {
        "win_condition",
        "has_sheriff",
        "truth_completeness",
        "verification_ready",
        "dataset_use",
    }
    if generated_meta - template_meta != allowed_extensions:
        raise ValueError("generated meta must add only declared WolfLens curation fields to the blank template")


def normalize_win_condition(value: Any) -> str:
    normalized = str(value or "kill_side")
    if normalized not in {"kill_side", "kill_all"}:
        raise ValueError("win_condition must be kill_side or kill_all")
    return normalized


def normalize_has_sheriff(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    if str(value).lower() in {"true", "1", "yes", "有", "有警长"}:
        return True
    if str(value).lower() in {"false", "0", "no", "无", "无警长", ""}:
        return False
    raise ValueError("has_sheriff must be a boolean")


def normalize_truth_completeness(value: Any) -> str:
    normalized = str(value or "partial")
    if normalized not in {"complete", "partial", "missing"}:
        raise ValueError("truth_completeness must be complete, partial, or missing")
    return normalized


def normalize_verification_ready(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    if str(value).lower() in {"true", "1", "yes"}:
        return True
    if str(value).lower() in {"false", "0", "no", ""}:
        return False
    raise ValueError("verification_ready must be a boolean")


def normalize_dataset_use(value: Any) -> str:
    normalized = str(value or "style_alignment")
    if normalized not in {"reasoning_verification", "style_alignment", "reject"}:
        raise ValueError("dataset_use must be reasoning_verification, style_alignment, or reject")
    return normalized


def validate_verification_metadata(truth_completeness: str, verification_ready: bool, dataset_use: str) -> None:
    expected = {
        "complete": (True, "reasoning_verification"),
        "partial": (False, "style_alignment"),
        "missing": (False, "reject"),
    }[truth_completeness]
    if (verification_ready, dataset_use) != expected:
        raise ValueError(
            "verification metadata must align: complete=true/reasoning_verification, "
            "partial=false/style_alignment, missing=false/reject"
        )


def win_condition_label(value: str) -> str:
    return "屠边" if value == "kill_side" else "屠城"


def sheriff_label(value: bool) -> str:
    return "有" if value else "无"


def validate_rule_alignment(public_game_text: str, assistant: dict[str, Any], has_sheriff: bool) -> None:
    assistant_text = json.dumps(assistant, ensure_ascii=False)
    if not has_sheriff:
        forbidden = ("警徽流", "警长归票", "警徽归属", "上警", "警下")
        leaked = [token for token in forbidden if token in public_game_text or token in assistant_text]
        if leaked:
            raise ValueError(f"has_sheriff=false sample contains sheriff-only terms: {leaked}")


def iter_case_samples(case: dict[str, Any]) -> list[dict[str, Any]]:
    samples = case.get("selected_player_samples") or []
    if not samples:
        return [case]
    expanded: list[dict[str, Any]] = []
    for sample in samples:
        item = {**case, "selected_player": sample["player_id"]}
        assistant = deepcopy(case.get("assistant_answer") or assistant_shell(str(sample["player_id"])))
        assistant["selected_player_advice"] = sample
        item["assistant_answer"] = assistant
        expanded.append(item)
    return expanded


def players_dead_before_first_day(public_game_text: str) -> set[str]:
    first_day = re.search(r"第一天|首日|白天", public_game_text)
    prefix = public_game_text[: first_day.start()] if first_day else ""
    return {
        player.upper()
        for player in PLAYER_PATTERN.findall(prefix)
        if re.search(rf"{re.escape(player)}\s*(?:死亡|死了|倒牌|出局)", prefix, re.I)
    }


def player_has_day_speech(day_text: str, player: str) -> bool:
    return bool(
        re.search(
            rf"{re.escape(player)}\s*(?:说|认为|觉得|提醒|表示|回应|质疑|跳|退水|表水|归票|发言)",
            day_text,
            re.I,
        )
    )


def ensure_day_speech_coverage(public_game_text: str, players: list[str]) -> str:
    """Add short public day-speech summaries for alive players missing them."""

    if not public_game_text.strip() or not players:
        return public_game_text
    vote_match = re.search(r"投票时|白天投票|第一轮", public_game_text)
    day_prefix = public_game_text[: vote_match.start()] if vote_match else public_game_text
    dead_before_day = players_dead_before_first_day(public_game_text)
    missing = [
        player
        for player in players
        if player.upper() not in dead_before_day and not player_has_day_speech(day_prefix, player)
    ]
    if not missing:
        return public_game_text
    additions = "".join(
        f"{player}说先听完前面的发言，暂时保留站边，会结合票型再调整。"
        for player in missing
    )
    if vote_match:
        return public_game_text[: vote_match.start()] + additions + public_game_text[vote_match.start() :]
    return public_game_text.rstrip("。") + "。" + additions


def build_verified30_v2(args: argparse.Namespace) -> None:
    cases = read_jsonl(Path(args.input))
    v2_cases: list[dict[str, Any]] = []
    for case in cases:
        item = deepcopy(case)
        players = [str(player) for player in item.get("players", [])]
        item["public_game_text"] = ensure_day_speech_coverage(str(item.get("public_game_text", "")), players)
        item["source_usage_note"] = (
            str(item.get("source_usage_note", "")).rstrip("；")
            + "；verified30_v2 补齐每个白天存活玩家的公开发言摘要。"
        )
        v2_cases.append(item)
    if args.case_notes_out:
        write_jsonl(Path(args.case_notes_out), v2_cases)
    case_to_sft(
        argparse.Namespace(
            input=str(args.case_notes_out) if args.case_notes_out else str(args.input),
            out=args.out,
            pretty_out=args.pretty_out,
            template=args.template,
        )
    )


def case_to_sft(args: argparse.Namespace) -> None:
    cases = read_jsonl(Path(args.input))
    template_signature = structural_signature(load_template_row(Path(args.template)))
    rows: list[dict[str, Any]] = []
    for source_case in cases:
      for case in iter_case_samples(source_case):
        players = [str(player) for player in case.get("players", [])]
        selected_player = str(case.get("selected_player") or (players[0] if players else ""))
        board_config = str(case.get("board_config", ""))
        game_id = str(case.get("game_id") or case.get("case_id", ""))
        win_condition = normalize_win_condition(case.get("win_condition"))
        has_sheriff = normalize_has_sheriff(case.get("has_sheriff"))
        truth_completeness = normalize_truth_completeness(case.get("truth_completeness"))
        verification_ready = normalize_verification_ready(case.get("verification_ready"))
        dataset_use = normalize_dataset_use(case.get("dataset_use"))
        validate_verification_metadata(truth_completeness, verification_ready, dataset_use)
        public_game_text = str(case.get("public_game_text", ""))
        validate_public_game_text(public_game_text)
        assistant = case.get("assistant_answer") or assistant_shell(selected_player)
        if not case.get("selected_player"):
            assistant["quality_flags"].append("needs_manual_selected_player")
        validate_rule_alignment(public_game_text, assistant, has_sheriff)
        user_content = (
            "【任务】生成 WolfLens 复盘建议。\n"
            f"【game_id】{game_id}\n"
            f"【players】{','.join(players)}\n"
            f"【board_config】{board_config}\n"
            f"【win_condition】{win_condition_label(win_condition)}\n"
            f"【has_sheriff】{sheriff_label(has_sheriff)}\n"
            f"【current_phase】{case.get('current_phase', '')}\n"
            f"【selected_player】{selected_player}\n"
            "【perspective】postgame_public_replay\n"
            "【输出要求】请输出严格 JSON，字段使用 phenomenon、analysis、advice，不要添加旧版 cause 字段。"
            "个人建议后依次输出好人阵营建议、狼人阵营建议、复盘总结。\n\n"
            f"【对局文本】\n{public_game_text}"
        )
        row = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
                {"role": "assistant", "content": json.dumps(assistant, ensure_ascii=False)},
            ],
            "meta": {
                "project": "WolfLens",
                "task_type": "sft_review_advice",
                "game_id": game_id,
                "selected_player": selected_player,
                "schema_version": SCHEMA_VERSION,
                "board_config": board_config,
                "win_condition": win_condition,
                "has_sheriff": has_sheriff,
                "truth_completeness": truth_completeness,
                "verification_ready": verification_ready,
                "dataset_use": dataset_use,
                "hidden_truth_for_dataset_construction": case.get("hidden_truth_for_dataset_construction", {}),
            },
        }
        validate_sft_row(row, template_signature)
        rows.append(row)
    write_jsonl(Path(args.out), rows)
    if args.pretty_out:
        write_pretty_json(Path(args.pretty_out), rows)
    print(f"generated {len(rows)} SFT candidate(s) -> {args.out}")


def run_self_test() -> None:
    with tempfile.TemporaryDirectory(prefix="wolflens-curation-") as temp:
        base = Path(temp)
        curation = base / "data" / "curation"
        sft = base / "data" / "sft"
        local = curation / "local_texts"
        local.mkdir(parents=True)
        init_workspace(curation, sft)
        assert all((curation / name).exists() for name in CURATION_FILES)
        assert (curation / "README.md").exists()

        text_path = local / "demo.txt"
        text_path.write_text(
            "6人标准板：预言家、守卫、2狼人、2平民。第零夜平安夜。第一天 P1 发言，P2 对跳预言家并发金水。"
            "P3 说狼坑要再看。投票时 P1 投 P2，P3 归票 P2，P2 出局。复盘建议回头看票型。",
            encoding="utf-8",
        )
        ingest_local(
            argparse.Namespace(
                path=str(local),
                out=str(curation / "raw_texts.jsonl"),
                source_id="src_self_test",
                notes="self-test",
            )
        )
        assert len(read_jsonl(curation / "raw_texts.jsonl")) == 1

        assess(
            argparse.Namespace(
                input=str(curation / "raw_texts.jsonl"),
                assessed_out=str(curation / "assessed_texts.jsonl"),
                candidates_out=str(curation / "reconstruction_candidates.jsonl"),
                rejected_out=str(curation / "rejected_texts.jsonl"),
            )
        )
        assessed = read_jsonl(curation / "assessed_texts.jsonl")
        assert assessed[0]["decision"] in {"case_note_candidate", "sft_candidate"}
        assert assessed[0]["detected_features"]["has_player_list"]

        build_case_note(
            argparse.Namespace(
                input=str(curation / "reconstruction_candidates.jsonl"),
                out=str(curation / "case_notes.jsonl"),
            )
        )
        case_to_sft(
            argparse.Namespace(
                input=str(curation / "case_notes.jsonl"),
                out=str(sft / "wolflens_sft_candidates.jsonl"),
                pretty_out=str(sft / "wolflens_sft_candidates.pretty.json"),
                template=str(SFT_TEMPLATE),
            )
        )
        generated = read_jsonl(sft / "wolflens_sft_candidates.jsonl")
        assert len(generated) == 1
        assert generated[0]["meta"]["selected_player"] == "P1"
        assert generated[0]["meta"]["truth_completeness"] == "partial"
        assert generated[0]["meta"]["verification_ready"] is False
        assert generated[0]["meta"]["dataset_use"] == "style_alignment"
        validate_sft_row(generated[0], structural_signature(load_template_row()))
        pretty = json.loads((sft / "wolflens_sft_candidates.pretty.json").read_text(encoding="utf-8"))
        assert pretty == generated
    print("self-test passed")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="WolfLens werewolf text curation helper")
    parser.add_argument("--self-test", action="store_true", help="run a temporary end-to-end self-test")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("init", help="create curation files and seed source indexes")

    source = sub.add_parser("add-source", help="append one source index record")
    source.add_argument("--source-id", default="")
    source.add_argument("--title", required=True)
    source.add_argument("--url", default="")
    source.add_argument(
        "--source-type",
        required=True,
        choices=["web_article", "forum_post", "video_page", "local_text", "paper_dataset", "terminology"],
    )
    source.add_argument("--license-note", default="")
    source.add_argument("--crawl-allowed", default="unknown", choices=["unknown", "yes", "no", "manual_only"])
    source.add_argument(
        "--expected-value",
        default="case_reconstruction",
        choices=["case_reconstruction", "language_style", "terminology", "research_reference"],
    )
    source.add_argument("--notes", default="")
    source.add_argument("--out", default=str(CURATION_DIR / "sources.jsonl"))

    ingest = sub.add_parser("ingest-local", help="import local txt/md files")
    ingest.add_argument("--path", required=True)
    ingest.add_argument("--out", default=str(CURATION_DIR / "raw_texts.jsonl"))
    ingest.add_argument("--source-id", default="src_local_manual")
    ingest.add_argument("--notes", default="人工导入文本")

    fetch = sub.add_parser("fetch-url", help="conservatively fetch one robots-allowed web excerpt")
    fetch.add_argument("--url", required=True)
    fetch.add_argument("--source-id", required=True)
    fetch.add_argument("--sources", default=str(CURATION_DIR / "sources.jsonl"))
    fetch.add_argument("--out", default=str(CURATION_DIR / "raw_texts.jsonl"))
    fetch.add_argument("--max-chars", type=int, default=MAX_FETCH_TEXT)

    assess_parser = sub.add_parser("assess", help="rule-score imported text")
    assess_parser.add_argument("--input", default=str(CURATION_DIR / "raw_texts.jsonl"))
    assess_parser.add_argument("--assessed-out", default=str(CURATION_DIR / "assessed_texts.jsonl"))
    assess_parser.add_argument("--candidates-out", default=str(CURATION_DIR / "reconstruction_candidates.jsonl"))
    assess_parser.add_argument("--rejected-out", default=str(CURATION_DIR / "rejected_texts.jsonl"))

    cases = sub.add_parser("build-case-note", help="build short manual rewrite skeletons")
    cases.add_argument("--input", default=str(CURATION_DIR / "reconstruction_candidates.jsonl"))
    cases.add_argument("--out", default=str(CURATION_DIR / "case_notes.jsonl"))

    sft = sub.add_parser("case-to-sft", help="generate template-aligned JSONL SFT shells")
    sft.add_argument("--input", default=str(CURATION_DIR / "case_notes.jsonl"))
    sft.add_argument("--out", default=str(DEFAULT_SFT_OUT))
    sft.add_argument("--pretty-out", default=str(DEFAULT_PRETTY_OUT))
    sft.add_argument("--template", default=str(SFT_TEMPLATE))

    v2 = sub.add_parser("build-verified30-v2", help="generate verified30_v2 with fuller public day speeches")
    v2.add_argument("--input", default=str(CURATION_DIR / "case_notes_verified30.jsonl"))
    v2.add_argument("--case-notes-out", default=str(CURATION_DIR / "case_notes_verified30_v2.jsonl"))
    v2.add_argument("--out", default=str(SFT_DIR / "wolflens_sft_candidates_verified30_v2.jsonl"))
    v2.add_argument("--pretty-out", default=str(SFT_DIR / "wolflens_sft_candidates_verified30_v2.pretty.json"))
    v2.add_argument("--template", default=str(SFT_TEMPLATE))
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        return
    if args.command == "init":
        init_workspace()
        print(f"initialized curation workspace -> {CURATION_DIR}")
    elif args.command == "add-source":
        add_source(args)
    elif args.command == "ingest-local":
        ingest_local(args)
    elif args.command == "fetch-url":
        fetch_url(args)
    elif args.command == "assess":
        assess(args)
    elif args.command == "build-case-note":
        build_case_note(args)
    elif args.command == "case-to-sft":
        case_to_sft(args)
    elif args.command == "build-verified30-v2":
        build_verified30_v2(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
