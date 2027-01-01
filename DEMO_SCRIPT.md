# Demo video script: Who gets the last GPU? (2-3 minutes)

Team Loopy · Track: Multi-Agent Systems / Negotiation and Fairness

## 0:00-0:20: Hook
Say: "Three agents share one GPU across six slots with private constraints. Slot 4 goes offline, then Boreal's checkpoint corrupts mid-negotiation. Renegotiate fairly without exposing private notes. Our system's verified answer: typed public proposals and accept/reject verdicts, exact optima preserved, and private verification isolated behind --debug."

## 0:20-1:00: Run the solution
On screen, in the repo root:
```
python -m p05_gpu
```
Point at these lines while they scroll: `PUBLIC NEGOTIATION TRANSCRIPT`, `reason withheld`, `PUBLIC VERDICT`

## 1:00-1:40: The failure mode that matters
Say: "A public/private firewall: the default transcript contains only public slots, scores, schedules, and accept/reject verdicts. Private windows, notes, and rejection reasons are isolated behind an explicit debug view, and persuasive text cannot change the selected schedule."
Show the relevant section of the report output.

## 1:40-2:20: Proof, not claims
```
python -m pytest tests/ -q
```
Say: "Every test pins an exact expected answer from the problem statement: all pass. The tests map one-to-one to the judging criteria: Coverage, full results and fairness before/after the change; double bookings; unnecessary disclosure; a clear reason for the final compromise."

## 2:20-2:40: Close
Show the README's 60-second verification section and the live demo URL.
Say: "Reproduce everything with two commands; links in the README."
