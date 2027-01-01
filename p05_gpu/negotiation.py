"""Coordinator-driven negotiation with typed public proposals and verdicts."""
from itertools import combinations, product

from .model import GROUPS, SLOTS, GroupRule, Option, derive_options
from .optimizer import Schedule, score
from .public import (
    PublicAgent,
    PublicAllocation,
    PublicResponse,
    PublicVerdict,
    format_verdict,
    proposal_view,
    public_error,
)


class Agent:
    def __init__(self, name: str, private_note: str, rule: GroupRule) -> None:
        self.name = name
        self.private_note = private_note
        self.rule = rule
        self._options = derive_options(rule)
        self.responses = 0

    def update_rule(self, rule: GroupRule, private_note: str | None = None) -> None:
        self.rule = rule
        self._options = derive_options(rule)
        if private_note is not None:
            self.private_note = private_note

    def review(self, allocation: PublicAllocation) -> PublicResponse:
        """Answer one public allocation without revealing the private rule or reason."""
        if allocation.group != self.name:
            raise ValueError(f"allocation for {allocation.group!r} sent to {self.name!r}")
        self.responses += 1
        option = Option(allocation.slots, allocation.result)
        accepted = any(option == candidate for candidate in self._options)
        return PublicResponse(self.name, "accept" if accepted else "reject")

    def accept(self, schedule: Schedule) -> bool:
        option = schedule.allocations[self.name]
        allocation = PublicAllocation(self.name, option.slots, option.result)
        return self.review(allocation).decision == "accept"


def _public_proposals() -> list[Option]:
    """Proposal shapes built from public information (free slots) only."""
    proposals = [Option((), "none"), Option((), "lim")]
    for slot in SLOTS:
        proposals += [Option((slot,), "lim"), Option((slot,), "full")]
    proposals += [Option(pair, "full") for pair in combinations(SLOTS, 2)]
    return proposals


class Coordinator:
    def __init__(self, agents: list[PublicAgent]) -> None:
        self.agents = agents
        self.transcript: list[PublicVerdict] = []
        self.disclosure_log: list[str] = []

    def _candidates(self) -> list[Schedule]:
        candidates: list[Schedule] = []
        for combo in product(_public_proposals(), repeat=len(GROUPS)):
            allocations = dict(zip(GROUPS, combo))
            if public_error(allocations) is not None:
                continue
            candidates.append(Schedule(allocations, score(allocations)))
        candidates.sort(key=lambda schedule: schedule.score.key(), reverse=True)
        return candidates

    def run(self) -> Schedule:
        for index, schedule in enumerate(self._candidates(), 1):
            proposal = proposal_view(index, schedule)
            allocations = {item.group: item for item in proposal.allocations}
            responses = tuple(
                agent.review(allocations[agent.name]) for agent in self.agents
            )
            verdict = PublicVerdict(proposal, responses)
            self.transcript.append(verdict)
            self.disclosure_log.append(format_verdict(verdict))
            if all(response.decision == "accept" for response in responses):
                error = public_error(schedule.allocations)
                if error is not None:
                    raise ValueError(f"invalid public schedule: {error}")
                return schedule
        raise ValueError("no schedule accepted by all agents")
