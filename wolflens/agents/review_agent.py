from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .alignment_agent import AlignmentAgent
from .reasoning_agent import ReasoningAgent


@dataclass
class ReviewAgentOutput:
    styled_outputs: dict[str, Any]
    structured_claims: dict[str, Any] | None
    trace: dict[str, Any]


class ReviewAgent:
    """Main controller for the lightweight dual-agent review layer."""

    def __init__(
        self,
        reasoning_agent: ReasoningAgent | None = None,
        alignment_agent: AlignmentAgent | None = None,
    ) -> None:
        self.reasoning_agent = reasoning_agent or ReasoningAgent()
        self.alignment_agent = alignment_agent or AlignmentAgent()

    def run(self, **kwargs: Any) -> ReviewAgentOutput:
        from wolflens.agent_harness import AgentHarness

        return AgentHarness(self.reasoning_agent, self.alignment_agent).run(**kwargs)
