"""Pre/post-twist negotiation report for problem 05."""
from .model import SHORTFALLS, SLOTS, options
from .negotiation import Agent, Mediator
from .optimizer import Schedule, solve


def fmt_schedule(schedule: Schedule) -> str:
    return " | ".join(f"{group}: {option.result} {list(option.slots)}" for group, option in schedule.allocations.items())


def build_agents(boreal_consecutive: bool) -> list[Agent]:
    opts = options(boreal_consecutive)
    return [
        Agent("Atlas", "PRIVATE: demo dataset tied to workstations 1-3", opts["Atlas"]),
        Agent("Boreal", "PRIVATE: can pause/resume from checkpoint", opts["Boreal"]),
        Agent("Cobalt", "PRIVATE: cannot resume an interrupted run", opts["Cobalt"]),
    ]


def main() -> None:
    print(f"Free slots after the outage: {list(SLOTS)} (slot 1 used by Atlas, slot 4 offline)")
    print(f"Shortfalls: {SHORTFALLS}\n")

    agents = build_agents(boreal_consecutive=False)
    pre = Mediator(agents).run()
    benchmark_pre = solve(False)[0]
    print("BEFORE the checkpoint corruption:")
    print("  negotiated:", fmt_schedule(pre), " score=", pre.score.key())
    print("  omniscient benchmark:", fmt_schedule(benchmark_pre), " score=", benchmark_pre.score.key(), " match:", benchmark_pre.score == pre.score)
    print("  -> Boreal gets the FULL run: tie-break sum 2 beats Atlas-full (1) and Cobalt-full (0).\n")

    print("TWIST: Boreal's checkpoint is corrupt -> its full run now needs CONSECUTIVE slots.")
    boreal = agents[1]
    boreal.private_note = "PRIVATE: checkpoint corrupt (never disclosed)"
    boreal.feasible = options(True)["Boreal"]
    print("  Boreal withdraws its promise and publishes ONLY its new feasible sets:")
    print(f"    {boreal.feasible}\n")

    mediator = Mediator(agents)
    post = mediator.run()
    benchmark_post = solve(True)[0]
    print("AFTER the corruption - renegotiated:")
    print("  negotiated:", fmt_schedule(post), " score=", post.score.key())
    print("  omniscient benchmark:", fmt_schedule(benchmark_post), " score=", benchmark_post.score.key(), " match:", benchmark_post.score == post.score)
    print("  -> Boreal-full would need {2,3}, starving Atlas (coverage 2 < 3). Coverage is")
    print("     lexicographically first, so the optimum flips to ATLAS full {2,3}.\n")

    print("DISCLOSURE LOG (everything that left the agents in the final round):")
    for line in mediator.disclosure_log:
        print("  ", line)
    print("  NEVER disclosed: Atlas' dataset reason, Boreal's corrupt checkpoint, Cobalt's resume limit.")


if __name__ == "__main__":
    main()
