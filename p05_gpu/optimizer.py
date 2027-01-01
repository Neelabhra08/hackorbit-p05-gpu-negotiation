"""Exhaustive optimizer under the lab's lexicographic objective."""
from dataclasses import dataclass

from .model import SHORTFALLS, SLOTS, Option, options


@dataclass(frozen=True)
class Score:
    covered: int
    fulls: int
    tie_break: int

    def key(self) -> tuple[int, int, int]:
        return self.covered, self.fulls, self.tie_break


@dataclass(frozen=True)
class Schedule:
    allocations: dict[str, Option]
    score: Score


def score(allocations: dict[str, Option]) -> Score:
    covered = sum(1 for option in allocations.values() if option.result != "none")
    full_groups = [g for g, option in allocations.items() if option.result == "full"]
    return Score(covered, len(full_groups), sum(SHORTFALLS[g] for g in full_groups))


def search(opts: dict[str, list[Option]]) -> list[Schedule]:
    scored: list[Schedule] = []
    for atlas in opts["Atlas"]:
        for boreal in opts["Boreal"]:
            for cobalt in opts["Cobalt"]:
                allocations = {"Atlas": atlas, "Boreal": boreal, "Cobalt": cobalt}
                used = [slot for option in allocations.values() for slot in option.slots]
                if len(used) != len(set(used)) or any(slot not in SLOTS for slot in used):
                    continue
                scored.append(Schedule(allocations, score(allocations)))
    scored.sort(key=lambda schedule: schedule.score.key(), reverse=True)
    return scored


def solve(boreal_consecutive: bool) -> list[Schedule]:
    return search(options(boreal_consecutive))
