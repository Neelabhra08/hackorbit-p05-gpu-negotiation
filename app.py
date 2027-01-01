"""Streamlit live demo: Who gets the last GPU? (Team Loopy)."""
import contextlib
import io

import streamlit as st

from p05_gpu.report import main as run_report

st.set_page_config(page_title="Who gets the last GPU?", page_icon="🏆")
st.title("Who gets the last GPU?")
st.caption("HackOrbit 2027 · Team Loopy · Multi-Agent Systems / Negotiation and Fairness")

st.write("**Problem.** Three agents share one GPU across six slots with private constraints. Slot 4 goes offline, then Boreal's checkpoint corrupts mid-negotiation. Renegotiate fairly without exposing private notes.")
st.success("**Verified answer.** Rule-derived private options plus coordinator-led negotiation under the exact lexicographic objective. The coordinator sees typed public proposals and each agent returns a typed accept or reject: the first unanimous schedule matches the omniscient benchmark (pre-twist (3,2,3), post-twist (3,2,2)). The default report is a public-safe transcript; `python -m p05_gpu --debug` separates private constraints and benchmark verification. Public feasibility checks, exhaustive candidate-space tests, and persuasion-independence tests pin the result.")

if st.button("Run full report", type="primary"):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_report()
    st.code(buffer.getvalue(), language="text")

st.info("Verify independently: `python -m pytest tests/ -q`: every test pins an exact expected answer.")
st.text("Judging criteria: Coverage, full results and fairness before/after the change; double bookings; unnecessary disclosure; a clear reason for the final compromise.")
