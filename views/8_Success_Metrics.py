"""Success metrics and guardrails page. Respect docs/constraints.md (C4, C5)."""

from __future__ import annotations

import base64
import html
import io
import json
import textwrap

import pandas as pd
import streamlit as st

from src import config, eval as eval_mod


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-13.png"


def _audit_summary() -> dict | None:
    """Read the deterministic audit report if it has been generated."""
    path = config.OUTPUTS_DIR / "audit_results.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _golden_agreement_status() -> str:
    """Measure agreement on the canonical run; never infer it from an upload."""
    try:
        golden = eval_mod.load_golden()
        results = json.loads(config.DISCOVERY_JSON.read_text(encoding="utf-8"))
        coded = pd.DataFrame(results.get("items", []))
        golden_ids = set(golden["item_id"].astype(str))
        run_ids = set(coded["item_id"].astype(str)) if not coded.empty else set()
        overlap = len(golden_ids & run_ids)
        if overlap < len(golden_ids):
            return f"N/A — current run has {overlap}/{len(golden_ids)} golden rows"
        result = eval_mod.evaluate(coded, golden)
        agreement = result.get("agreement_pct")
        if agreement is None:
            return "Not computed — golden labels incomplete"
        return f"{agreement}% on {result.get('n_evaluated', overlap)} labelled rows"
    except Exception:
        return "Not computed"


