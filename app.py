"""Streamlit live demo — Who gets the last GPU? (Team Neelabhra08)."""
import contextlib
import io

import streamlit as st

from p05_gpu.report import main as run_report

st.set_page_config(page_title="Who gets the last GPU?", page_icon="🏆")
st.title("Who gets the last GPU?")
st.caption("HackOrbit 2027 · Team Neelabhra08 · Multi-Agent Systems / Negotiation and Fairness")

st.write("**Problem.** Three agents share one GPU across six slots with private constraints. Slot 4 goes offline, then Boreal's checkpoint corrupts mid-negotiation. Renegotiate fairly without exposing private notes.")
st.success("**Verified answer.** Exhaustive optimizer under the lab's lexicographic objective plus privacy-preserving negotiation. Pre-twist: Boreal gets the full run (shortfall tie-break 2 > 1 > 0). Post-twist: Boreal-full would starve Atlas, so coverage wins and the optimum flips to Atlas full {2,3}, Boreal {5}, Cobalt {6}. Negotiated result matches the omniscient benchmark; private notes never leave the agents.")

if st.button("Run full report", type="primary"):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_report()
    st.code(buffer.getvalue(), language="text")

st.info("Verify independently: `python -m pytest tests/ -q` — every test pins an exact expected answer.")
st.text("Judging criteria: Coverage, full results and fairness before/after the change; double bookings; unnecessary disclosure; a clear reason for the final compromise.")
