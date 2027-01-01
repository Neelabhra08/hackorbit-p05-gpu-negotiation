"""Privacy-preserving negotiation: agents share feasible sets only."""
from .model import Option
from .optimizer import Schedule, search


class Agent:
    def __init__(self, name: str, private_note: str, feasible: list[Option]) -> None:
        self.name = name
        self.private_note = private_note
        self.feasible = feasible
        self.disclosed: list[str] = []

    def offer(self) -> list[Option]:
        self.disclosed.append(f"feasible sets {self.feasible}")
        return self.feasible

    def review(self, schedule: Schedule) -> bool:
        mine = schedule.allocations[self.name]
        accepted = any(mine == option for option in self.feasible)
        self.disclosed.append("accept" if accepted else "reject (infeasible for me; reason withheld)")
        return accepted


class Mediator:
    def __init__(self, agents: list[Agent]) -> None:
        self.agents = agents
        self.disclosure_log: list[str] = []

    def run(self) -> Schedule:
        offers: dict[str, list[Option]] = {}
        for agent in self.agents:
            offers[agent.name] = agent.offer()
            self.disclosure_log.append(f"{agent.name} shared: {agent.disclosed[-1]}")
        schedule = search(offers)[0]
        for agent in self.agents:
            accepted = agent.review(schedule)
            self.disclosure_log.append(f"{agent.name} -> {agent.disclosed[-1]}")
            if not accepted:
                raise ValueError(f"{agent.name} rejects the negotiated schedule")
        return schedule
