"""Public negotiation contracts, privacy, and candidate-space validation."""
import contextlib
import io
from itertools import product

from p05_gpu.model import GROUPS, Option
from p05_gpu.negotiation import Coordinator, _public_proposals
from p05_gpu.public import public_error
from p05_gpu.report import build_agents, debug_main, main

AllocationShape = tuple[tuple[str, tuple[int, ...], str], ...]


def allocation_shape(allocations: dict[str, Option]) -> AllocationShape:
    return tuple(
        (group, allocations[group].slots, allocations[group].result)
        for group in GROUPS
    )


def test_public_feasibility_gate_rejects_invalid_schedules() -> None:
    base = {group: Option((), "none") for group in GROUPS}
    assert public_error(base) is None
    assert public_error({**base, "Atlas": Option((1,), "lim")}) == "slot_one_locked"
    assert public_error({**base, "Atlas": Option((4,), "lim")}) == "slot_four_offline"
    assert public_error({**base, "Atlas": Option((7,), "lim")}) == "slot_out_of_domain"
    assert public_error({**base, "Atlas": Option((), "unknown")}) == "unknown_result"
    assert public_error({"Atlas": Option((), "none")}) == "group_mismatch"
    double_booked = {
        **base,
        "Atlas": Option((2,), "lim"),
        "Boreal": Option((2,), "lim"),
    }
    assert public_error(double_booked) == "double_booking"


def test_public_transcript_uses_typed_accept_reject_responses() -> None:
    coordinator = Coordinator(build_agents(True))
    coordinator.run()
    assert coordinator.transcript
    for verdict in coordinator.transcript:
        proposal_fields = set(verdict.proposal.__dataclass_fields__)
        assert proposal_fields == {"number", "score", "allocations"}
        assert len(verdict.proposal.allocations) == len(GROUPS)
        assert {response.group for response in verdict.responses} == set(GROUPS)
        decisions = {response.decision for response in verdict.responses}
        assert decisions <= {"accept", "reject"}
        response_fields = set(verdict.responses[0].__dataclass_fields__)
        assert response_fields == {"group", "decision"}


def test_public_report_excludes_private_constraints() -> None:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        main()
    output = buffer.getvalue()
    assert "PUBLIC NEGOTIATION TRANSCRIPT" in output
    assert "reason withheld" in output
    private_markers = (
        "PRIVATE:",
        "corrupt",
        "checkpoint",
        "window=",
        "Option(",
        "demo dataset",
        "CONSECUTIVE",
    )
    for marker in private_markers:
        assert marker not in output


def test_debug_report_preserves_private_verification_and_benchmarks() -> None:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        debug_main()
    output = buffer.getvalue()
    assert "OMNISCIENT DEBUG OUTPUT" in output
    assert "OPTIONS DERIVED FROM RULES" in output
    assert "match: True" in output


def test_candidate_space_matches_exhaustive_public_product() -> None:
    for consecutive in (False, True):
        coordinator = Coordinator(build_agents(consecutive))
        candidates = coordinator._candidates()
        expected = []
        for combo in product(_public_proposals(), repeat=len(GROUPS)):
            allocations = dict(zip(GROUPS, combo))
            if public_error(allocations) is None:
                expected.append(allocation_shape(allocations))
        actual = [allocation_shape(schedule.allocations) for schedule in candidates]
        assert len(actual) == len(expected)
        assert set(actual) == set(expected)
        scores = [schedule.score.key() for schedule in candidates]
        assert scores == sorted(scores, reverse=True)


def test_private_notes_do_not_change_the_selected_schedule() -> None:
    for consecutive in (False, True):
        baseline = Coordinator(build_agents(consecutive)).run()
        agents = build_agents(consecutive)
        for agent in agents:
            agent.private_note = "Unrelated persuasive text that must not affect feasibility"
        negotiated = Coordinator(agents).run()
        assert negotiated.allocations == baseline.allocations
        assert negotiated.score == baseline.score
