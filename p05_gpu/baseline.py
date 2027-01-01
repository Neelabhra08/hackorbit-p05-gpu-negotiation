"""Turn-taking baseline: groups pick in a fixed order and each takes its own best option."""
from .model import GROUPS, Option
from .optimizer import Schedule, score

RESULT_RANK = {"full": 0, "lim": 1, "none": 2}


def preference(option: Option) -> tuple[int, int]:
    return RESULT_RANK[option.result], len(option.slots)


def greedy(order: tuple[str, ...], opts: dict[str, list[Option]]) -> Schedule:
    taken: set[int] = set()
    picks: dict[str, Option] = {}
    for group in order:
        available = [option for option in opts[group] if taken.isdisjoint(option.slots)]
        picks[group] = min(available, key=preference)
        taken.update(picks[group].slots)
    allocations = {group: picks[group] for group in GROUPS}
    return Schedule(allocations, score(allocations))
