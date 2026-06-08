from __future__ import annotations

import json
import os
import re
from copy import deepcopy
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from wolflens.llm_client import LLMClient


class AlignmentAgent:
    """Rewrite structured claims into natural Werewolf review language.

    The agent may change wording and pacing, but it may not introduce new
    players, new evidence IDs, or stronger conclusions than Reasoning Agent
    produced.
    """

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.model = os.getenv("WOLFLENS_ALIGNMENT_MODEL") or os.getenv("WOLFLENS_LLM_MODEL") or "deepseek-v4-flash"
        self.critic = StyleCritic()
        self.last_critic_report: dict[str, Any] = {}

    def run(
        self,
        *,
        structured_claims: dict[str, Any],
        styled_outputs: dict[str, Any],
        players: list[str],
        evidence_ids: set[str],
        player_contexts: dict[str, dict[str, Any]] | None = None,
        style_hints: list[str] | None = None,
        language: str = "zh",
    ) -> dict[str, Any] | None:
        if not self.llm.available:
            return None
        system = self._system_prompt()
        payload = {
            "language": language,
            "players": players,
            "structured_claims": structured_claims,
            "current_styled_outputs": styled_outputs,
            "player_contexts": player_contexts or {},
            "style_hints": list(dict.fromkeys(style_hints or []))[:5],
            "style_guide": STYLE_GUIDE,
            "style_examples": self._style_examples_text(),
        }
        raw = self.llm.chat_json_configured(
            system,
            json.dumps(payload, ensure_ascii=False),
            model=self.model,
            temperature=0.7,
            timeout=45,
            thinking=False,
        )
        if not raw:
            return None
        aligned = self.validate_and_apply(raw, styled_outputs, players=set(players), evidence_ids=evidence_ids)
        if aligned is None:
            return None
        critic_report = self.critic.evaluate(aligned, players=set(players), evidence_ids=evidence_ids)
        self.last_critic_report = critic_report
        if critic_report.get("rewrite_needed"):
            retry_payload = {
                **payload,
                "previous_output": raw,
                "critic_report": critic_report,
                "instruction": (
                    "Rewrite once. Use a natural short paragraph as the default card text. "
                    "Avoid labels like 现象/分析/建议 in natural_text. If the critic reports duplicate wording, "
                    "change the entry point for each duplicated player: use their own key_speeches, vote_actions, "
                    "received_votes, public_results_related, or low_information state. Do not just swap names."
                ),
            }
            retry = self.llm.chat_json_configured(
                system,
                json.dumps(retry_payload, ensure_ascii=False),
                model=self.model,
                temperature=0.75,
                timeout=45,
                thinking=False,
            )
            if retry:
                retry_aligned = self.validate_and_apply(retry, styled_outputs, players=set(players), evidence_ids=evidence_ids)
                if retry_aligned is not None:
                    retry_report = self.critic.evaluate(retry_aligned, players=set(players), evidence_ids=evidence_ids)
                    retry_aligned["_style_critic"] = retry_report
                    self.last_critic_report = retry_report
                    return retry_aligned
        aligned["_style_critic"] = critic_report
        return aligned

    def _system_prompt(self) -> str:
        return (
            "You are the Alignment Agent for WolfLens. Your job is style alignment, not new reasoning. "
            "Rewrite structured claims into natural Chinese Werewolf replay-coach language. "
            "Do not use fixed headings like 现象/分析/建议 in natural_text. Do not write a rigid three-part template. "
            "Each player suggestion should usually be 80-160 Chinese characters, concrete and table-talk-like. "
            "Point out the main problem and give a next sentence/question the player can actually say. "
            "Every player suggestion must be based on that player's player_context and focus_type. "
            "If a player has low_information, say that clearly instead of forcing a side-taking/push template. "
            "Use style_examples and style_hints as weak writing references, not as facts. "
            "Avoid repeating the same opening across players. Avoid always saying 收益/风险. "
            "Avoid name-swap templates such as '这轮要重点听', '问题不是他投了谁，而是', "
            "'如果他说不出能被检查的标准', or the same death-card sentence across players. "
            "Do not add facts, players, roles, deaths, votes, or evidence_ids. Keep uncertainty and avoid definitive accusations. "
            "Return JSON only with keys: players, factions, recap, warnings. "
            "Each item may include natural_text, copyable_script, short_chain, detail_steps, evidence_ids, focus_type."
        )

    def _style_examples_text(self) -> str:
        path = Path(__file__).resolve().parents[2] / "docs" / "style_examples" / "wolflens_human_style_examples.md"
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            return ""
        return text[:4000]

    def validate_and_apply(
        self,
        raw: dict[str, Any],
        styled_outputs: dict[str, Any],
        *,
        players: set[str],
        evidence_ids: set[str],
    ) -> dict[str, Any] | None:
        try:
            patched = deepcopy(styled_outputs or {})
            warnings = [str(item)[:180] for item in raw.get("warnings", []) if str(item).strip()]
            for player, payload in (raw.get("players") or {}).items():
                player = str(player)
                if player not in players:
                    warnings.append(f"ignored unknown player: {player}")
                    continue
                current = (patched.get("players") or {}).get(player)
                if current:
                    patched.setdefault("players", {})[player] = self._patch_item(current, payload, evidence_ids)
            for faction in ("good", "wolf", "reviewer"):
                payload = (raw.get("factions") or {}).get(faction)
                current = (patched.get("factions") or {}).get(faction)
                if payload and current:
                    patched.setdefault("factions", {})[faction] = self._patch_item(current, payload, evidence_ids)
            if raw.get("recap") and patched.get("recap"):
                patched["recap"] = self._patch_item(patched["recap"], raw["recap"], evidence_ids)
            patched["_alignment_warnings"] = warnings
        except Exception:
            return None
        return patched

    def _patch_item(self, current: dict[str, Any], payload: Any, evidence_ids: set[str]) -> dict[str, Any]:
        if not isinstance(payload, dict):
            return current
        patched = dict(current)
        evidence = self._filter_ids(payload.get("evidence_ids", current.get("evidence_ids", [])), evidence_ids)
        for key in ("natural_text", "copyable_script"):
            text = self._clean_text(payload.get(key))
            if text:
                patched[key] = text
        focus_type = self._clean_text(payload.get("focus_type"))
        if focus_type:
            patched["focus_type"] = focus_type[:48]
        chain = payload.get("short_chain")
        if isinstance(chain, list) and len(chain) >= 3:
            patched["short_chain"] = [self._clean_text(item)[:80] for item in chain[:3]]
        steps = payload.get("detail_steps")
        if isinstance(steps, list) and steps:
            clean_steps = []
            for idx, step in enumerate(steps[:3], start=1):
                if isinstance(step, dict):
                    clean_steps.append(
                        {
                            "label": self._clean_text(step.get("label") or ["现象", "分析", "建议"][idx - 1])[:16],
                            "text": self._clean_text(step.get("text"))[:260],
                        }
                    )
            if len(clean_steps) == 3:
                patched["detail_steps"] = clean_steps
        if evidence:
            patched["evidence_ids"] = evidence
        patched["llm_aligned"] = True
        return patched

    def _filter_ids(self, values: Any, allowed: set[str]) -> list[str]:
        if isinstance(values, str):
            values = [values]
        if not isinstance(values, list):
            return []
        return list(dict.fromkeys(str(value) for value in values if str(value) in allowed))[:8]

    def _clean_text(self, value: Any) -> str:
        text = re.sub(r"\s+", " ", str(value or "")).strip()
        return text[:900]


