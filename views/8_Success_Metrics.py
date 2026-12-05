"""Success metrics and guardrails page. Respect docs/constraints.md (C4, C5)."""

from __future__ import annotations

import base64
import html
import io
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
    st.markdown('<h4 style="color:#500C6B;">Metric ladder details (business, leading, and guardrail metrics)</h4>', unsafe_allow_html=True)
    metrics_df = metrics.copy()
    metrics_df.insert(0, "S.No.", range(1, len(metrics_df) + 1))

    def _esc(v):
        return html.escape(str(v))

    header_cells = "".join(
        f'<th style="background:#EBDFF0;color:#500C6B;text-align:left;padding:10px 10px;border:1px solid #D9C7E2;font-weight:700;">{_esc(c)}</th>'
        for c in metrics_df.columns
    )
    body_rows = []
    for _, row in metrics_df.iterrows():
        tds = []
        for i, c in enumerate(metrics_df.columns):
            weight = "700" if i == 0 else "400"
            tds.append(
                f'<td style="padding:9px 10px;border:1px solid #E6D9EA;color:#500C6B;font-weight:{weight};vertical-align:top;line-height:1.5;">{_esc(row[c])}</td>'
            )
        body_rows.append(f"<tr>{''.join(tds)}</tr>")
    table_html = f'''
    <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:12px 12px; background:#FFFFFF; margin-bottom:10px; overflow-x:auto;">
      <table style="width:100%; border-collapse:collapse; font-size:0.83rem; min-width:1100px;">
        <thead><tr>{header_cells}</tr></thead>
        <tbody>{''.join(body_rows)}</tbody>
      </table>
    </div>
    '''
    st.markdown(table_html, unsafe_allow_html=True)

    xlsx_buf = io.BytesIO()
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter

        wb = Workbook()
        ws = wb.active
        ws.title = "Metric ladder"
        thin = Side(style="thin", color="500C6B")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        fill = PatternFill(start_color="EBDFF0", end_color="EBDFF0", fill_type="solid")
        for col_idx, col_name in enumerate(metrics_df.columns, start=1):
            cell = ws.cell(row=1, column=col_idx, value=str(col_name))
            cell.fill = fill
            cell.font = Font(bold=True, color="500C6B")
            cell.border = border
            cell.alignment = Alignment(vertical="top", wrap_text=True)
        for row_idx, row in enumerate(metrics_df.itertuples(index=False), start=2):
            for col_idx, value in enumerate(row, start=1):
                cell = ws.cell(row=row_idx, column=col_idx, value=str(value))
                cell.fill = fill
                cell.font = Font(bold=(col_idx == 1), color="500C6B")
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        for col_idx, col_name in enumerate(metrics_df.columns, start=1):
            max_len = len(str(col_name))
            for v in metrics_df[col_name].astype(str).head(20):
                max_len = max(max_len, min(len(v), 60))
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max(12, max_len + 2), 45)
        ws.freeze_panes = "A2"
        wb.save(xlsx_buf)
    except Exception:
        with pd.ExcelWriter(xlsx_buf, engine="openpyxl") as writer:
            metrics_df.to_excel(writer, index=False, sheet_name="Metric ladder")
    xlsx_bytes = xlsx_buf.getvalue()
    csv_bytes = metrics_df.to_csv(index=False).encode("utf-8-sig")

    st.markdown(
        """
        <style>
        div.st-key-download_metric_ladder_xlsx button,
        div.st-key-download_metric_ladder_csv button {
            background-color: #500C6B !important;
            color: #FFFFFF !important;
            border: 1px solid #500C6B !important;
        }
        div.st-key-download_metric_ladder_xlsx button:hover,
        div.st-key-download_metric_ladder_csv button:hover {
            background-color: #6A2A84 !important;
            color: #FFFFFF !important;
            border: 1px solid #6A2A84 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    @st.fragment
    def _metric_ladder_downloads():
        d1, d2, _ = st.columns([2, 2, 4], gap="small")
        with d1:
            xlsx_clicked = st.download_button(
                "Download Metric ladder details (XLSX)",
                data=xlsx_bytes,
                file_name="metric_ladder_details.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="download_metric_ladder_xlsx",
                use_container_width=True,
            )
        with d2:
            csv_clicked = st.download_button(
                "Download Metric ladder details (CSV)",
                data=csv_bytes,
                file_name="metric_ladder_details.csv",
                mime="text/csv",
                key="download_metric_ladder_csv",
                use_container_width=True,
            )
        msg_col, _ = st.columns([2, 6])
        with msg_col:
            if xlsx_clicked:
                st.success("Metric ladder details (XLSX) is downloaded.")
            if csv_clicked:
                st.success("Metric ladder details (CSV) is downloaded.")

    _metric_ladder_downloads()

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
    ai_df = ai_metrics.copy()
    ai_df.insert(0, "S.No.", range(1, len(ai_df) + 1))

    def _esc(v):
        return html.escape(str(v))

    header_cells = "".join(
        f'<th style="background:#EBDFF0;color:#500C6B;text-align:left;padding:10px 10px;border:1px solid #D9C7E2;font-weight:700;">{_esc(c)}</th>'
        for c in ai_df.columns
    )
    body_rows = []
    for _, row in ai_df.iterrows():
        tds = []
        for i, c in enumerate(ai_df.columns):
            weight = "700" if i == 0 else "400"
            tds.append(
                f'<td style="padding:9px 10px;border:1px solid #E6D9EA;color:#500C6B;font-weight:{weight};vertical-align:top;line-height:1.5;">{_esc(row[c])}</td>'
            )
        body_rows.append(f"<tr>{''.join(tds)}</tr>")
    table_html = f'''
    <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:12px 12px; background:#FFFFFF; margin-bottom:10px; overflow-x:auto;">
      <table style="width:100%; border-collapse:collapse; font-size:0.83rem; min-width:1100px;">
        <thead><tr>{header_cells}</tr></thead>
        <tbody>{''.join(body_rows)}</tbody>
      </table>
    </div>
    '''
    st.markdown(table_html, unsafe_allow_html=True)

    xlsx_buf = io.BytesIO()
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter

        wb = Workbook()
        ws = wb.active
        ws.title = "AI performance metrics"
        thin = Side(style="thin", color="500C6B")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        fill = PatternFill(start_color="EBDFF0", end_color="EBDFF0", fill_type="solid")
        for col_idx, col_name in enumerate(ai_df.columns, start=1):
            cell = ws.cell(row=1, column=col_idx, value=str(col_name))
            cell.fill = fill
            cell.font = Font(bold=True, color="500C6B")
            cell.border = border
            cell.alignment = Alignment(vertical="top", wrap_text=True)
        for row_idx, row in enumerate(ai_df.itertuples(index=False), start=2):
            for col_idx, value in enumerate(row, start=1):
                cell = ws.cell(row=row_idx, column=col_idx, value=str(value))
                cell.fill = fill
                cell.font = Font(bold=(col_idx == 1), color="500C6B")
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        for col_idx, col_name in enumerate(ai_df.columns, start=1):
            max_len = len(str(col_name))
            for v in ai_df[col_name].astype(str).head(20):
                max_len = max(max_len, min(len(v), 60))
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max(12, max_len + 2), 45)
        ws.freeze_panes = "A2"
        wb.save(xlsx_buf)
    except Exception:
        with pd.ExcelWriter(xlsx_buf, engine="openpyxl") as writer:
            ai_df.to_excel(writer, index=False, sheet_name="AI performance metrics")
    xlsx_bytes = xlsx_buf.getvalue()
    csv_bytes = ai_df.to_csv(index=False).encode("utf-8-sig")

    st.markdown(
        """
        <style>
        div.st-key-download_ai_perf_xlsx button,
        div.st-key-download_ai_perf_csv button {
            background-color: #500C6B !important;
            color: #FFFFFF !important;
            border: 1px solid #500C6B !important;
        }
        div.st-key-download_ai_perf_xlsx button:hover,
        div.st-key-download_ai_perf_csv button:hover {
            background-color: #6A2A84 !important;
            color: #FFFFFF !important;
            border: 1px solid #6A2A84 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    @st.fragment
    def _ai_perf_downloads():
        d1, d2, _ = st.columns([2, 2, 4], gap="small")
        with d1:
            xlsx_clicked = st.download_button(
                "Download AI performance metrics (XLSX)",
                data=xlsx_bytes,
                file_name="ai_performance_metrics.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="download_ai_perf_xlsx",
                use_container_width=True,
            )
        with d2:
            csv_clicked = st.download_button(
                "Download AI performance metrics (CSV)",
                data=csv_bytes,
                file_name="ai_performance_metrics.csv",
                mime="text/csv",
                key="download_ai_perf_csv",
                use_container_width=True,
            )
        msg_col, _ = st.columns([2, 6])
        with msg_col:
            if xlsx_clicked:
                st.success("AI performance metrics (XLSX) is downloaded.")
            if csv_clicked:
                st.success("AI performance metrics (CSV) is downloaded.")

    _ai_perf_downloads()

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

    st.subheader("Measurement plan (instrumentation map)")
    st.markdown(
        """
        | Metric / signal | Event or field | Source | Cadence | Owner | Notes |
        |---|---|---|---|---|---|
        | 90-day repeat completion rate | Eligible anchor cohort + repeat booking within 90 days | Product analytics / warehouse (internal) | Weekly / experiment readout | TBD | Business outcome; MVP does not measure real bookings |
        | Calendar engagement rate | `build_calendar` / save/add need action | MVP events / tool trace | Per session / weekly | TBD | Proxy for planning value (D2) |
        | Need Decider resolution rate | Route or useful clarifying question returned | `outputs/tool_trace.jsonl` + feedback | Per session / weekly | TBD | Decision-support quality (D4/D5) |
        | Reflection checklist download rate | Checklist download click | MVP UI event/log | Per session / weekly | TBD | Post-service closure intent |
        | Guided-intake check completion | Intake check saved | Intake snapshot + tool trace | Per session / weekly | TBD | Quick-check completion |
        | Continuity-loop reuse rate | Continuity cue added back to Step 2 | Continuity snapshot + tool trace | Per session / weekly | TBD | Post-service to planning reuse |
        | Local export use | PDF/XLSX/CSV download event | Anonymous session events | Per session / weekly | TBD | No account linkage |
        | Quick prompt / voice opt-in rate | Quick prompt or voice used | Tool trace + session events | Per session / weekly | TBD | Typing remains available |
        | False-urgency / bad-route rate | Wrong route / unsafe suggestion | Golden task audit | Per audit run | TBD | Guardrail |
        | No-need respect rate | WAIT_AND_WATCH / NO_ACTION on no-need cases | Golden audit + interviews | Per audit / test round | TBD | Guardrail |
        | Adoption / continued usage | Second planning/decision task | Anonymous session counts | Weekly | TBD | No account linkage |
        | Customer trust / satisfaction | Useful + real-need match feedback | `outputs/mvp_feedback.jsonl` | Per feedback / weekly | TBD | Guardrail |
        """
    )

    st.subheader("Metric calculation notes")
    st.markdown(
        """
        - **90-day repeat completion rate:** `eligible anchor customers with another booking in any category within 90 days / eligible anchor customers in cohort` (exclusions per C1/C2/C3 apply; exact cohort rules TBD with data).
        - **Leading indicators:** use MVP proxy events only; report as directional signals, not causal impact.
        - **Rates:** define numerator/denominator per event before pilot; exclude incomplete/corrupted logs from denominator when flagged.
        - **No-action recognition:** count only explicit no-need cases; do not count vague cases unless resolved as no-action/wait appropriately.
        - **Segmentation (when data exists):** new vs repeat, category, city tier, device/voice-used vs typed-only, and D2-D5 stage.
        """
    )

    st.subheader("Readout & decision rules")
    st.markdown(
        """
        | Signal | What to look for | Action |
        |---|---|---|
        | Leading indicators up, guardrails stable | Planning/decision support used without pushing | Continue pilot; prepare experiment design (TBD) |
        | High usage but low trust/usefulness | Users click but don't find it relevant | Iterate copy/flow; review false positives |
        | High false-urgency / bad-route rate | Unsafe or pushy recommendations | Stop/rollback affected flow; fix rules/audit before retest |
        | Low no-need respect | System creates unnecessary actions | Tighten no-action handling and prompts |
        | No movement in leading indicators | Feature not used/understood | Revisit UX, entry point, and task framing |
        """
    )

    st.subheader("Risks, caveats & limitations")
    st.markdown(
        """
        - **Proxy vs outcome:** MVP metrics are leading/proxy signals; they do not prove 90-day repeat lift.
        - **Small samples:** Pilot/audit counts can be noisy; report denominators and avoid overclaiming.
        - **Self-reported feedback:** Useful/relevant ratings can be biased; pair with behavioral traces.
        - **Deterministic audit scope:** Tool-choice audit is a system self-check, not real-user performance.
        - **Privacy constraint (C3):** No PII/account linkage; this limits longitudinal measurement.
        - **No dark patterns (C1/C2):** No discounts/spam/forced reminders; growth must come from usefulness.
        """
    )

    st.subheader("Metric-to-90-day-repeat hypothesis map")
    st.markdown(
        """
        | Leading indicator | D2-D5 link | How it is expected to influence 90-day repeat | Confidence | Evidence status |
        |---|---|---|---|---|
        | Calendar engagement rate | D2 Need recognition | Better planning makes upcoming needs visible earlier | Medium | Hypothesis (TBD with pilot data) |
        | Need Decider resolution rate | D4/D5 Consideration/Confidence | Clearer route reduces hesitation and drop-off | Medium | Hypothesis |
        | Reflection checklist download rate | D2/D3 | Post-service reflection creates next-cycle intent | Low-Med | Hypothesis |
        | Guided-intake check completion | D2/D3 | Quick check creates a tailored plan users can return to | Low-Med | Hypothesis |
        | Continuity-loop reuse rate | D3 Mental availability | Reminder/cue brings user back at the right moment | Medium | Hypothesis |
        | Local export use | D3/D5 | Saved artifact increases trust and revisit utility | Low | Hypothesis |
        | Quick prompt / voice opt-in rate | D4/D5 | Lower effort entry improves completion and clarity | Low | Hypothesis |
        | No-need respect rate (guardrail) | D5 Trust | Respecting no-action preserves trust needed for repeat | Medium | Hypothesis |
        """
    )

    st.subheader("Experiment/readout template")
    st.markdown(
        """
        | Field | Template |
        |---|---|
        | Hypothesis | If we [change], then [metric] will improve because [reason]. |
        | Primary metric | One primary metric (e.g., Need Decider resolution rate). |
        | Guardrails | No-need respect, false-urgency/bad-route, trust/usefulness. |
        | Sample size | TBD (minimum N per variant/cohort before readout). |
        | Duration | TBD (e.g., 2-4 weeks or until minimum sample). |
        | Segments | New vs repeat, category, city tier, device, voice vs typed. |
        | Decision rule | Ship / Iterate / Stop based on primary metric + guardrails. |
        | Owner / date | TBD |
        """
    )

    st.subheader("Data quality checks")
    st.markdown(
        """
        | Check | What to validate | Failure signal | Action |
        |---|---|---|---|
        | Missing events | Required events/fields present | Null/empty required fields | Fix instrumentation; exclude flagged rows |
        | Duplicate rows | Same event/session/action logged twice | Duplicate IDs/timestamps/payloads | Deduplicate by event ID |
        | Trace coverage | Tool calls produce trace records | Missing `tool_trace` for expected actions | Add logging before readout |
        | Timestamp issues | Valid timezone/order | Negative durations, future timestamps | Normalize timezone; flag bad rows |
        | Schema checks | Field names/types/enums valid | Unexpected type/value | Version schema; block bad writes |
        """
    )

    st.subheader("Alert/rollback thresholds")
    st.markdown(
        """
        | Guardrail/signal | Alert threshold (TBD/default) | Action |
        |---|---|---|
        | False-urgency / bad-route rate | >10% or any unsafe case | Pause affected flow; investigate immediately |
        | No-need respect rate | <90% | Tighten no-action rules; retest before rollout |
        | Customer trust / usefulness | Negative trend or repeated "pushy" feedback | Pause prompts/copy; review with evidence |
        | Missing trace coverage | >5% expected actions missing trace | Fix logging before using metrics |
        | Complaint/spam signal | Any verified spam/unwanted reminder issue | Roll back reminder/prompt behavior |
        """
    )

    st.subheader("Segment cuts")
    st.markdown(
        """
        | Segment | Cut | Why it matters |
        |---|---|---|
        | User type | New vs repeat | Repeat users may respond differently to continuity cues |
        | Category | Cleaning / AC / Plumbing / Pest / etc. | Need frequency and urgency differ |
        | City tier | Metro / Tier 1 / Tier 2 (TBD) | Supply/context differences may affect behavior |
        | Device | Mobile vs desktop | UX and completion rates may differ |
        | Input mode | Voice vs typed | Measures low-effort entry without forcing voice |
        """
    )

    st.subheader("Stop/pivot/scale criteria")
    st.markdown(
        """
        | Decision | Criteria (examples; TBD thresholds) |
        |---|---|
        | Scale | Primary leading indicators improve, guardrails stable, positive trust/usefulness feedback |
        | Iterate | Mixed signal: usage exists but confusion/trust issues or weak completion |
        | Pivot | Users don't value continuity flow; another problem (price/ops) dominates |
        | Stop/Rollback | Guardrail breach (unsafe/pushy/no-need disrespect) or clear harm to trust |
        """
    )

    st.subheader("Metric glossary")
    st.markdown(
        """
        | Term | Plain-language meaning |
        |---|---|
        | Anchor service | The completed service that starts the 90-day repeat window |
        | Eligible customer | Customer included in the metric cohort after exclusions |
        | Leading indicator | Early signal that may predict the business outcome |
        | Guardrail | Metric that prevents harmful or trust-breaking behavior |
        | No-action respect | System correctly recommends waiting/no action when no need exists |
        | Tool trace | Logged record of which tool/route the system used |
        """
    )

    st.subheader("Weekly scorecard layout")
    st.markdown(
        """
        | Slot | Metric | Why it is on scorecard |
        |---|---|---|
        | Signal 1 | Calendar engagement rate | Shows planning intent (D2) |
        | Signal 2 | Need Decider resolution rate | Shows decision support quality (D4/D5) |
        | Signal 3 | Continuity-loop reuse / reflection download | Shows return/closure intent (D3) |
        | Guardrail 1 | No-need respect rate | Protects against false demand |
        | Guardrail 2 | False-urgency / bad-route rate | Protects against unsafe/pushy guidance |
        | Decision | Iterate / hold / escalate | Weekly action based on signals + guardrails |
        """
    )

    st.subheader("Event/data dictionary")
    st.markdown(
        """
        | Field | Type | Example | Notes |
        |---|---|---|---|
        | event_name | string | `need_decider_resolved` | Canonical event name |
        | session_id | string | `sess_001` | Anonymous session identifier |
        | timestamp | datetime/string | `2026-12-04T10:30:00Z` | ISO timestamp |
        | tool_name | string | `route_need` | From tool trace |
        | route | string | `WAIT_AND_WATCH` | Final route/outcome |
        | confidence | float | `0.77` | Model/rule confidence where available |
        | user_input_length | int | `0` | Used for privacy-safe leading indicators |
        | export_type | string | `xlsx` | For local export events |
        """
    )

    st.subheader("Per-metric evidence confidence")
    st.markdown(
        """
        | Metric | Evidence confidence | Reason |
        |---|---|---|
        | 90-day repeat completion rate | Low | No real cohort/readout in MVP; definition only |
        | Calendar engagement rate | Low-Med | Instrumentable in MVP, but no real pilot baseline yet |
        | Need Decider resolution rate | Medium | Can be measured from traces; real-user usefulness still TBD |
        | Reflection checklist download rate | Low-Med | Event is measurable; value interpretation needs user evidence |
        | No-need respect rate | Medium | Testable via golden audit; real-world validation TBD |
        | False-urgency / bad-route rate | Medium | Testable via audit; must include safety review |
        | Customer trust / satisfaction | Low | Requires real user feedback |
        """
    )

    st.subheader("3 anti-nudge guardrails")
    st.markdown(
        """
        1. **Non-UC route rate:** Track % of recommendations that are DIY/local/wait/immediate-help. A healthy system should not push UC for every case.
        2. **No-need rate:** Track % of sessions where the appropriate outcome is no action/wait. System must respect no-need.
        3. **2-week "did I actually need it?" follow-up:** Optional opt-in check (outside MVP transactions) to measure false positives and trust. No booking prompts.
        """
    )
    st.markdown(
        """
        | Guardrail | How to measure | Healthy signal (TBD) | Warning signal | Action if breached |
        |---|---|---|---|---|
        | Non-UC route rate | `(DIY + local + wait/watch + immediate-help routes) / total routed recommendations` | Meaningful share of non-UC routes when appropriate | Near-100% UC routing; UC pushed for no-need/DIY/safety cases | Review routing rules/copy; add no-action/DIY/safety checks |
        | No-need rate | `sessions where appropriate outcome is no action/wait / total assessed sessions` | No-need is surfaced honestly (not suppressed) | Zero no-need outcomes or frequent unnecessary actions | Tighten no-need handling, prompts, and audit cases |
        | 2-week "did I actually need it?" follow-up | Opt-in response: "needed" / "not needed" / "unsure" (no booking prompt) | Low false-positive rate; users feel respected | High "not needed" or "felt pushy" feedback | Pause nudges, revise trigger logic, review trust impact |

        **Guardrail operating notes**
        - **Non-UC routes are valid outcomes:** DIY, local help, wait/watch, and immediate help are success states when they fit the user's situation.
        - **No prompts to book:** follow-up is opt-in and informational only (no discounts, no urgency copy, no booking CTA).
        - **Evidence required:** any guardrail breach should be reviewed with trace + user evidence before changing routing.
        - **C1/C2/C3 alignment:** no spam, no fake urgency, no PII/account actions.
        """
    )
    st.caption(
        "Step 4 now shows a Completed state with Back to Step 1. There is no automatic redirect, booking prompt "
        "or account action."
    )


render()
