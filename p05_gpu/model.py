"""GPU scheduling model: slots, shortfalls, and each agent's feasible options."""
from dataclasses import dataclass

SLOTS = (2, 3, 5, 6)
SHORTFALLS = {"Atlas": 1, "Boreal": 2, "Cobalt": 0}
GROUPS = ("Atlas", "Boreal", "Cobalt")


@dataclass(frozen=True)
class Option:
    slots: tuple[int, ...]
    result: str


def options(boreal_consecutive: bool) -> dict[str, list[Option]]:
    atlas = [Option((2,), "lim"), Option((3,), "lim"), Option((2, 3), "full"), Option((), "none")]
    pairs = [(2, 3)] if boreal_consecutive else [(2, 3), (2, 5), (3, 5)]
    boreal = [Option(pair, "full") for pair in pairs] + [
        Option((2,), "lim"),
        Option((3,), "lim"),
        Option((5,), "lim"),
        Option((), "none"),
    ]
    cobalt = [Option((5,), "lim"), Option((6,), "lim"), Option((5, 6), "full"), Option((), "none")]
    return {"Atlas": atlas, "Boreal": boreal, "Cobalt": cobalt}
