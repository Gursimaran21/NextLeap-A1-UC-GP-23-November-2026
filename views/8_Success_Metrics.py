"""Success metrics and guardrails page. Respect docs/constraints.md (C4, C5)."""

from __future__ import annotations

import base64
import json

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
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem;">'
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

    st.subheader("Metric ladder")
    st.info(config.METRIC_DEFINITION)

    metrics = pd.DataFrame([
        {
            "type": "Business metric",
            "metric": "90-day repeat completion rate (eligible anchor customers)",
            "definition": "Share of eligible anchor customers completing another booking in any category within 90 days.",
            "rationale": "Core business outcome; repeat drives NTV.",
            "target": "Directional lift vs baseline (TBD with real data)",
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
            "target": "Directional; baseline TBD with real users",
            "measurement_source": "Intake check snapshot + tool trace.",
        },
        {
            "type": "Leading indicator",
            "metric": "Continuity-loop reuse rate",
            "definition": "% of Step 4 users who add the continuity review cue back to Step 2.",
            "rationale": "Tests whether post-service reflection feeds the next planning cycle.",
            "target": "Directional; baseline TBD with real users",
            "measurement_source": "Continuity check snapshot + tool trace.",
        },
        {
            "type": "Leading indicator",
            "metric": "Local export use",
            "definition": "% of sessions that download a session PDF, care-plan PDF or XLSX/CSV snapshot.",
            "rationale": "Indicates whether private artifacts are useful, without uploading anything.",
            "target": "Directional; baseline TBD with real users",
            "measurement_source": "Anonymous session events; no account linkage.",
        },
        {
            "type": "Leading indicator",
            "metric": "Quick prompt / voice opt-in rate",
            "definition": "% of Step 3 sessions using a Quick prompt or browser voice while typing remains available.",
            "rationale": "Measures low-effort entry without making voice mandatory.",
            "target": "Directional; baseline TBD with real users",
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
            "target": "Directional; baseline TBD with real users",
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
    st.dataframe(metrics, width="stretch", hide_index=True)

    st.subheader("AI performance metrics (R7)")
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
        incorrect_status = f"{audit.get('incorrect_route_pct')}% route mismatches; user feedback still pending"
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
    st.dataframe(ai_metrics, width="stretch", hide_index=True)

    st.subheader("Tool-choice golden tasks (10)")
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
    st.dataframe(golden_tasks, width="stretch", hide_index=True)

    st.subheader("Four-step Insta Talk implementation tasks")
    st.caption("Now included in outputs/audit_results.json. Expected tools/routes match the callable functions in src/insta_talk.py.")
    implementation_tasks = pd.DataFrame([
        {"task": "Guided intake: routine Deep Cleaning answer", "expected_tool": "guided_intake_plan", "expected_route": "CARE_PLAN", "audited": "Yes"},
        {"task": "Guided intake: possible-urgency answer", "expected_tool": "guided_intake_plan", "expected_route": "SEEK_IMMEDIATE_HELP", "audited": "Yes"},
        {"task": "Add a private Step 2 reminder from a spoken timing note", "expected_tool": "insta_talk_planning_cue", "expected_route": "PLAN_CUE", "audited": "Yes"},
        {"task": "Choose 'No service needed right now'", "expected_tool": "route_need", "expected_route": "NO_ACTION (no reminder)", "audited": "Yes"},
        {"task": "Explain why a checked public cue outranks an unrecorded note", "expected_tool": "confidence_v2", "expected_route": "EXPLAIN (score + parts)", "audited": "Yes"},
        {"task": "Complete aftercare and build the continuity review cue", "expected_tool": "continuity_loop", "expected_route": "CONTINUITY", "audited": "Yes"},
    ])
    st.dataframe(implementation_tasks, width="stretch", hide_index=True)

    st.markdown("**Precision/recall of tool choice:** computed below from real deterministic runs of the router against the written task specification.")
    st.code("precision = TP / (TP + FP)\nrecall = TP / (TP + FN)\nReport per tool and macro average.", language="text")

    audit_path = config.OUTPUTS_DIR / "audit_results.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        st.subheader("Computed tool-choice audit (system self-check)")
        st.caption(
            f"Scope: {audit_scope} · Generated: {audit.get('generated_at', 'unknown')} · "
            f"No-action recognition: {audit.get('no_action_recognition_pct')}% on "
            f"{audit.get('n_no_action_tasks', 0)} no-need tasks"
        )
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Tool accuracy", f"{audit.get('tool_accuracy_pct')}%")
        m2.metric("Route accuracy", f"{audit.get('route_accuracy_pct')}%")
        m3.metric("No-action routes", f"{audit.get('no_action_route_pct')}%")
        m4.metric("Incorrect routes", f"{audit.get('incorrect_route_pct')}%")
        audit_rows = pd.DataFrame(audit.get("rows", []))
        if not audit_rows.empty:
            show_cols = [
                c for c in ["task", "scope", "input", "expected_tool", "actual_tool",
                            "expected_route", "actual_route", "tool_evidence"]
                if c in audit_rows.columns
            ]
            st.dataframe(audit_rows[show_cols], width="stretch", hide_index=True)
        per_tool = pd.DataFrame([
            {"tool": k, **v} for k, v in audit.get("per_tool", {}).items()
        ])
        if not per_tool.empty:
            st.dataframe(per_tool, width="stretch", hide_index=True)
        st.caption(audit.get("limitation", ""))
    else:
        st.warning("Run `python -m scripts.audit_tool_choice` to compute real tool-choice metrics.")

    st.subheader("3 anti-nudge guardrails")
    st.markdown(
        """
        1. **Non-UC route rate:** Track % of recommendations that are DIY/local/wait/immediate-help. A healthy system should not push UC for every case.
        2. **No-need rate:** Track % of sessions where the appropriate outcome is no action/wait. System must respect no-need.
        3. **2-week "did I actually need it?" follow-up:** Optional opt-in check (outside MVP transactions) to measure false positives and trust. No booking prompts.
        """
    )
    st.caption(
        "Step 4 now shows a Completed state with Back to Step 1. There is no automatic redirect, booking prompt "
        "or account action."
    )


render()
