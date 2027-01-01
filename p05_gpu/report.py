"""Pre/post-twist negotiation report for problem 05."""
from .baseline import greedy
from .model import BOOKING_ORDER, PERSUASION_ORDER, SHORTFALLS, SLOTS, derive_options, options, rules
from .negotiation import Agent, Coordinator
from .optimizer import Schedule, solve

PRIVATE_NOTES = {
    "Atlas": "PRIVATE: demo dataset tied to workstations 1-3",
    "Boreal": "PRIVATE: can pause/resume from checkpoint",
    "Cobalt": "PRIVATE: cannot resume an interrupted run",
}


def fmt_schedule(schedule: Schedule) -> str:
    return " | ".join(f"{group}: {option.result} {list(option.slots)}" for group, option in schedule.allocations.items())


def build_agents(boreal_consecutive: bool) -> list[Agent]:
    return [Agent(name, PRIVATE_NOTES[name], rule) for name, rule in rules(boreal_consecutive).items()]


def print_comparison() -> None:
    print("\nBASELINE COMPARISON (score = groups covered, full results, fairness tie-break)")
    methods = (("booking order picks first", BOOKING_ORDER), ("most persuasive picks first", PERSUASION_ORDER))
    for label, consecutive in (("before the corruption", False), ("after the corruption", True)):
        opts = options(consecutive)
        print(f"  {label}:")
        for name, order in methods:
            schedule = greedy(order, opts)
            print(f"    {name:28} {schedule.score.key()}  {fmt_schedule(schedule)}")
        best = solve(consecutive)[0]
        print(f"    {'lab objective (ours)':28} {best.score.key()}  {fmt_schedule(best)}")


def main() -> None:
    print(f"Free slots after the outage: {list(SLOTS)} (slot 1 used by Atlas, slot 4 offline)")
    print(f"Shortfalls: {SHORTFALLS}\n")
    print("OPTIONS DERIVED FROM RULES (no hand-typed lists):")
    for name, rule in rules(False).items():
        print(f"  {name}: window={rule.window} mode={rule.full_mode} used={list(rule.used)} offline={list(rule.offline)}")
        print(f"    -> {derive_options(rule)}")

    agents = build_agents(boreal_consecutive=False)
    coordinator = Coordinator(agents)
    pre = coordinator.run()
    benchmark_pre = solve(False)[0]
    print("\nBEFORE the checkpoint corruption:")
    print("  negotiated:", fmt_schedule(pre), " score=", pre.score.key())
    print("  omniscient benchmark:", fmt_schedule(benchmark_pre), " score=", benchmark_pre.score.key(), " match:", benchmark_pre.score == pre.score)
    print(f"  coordinator proposals tried: {len(coordinator.disclosure_log)}; agents sent only accept/reject")
    print("  -> ATLAS and BOREAL both get FULL runs: slot 2 completes the run Atlas began in slot 1,")
    print("     and Boreal splits its run across 3 and 5. Tie-break sum 3 beats every other pair.\n")

    print("TWIST: Boreal's checkpoint is corrupt -> its full run now needs CONSECUTIVE slots.")
    boreal = agents[1]
    boreal.update_rule(rules(True)["Boreal"], "PRIVATE: checkpoint corrupt (never disclosed)")
    print("  Boreal updates its PRIVATE rule; nothing is published. The coordinator re-proposes.\n")

    coordinator = Coordinator(agents)
    post = coordinator.run()
    benchmark_post = solve(True)[0]
    print("AFTER the corruption - renegotiated:")
    print("  negotiated:", fmt_schedule(post), " score=", post.score.key())
    print("  omniscient benchmark:", fmt_schedule(benchmark_post), " score=", benchmark_post.score.key(), " match:", benchmark_post.score == post.score)
    print(f"  coordinator proposals tried: {len(coordinator.disclosure_log)}")
    print("  -> BOREAL and COBALT get FULL runs: Boreal now needs {2,3}, the slot Atlas wanted, so Atlas")
    print("     keeps its limited result from slot 1. Tie-break sum 2 beats Atlas + Cobalt (1).\n")

    print("DISCLOSURE LOG (summary of the final round):")
    print(f"  proposals tried: {len(coordinator.disclosure_log)}")
    print(f"  agent responses: {[(agent.name, agent.responses) for agent in agents]} (accept/reject only)")
    for line in coordinator.disclosure_log[:3] + coordinator.disclosure_log[-1:]:
        print("  ", line)
    print("  NEVER disclosed: option lists, rule windows, Atlas' dataset reason,")
    print("  Boreal's corrupt checkpoint, Cobalt's resume limit.")
    print_comparison()


if __name__ == "__main__":
    main()
