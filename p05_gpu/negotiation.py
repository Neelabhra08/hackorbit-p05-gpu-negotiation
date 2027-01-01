"""Coordinator-driven negotiation: agents answer only accept or reject.

The coordinator proposes schedules in the lab's priority order using public
information only. The first schedule all agents accept is the optimum, and each
agent reveals far less than a feasible-set exchange would.
"""
from itertools import combinations, product

from .model import GROUPS, SLOTS, GroupRule, Option, derive_options
from .optimizer import Schedule, score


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

    def accept(self, schedule: Schedule) -> bool:
        """The only message an agent ever sends: one bit."""
        self.responses += 1
        mine = schedule.allocations[self.name]
        return any(mine == option for option in self._options)


def _public_proposals() -> list[Option]:
    """Proposal shapes built from public information (free slots) only."""
    proposals = [Option((), "none"), Option((), "lim")]
    for slot in SLOTS:
        proposals += [Option((slot,), "lim"), Option((slot,), "full")]
    proposals += [Option(pair, "full") for pair in combinations(SLOTS, 2)]
    return proposals


class Coordinator:
    def __init__(self, agents: list[Agent]) -> None:
        self.agents = agents
        self.disclosure_log: list[str] = []

    def _candidates(self) -> list[Schedule]:
        candidates: list[Schedule] = []
        for combo in product(_public_proposals(), repeat=len(GROUPS)):
            allocations = dict(zip(GROUPS, combo))
            used = [slot for option in allocations.values() for slot in option.slots]
            if len(used) != len(set(used)):
                continue
            candidates.append(Schedule(allocations, score(allocations)))
        candidates.sort(key=lambda schedule: schedule.score.key(), reverse=True)
        return candidates

    def run(self) -> Schedule:
        for index, proposal in enumerate(self._candidates(), 1):
            responses = {agent.name: agent.accept(proposal) for agent in self.agents}
            verdict = ", ".join(f"{name} {'accept' if ok else 'reject'}" for name, ok in responses.items())
            self.disclosure_log.append(f"proposal #{index} {proposal.score.key()} -> {verdict}")
            if all(responses.values()):
                return proposal
        raise ValueError("no schedule accepted by all agents")
