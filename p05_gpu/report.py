"""Public negotiation transcript and baseline comparisons."""
from .baseline import greedy
from .model import BOOKING_ORDER, PERSUASION_ORDER, SHORTFALLS, SLOTS, options, rules
from .negotiation import Agent, Coordinator
from .optimizer import Schedule, solve

PRIVATE_NOTES = {
    "Atlas": "PRIVATE: demo dataset tied to workstations 1-3",
    "Boreal": "PRIVATE: can pause/resume from checkpoint",
    "Cobalt": "PRIVATE: cannot resume an interrupted run",
}


def fmt_schedule(schedule: Schedule) -> str:
    return " | ".join(
        f"{group}: {option.result} {list(option.slots)}"
        for group, option in schedule.allocations.items()
    )


def build_agents(boreal_consecutive: bool) -> list[Agent]:
    return [
        Agent(name, PRIVATE_NOTES[name], rule)
        for name, rule in rules(boreal_consecutive).items()
    ]


def print_comparison() -> None:
    print("\nBASELINE COMPARISON (score = groups covered, full results, fairness tie-break)")
    methods = (
        ("booking order picks first", BOOKING_ORDER),
        ("most persuasive picks first", PERSUASION_ORDER),
    )
    for label, consecutive in (
        ("before the corruption", False),
        ("after the corruption", True),
    ):
        opts = options(consecutive)
        print(f"  {label}:")
        for name, order in methods:
            schedule = greedy(order, opts)
            print(f"    {name:28} {schedule.score.key()}  {fmt_schedule(schedule)}")
        best = solve(consecutive)[0]
        print(f"    {'lab objective (ours)':28} {best.score.key()}  {fmt_schedule(best)}")


def _print_public_round(
    label: str, schedule: Schedule, coordinator: Coordinator
) -> None:
    print(f"\n{label}")
    print("  schedule:", fmt_schedule(schedule))
    print("  score:", schedule.score.key(), "(covered, full results, shortfall tie-break)")
    print(f"  proposals tried: {len(coordinator.disclosure_log)}")
    for line in coordinator.disclosure_log[:2] + coordinator.disclosure_log[-1:]:
        print("   ", line)


def main() -> None:
    """Print only information that may leave the agents in the negotiation."""
    print("PUBLIC NEGOTIATION TRANSCRIPT")
    print(f"Public free slots: {list(SLOTS)}")
    print(f"Public shortfalls: {SHORTFALLS}")
    agents = build_agents(boreal_consecutive=False)
    coordinator = Coordinator(agents)
    pre = coordinator.run()
    _print_public_round("ROUND 1", pre, coordinator)

    print("\nPUBLIC EVENT: Boreal withdrew a promise; reason withheld.")
    agents[1].update_rule(
        rules(True)["Boreal"], "PRIVATE: checkpoint corrupt (never disclosed)"
    )
    coordinator = Coordinator(agents)
    post = coordinator.run()
    _print_public_round("ROUND 2", post, coordinator)

    print("\nPUBLIC VERDICT")
    print("  First unanimous proposal in lab priority order; no rejection reasons published.")
    print("  Private rules, notes, and option lists are not included in this transcript.")


def debug_main() -> None:
    """Load the private report only when explicitly requested."""
    from .debug_report import debug_main as run_debug_report

    run_debug_report()


if __name__ == "__main__":
    main()