STYLE_GUIDE = [
    "先抓本轮最值得复查的一条线，不要铺开成长报告。",
    "主卡默认用自然短段，不固定写现象/分析/建议标题。",
    "每条建议 80-160 字为主，可以一句话里同时包含判断和下一步追问。",
    "不要每条都写收益/风险，也不要每条都用同一个开头。",
    "不要重复使用容易被回看成、只听谁声音大容易被带节奏等固定句。",
    "不要装作知道身份，只写当前证据下偏像、值得复查或需要补逻辑。",
    "不能新增 evidence_ids 以外的信息。",
]


class StyleCritic:
    """Lightweight rule critic for template smell and fact safety."""

    TEMPLATE_MARKERS = ["现象：", "分析：", "建议：", "收益：", "风险：", "核心判断："]
    REPEATED_PHRASES = [
        "容易被回看成",
        "只听谁声音大容易被带节奏",
        "先问",
        "再拆",
        "这轮要重点听",
        "问题不是他投了谁，而是",
        "如果他说不出能被检查的标准",
        "已经倒牌，复盘时先回看",
    ]

    def evaluate(self, output: dict[str, Any], *, players: set[str], evidence_ids: set[str]) -> dict[str, Any]:
        texts = self._texts(output)
        joined = "\n".join(texts)
        template_hits = sum(joined.count(marker) for marker in self.TEMPLATE_MARKERS)
        repeated_hits = sum(max(0, joined.count(phrase) - 1) for phrase in self.REPEATED_PHRASES)
        unknown_players = sorted(set(re.findall(r"\bP\d+\b", joined)) - players)
        unknown_evidence = self._unknown_evidence(output, evidence_ids)
        too_long = any(len(text) > 240 for text in texts)
        semantic_duplicate = self._semantic_duplicate(texts)
        repeated_opening = self._repeated_opening(texts)
        focus_type_overused = self._focus_type_overused(output)
        missing_specific = self._missing_player_specific_action(output)
        human_style_score = 5
        if template_hits:
            human_style_score -= 2
        if repeated_hits:
            human_style_score -= 1
        if semantic_duplicate or repeated_opening:
            human_style_score -= 2
        if focus_type_overused or missing_specific:
            human_style_score -= 1
        if too_long:
            human_style_score -= 1
        human_style_score = max(0, human_style_score)
        report = {
            "human_style_score": human_style_score,
            "template_score": min(5, template_hits),
            "repetition_score": min(5, repeated_hits),
            "evidence_grounded": not unknown_evidence,
            "added_new_facts": bool(unknown_players or unknown_evidence),
            "too_rigid": template_hits > 0,
            "semantic_duplicate": semantic_duplicate,
            "repeated_opening": repeated_opening,
            "focus_type_overused": focus_type_overused,
            "missing_player_specific_action": missing_specific,
            "issues": [],
            "rewrite_needed": False,
        }
        if template_hits:
            report["issues"].append("default text still contains rigid headings")
        if repeated_hits:
            report["issues"].append("phrasing is repetitive")
        if unknown_players:
            report["issues"].append("unknown players: " + ",".join(unknown_players))
        if unknown_evidence:
            report["issues"].append("unknown evidence_ids: " + ",".join(unknown_evidence))
        if semantic_duplicate:
            report["issues"].append("multiple player suggestions look like name-swapped templates")
        if repeated_opening:
            report["issues"].append("same opening appears too often")
        if focus_type_overused:
            report["issues"].append("same focus_type appears too often")
        if missing_specific:
            report["issues"].append("player advice lacks player-specific action/evidence")
        report["rewrite_needed"] = (
            report["human_style_score"] < 4
            or report["template_score"] > 2
            or report["repetition_score"] > 2
            or report["added_new_facts"]
            or not report["evidence_grounded"]
            or semantic_duplicate
            or repeated_opening
            or focus_type_overused
            or missing_specific
        )
        return report

    def _texts(self, output: dict[str, Any]) -> list[str]:
        texts: list[str] = []
        for item in (output.get("players") or {}).values():
            if isinstance(item, dict):
                texts.append(str(item.get("natural_text") or ""))
        for item in (output.get("factions") or {}).values():
            if isinstance(item, dict):
                texts.append(str(item.get("natural_text") or ""))
        recap = output.get("recap")
        if isinstance(recap, dict):
            texts.append(str(recap.get("natural_text") or ""))
        return [text for text in texts if text.strip()]

    def _unknown_evidence(self, output: dict[str, Any], evidence_ids: set[str]) -> list[str]:
        found: list[str] = []
        containers = list((output.get("players") or {}).values()) + list((output.get("factions") or {}).values())
        if isinstance(output.get("recap"), dict):
            containers.append(output["recap"])
        for item in containers:
            if not isinstance(item, dict):
                continue
            values = item.get("evidence_ids") or []
            if isinstance(values, str):
                values = [values]
            found.extend(str(value) for value in values if str(value) not in evidence_ids)
        return list(dict.fromkeys(found))

    def _semantic_duplicate(self, texts: list[str]) -> bool:
        normalized = [self._normalize_text(text) for text in texts if len(self._normalize_text(text)) > 8]
        for idx, left in enumerate(normalized):
            for right in normalized[idx + 1 :]:
                if SequenceMatcher(None, left, right).ratio() > 0.72:
                    return True
        return False

    def _repeated_opening(self, texts: list[str]) -> bool:
        openings: dict[str, int] = {}
        for text in texts:
            normalized = self._normalize_text(text)
            if not normalized:
                continue
            opening = normalized[:12]
            openings[opening] = openings.get(opening, 0) + 1
        return any(count > 2 for count in openings.values())

    def _focus_type_overused(self, output: dict[str, Any]) -> bool:
        counts: dict[str, int] = {}
        for item in (output.get("players") or {}).values():
            if not isinstance(item, dict):
                continue
            focus = str(item.get("focus_type") or "").strip()
            if not focus or focus == "low_information":
                continue
            counts[focus] = counts.get(focus, 0) + 1
        return any(count > 2 for count in counts.values())

    def _missing_player_specific_action(self, output: dict[str, Any]) -> bool:
        for player, item in (output.get("players") or {}).items():
            if not isinstance(item, dict):
                continue
            focus = str(item.get("focus_type") or "")
            if focus == "low_information":
                continue
            evidence = item.get("evidence_ids") or []
            context = item.get("player_context") or {}
            has_context_action = any(context.get(key) for key in ("key_speeches", "vote_actions", "received_votes", "claims", "pressure_events", "public_results_related"))
            text = str(item.get("natural_text") or "")
            if not evidence or (not has_context_action and player not in text):
                return True
        return False

    def _normalize_text(self, text: str) -> str:
        text = re.sub(r"P\d+", "P", text or "")
        text = re.sub(r"\d+", "N", text)
        text = re.sub(r"[，。；：、？！\s\"“”‘’'（）()《》<>]", "", text)
        for phrase in ["这轮要重点听", "问题不是他投了谁而是", "先别急着打死"]:
            text = text.replace(phrase, "")
        return text
