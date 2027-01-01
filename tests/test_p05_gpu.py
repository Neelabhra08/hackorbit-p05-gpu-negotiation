"""Validation for problem 05: optima, feasibility, benchmark, disclosure."""
from p05_gpu.baseline import greedy
from p05_gpu.model import BOOKING_ORDER, PERSUASION_ORDER, Option, options
from p05_gpu.negotiation import Coordinator
from p05_gpu.optimizer import solve
from p05_gpu.report import build_agents


def test_pre_twist_optimum_gives_atlas_and_boreal_full_runs():
    best = solve(False)[0]
    assert best.score.key() == (3, 2, 3)
    assert best.allocations["Atlas"] == Option((2,), "full")
    assert best.allocations["Boreal"] == Option((3, 5), "full")
    assert best.allocations["Cobalt"] == Option((6,), "lim")


def test_post_twist_optimum_gives_boreal_and_cobalt_full_runs():
    best = solve(True)[0]
    assert best.score.key() == (3, 2, 2)
    assert best.allocations["Atlas"] == Option((), "lim")
    assert best.allocations["Boreal"] == Option((2, 3), "full")
    assert best.allocations["Cobalt"] == Option((5, 6), "full")


def test_optimum_is_unique():
    for consecutive in (False, True):
        ranked = solve(consecutive)
        assert ranked[0].score.key() > ranked[1].score.key()


def test_options_are_derived_from_rules_and_match_verified_sets():
    pre = options(False)
    assert set(pre["Atlas"]) == {
        Option((), "lim"),
        Option((2,), "full"),
        Option((3,), "lim"),
        Option((2, 3), "full"),
    }
    assert set(pre["Boreal"]) == {
        Option((2, 3), "full"),
        Option((2, 5), "full"),
        Option((3, 5), "full"),
        Option((2,), "lim"),
        Option((3,), "lim"),
        Option((5,), "lim"),
        Option((), "none"),
    }
    assert set(pre["Cobalt"]) == {
        Option((5,), "lim"),
        Option((6,), "lim"),
        Option((5, 6), "full"),
        Option((), "none"),
    }
    post = options(True)
    assert set(post["Boreal"]) == {
        Option((2, 3), "full"),
        Option((2,), "lim"),
        Option((3,), "lim"),
        Option((5,), "lim"),
        Option((), "none"),
    }


def test_atlas_keeps_a_result_from_slot_one_without_new_slots():
    for consecutive in (False, True):
        assert Option((), "lim") in options(consecutive)["Atlas"]
        assert Option((2,), "full") in options(consecutive)["Atlas"]


def test_schedules_are_feasible():
    for consecutive in (False, True):
        best = solve(consecutive)[0]
        used = [slot for option in best.allocations.values() for slot in option.slots]
        assert len(used) == len(set(used))
        assert 1 not in used
        assert 4 not in used


def test_coordinator_matches_omniscient_benchmark():
    for consecutive in (False, True):
        schedule = Coordinator(build_agents(consecutive)).run()
        assert schedule.score == solve(consecutive)[0].score


def test_agents_reveal_only_accept_or_reject():
    agents = build_agents(boreal_consecutive=True)
    agents[1].private_note = "PRIVATE: checkpoint corrupt"
    coordinator = Coordinator(agents)
    coordinator.run()
    log = " ".join(coordinator.disclosure_log)
    assert "corrupt" not in log
    assert "PRIVATE" not in log
    assert "feasible sets" not in log
    assert "Option(" not in log
    assert all(agent.responses > 0 for agent in agents)


def test_persuasion_baseline_leaves_the_most_underserved_group_limited():
    for consecutive in (False, True):
        schedule = greedy(PERSUASION_ORDER, options(consecutive))
        assert schedule.score.key() == (3, 2, 1)
        assert schedule.allocations["Boreal"].result == "lim"


def test_booking_order_baseline_only_fails_after_the_twist():
    assert greedy(BOOKING_ORDER, options(False)).score.key() == (3, 2, 3)
    assert greedy(BOOKING_ORDER, options(True)).score.key() == (3, 2, 1)


def test_baselines_never_beat_the_lab_objective():
    for consecutive in (False, True):
        best = solve(consecutive)[0].score.key()
        for order in (BOOKING_ORDER, PERSUASION_ORDER):
            assert greedy(order, options(consecutive)).score.key() <= best
