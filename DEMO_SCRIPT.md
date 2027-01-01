# Demo video script: Who gets the last GPU? (2-3 minutes)

Team Loopy · Track: Multi-Agent Systems / Negotiation and Fairness

## 0:00-0:20: Hook
Say: "Three agents share one GPU across six slots with private constraints. Slot 4 goes offline, then Boreal's checkpoint corrupts mid-negotiation. Renegotiate fairly without exposing private notes. Our system's verified answer: rule-derived options and a coordinator that wins with accept/reject bits only: matching the omniscient benchmark before and after the twist."

## 0:20-1:00: Run the solution
On screen, in the repo root:
```
python -m p05_gpu
```
Point at these lines while they scroll: `ATLAS and BOREAL both get FULL runs`, `BOREAL and COBALT get FULL runs`, `match: True`

## 1:00-1:40: The failure mode that matters
Say: "The twist: Boreal updates its private rule and publishes nothing. The coordinator re-proposes; agents send only accept/reject bits, so the corrupt-checkpoint reason and every option list stay private."
Show the relevant section of the report output.

## 1:40-2:20: Proof, not claims
```
python -m pytest tests/ -q
```
Say: "Every test pins an exact expected answer from the problem statement: all pass. The tests map one-to-one to the judging criteria: Coverage, full results and fairness before/after the change; double bookings; unnecessary disclosure; a clear reason for the final compromise."

## 2:20-2:40: Close
Show the README's 60-second verification section and the live demo URL.
Say: "Reproduce everything with two commands; links in the README."
