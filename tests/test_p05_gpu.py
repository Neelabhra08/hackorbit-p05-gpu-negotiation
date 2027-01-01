"""Validation for problem 05: optima, feasibility, benchmark, disclosure."""
from p05_gpu.negotiation import Mediator
from p05_gpu.optimizer import solve
from p05_gpu.report import build_agents


def test_pre_twist_optimum_gives_boreal_the_full_run():
    best = solve(False)[0]
    assert best.score.key() == (3, 1, 2)
    assert best.allocations["Boreal"].result == "full"


def test_post_twist_optimum_flips_to_atlas_full():
    best = solve(True)[0]
    assert best.score.key() == (3, 1, 1)
    atlas = best.allocations["Atlas"]
    assert atlas.result == "full"
    assert atlas.slots == (2, 3)


def test_schedules_are_feasible():
    for consecutive in (False, True):
        best = solve(consecutive)[0]
        used = [slot for option in best.allocations.values() for slot in option.slots]
        assert len(used) == len(set(used))
        assert 1 not in used
        assert 4 not in used


def test_negotiation_matches_omniscient_benchmark():
    for consecutive in (False, True):
        schedule = Mediator(build_agents(consecutive)).run()
        assert schedule.score == solve(consecutive)[0].score


def test_private_notes_never_leak_into_disclosure_log():
    agents = build_agents(boreal_consecutive=True)
    agents[1].private_note = "PRIVATE: checkpoint corrupt"
    mediator = Mediator(agents)
    mediator.run()
    log = " ".join(mediator.disclosure_log)
    assert "corrupt" not in log
    assert "PRIVATE" not in log
