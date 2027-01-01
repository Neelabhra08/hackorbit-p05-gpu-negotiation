"""Streamlit live demo: Who gets the last GPU? (Team Loopy)."""
import contextlib
import io

import streamlit as st

from p05_gpu.report import main as run_report

st.set_page_config(page_title="Who gets the last GPU?", page_icon="🏆")
st.title("Who gets the last GPU?")
st.caption("HackOrbit 2027 · Team Loopy · Multi-Agent Systems / Negotiation and Fairness")

st.write("**Problem.** Three agents share one GPU across six slots with private constraints. Slot 4 goes offline, then Boreal's checkpoint corrupts mid-negotiation. Renegotiate fairly without exposing private notes.")
st.success("**Verified answer.** Rule-derived options plus coordinator-led negotiation under the lab's lexicographic objective. Each agent's feasible options are derived from its rule (window, consecutive or not, slots already used), never typed by hand. The coordinator proposes schedules in priority order and each agent answers only accept or reject: the first unanimous schedule is the optimum and matches the omniscient benchmark (pre-twist score (3,2,3): Atlas full {2}, Boreal full {3,5}; post-twist (3,2,2): Boreal full {2,3}, Cobalt full {5,6}, Atlas keeps its limited result). Private notes and option lists never leave the agents.")

if st.button("Run full report", type="primary"):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_report()
    st.code(buffer.getvalue(), language="text")

st.info("Verify independently: `python -m pytest tests/ -q`: every test pins an exact expected answer.")
st.text("Judging criteria: Coverage, full results and fairness before/after the change; double bookings; unnecessary disclosure; a clear reason for the final compromise.")
