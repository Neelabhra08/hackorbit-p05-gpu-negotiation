"""Public negotiation contract: typed proposals, verdicts, and feasibility."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal, Protocol

from .model import GROUPS, SLOTS, Option

if TYPE_CHECKING:
    from .optimizer import Schedule

Decision = Literal["accept", "reject"]
RESULTS = frozenset({"none", "lim", "full"})


@dataclass(frozen=True)
class PublicAllocation:
    group: str
    slots: tuple[int, ...]
    result: str


@dataclass(frozen=True)
class PublicProposal:
    number: int
    score: tuple[int, int, int]
    allocations: tuple[PublicAllocation, ...]


@dataclass(frozen=True)
class PublicResponse:
    group: str
    decision: Decision


@dataclass(frozen=True)
class PublicVerdict:
    proposal: PublicProposal
    responses: tuple[PublicResponse, ...]


class PublicAgent(Protocol):
    name: str

    def review(self, allocation: PublicAllocation) -> PublicResponse: ...


def public_error(allocations: dict[str, Option]) -> str | None:
    """Return a machine-readable public feasibility error, or None when valid."""
    if set(allocations) != set(GROUPS):
        return "group_mismatch"
    for option in allocations.values():
        if option.result not in RESULTS:
            return "unknown_result"
        if 1 in option.slots:
            return "slot_one_locked"
        if 4 in option.slots:
            return "slot_four_offline"
        if any(slot not in SLOTS for slot in option.slots):
            return "slot_out_of_domain"
    used = [slot for option in allocations.values() for slot in option.slots]
    if len(used) != len(set(used)):
        return "double_booking"
    return None


def proposal_view(number: int, schedule: Schedule) -> PublicProposal:
    allocations = tuple(
        PublicAllocation(
            group,
            schedule.allocations[group].slots,
            schedule.allocations[group].result,
        )
        for group in GROUPS
    )
    return PublicProposal(number, schedule.score.key(), allocations)


def format_verdict(verdict: PublicVerdict) -> str:
    responses = ", ".join(
        f"{response.group} {response.decision}" for response in verdict.responses
    )
    return f"proposal #{verdict.proposal.number} {verdict.proposal.score} -> {responses}"
