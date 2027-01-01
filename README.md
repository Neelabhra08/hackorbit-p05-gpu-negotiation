# Who gets the last GPU? — HackOrbit 2027 Submission

**Team:** Neelabhra08
**Track:** Multi-Agent Systems / Negotiation and Fairness
**Problem:** Three agents share one GPU across six slots with private constraints. Slot 4 goes offline, then Boreal's checkpoint corrupts mid-negotiation. Renegotiate fairly without exposing private notes.

## Our answer (verified)

Exhaustive optimizer under the lab's lexicographic objective plus privacy-preserving negotiation. Pre-twist: Boreal gets the full run (shortfall tie-break 2 > 1 > 0). Post-twist: Boreal-full would starve Atlas, so coverage wins and the optimum flips to Atlas full {2,3}, Boreal {5}, Cobalt {6}. Negotiated result matches the omniscient benchmark; private notes never leave the agents.

## Quickstart

```bash
pip install -r requirements.txt
python -m p05_gpu                 # full report with reasoning trace
python -m pytest tests/ -q    # test suite — all pass
```

## 60-second verification for judges

1. Run `python -m p05_gpu` — confirm the key lines: `Boreal gets the FULL run`, `ATLAS full {2,3}`, `match: True`
2. Run `python -m pytest tests/ -q` — every test pins an exact expected answer from the problem statement.
3. Compare against the judging criteria below.

## Judging criteria → where we address them

- Coverage, full results and fairness before/after the change; double bookings; unnecessary disclosure; a clear reason for the final compromise.
- Executable mapping: every test in `tests/` pins an exact expected answer from the statement.

**Highlight:** The twist: Boreal withdraws its promise and publishes only its new feasible sets — the corrupt-checkpoint reason stays private — and the deterministic mechanism re-solves without rhetoric buying slots.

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
- **Demo video:** _(add YouTube link after recording — see DEMO_SCRIPT.md)_

## Design notes

- Domain logic is pure and importable; `report`/`evaluate` modules are the only I/O edge, so tests exercise logic directly.
- Scenarios and records are data modules — new cases are data changes, not logic changes.
- No unnecessary comments; naming and structure carry the meaning (see team coding rules in the main workspace `AGENTS.md`).
