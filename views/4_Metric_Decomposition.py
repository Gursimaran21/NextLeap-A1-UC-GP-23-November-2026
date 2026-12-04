"""Metric decomposition page. Respect docs/constraints.md (C4, C5)."""

from __future__ import annotations

import base64
import html
import io

import pandas as pd
import streamlit as st

from src import config


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-9.png"


def _html_table(df: pd.DataFrame, bold_first: bool = False, body_color: str = "#500C6B") -> None:
    if df is None or df.empty:
        st.info("No data available.")
        return
    headers = "".join(
        f"<th style='text-align:left;padding:8px 10px;border:1px solid #D9C6E0;background:#EBDFF0;color:#500C6B;font-weight:700;'>{html.escape(str(c))}</th>"
        for c in df.columns
    )
    rows = []
    for _, row in df.iterrows():
        cells = []
        for i, col in enumerate(df.columns):
            val = row[col]
            txt = "" if pd.isna(val) else str(val)
            weight = "700" if bold_first and i == 0 else "400"
            cells.append(
                f"<td style='text-align:left;padding:8px 10px;border:1px solid #E6D9EA;color:{body_color};font-weight:{weight};vertical-align:top;'>{html.escape(txt)}</td>"
            )
        rows.append(f"<tr>{''.join(cells)}</tr>")
    table = (
        "<div style='overflow-x:auto;'>"
        "<table style='border-collapse:collapse;width:100%;font-size:0.9rem;'>"
        f"<thead><tr>{headers}</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table></div>"
    )
    st.markdown(table, unsafe_allow_html=True)


def _build_xlsx(
    df: pd.DataFrame,
    sheet_title: str = "Data",
    styled: bool = False,
    text_color: str = "500C6B",
    bg_color: str = "EBDFF0",
    border_color: str = "500C6B",
) -> bytes:
    buf = io.BytesIO()
    safe_title = "".join("-" if ch in "[]:*?/\\\"'" else ch for ch in str(sheet_title))[:31] or "Data"
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=safe_title)
        if styled:
            from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

            ws = writer.sheets[safe_title]
            fill = PatternFill(fill_type="solid", fgColor=bg_color)
            font = Font(color=text_color)
            bold_font = Font(color=text_color, bold=True)
            side = Side(style="thin", color=border_color)
            border = Border(left=side, right=side, top=side, bottom=side)

            for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
                for cell in row:
                    is_header = cell.row == 1
                    is_sno = (not is_header) and cell.column == 1 and str(df.columns[0]).strip().lower() in {"s.no.", "s.no", "sno"}
                    cell.fill = fill
                    cell.font = bold_font if (is_header or is_sno) else font
                    cell.border = border
                    cell.alignment = Alignment(vertical="top", wrap_text=True)

            for col in ws.columns:
                max_len = max((len(str(c.value)) if c.value is not None else 0) for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 2, 12), 50)
    return buf.getvalue()


