# HackOrbit 2027 Submission: Who gets the last GPU?

**Team:** Team Loopy
**Track:** Multi-Agent Systems / Negotiation and Fairness
**Problem:** Three agents share one GPU across six slots with private constraints. Slot 4 goes offline, then Boreal's checkpoint corrupts mid-negotiation. Renegotiate fairly without exposing private notes.

## Our answer (verified)

Rule-derived options plus coordinator-led negotiation under the lab's lexicographic objective. Each agent's feasible options are derived from its rule (window, consecutive or not, slots already used), never typed by hand. The coordinator proposes schedules in priority order and each agent answers only accept or reject: the first unanimous schedule is the optimum and matches the omniscient benchmark (pre-twist score (3,2,3): Atlas full {2}, Boreal full {3,5}; post-twist (3,2,2): Boreal full {2,3}, Cobalt full {5,6}, Atlas keeps its limited result). Private notes and option lists never leave the agents.

## Quickstart

```bash
pip install -r requirements.txt
python -m p05_gpu                 # full report with reasoning trace
python -m pytest tests/ -q    # test suite: all pass
```

## 60-second verification for judges

1. Run `python -m p05_gpu`: confirm the key lines: `ATLAS and BOREAL both get FULL runs`, `BOREAL and COBALT get FULL runs`, `match: True`
2. Run `python -m pytest tests/ -q`: every test pins an exact expected answer from the problem statement.
3. Compare against the judging criteria below.

## Judging criteria → where we address them

- Coverage, full results and fairness before/after the change; double bookings; unnecessary disclosure; a clear reason for the final compromise.
- Executable mapping: every test in `tests/` pins an exact expected answer from the statement.

**Highlight:** The twist: Boreal updates its private rule and publishes nothing. The coordinator re-proposes; agents send only accept/reject bits, so the corrupt-checkpoint reason and every option list stay private.

## Project structure

```
p05_gpu/            # solution package (stdlib-only logic)
  ├── ...         # domain logic separate from reporting
tests/            # pytest suite pinning the exact expected answers
app.py            # Streamlit live demo
DEMO_SCRIPT.md    # demo video script (2-3 min)
```

## Links

- **Live demo:** https://neelabhra08.github.io/hackorbit-p05-gpu-negotiation/
- **Demo video:** _(add YouTube link after recording: see DEMO_SCRIPT.md)_

## Design notes

- Domain logic is pure and importable; `report`/`evaluate` modules are the only I/O edge, so tests exercise logic directly.
- Scenarios and records are data modules: new cases are data changes, not logic changes.
- No unnecessary comments; naming and structure carry the meaning (see team coding rules in the main workspace `AGENTS.md`).