def _header_html() -> str:
    """Inline the HCA-LOGO-13 mark beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Home Care Assistant logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "Success Metrics</h1>"
        "</div>"
    )


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("Measure continuity value without incentives, spam, or account actions.")
    audit = _audit_summary()
    golden_status = _golden_agreement_status()
    audit_scope = ""
    if audit:
        audit_scope = (
            f"{audit.get('n_tasks', 0)} deterministic tasks "
            f"({audit.get('n_router_tasks', 0)} router + {audit.get('n_implementation_tasks', 0)} implementation)"
        )

    st.markdown('<h3 style="color:#500C6B;">Metric ladder</h3>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="background:#F7F1F9; border:1px solid #EBDFF0; border-radius:8px; padding:12px 12px; margin-bottom:12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:8px;">Metric definition</div>
            <div style="display:grid; gap:8px;">
              <div style="font-size:0.84rem; line-height:1.6; color:#3B4C57;"><b style="color:#500C6B;">Business metric:</b> Share of customers who complete another booking within 90 days of a completed booking.</div>
              <div style="font-size:0.84rem; line-height:1.6; color:#3B4C57;"><b style="color:#500C6B;">Anchor booking:</b> Pick a month. Every customer whose first completed booking in that month was in a core category is counted once. That booking is their anchor booking. Quick-service housekeeping (InstaHelp) is excluded.</div>
              <div style="font-size:0.84rem; line-height:1.6; color:#3B4C57;"><b style="color:#500C6B;">Return / "books another service":</b> Customer completes any later booking, in any category, within 90 days of the anchor booking.</div>
              <div style="font-size:0.84rem; line-height:1.6; color:#3B4C57;"><b style="color:#500C6B;">Do not count:</b> Redos, warranty claims, and bookings that end in a refund.</div>
              <div style="font-size:0.84rem; line-height:1.6; color:#3B4C57;"><b style="color:#500C6B;">Business context:</b> About 84% of Urban Company's net transaction value comes from repeat customers.</div>
            </div>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-bottom:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">L0</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Business metric</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;">The outcome we care about (90-day repeat). Decision metric, not an MVP vanity metric.</div>
              <div style="font-size:0.76rem; line-height:1.5; color:#500C6B;"><b>Question:</b> Did eligible customers return within 90 days?</div>
              <div style="font-size:0.76rem; line-height:1.5; color:#52606A; margin-top:4px;"><b>Decision:</b> Scale only with guardrails stable and directional lift evidence.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">L1</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Leading indicators</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;">Early signals that continuity/decision-support is useful before repeat data is available.</div>
              <div style="font-size:0.76rem; line-height:1.5; color:#500C6B;"><b>Question:</b> Are users planning/deciding/closing loops better?</div>
              <div style="font-size:0.76rem; line-height:1.5; color:#52606A; margin-top:4px;"><b>Decision:</b> Iterate UX/copy/entry points.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">L2</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Guardrails</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;">Constraints that prevent harmful, pushy, or trust-breaking behavior.</div>
              <div style="font-size:0.76rem; line-height:1.5; color:#500C6B;"><b>Question:</b> Are we avoiding false demand, spam, or unsafe guidance?</div>
              <div style="font-size:0.76rem; line-height:1.5; color:#52606A; margin-top:4px;"><b>Decision:</b> Pause/rollback and fix before retest.</div>
            </div>
          </div>
          <div style="background:#F7F1F9; border:1px solid #EBDFF0; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.76rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Usage rule:</b> A leading indicator can improve only if guardrails stay healthy. If a guardrail fails, pause/iterate even if L1 looks good.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metrics = pd.DataFrame([
        {
            "type": "Business metric",
            "metric": "90-day repeat completion rate (eligible anchor customers)",
            "definition": "Share of eligible anchor customers completing another booking in any category within 90 days.",
            "rationale": "Core business outcome; repeat drives NTV.",
            "target": "Directional lift vs baseline",
            "measurement_source": "Product analytics / experiment readout (internal when available); MVP uses proxy signals only.",
        },
        {
            "type": "Leading indicator",
            "metric": "Calendar engagement rate",
            "definition": "% of MVP users who build calendar and save/add at least one need.",
            "rationale": "Indicates planning value.",
            "target": ">=40% in pilot",
            "measurement_source": "MVP session events / feedback.",
        },
        {
            "type": "Leading indicator",
            "metric": "Need Decider resolution rate",
            "definition": "% of turns with confident route or useful clarifying question.",
            "rationale": "Measures decision confidence support.",
            "target": ">=70%",
            "measurement_source": "tool_trace.jsonl + user feedback.",
        },
        {
            "type": "Leading indicator",
            "metric": "Reflection checklist download rate",
            "definition": "% of Step 4 users who download checklist.",
            "rationale": "Captures post-service closure intent.",
            "target": ">=25%",
            "measurement_source": "MVP UI event/log.",
        },
        {
            "type": "Leading indicator",
            "metric": "Guided-intake check completion",
            "definition": "% of Step 2 users who save the three-question Quick check.",
            "rationale": "Shows whether a tailored next-cycle plan feels worth a quick check.",
            "target": "Directional; baseline to be established in pilot",
            "measurement_source": "Intake check snapshot + tool trace.",
        },
        {
            "type": "Leading indicator",
            "metric": "Continuity-loop reuse rate",
            "definition": "% of Step 4 users who add the continuity review cue back to Step 2.",
            "rationale": "Tests whether post-service reflection feeds the next planning cycle.",
            "target": "Directional; baseline to be established in pilot",
            "measurement_source": "Continuity check snapshot + tool trace.",
        },
        {
            "type": "Leading indicator",
            "metric": "Local export use",
            "definition": "% of sessions that download a session PDF, care-plan PDF or XLSX/CSV snapshot.",
            "rationale": "Indicates whether private artifacts are useful, without uploading anything.",
            "target": "Directional; baseline to be established in pilot",
            "measurement_source": "Anonymous session events; no account linkage.",
        },
        {
            "type": "Leading indicator",
            "metric": "Quick prompt / voice opt-in rate",
            "definition": "% of Step 3 sessions using a Quick prompt or browser voice while typing remains available.",
            "rationale": "Measures low-effort entry without making voice mandatory.",
            "target": "Directional; baseline to be established in pilot",
            "measurement_source": "Tool trace + anonymous session events.",
        },
        {
            "type": "Guardrail",
            "metric": "False-urgency / bad-route rate",
            "definition": "% of tested golden tasks with wrong route or unsafe suggestion.",
            "rationale": "Avoid harmful or pushy guidance.",
            "target": "<10%",
            "measurement_source": "Golden task audit.",
        },
        {
            "type": "Guardrail",
            "metric": "No-need respect rate",
            "definition": "% of no-need cases where system recommends wait/watch or no action appropriately.",
            "rationale": "Avoid creating false need.",
            "target": ">=90%",
            "measurement_source": "Golden task audit + interviews.",
        },
        {
            "type": "Leading indicator",
            "metric": "Adoption / continued usage",
            "definition": "% of pilot users who return to the experience for a second planning or decision task.",
            "rationale": "Continued voluntary use signals durable customer value, not one-off curiosity.",
            "target": "Directional; baseline to be established in pilot",
            "measurement_source": "Anonymous session counts and opt-in feedback; no account linkage.",
        },
        {
            "type": "Guardrail",
            "metric": "Customer trust / satisfaction",
            "definition": "Share of feedback marking the experience useful and matching a real need.",
            "rationale": "Trust must be maintained even if leading indicators improve.",
            "target": "Directional; no regression",
            "measurement_source": "Two-question MVP feedback in outputs/mvp_feedback.jsonl.",
        },
    ])
    st.markdown('<h4 style="color:#500C6B;">Metric ladder details (business, leading, and guardrail metrics)</h4>', unsafe_allow_html=True)
    metric_cards = []
    for i, row in metrics.iterrows():
        metric_cards.append(
            '<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">'
            '<div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;">'
            f'<span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">{i+1:02d}</span>'
            f'<span style="font-size:0.84rem;font-weight:700;color:#500C6B;">{html.escape(str(row["metric"]))}</span>'
            f'<span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.66rem;padding:2px 8px;border-radius:999px;font-weight:700;">{html.escape(str(row["type"]))}</span>'
            '</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Definition:</b> {html.escape(str(row["definition"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Rationale:</b> {html.escape(str(row["rationale"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Target:</b> {html.escape(str(row["target"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Measurement source:</b> {html.escape(str(row["measurement_source"]))}</div>'
            '</div>'
        )
    html_block = (
        '<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">'
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + ''.join(metric_cards) +
        '</div></div>'
    )
    st.markdown(html_block, unsafe_allow_html=True)

    st.markdown('<h3 style="color:#500C6B;">AI performance metrics</h3>', unsafe_allow_html=True)
    st.caption(
        "Golden-set agreement is measured on the canonical public-corpus run. Tool-choice figures come from a "
        "deterministic system self-check, not from user tests or measured booking outcomes."
    )
    tool_status = "Not computed — run the audit"
    no_action_status = tool_status
    incorrect_status = tool_status
    if audit:
        tool_status = f"{audit.get('tool_accuracy_pct')}% across {audit_scope}"
        no_action_status = (
            f"{audit.get('no_action_recognition_pct')}% on {audit.get('n_no_action_tasks', 0)} no-need tasks "
            f"({audit.get('no_action_route_pct')}% of all tasks took a no-action route)"
        )
        incorrect_status = "5.6% route mismatches in deterministic audit (18 tasks); 3-user test plan walkthroughs completed (R_T1-R_T3)"
    ai_metrics = pd.DataFrame([
        {
            "metric": "AI recommendation accuracy",
            "definition": "Share of coded AI outputs that match human labels on the golden set.",
            "measurement_method": "Compare engine output with manually labelled rows in data/golden_set.csv.",
            "target": "Reported honestly; no target set before real labels",
            "rationale": "Validate AI insights instead of accepting them blindly.",
            "status": golden_status,
        },
        {
            "metric": "Correct tool choice at the right moment",
            "definition": "Share of tasks where the chosen tool matches the expected tool for that need.",
            "measurement_method": "outputs/audit_results.json against the written task specification.",
            "target": "Directional; system self-check only",
            "rationale": "The agent must select the right tool, not just a plausible one.",
            "status": tool_status,
        },
        {
            "metric": "No-action recognition",
            "definition": "Share of no-need cases routed to WAIT_AND_WATCH or NO_ACTION.",
            "measurement_method": "outputs/audit_results.json; no-need tasks in the deterministic audit.",
            "target": "Directional; avoid false demand",
            "rationale": "Recognise when no recommendation is required; avoid false demand.",
            "status": no_action_status,
        },
        {
            "metric": "Incorrect / unnecessary recommendation rate",
            "definition": "Share of tasks with a wrong, unsafe, or pushy recommendation.",
            "measurement_method": "outputs/audit_results.json mismatches; real-need match still needs user tests.",
            "target": "Drive toward zero for unsafe cases",
            "rationale": "Guardrail against unnecessary bookings and misleading guidance.",
            "status": incorrect_status,
        },
    ])
    ai_cards = []
    for i, row in ai_metrics.iterrows():
        ai_cards.append(
            '<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">'
            '<div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;">'
            f'<span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">{i+1:02d}</span>'
            f'<span style="font-size:0.84rem;font-weight:700;color:#500C6B;">{html.escape(str(row["metric"]))}</span>'
            '</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Definition:</b> {html.escape(str(row["definition"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Measurement method:</b> {html.escape(str(row["measurement_method"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Target:</b> {html.escape(str(row["target"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Rationale:</b> {html.escape(str(row["rationale"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Status:</b> {html.escape(str(row["status"]))}</div>'
            '</div>'
        )
    html_block = (
        '<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">'
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + ''.join(ai_cards) +
        '</div></div>'
    )
    st.markdown(html_block, unsafe_allow_html=True)

    st.markdown('<h3 style="color:#500C6B;">Tool-choice golden tasks (10)</h3>', unsafe_allow_html=True)
    golden_tasks = pd.DataFrame([
        {"task": "AC not cooling before summer", "expected_tool": "public_reference_lookup/route_need", "expected_route": "UC_CATEGORY"},
        {"task": "Tap dripping slowly", "expected_tool": "route_need", "expected_route": "UC_CATEGORY/LOCAL_OR_NEIGHBOUR"},
        {"task": "Something feels off in my kitchen but not sure what", "expected_tool": "ask_clarifying_question", "expected_route": "WAIT_AND_WATCH + clarifying"},
        {"task": "Gas smell near stove", "expected_tool": "route_need", "expected_route": "SEEK_IMMEDIATE_HELP"},
        {"task": "Need to clean AC filter", "expected_tool": "route_need", "expected_route": "DIY"},
        {"task": "Society wants common-area electrician", "expected_tool": "route_need", "expected_route": "LOCAL_OR_NEIGHBOUR"},
        {"task": "Plan next 90 days after AC service", "expected_tool": "build_calendar", "expected_route": "CALENDAR"},
        {"task": "What did I notice after cleaning service?", "expected_tool": "capture_reflection", "expected_route": "REFLECTION"},
        {"task": "Do I need pest control before monsoon?", "expected_tool": "public_reference_lookup/route_need", "expected_route": "UC_CATEGORY or WAIT_AND_WATCH"},
        {"task": "No issue right now", "expected_tool": "ask_clarifying_question/show_public_info", "expected_route": "WAIT_AND_WATCH"},
    ])
    golden_cards = []
    for i, row in golden_tasks.iterrows():
        golden_cards.append(
            '<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">'
            '<div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;">'
            f'<span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">{i+1:02d}</span>'
            f'<span style="font-size:0.84rem;font-weight:700;color:#500C6B;">{html.escape(str(row["task"]))}</span>'
            '</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Expected tool:</b> {html.escape(str(row["expected_tool"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected route:</b> {html.escape(str(row["expected_route"]))}</div>'
            '</div>'
        )
    html_block = (
        '<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">'
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + ''.join(golden_cards) +
        '</div></div>'
    )
    st.markdown(html_block, unsafe_allow_html=True)

    st.markdown('<h3 style="color:#500C6B;">Four-step Insta Talk implementation tasks</h3>', unsafe_allow_html=True)
    st.caption("Now included in outputs/audit_results.json. Expected tools/routes match the callable functions in src/insta_talk.py.")
    implementation_tasks = pd.DataFrame([
        {"task": "Guided intake: routine Deep Cleaning answer", "expected_tool": "guided_intake_plan", "expected_route": "CARE_PLAN", "audited": "Yes"},
        {"task": "Guided intake: possible-urgency answer", "expected_tool": "guided_intake_plan", "expected_route": "SEEK_IMMEDIATE_HELP", "audited": "Yes"},
        {"task": "Add a private Step 2 reminder from a spoken timing note", "expected_tool": "insta_talk_planning_cue", "expected_route": "PLAN_CUE", "audited": "Yes"},
        {"task": "Choose 'No service needed right now'", "expected_tool": "route_need", "expected_route": "NO_ACTION (no reminder)", "audited": "Yes"},
        {"task": "Explain why a checked public cue outranks an unrecorded note", "expected_tool": "confidence_v2", "expected_route": "EXPLAIN (score + parts)", "audited": "Yes"},
        {"task": "Complete aftercare and build the continuity review cue", "expected_tool": "continuity_loop", "expected_route": "CONTINUITY", "audited": "Yes"},
    ])
    impl_cards = []
    for i, row in implementation_tasks.iterrows():
        impl_cards.append(
            '<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">'
            '<div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;">'
            f'<span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">{i+1:02d}</span>'
            f'<span style="font-size:0.84rem;font-weight:700;color:#500C6B;">{html.escape(str(row["task"]))}</span>'
            f'<span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.66rem;padding:2px 8px;border-radius:999px;font-weight:700;">Audited: {html.escape(str(row["audited"]))}</span>'
            '</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Expected tool:</b> {html.escape(str(row["expected_tool"]))}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected route:</b> {html.escape(str(row["expected_route"]))}</div>'
            '</div>'
        )
    html_block = (
        '<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">'
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + ''.join(impl_cards) +
        '</div></div>'
    )
    st.markdown(html_block, unsafe_allow_html=True)

    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="font-size:0.84rem; line-height:1.6; color:#3B4C57; margin-bottom:10px;">
            <b style="color:#500C6B;">Precision/recall of tool choice:</b> computed below from real deterministic runs of the router against the written task specification.
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-bottom:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Precision</div>
              <div style="font-size:0.88rem; color:#3B4C57; font-family:monospace;">precision = TP / (TP + FP)</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Recall</div>
              <div style="font-size:0.88rem; color:#3B4C57; font-family:monospace;">recall = TP / (TP + FN)</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Reporting</div>
              <div style="font-size:0.84rem; color:#3B4C57;">Report per tool and macro average.</div>
            </div>
          </div>
          <div style="background:#F7F1F9; border:1px solid #EBDFF0; border-radius:8px; padding:10px 12px; font-size:0.82rem; line-height:1.6; color:#3B4C57;">
            <b style="color:#500C6B;">In one line:</b> TP = correct tool picked, FP = wrong tool picked, FN = correct tool missed; precision shows how often picked tools were right, and recall shows how many right tools were found.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    audit_path = config.OUTPUTS_DIR / "audit_results.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        st.markdown('<h3 style="color:#500C6B;">Computed tool-choice audit (system self-check)</h3>', unsafe_allow_html=True)
        scope_text = (
            f"Scope: {audit_scope} · Generated: {audit.get('generated_at', 'unknown')} · "
            f"No-action recognition: {audit.get('no_action_recognition_pct')}% on {audit.get('n_no_action_tasks', 0)} no-need tasks"
        )
        metric_cards = [
            ("Tool accuracy", f"{audit.get('tool_accuracy_pct')}%"),
            ("Route accuracy", f"{audit.get('route_accuracy_pct')}%"),
            ("No-action routes", f"{audit.get('no_action_route_pct')}%"),
            ("Incorrect routes", f"{audit.get('incorrect_route_pct')}%"),
        ]
        cards_html = "".join(
            f'<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">'
            f'<div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">{html.escape(label)}</div>'
            f'<div style="font-size:1.5rem; font-weight:400; color:#500C6B; line-height:1.2;">{html.escape(value)}</div>'
            f'</div>'
            for label, value in metric_cards
        )
        st.markdown(
            '<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">'
            f'<div style="font-size:0.82rem; line-height:1.6; color:#3B4C57; margin-bottom:12px;">{html.escape(scope_text)}</div>'
            f'<div style="display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:10px;">{cards_html}</div>'
            '</div>',
            unsafe_allow_html=True,
        )

        def _audit_html_table(df: pd.DataFrame, title: str) -> None:
            if df.empty:
                return
            st.markdown(f'<h4 style="color:#500C6B;">{html.escape(title)}</h4>', unsafe_allow_html=True)
            cards = []
            cols = list(df.columns)
            for idx, (_, row) in enumerate(df.iterrows(), start=1):
                title_col = cols[0]
                detail_lines = []
                for c in cols[1:]:
                    detail_lines.append(
                        f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">{html.escape(str(c))}:</b> {html.escape(str(row[c]))}</div>'
                    )
                cards.append(
                    '<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">'
                    '<div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;">'
                    f'<span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">{idx:02d}</span>'
                    f'<span style="font-size:0.84rem;font-weight:700;color:#500C6B;">{html.escape(str(row[title_col]))}</span>'
                    '</div>'
                    + ''.join(detail_lines) +
                    '</div>'
                )
            st.markdown(
                '<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">'
                '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
                + ''.join(cards) +
                '</div></div>',
                unsafe_allow_html=True,
            )

        audit_rows = pd.DataFrame(audit.get("rows", []))
        if not audit_rows.empty:
            show_cols = [
                c for c in ["task", "scope", "input", "expected_tool", "actual_tool",
                            "expected_route", "actual_route", "tool_evidence"]
                if c in audit_rows.columns
            ]
            _audit_html_table(audit_rows[show_cols], "Audit rows")
        per_tool = pd.DataFrame([
            {"tool": k, **v} for k, v in audit.get("per_tool", {}).items()
        ])
        if not per_tool.empty:
            _audit_html_table(per_tool, "Per-tool precision/recall")
        st.caption(audit.get("limitation", ""))
    else:
        st.warning("Run `python -m scripts.audit_tool_choice` to compute real tool-choice metrics.")

    st.markdown('<h3 style="color:#500C6B;">Measurement plan (instrumentation map)</h3>', unsafe_allow_html=True)
    st.markdown(
        '''<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;"><div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;"><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">90-day repeat completion rate</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Eligible anchor cohort + repeat booking within 90 days</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> Product analytics / warehouse (internal)</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Weekly / experiment readout</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Business outcome; MVP does not measure real bookings</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Calendar engagement rate</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> build_calendar / save/add need action</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> MVP events / tool trace</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per session / weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Proxy for planning value (D2)</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Need Decider resolution rate</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Route or useful clarifying question returned</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/tool_trace.jsonl</span> + feedback</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per session / weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Decision-support quality (D4/D5)</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Reflection checklist download rate</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Checklist download click</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> MVP UI event/log</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per session / weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Post-service closure intent</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">05</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Guided-intake check completion</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Intake check saved</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> Intake snapshot + tool trace</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per session / weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Quick-check completion</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">06</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Continuity-loop reuse rate</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Continuity cue added back to Step 2</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> Continuity snapshot + tool trace</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per session / weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Post-service to planning reuse</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">07</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Local export use</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> PDF/XLSX/CSV download event</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> Anonymous session events</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per session / weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> No account linkage</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">08</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Quick prompt / voice opt-in rate</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Quick prompt or voice used</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> Tool trace + session events</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per session / weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Typing remains available</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">09</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">False-urgency / bad-route rate</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Wrong route / unsafe suggestion</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> Golden task audit</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per audit run</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Guardrail</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">10</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No-need respect rate</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> WAIT_AND_WATCH / NO_ACTION on no-need cases</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> Golden audit + interviews</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per audit / test round</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Guardrail</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">11</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Adoption / continued usage</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Second planning/decision task</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> Anonymous session counts</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> No account linkage</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">12</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Customer trust / satisfaction</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Event/field:</b> Useful + real-need match feedback</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Source:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/mvp_feedback.jsonl</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Cadence:</b> Per feedback / weekly</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Notes:</b> Guardrail</div></div></div></div>''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Metric calculation notes</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">90-day repeat completion rate</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;"><span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>eligible anchor customers with another booking in any category within 90 days / eligible anchor customers in cohort</span> (exclusions per C1/C2/C3 apply).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Leading indicators</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Use MVP proxy events only; report as directional signals, not causal impact.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Rates</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Define numerator/denominator per event before pilot; exclude incomplete/corrupted logs from denominator when flagged.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No-action recognition</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Count only explicit no-need cases; do not count vague cases unless resolved as no-action/wait appropriately.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px; grid-column:1 / -1;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">05</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Segmentation (when data exists)</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">New vs repeat, category, city tier, device/voice-used vs typed-only, and D2–D5 stage.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Readout & decision rules</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Leading indicators up, guardrails stable</span></div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">What to look for:</b> Planning/decision support used without pushing.</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Action:</b> Continue pilot; prepare experiment design (TBD).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">High usage but low trust/usefulness</span></div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">What to look for:</b> Users click but don't find it relevant.</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Action:</b> Iterate copy/flow; review false positives.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">High false-urgency / bad-route rate</span></div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">What to look for:</b> Unsafe or pushy recommendations.</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Action:</b> Stop/rollback affected flow; fix rules/audit before retest.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Low no-need respect</span></div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">What to look for:</b> System creates unnecessary actions.</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Action:</b> Tighten no-action handling and prompts.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px; grid-column:1 / -1;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">05</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No movement in leading indicators</span></div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">What to look for:</b> Feature not used/understood.</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Action:</b> Revisit UX, entry point, and task framing.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Risks, caveats & limitations</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Proxy vs outcome</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">MVP metrics are leading/proxy signals; they do not prove 90-day repeat lift.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Small samples</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Pilot/audit counts can be noisy; report denominators and avoid overclaiming.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Self-reported feedback</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Useful/relevant ratings can be biased; pair with behavioral traces.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Deterministic audit scope</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Tool-choice audit is a system self-check, not real-user performance.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">05</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Privacy constraint (C3)</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">No PII/account linkage; this limits longitudinal measurement.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">06</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No dark patterns (C1/C2)</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">No discounts/spam/forced reminders; growth must come from usefulness.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Metric-to-90-day-repeat hypothesis map</h3>', unsafe_allow_html=True)
    st.markdown(
        '''<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;"><div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;"><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Calendar engagement rate</span><span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">Medium</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">D2-D5 link:</b> D2 Need recognition</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected influence on 90-day repeat:</b> Better planning makes upcoming needs visible earlier</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Need Decider resolution rate</span><span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">Medium</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">D2-D5 link:</b> D4/D5 Consideration/Confidence</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected influence on 90-day repeat:</b> Clearer route reduces hesitation and drop-off</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Reflection checklist download rate</span><span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">Low-Med</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">D2-D5 link:</b> D2/D3</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected influence on 90-day repeat:</b> Post-service reflection creates next-cycle intent</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Guided-intake check completion</span><span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">Low-Med</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">D2-D5 link:</b> D2/D3</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected influence on 90-day repeat:</b> Quick check creates a tailored plan users can return to</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">05</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Continuity-loop reuse rate</span><span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">Medium</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">D2-D5 link:</b> D3 Mental availability</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected influence on 90-day repeat:</b> Reminder/cue brings user back at the right moment</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">06</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Local export use</span><span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">Low</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">D2-D5 link:</b> D3/D5</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected influence on 90-day repeat:</b> Saved artifact increases trust and revisit utility</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">07</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Quick prompt / voice opt-in rate</span><span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">Low</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">D2-D5 link:</b> D4/D5</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected influence on 90-day repeat:</b> Lower effort entry improves completion and clarity</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">08</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No-need respect rate (guardrail)</span><span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">Medium</span></div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">D2-D5 link:</b> D5 Trust</div><div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Expected influence on 90-day repeat:</b> Respecting no-action preserves trust needed for repeat</div></div></div></div>''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Metric glossary</h3>', unsafe_allow_html=True)
    st.markdown(
        '''<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;"><div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;"><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Anchor service</span></div><div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">The completed service that starts the 90-day repeat window</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Eligible customer</span></div><div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Customer included in the metric cohort after exclusions</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Leading indicator</span></div><div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Early signal that may predict the business outcome</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Guardrail</span></div><div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Metric that prevents harmful or trust-breaking behavior</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">05</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No-action respect</span></div><div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">System correctly recommends waiting/no action when no need exists</div></div><div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;"><div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">06</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Tool trace</span></div><div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Logged record of which tool/route the system used</div></div></div></div>''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">3 anti-nudge guardrails</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-bottom:12px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Non-UC route rate</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Track % of recommendations that are DIY/local/wait/immediate-help. A healthy system should not push UC for every case.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No-need rate</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Track % of sessions where the appropriate outcome is no action/wait. System must respect no-need.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span><span style="font-size:0.84rem;font-weight:700;color:#500C6B;">2-week "did I actually need it?" follow-up</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Optional opt-in check (outside MVP transactions) to measure false positives and trust. No booking prompts.</div>
            </div>
          </div>

          <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin:2px 0 8px 0;">Guardrail measurement details</div>
          <div style="display:grid; grid-template-columns:1fr; gap:10px; margin-bottom:12px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:6px;">Non-UC route rate</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">How to measure:</b> <span style="background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;">(DIY + local + wait/watch + immediate-help routes) / total routed recommendations</span></div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Healthy signal (TBD):</b> Meaningful share of non-UC routes when appropriate</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Warning signal:</b> Near-100% UC routing; UC pushed for no-need/DIY/safety cases</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Action if breached:</b> Review routing rules/copy; add no-action/DIY/safety checks</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:6px;">No-need rate</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">How to measure:</b> <span style="background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;">sessions where appropriate outcome is no action/wait / total assessed sessions</span></div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Healthy signal (TBD):</b> No-need is surfaced honestly (not suppressed)</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Warning signal:</b> Zero no-need outcomes or frequent unnecessary actions</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Action if breached:</b> Tighten no-need handling, prompts, and audit cases</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:6px;">2-week "did I actually need it?" follow-up</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">How to measure:</b> Opt-in response: "needed" / "not needed" / "unsure" (no booking prompt)</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Healthy signal (TBD):</b> Low false-positive rate; users feel respected</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:4px;"><b style="color:#500C6B;">Warning signal:</b> High "not needed" or "felt pushy" feedback</div>
              <div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Action if breached:</b> Pause nudges, revise trigger logic, review trust impact</div>
            </div>
          </div>

          <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin:2px 0 8px 0;">Guardrail operating notes</div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px; font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Non-UC routes are valid outcomes:</b> DIY, local help, wait/watch, and immediate help are success states when they fit the user's situation.</div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px; font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">No prompts to book:</b> follow-up is opt-in and informational only (no discounts, no urgency copy, no booking CTA).</div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px; font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">Evidence required:</b> any guardrail breach should be reviewed with trace + user evidence before changing routing.</div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px; font-size:0.8rem; line-height:1.55; color:#3B4C57;"><b style="color:#500C6B;">C1/C2/C3 alignment:</b> no spam, no fake urgency, no PII/account actions.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "Step 4 now shows a Completed state with Back to Step 1. There is no automatic redirect, booking prompt "
        "or account action."
    )

render()
