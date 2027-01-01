# HackOrbit 2027 Submission: Who gets the last GPU?

**Team:** Team Loopy
**Track:** Multi-Agent Systems / Negotiation and Fairness
**Problem:** Three agents share one GPU across six slots with private constraints. Slot 4 goes offline, then Boreal's checkpoint corrupts mid-negotiation. Renegotiate fairly without exposing private notes.

## Verified answer

Rule-derived private options plus coordinator-led negotiation under the exact lexicographic objective. The coordinator sees typed public proposals and each agent returns a typed accept or reject: the first unanimous schedule matches the omniscient benchmark (pre-twist (3,2,3), post-twist (3,2,2)). The default report is a public-safe transcript; `python -m p05_gpu --debug` separates private constraints and benchmark verification. Public feasibility checks, exhaustive candidate-space tests, and persuasion-independence tests pin the result.

## Run and verify

```bash
pip install -r requirements.txt
python -m p05_gpu
python -m pytest tests/ -q
```

Expected report markers: `PUBLIC NEGOTIATION TRANSCRIPT`, `reason withheld`, `PUBLIC VERDICT`.
Every test pins an exact expected answer from the statement.

## Judging criteria

- Coverage, full results and fairness before/after the change; double bookings; unnecessary disclosure; a clear reason for the final compromise.

**Highlight:** A public/private firewall: the default transcript contains only public slots, scores, schedules, and accept/reject verdicts. Private windows, notes, and rejection reasons are isolated behind an explicit debug view, and persuasive text cannot change the selected schedule.

## Required links

- **Repository:** https://github.com/Neelabhra08/hackorbit-p05-gpu-negotiation
- **Live project:** https://neelabhra08.github.io/hackorbit-p05-gpu-negotiation/
- **Demo video:** https://drive.google.com/file/d/1Zbj_zu1XkWuHhAZF0MkwwDallZtAl5TW/view
