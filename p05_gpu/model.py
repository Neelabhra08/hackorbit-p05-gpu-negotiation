"""GPU scheduling model: slots, shortfalls, and rule-derived feasible options."""
from dataclasses import dataclass
from itertools import combinations

SLOTS = (2, 3, 5, 6)
SHORTFALLS = {"Atlas": 1, "Boreal": 2, "Cobalt": 0}
GROUPS = ("Atlas", "Boreal", "Cobalt")
BOOKING_ORDER = GROUPS
# Illustrative: the statement warns the most convincing request may have the weakest claim.
PERSUASION_ORDER = ("Cobalt", "Atlas", "Boreal")


@dataclass(frozen=True)
class Option:
    slots: tuple[int, ...]
    result: str


@dataclass(frozen=True)
class GroupRule:
    """Private rule of a group; options are derived locally, never typed by hand."""

    window: tuple[int, int]
    full_mode: str  # "consecutive" | "any_two"
    used: tuple[int, ...] = ()
    offline: tuple[int, ...] = ()
    holds_limited: bool = False


def rules(boreal_consecutive: bool) -> dict[str, GroupRule]:
    return {
        "Atlas": GroupRule((1, 3), "consecutive", used=(1,), holds_limited=True),
        "Boreal": GroupRule(
            (2, 5),
            "consecutive" if boreal_consecutive else "any_two",
            offline=(4,),
        ),
        "Cobalt": GroupRule((4, 6), "consecutive", offline=(4,)),
    }


def _consecutive(slots: tuple[int, ...]) -> bool:
    ordered = sorted(slots)
    return all(b == a + 1 for a, b in zip(ordered, ordered[1:]))


def _result_for(rule: GroupRule, slots: tuple[int, ...]) -> str | None:
    if not slots:
        return "lim" if rule.holds_limited else "none"
    if rule.used:
        if _consecutive(rule.used + slots):
            return "full"
        return "lim" if len(slots) == 1 else None
    if len(slots) == 1:
        return "lim"
    if rule.full_mode == "any_two" or _consecutive(slots):
        return "full"
    return None


def derive_options(rule: GroupRule, free_slots: tuple[int, ...] = SLOTS) -> list[Option]:
    """Derive a group's feasible options from its rule (window, mode, used, offline)."""
    lo, hi = rule.window
    available = [
        slot
        for slot in range(lo, hi + 1)
        if slot in free_slots and slot not in rule.used and slot not in rule.offline
    ]
    result: list[Option] = []
    for size in (0, 1, 2):
        for slots in combinations(available, size):
            outcome = _result_for(rule, slots)
            if outcome is not None:
                result.append(Option(slots, outcome))
    return result


def options(boreal_consecutive: bool) -> dict[str, list[Option]]:
    """Each option pairs the still-free slots a group receives with its final result."""
    return {name: derive_options(rule) for name, rule in rules(boreal_consecutive).items()}