def _header_html() -> str:
    """Inline the HCA-LOGO-9 mark beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Home Care Assistant logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "Metric Breakdown</h1>"
        "</div>"
    )


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("Metric decomposition using only customer self-report or public data. No internal UC data.")

    st.markdown('<h3 style="color:#500C6B;">Exact metric definition</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">1</span>Business metric</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Share of customers who complete another booking within 90 days of a completed booking.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">2</span>Anchor booking</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Pick a month. Every customer whose first completed booking in that month was in a core category is counted once. That booking is their anchor booking. Quick-service housekeeping (InstaHelp) is excluded.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">3</span>Return / "books another service"</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Customer completes any later booking, in any category, within 90 days of the anchor booking.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">4</span>Do not count</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Redos, warranty claims, and bookings that end in a refund.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px; grid-column:1 / -1;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">5</span>Business context</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">About 84% of Urban Company's net transaction value comes from repeat customers.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h4 style="color:#500C6B;">Formula-style breakdown</h4>', unsafe_allow_html=True)
    formula_df = pd.DataFrame(
        [
            {"Component": "Numerator", "Definition": "Eligible anchor customers who complete any later booking, in any category, within 90 days of the anchor booking."},
            {"Component": "Denominator", "Definition": "Eligible anchor customers whose first completed booking in the selected anchor month was in a core category (counted once)."},
            {"Component": "Metric formula", "Definition": "90-day repeat completion rate = Numerator / Denominator."},
            {"Component": "Measurement window", "Definition": "90 days from the anchor booking completion."},
            {"Component": "Anchor month / cohort rule", "Definition": "Pick a month. Every eligible customer with their first completed booking in that month is assigned to that cohort once; that booking is their anchor booking."},
            {"Component": "Cohort maturity rule", "Definition": "A cohort is mature only after all anchor customers in that anchor month have had a full 90-day observation window."},
            {"Component": "Return counting rule", "Definition": "Count an anchor customer as returned if they complete any qualifying later booking within 90 days (any return, not limited to first return); keep return-frequency as a separate secondary metric."},
            {"Component": "Exclusion handling", "Definition": "Do not count InstaHelp as an anchor, and exclude redos, warranty claims, and refund-ended bookings from qualifying return/completion counts."},
            {"Component": "Observation window start/end", "Definition": "Whether the 90-day window starts at anchor completion timestamp and ends at day 90 inclusive/exclusive (calendar days vs 24-hour)."},
            {"Component": "Qualifying return definition", "Definition": "What “completed booking” means (service completed, not just scheduled/paid)."},
            {"Component": "Late refund / status-change rule", "Definition": "How bookings refunded or reclassified after initial completion are handled."},
            {"Component": "Cohort assignment cutoff", "Definition": "Use anchor month by completion date/timezone; define cutoff for late-arriving data."},
            {"Component": "Denominator eligibility freeze", "Definition": "When the eligible anchor cohort is locked (e.g., after month close/data freshness SLA)."},
            {"Component": "Duplicate/identity resolution rule", "Definition": "How duplicate customers/accounts are deduped before counting once."},
            {"Component": "Category scope note", "Definition": "“Core category” definition/list and how category taxonomy changes are versioned."},
            {"Component": "Cancellation vs refund distinction", "Definition": "Cancelled-before-completion vs completed-then-refunded; only the latter affects refund exclusion."},
            {"Component": "Reschedule/rebook handling", "Definition": "Whether rescheduled bookings keep original anchor/return logic or are treated as new bookings."},
            {"Component": "Multi-service/same-day bookings", "Definition": "How multiple bookings on the same day are counted (anchor selection and return qualification)."},
            {"Component": "Cross-category return attribution", "Definition": "Return counts in numerator regardless of category, but can be tagged separately for category-expansion analysis."},
            {"Component": "Missing/invalid data rule", "Definition": "How missing completion timestamps, unknown refund status, or invalid intervals are treated/excluded."},
            {"Component": "Rounding/display precision", "Definition": "Percentage rounding (e.g., 1 decimal) and minimum cohort size before reporting."},
            {"Component": "Definition version reference", "Definition": "Link row to metric definition version/date so formula changes are traceable."},
            {"Component": "Test/internal booking exclusion", "Definition": "Exclude employee/test/fraudulent bookings if identifiable."},
            {"Component": "Backfill/restatement policy", "Definition": "When past cohort rates are recalculated due to late refunds/data corrections."},
            {"Component": "Minimum reportable cohort size", "Definition": "Suppress or flag small cohorts to avoid noisy/misleading rates."},
        ]
    )
    formula_cards = "".join(
        f"""
        <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
          <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">{i}</span>{html.escape(str(r['Component']))}</div>
          <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">{html.escape(str(r['Definition']))}</div>
        </div>
        """
        for i, (_, r) in enumerate(formula_df.iterrows(), start=1)
    )
    st.markdown(
        f"""
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            {formula_cards}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h4 style="color:#500C6B;">Inclusions / exclusions</h4>', unsafe_allow_html=True)
    incl_df = pd.DataFrame(
        [
            {"Type": "Included", "Rule": "Any later completed booking, in any category, within 90 days of the anchor booking."},
            {"Type": "Excluded", "Rule": "Quick-service housekeeping (InstaHelp) as anchor booking."},
            {"Type": "Excluded", "Rule": "Redos, warranty claims, and bookings that end in a refund."},
            {"Type": "Included", "Rule": "Completed bookings only (service completed, not just scheduled/paid)."},
            {"Type": "Included", "Rule": "Cross-category returns (later booking can be in a different category)."},
            {"Type": "Excluded", "Rule": "Cancelled-before-completion bookings."},
            {"Type": "Excluded", "Rule": "Employee/test/internal/fraudulent bookings (if identifiable)."},
            {"Type": "Excluded", "Rule": "Bookings outside the 90-day observation window."},
            {"Type": "Excluded/clarify", "Rule": "Rescheduled bookings - clarify whether treated as original booking or new booking."},
            {"Type": "Excluded/clarify", "Rule": "Same-day/multi-service duplicates - clarify dedupe/qualification rule."},
            {"Type": "Clarify", "Rule": "Partially refunded bookings - counted as completed/refunded/excluded (TBD)."},
            {"Type": "Clarify", "Rule": "Disputed/chargeback bookings - how final status is treated."},
            {"Type": "Clarify", "Rule": "Free/promotional/zero-value bookings - included or excluded."},
            {"Type": "Clarify", "Rule": "Non-core-category anchor bookings - excluded from denominator (currently implied)."},
            {"Type": "Clarify", "Rule": "Duplicate/merged-customer bookings - dedupe before counting."},
            {"Type": "Excluded", "Rule": "Invalid/missing timestamp bookings that cannot be placed in cohort/window (data quality exclusion)."},
            {"Type": "Clarify", "Rule": "Bookings moved across months due to completion-date correction - which cohort owns the anchor."},
            {"Type": "Clarify", "Rule": "Partner-cancelled vs customer-cancelled before completion."},
            {"Type": "Clarify", "Rule": "Service-completed but not rated/closed in system - counted as completed or pending."},
            {"Type": "Clarify", "Rule": "International/timezone edge cases for 90-day boundary."},
        ]
    )
    incl_cards = "".join(
        f"""
        <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
          <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">{i}</span>{html.escape(str(r['Type']))}</div>
          <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">{html.escape(str(r['Rule']))}</div>
        </div>
        """
        for i, (_, r) in enumerate(incl_df.iterrows(), start=1)
    )
    st.markdown(
        f"""
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            {incl_cards}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h4 style="color:#500C6B;">Edge cases / clarifications</h4>', unsafe_allow_html=True)
    edge_cases = [
        ("Counted once", "“First completed booking in that month” is counted once per eligible customer."),
        ("Category change allowed", "The return booking can be in a different category than the anchor booking."),
        ("Anchor scope", "Anchor must be in a core category; InstaHelp is excluded as anchor."),
        ("90-day boundary", "Clarify if day 90 is inclusive and whether calendar days or 24-hour windows are used."),
        ("Multiple returns", "Any qualifying return within 90 days counts; additional returns can be tracked as secondary metrics."),
        ("Same-day bookings", "If multiple eligible bookings occur on same day, define anchor/return selection rule."),
        ("Refund after return counted", "If a qualifying return is later refunded, define whether it remains counted or is restated."),
        ("Cohort maturity", "Cohort is only final after the full 90-day window has passed for all anchors."),
        ("Missing timestamps/status", "Rows with missing completion/refund timestamps need a data-quality rule (exclude/flag)."),
        ("Category taxonomy changes", "If core-category mapping changes, define which version applies to historical cohorts."),
        ("Anchor cancelled/rescheduled", "If the first booking is rescheduled or cancelled before completion, the next eligible completed booking in that month becomes anchor (clarify rule)."),
        ("Late-arriving data", "Refunds/completions posted after cohort close may require restatement; define cutoff."),
        ("Merged/duplicate identities", "Same customer across accounts should be deduped before “counted once.”"),
        ("Service completed, status pending", "Clarify whether operationally completed but system-pending bookings qualify."),
    ]
    edge_cards = "".join(
        f"""
        <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
          <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">{i}</span>{html.escape(title)}</div>
          <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">{html.escape(body)}</div>
        </div>
        """
        for i, (title, body) in enumerate(edge_cases, start=1)
    )
    st.markdown(
        f"""
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            {edge_cards}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h4 style="color:#500C6B;">Data / measurement note</h4>', unsafe_allow_html=True)
    dm_items = [
        ("Data sources", "Customer self-report (interviews/surveys), public traces/reviews; explicitly no internal UC logs/transactions."),
        ("Measurement method", "How proxies map to D1–D6 indicators vs the 90-day repeat outcome."),
        ("Coverage limits", "Sample size, geography, category, and time-period coverage."),
        ("Freshness/cadence", "How often data is collected/updated."),
        ("Confidence/quality", "Known gaps, bias, and confidence labeling."),
        ("Privacy boundary", "No PII/internal customer data; aggregated/public evidence only."),
        ("Proxy validity", "What each proxy can/cannot infer about actual 90-day repeat behavior."),
        ("Triangulation", "Combine multiple self-report/public signals before drawing conclusions."),
        ("Instrumentation status", "What is tracked today vs planned/TBD."),
        ("Reproducibility/auditability", "Where source data, extraction date, and method are logged."),
        ("Known unknowns", "Gaps where no reliable public/self-report signal exists."),
        ("Reporting granularity", "Reported at cohort/segment level; avoid over-interpreting small slices."),
        ("Update trigger", "Refresh on new corpus ingest, golden-set change, or scheduled cadence."),
        ("Data ownership/access", "Who can update source data and who reviews changes."),
        ("Measurement exclusions", "What data is intentionally not collected/measured in this app."),
    ]
    dm_cards = "".join(
        f"""
        <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
          <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">{i}</span>{html.escape(title)}</div>
          <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">{html.escape(body)}</div>
        </div>
        """
        for i, (title, body) in enumerate(dm_items, start=1)
    )
    st.markdown(
        f"""
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            {dm_cards}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h4 style="color:#500C6B;">Context note</h4>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:10px; margin-bottom:12px;">
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">01</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Business context</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">About 84% of Urban Company’s net transaction value comes from repeat customers. This is context, not the metric itself.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h4 style="color:#500C6B;">Metric definition details</h4>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:10px; margin-bottom:12px;">
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">01</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Example calculation (illustrative)</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Illustrative only - not real data. Eligible anchor customers in anchor month: 100; qualifying returns within 90 days: 42; 90-day repeat completion rate: 42%. Calculation: 42 / 100 = 42%.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">02</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Cohort view</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Read the metric by anchor month/cohort, not just overall. Each cohort contains eligible customers whose first completed core-category booking in that month is their anchor; track their 90-day return outcome separately to avoid mixing cohorts with different maturity.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">03</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Segmentation cuts (if data available)</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Potential reporting dimensions (only if data available): city, category, new vs repeat, single-service vs multi-service, channel. Treat as segmentation cuts, not changes to the metric definition.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">04</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Guardrail / companion metrics</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Refund rate; Redo / warranty rate; Time-to-second-booking; Category expansion rate; Complaint rate. These help avoid optimizing repeat at the cost of quality.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">05</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Leading vs lagging map</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Use D1-D6 indicators as leading signals and 90-day repeat completion rate as the lagging outcome. Leading signals explain behavior movement; the lagging metric confirms business outcome.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">06</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Decision rules / thresholds</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">What change counts as meaningful movement: TBD (placeholder). Action triggered by movement: TBD (placeholder). Define thresholds before using the metric for decisions.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">07</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Caveats &amp; bias notes</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Self-report bias; Public-data coverage gaps; Seasonality; Promotions/pricing effects; Service availability.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">08</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Ownership / cadence</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Owner: TBD. Review cadence: weekly/monthly (TBD). Reporting location: TBD.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">09</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Data lineage / provenance</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Definition source: src/config.py (METRIC_DEFINITION) and product PRD/decision log. Last updated: TBD. Version / change log: TBD.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">10</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Time-boundary rules</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Define: completed booking timestamp, timezone, and whether the 90-day window uses calendar days or 24-hour windows. Current definition states - within 90 days of the anchor booking; implementation should make the boundary explicit.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">11</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Identity / eligibility rules</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Define how a customer is uniquely counted, and handle merged accounts, duplicate numbers, or household/shared devices (if applicable). For this app, no internal identity data is used.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">12</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Multiple-return handling</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Clarify whether the metric uses first return only, any return, or number of returns. Keep the primary 90-day repeat definition separate from secondary return-frequency metrics.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">13</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Window-sensitivity view</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Show 30/60/90/120-day repeat as sensitivity checks (clearly labeled secondary), while keeping 90-day as the primary metric.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">14</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Exclusion rationale</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">InstaHelp anchors excluded: quick-service housekeeping has different behavior/cadence than core categories. Redos/warranty claims excluded: not new demand; they are service recovery. Refund-ended bookings excluded: not a completed successful booking outcome. Rationale: prevent metric gaming/misinterpretation.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">15</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Data quality checks</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Missing completion dates; Negative/invalid intervals; Duplicate anchor bookings; Refund-status lag.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">16</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Metric governance</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Definition owner: TBD. Approver: TBD. Change-control process: TBD. Effective date: TBD. Version history: TBD.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">17</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Interpretation guardrails</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Correlation, not causation. This metric shows repeat outcome movement; it does not by itself prove which product change caused the movement.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">18</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Benchmarking context</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Use internal baseline/trend first. External benchmarks only if verified; otherwise mark as TBD.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">19</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Visualization spec</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Recommended views: cohort trend, funnel bridge, decomposition tree. Required annotations: definition version, window, exclusions, and data caveats.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">20</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Alert / anomaly rules</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Flag drops/spikes and distinguish data pipeline issues (missing data, refund lag, duplicates) from real behavior change (seasonality, availability, product changes). Thresholds: TBD.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">21</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Related experiment readout</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Primary metric: 90-day repeat completion rate. Secondary: time-to-return, category expansion. Guardrails: refunds/complaints, redo/warranty rate.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">22</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Not in scope</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">This metric does not measure satisfaction, NPS, revenue, margin, or first-booking conversion.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">23</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Compliance / privacy note</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">If customer-level data is ever used, follow consent/privacy/aggregation requirements. This app keeps evidence to self-report/public-only proxies and no internal UC data.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">24</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Data freshness / SLA</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Define how late data can arrive (refunds/completions) and when the metric is considered final. SLA: TBD.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">25</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Audit trail</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Track where the definition lives, who changed it, and links to supporting PRD/decision log. Current canonical definition: src/config.py.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">26</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Deprecation / retirement criteria</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Replace or sunset the metric if business model, category scope, or booking lifecycle changes make the 90-day anchor definition no longer comparable.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">27</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Localization / consistency</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Maintain a canonical name, formula, and translations/labels so teams do not create variant metric definitions.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">28</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Action playbook link</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">If the metric moves, look first at: decomposition tree (D1-D6), guardrail metrics, and segment/cohort cuts before attributing cause.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h4 style="color:#500C6B;">Implementation details (this app)</h4>', unsafe_allow_html=True)
    impl_items = [
        ("Canonical definition", "config.METRIC_DEFINITION in src/config.py."),
        ("UI location", "views/4_Metric_Decomposition.py under “Exact metric definition”."),
        ("Data boundary", "Customer self-report or public traces only; no internal Urban Company data."),
        ("Related views", "Metric decomposition tree, Success Metrics, Evidence Log."),
    ]
    impl_cards = "".join(
        f"""
        <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
          <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">{i:02d}</span>
          <div style="min-width:0;">
            <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">{html.escape(title)}</div>
            <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">{html.escape(body)}</div>
          </div>
        </div>
        """
        for i, (title, body) in enumerate(impl_items, start=1)
    )
    st.markdown(
        f"""
        <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:10px; margin-bottom:12px;">
          {impl_cards}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Business metric → product outcomes → customer behaviours → measurable indicators</h3>', unsafe_allow_html=True)
    chain = [
        ("Business metric", "90-day repeat completion rate for eligible anchor customers"),
        ("Product outcomes", "Need recognition, mental availability, category clarity, choice confidence, frictionless completion"),
        ("Customer behaviours", "D1-D6: what the customer actually does or decides"),
        ("Measurable indicators", "Customer self-report (interviews) or public traces only - no internal UC data"),
    ]
    chain_cards = "".join(
        f"""
        <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
          <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">{i:02d}</span>
          <div style="min-width:0;">
            <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">{html.escape(label)}</div>
            <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">{html.escape(detail)}</div>
          </div>
        </div>
        """
        for i, (label, detail) in enumerate(chain, start=1)
    )
    st.markdown(
        f"""
        <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:10px; margin-bottom:12px;">
          {chain_cards}
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<h4 style="color:#500C6B;">Chain details</h4>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:10px; margin-bottom:12px;">
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">01</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">How to read it</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Business metric is lagging; outcomes/behaviors/indicators are leading and diagnostic.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">02</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">D1-D6 mapping</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Explicitly list each behavior (D1-D6) under Customer behaviours.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">03</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Outcome-to-behavior link</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Which behaviors drive which product outcome.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">04</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Indicator quality</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Signal type (self-report/public), confidence, sample coverage, and caveats.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">05</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Guardrails</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">What this chain does not claim (no causation, no internal UC data).</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">06</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Decision use</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">What action to take when an indicator moves but the 90-day metric does not.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">07</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Example</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">One end-to-end example from indicator ? behavior ? outcome ? metric.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">08</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Ownership/cadence</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Who reviews each layer and how often.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">09</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Data source per indicator</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Exact source, collection method, and refresh frequency.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">10</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Thresholds/trigger rules</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">What change in an indicator warrants investigation.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">11</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Evidence strength</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Label each link as observed, inferred, or TBD.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">12</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Failure modes</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Where the chain can break (bad proxy, bias, low coverage).</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">13</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Version/history</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">When the chain was updated and why.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">14</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Scope boundaries</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">Which categories/segments/time windows this chain applies to.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">15</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Dependency notes</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">External factors (seasonality, pricing, availability) that can affect the chain.</div>
            </div>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:12px; padding:12px; display:flex; gap:10px; align-items:flex-start;">
            <span style="flex:0 0 26px; height:26px; border-radius:50%; background:#500C6B; color:#ffffff; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center;">16</span>
            <div style="min-width:0;">
              <div style="font-size:12px; font-weight:700; color:#500C6B; line-height:1.3;">Visualization</div>
              <div style="margin-top:4px; font-size:11px; line-height:1.45; color:#52606A;">A simple flow diagram with color/status for each link.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Implemented feature → indicator map</h3>', unsafe_allow_html=True)
    st.caption("How the current Insta Talk implementation maps to D2-D5. Indicators are leading signals only.")
    feature_map = pd.DataFrame([
        {
            "implementation_feature": "Step 1 saved home snapshot + Step 2 planning cues",
            "decomposition": "D2 - Need recognition",
            "leading_indicator": "Cue shown with why, basis, source and confidence",
            "evidence_source": "Session event + S. No. home snapshot",
        },
        {
            "implementation_feature": "Step 2 guided intake + next-cycle care plan",
            "decomposition": "D3 - Mental availability",
            "leading_indicator": "Care plan built and private reminder added back to Step 2",
            "evidence_source": "Guided-intake check snapshot + tool trace",
        },
        {
            "implementation_feature": "Step 3 service-category explainer + coverage badge",
            "decomposition": "D4 - Category consideration",
            "leading_indicator": "Category route shown with public basis and confidence",
            "evidence_source": "Decision-journal entry + tool trace",
        },
        {
            "implementation_feature": "Step 3 modes, quick prompts, why-not explanation",
            "decomposition": "D5 - Choice confidence",
            "leading_indicator": "Route confidence and why-not explanation understood without a booking prompt",
            "evidence_source": "Quick feedback snapshot + tool trace",
        },
        {
            "implementation_feature": "Step 4 continuity loop + review cue in Step 2",
            "decomposition": "D3/D5 - Continuity and choice",
            "leading_indicator": "Review cue added to Step 2 plan; revisit intent recorded",
            "evidence_source": "Continuity check snapshot + feedback snapshot",
        },
    ])
    feature_view_df = feature_map.copy()
    feature_view_df.insert(0, "S.No.", range(1, len(feature_view_df) + 1))
    _html_table(feature_view_df, bold_first=True, body_color="#500C6B")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    feature_xlsx = _build_xlsx(feature_view_df, sheet_title="Implemented feature", styled=True, text_color="500C6B", bg_color="EBDFF0", border_color="500C6B")
    feature_csv = feature_view_df.to_csv(index=False).encode("utf-8-sig")
    with st.container(horizontal=True, gap="small"):
        if st.download_button(
            "Download Implemented feature (XLSX)",
            data=feature_xlsx,
            file_name="implemented_feature_indicator_map.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="impl_feature_dl_xlsx",
        ):
            st.session_state["impl_feature_xlsx_downloaded"] = True
            st.session_state["impl_feature_csv_downloaded"] = False
        if st.download_button(
            "Download Implemented feature (CSV)",
            data=feature_csv,
            file_name="implemented_feature_indicator_map.csv",
            mime="text/csv",
            type="primary",
            key="impl_feature_dl_csv",
        ):
            st.session_state["impl_feature_csv_downloaded"] = True
            st.session_state["impl_feature_xlsx_downloaded"] = False

    mfeat, _ = st.columns([7, 3], gap="small")
    with mfeat:
        if st.session_state.get("impl_feature_xlsx_downloaded"):
            st.success("Implemented feature (XLSX) is downloaded.")
        elif st.session_state.get("impl_feature_csv_downloaded"):
            st.success("Implemented feature (CSV) is downloaded.")

    tree = pd.DataFrame([
        {
            "stage": f"{d['id']} · {d['stage']}",
            "customer_behaviour": d["question"],
            "product_outcome": d["product_outcome"],
            "measurable_indicator": d["measurable_indicator"],
            "influenceable": "Yes" if d.get("influenceable") else "No",
        }
        for d in config.DECOMPOSITION
    ])
    st.dataframe(tree, width="stretch", hide_index=True)

    st.subheader("D1-D6 decomposition")
    for d in config.DECOMPOSITION:
        influ = bool(d.get("influenceable"))
        badge = "🟢 Influencable" if influ else "⚪ Not directly influencable"
        meas = "Public/self-report measurable: limited" if not d.get("publicly_measurable") else "Public/self-report measurable"
        with st.container(border=True):
            st.markdown(f"### {d['id']} · {d['stage']} {badge}")
            st.write(f"**Question:** {d['question']}")
            st.write(f"**Customer can answer:** {d['customer_can_answer']}")
            st.write(f"**Public proxy:** {d['public_proxy']}")
            st.write(f"**How we'd measure (self-report/public only):** {d['customer_can_answer']} / {d['public_proxy']}")
            st.caption(f"{meas} · Notes: {d['notes']}")

    st.subheader("Where to focus")
    st.markdown(
        """
        Focus on **D2-D5**: recognition, mental availability, category consideration, and choice confidence.  
        The implemented four-step flow supports these through saved home snapshots, planning cues, guided intake,
        public-grounded routes, quick prompts and the continuity loop.  
        **D1** is partly exogenous; **D6** overlaps experience/ops but can include customer-side clarity.  
        All solutions must stay customer-side and respect C1/C2.
        """
    )


render()
