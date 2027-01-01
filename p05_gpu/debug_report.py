"""Private constraints and omniscient benchmarks for explicit debug runs."""
from .model import SHORTFALLS, SLOTS, derive_options, rules
from .negotiation import Coordinator
from .optimizer import solve
from .report import build_agents, fmt_schedule, print_comparison


def debug_main() -> None:
    """Print private constraints and benchmarks for verification, not negotiation."""
    print("OMNISCIENT DEBUG OUTPUT - private constraints for verification only")
    print(
        f"Free slots after the outage: {list(SLOTS)} "
        "(slot 1 used by Atlas, slot 4 offline)"
    )
    print(f"Shortfalls: {SHORTFALLS}\n")
    print("OPTIONS DERIVED FROM RULES (no hand-typed lists):")
    for name, rule in rules(False).items():
        print(
            f"  {name}: window={rule.window} mode={rule.full_mode} "
            f"used={list(rule.used)} offline={list(rule.offline)}"
        )
        print(f"    -> {derive_options(rule)}")

    agents = build_agents(boreal_consecutive=False)
    coordinator = Coordinator(agents)
    pre = coordinator.run()
    benchmark_pre = solve(False)[0]
    print("\nBEFORE the checkpoint corruption:")
    print("  negotiated:", fmt_schedule(pre), " score=", pre.score.key())
    print(
        f"  omniscient benchmark: {fmt_schedule(benchmark_pre)}  "
        f"score= {benchmark_pre.score.key()}  "
        f"match: {benchmark_pre.score == pre.score}"
    )
    print(
        f"  coordinator proposals tried: {len(coordinator.disclosure_log)}; "
        "agents sent only accept/reject"
    )
    print(
        "  -> ATLAS and BOREAL both get FULL runs: slot 2 completes the run "
        "Atlas began in slot 1,"
    )
    print(
        "     and Boreal splits its run across 3 and 5. "
        "Tie-break sum 3 beats every other pair.\n"
    )

    print(
        "TWIST: Boreal's checkpoint is corrupt -> "
        "its full run now needs CONSECUTIVE slots."
    )
    agents[1].update_rule(
        rules(True)["Boreal"], "PRIVATE: checkpoint corrupt (never disclosed)"
    )
    coordinator = Coordinator(agents)
    post = coordinator.run()
    benchmark_post = solve(True)[0]
    print("AFTER the corruption - renegotiated:")
    print("  negotiated:", fmt_schedule(post), " score=", post.score.key())
    print(
        f"  omniscient benchmark: {fmt_schedule(benchmark_post)}  "
        f"score= {benchmark_post.score.key()}  "
        f"match: {benchmark_post.score == post.score}"
    )
    print(f"  coordinator proposals tried: {len(coordinator.disclosure_log)}")
    print(
        "  -> BOREAL and COBALT get FULL runs: Boreal now needs {2,3}, "
        "the slot Atlas wanted, so Atlas"
    )
    print(
        "     keeps its limited result from slot 1. "
        "Tie-break sum 2 beats Atlas + Cobalt (1).\n"
    )

    print("DISCLOSURE LOG (summary of the final round):")
    print(f"  proposals tried: {len(coordinator.disclosure_log)}")
    responses = [(agent.name, agent.responses) for agent in agents]
    print(f"  agent responses: {responses} (accept/reject only)")
    for line in coordinator.disclosure_log[:3] + coordinator.disclosure_log[-1:]:
        print("  ", line)
    print(
        "  The public transcript excludes these private details; "
        "this debug view is separate."
    )
    print_comparison()
