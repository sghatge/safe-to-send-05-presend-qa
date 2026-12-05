"""Streamlit interface for the Safe to Send pre-send QA engine.

Uses synthetic examples and the existing deterministic QA rules.
It does not connect to Adobe Campaign or execute sends.
"""
from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime
import pandas as pd
import streamlit as st

from presend_qa import run

ROOT = Path(__file__).parent
EXAMPLES = ROOT / "examples" / "deliveries.json"

st.set_page_config(page_title="Safe to Send | Campaign QA", page_icon="🛡️", layout="wide")
st.title("🛡️ Safe to Send — Campaign QA")
st.caption("Interactive pre-send validation · Deterministic checks · Synthetic demonstration data")
st.warning(
    "Portfolio prototype only. No Adobe Campaign connection, no campaign activation, "
    "and no send authorization. Use synthetic or explicitly approved non-sensitive data."
)

@st.cache_data
def load_examples():
    with EXAMPLES.open(encoding="utf-8") as f:
        return json.load(f)

examples = load_examples()
markets = {f"{d['market']} · {d['id']}": d for d in examples}

with st.sidebar:
    st.header("QA workspace")
    mode = st.radio("Assessment mode", ["Run synthetic market pack", "Inspect one scenario", "Build a test scenario"])
    st.divider()
    st.caption("Engine: presend_qa.py")
    st.caption("Rules: 8 blocking checks + 1 warning check")

def assess(deliveries):
    results = [run(d) for d in deliveries]
    rows = []
    for result in results:
        for item in result["results"]:
            rows.append({
                "Market": result["market"],
                "Delivery": result["delivery"],
                "Check": item["check"].replace("_", " ").title(),
                "Outcome": "PASS" if item["ok"] else ("BLOCK" if item["level"] == "error" else "WARNING"),
                "Severity": item["level"].upper(),
                "Finding": item["message"],
            })
    return results, pd.DataFrame(rows)

def render_results(deliveries):
    results, frame = assess(deliveries)
    total = len(results)
    blocked = sum(r["verdict"] == "BLOCK" for r in results)
    passed = total - blocked
    checks_passed = int((frame["Outcome"] == "PASS").sum())
    check_total = len(frame)
    warning_count = int((frame["Outcome"] == "WARNING").sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Deliveries assessed", total)
    c2.metric("Blocked deliveries", blocked)
    c3.metric("Warnings", warning_count)
    c4.metric("Checks passed", f"{checks_passed}/{check_total}")
    if blocked:
        st.error(f"{blocked} of {total} delivery assessment(s) are BLOCKED. Resolve blocking findings and rerun QA.")
    else:
        st.success(f"All {passed} delivery assessment(s) passed the configured blocking checks.")
    st.dataframe(frame, use_container_width=True, hide_index=True)
    failed = frame[frame["Outcome"] != "PASS"]
    if not failed.empty:
        st.subheader("Findings requiring action")
        st.dataframe(failed, use_container_width=True, hide_index=True)
    payload = {
        "tool": "Safe to Send — Campaign QA",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "assessment_count": total,
        "blocked_count": blocked,
        "warning_count": warning_count,
        "human_approval_required": True,
        "assessments": results,
        "disclaimer": "A PASS is not send authorization. Follow approved SOPs and human approval gates."
    }
    st.download_button(
        "⬇️ Download assessment JSON",
        data=json.dumps(payload, indent=2, ensure_ascii=False),
        file_name="safe_to_send_qa_report.json",
        mime="application/json",
        use_container_width=True,
    )
    st.download_button(
        "⬇️ Download findings CSV",
        data=frame.to_csv(index=False).encode("utf-8"),
        file_name="safe_to_send_qa_findings.csv",
        mime="text/csv",
        use_container_width=True,
    )

if mode == "Run synthetic market pack":
    st.subheader("Synthetic market pack")
    st.write("Five illustrative market scenarios exercise the existing pre-send rules.")
    st.dataframe(
        pd.DataFrame([{"Market": d["market"], "Delivery": d["id"], "Subject": d["subject"]} for d in examples]),
        use_container_width=True, hide_index=True
    )
    if st.button("Run all synthetic QA checks", type="primary", use_container_width=True):
        render_results(examples)

elif mode == "Inspect one scenario":
    label = st.selectbox("Select a synthetic delivery", list(markets.keys()))
    delivery = markets[label]
    st.write(f"**Market:** {delivery['market']}  ·  **Delivery:** {delivery['id']}")
    with st.expander("View synthetic input payload"):
        st.json(delivery)
    if st.button("Assess selected delivery", type="primary", use_container_width=True):
        render_results([delivery])

else:
    st.subheader("Build a controlled test scenario")
    st.caption("All values remain in this session; use synthetic test values only.")
    with st.form("scenario_form"):
        col1, col2 = st.columns(2)
        with col1:
            delivery_id = st.text_input("Delivery ID", "DEMO-NEW-01")
            market = st.text_input("Market code", "HR").upper()
            subject = st.text_input("Subject", "Example campaign — 20% offer")
            send_time = st.text_input("Local send time (HH:MM)", "10:00")
            typology = st.selectbox("Typology", ["marketing", "transactional", "none"])
        with col2:
            proof = st.text_input("Proof approved by (synthetic approver)", "demo.approver")
            seed = st.text_input("Seed address (synthetic)", "seed@example.test")
            consent = st.checkbox("Marketing consent filter applied", True)
            unsubscribe = st.checkbox("Unsubscribe link present", True)
            legal_footer = st.checkbox("Market legal footer present", True)
        html = (
            '<p>Example content</p>'
            + ('<a href="https://example.test/unsubscribe">Unsubscribe</a>' if unsubscribe else '')
            + ('<div id="legal-footer">Synthetic legal footer</div>' if legal_footer else '')
        )
        if market not in ("IE",) and st.checkbox("Include English-style price format (€1,299.00)", False):
            html += "<p>€1,299.00</p>"
        submitted = st.form_submit_button("Assess custom scenario", type="primary", use_container_width=True)
    if submitted:
        delivery = {
            "id": delivery_id or "UNNAMED",
            "market": market or "XX",
            "subject": subject,
            "html": html,
            "audience_filters": ["marketing_optin"] if consent else [],
            "proof_approved_by": proof,
            "send_local_time": send_time,
            "typology": typology,
            "seed_list": [seed] if seed else [],
        }
        render_results([delivery])

st.divider()
st.markdown("**Governance boundary:** This tool provides deterministic decision support. A PASS means configured checks passed; it never means a campaign is approved to send. Human review, local market policy and authorized operational controls remain mandatory.")
st.caption("Independent portfolio project · Synthetic data · Not affiliated with Adobe or any employer/client.")
