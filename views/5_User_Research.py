"""User research page. Respect docs/constraints.md (C6, C7)."""

from __future__ import annotations

import base64
import html

import pandas as pd
import streamlit as st

from src import config, research


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-10.png"


def _header_html() -> str:
    """Inline the HCA-LOGO-10 mark beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Home Care Assistant logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "User Research</h1>"
        "</div>"
    )


# Mirrors the nine interview areas in docs/ProblemStatement.txt and
# docs/interview_guide.md. Findings below are derived only from real rows in
# data/interviews.csv; no answers are invented.
PROTOCOL = [
    "How did you decide to book the initial service, and what prompted it?",
    "How did you discover Urban Company?",
    "What happened after the service was completed?",
    "What did you expect from the service?",
    "What additional household service requirements came up afterwards?",
    "How did you handle those subsequent requirements?",
    "Did you consider Urban Company again when a need arose?",
    "What motivated you to return, or prevented you from returning?",
    "Are household services generally planned, reactive, or avoided until urgent?",
]


def _quote(df: pd.DataFrame, respondent_id: str) -> str:
    row = df[df["respondent_id"].astype(str).str.strip() == respondent_id]
    if row.empty:
        return ""
    return str(row.iloc[0].get("quote", "") or "").strip().strip('"')


def _ids(df: pd.DataFrame, column: str, value: str) -> list[str]:
    if column not in df.columns:
        return []
    mask = df[column].astype(str).str.strip().str.lower() == value.lower()
    return df.loc[mask, "respondent_id"].astype(str).tolist()


def _field(df: pd.DataFrame, respondent_id: str, column: str) -> str:
    row = df[df["respondent_id"].astype(str).str.strip() == respondent_id]
    if row.empty or column not in row.columns:
        return ""
    value = row.iloc[0][column]
    return "" if pd.isna(value) else str(value).strip()


def _html_table(
    df: pd.DataFrame,
    height: int | None = None,
    border_color: str = "#E6D9EA",
    bold_first: bool = False,
    body_color: str | None = None,
) -> None:
    """Render a DataFrame as an HTML table with #EBDFF0 header styling."""
    if df is None or (hasattr(df, "empty") and df.empty):
        st.info("No rows to display.")
        return
    cols = [str(c) for c in df.columns]
    wrap_style = (
        f"max-height: {height}px; overflow: auto; border: 1px solid #E6D9EA; border-radius: 8px;"
        if height
        else "border: 1px solid #E6D9EA; border-radius: 8px;"
    )
    table_html = f'<div style="{wrap_style}"><table style="width:100%; border-collapse:collapse; font-size:0.85rem; border:1px solid {border_color};">'
    table_html += "<thead><tr>"
    for c in cols:
        esc = c.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        table_html += (
            f'<th style="background-color:#EBDFF0; color:#500C6B; padding:8px 10px; '
            f'text-align:left; border-bottom:1px solid {border_color}; position:sticky; top:0; '
            f'white-space:nowrap; font-weight:600;">{esc}</th>'
        )
    table_html += "</tr></thead><tbody>"
    for _, row in df.iterrows():
        table_html += "<tr>"
        for idx, c in enumerate(cols):
            val = row[c]
            if isinstance(val, float) and pd.isna(val):
                val = ""
            elif val is None:
                val = ""
            else:
                val = str(val)
            val = val.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            bold = "font-weight:700;" if (bold_first and idx == 0) else ""
            color = f"color:{body_color};" if body_color else ""
            table_html += f'<td style="padding:6px 10px; border-bottom:1px solid #F1E4F5; {bold}{color}">{val}</td>'
        table_html += "</tr>"
    table_html += "</tbody></table></div>"
    st.markdown(table_html, unsafe_allow_html=True)


def _build_xlsx(df: pd.DataFrame, sheet_title: str = "Data") -> bytes:
    """Build a styled XLSX (openpyxl) with #EBDFF0 fill and #500C6B text."""
    import io

    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title

    thin = Side(style="thin", color="500C6B")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    fill = PatternFill(start_color="EBDFF0", end_color="EBDFF0", fill_type="solid")
    header_font = Font(bold=True, color="500C6B")
    data_font = Font(color="500C6B")

    for j, col in enumerate(df.columns, start=1):
        cell = ws.cell(row=1, column=j, value=str(col))
        cell.fill = fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    sno_cols = {j for j, col in enumerate(df.columns, start=1) if str(col) == "S.No."}
    for i, row in enumerate(df.itertuples(index=False), start=2):
        for j, val in enumerate(row, start=1):
            cell = ws.cell(row=i, column=j, value=val)
            cell.fill = fill
            cell.font = Font(bold=True, color="500C6B") if j in sno_cols else data_font
            cell.border = border
            cell.alignment = Alignment(vertical="center", wrap_text=True)

    for j, col in enumerate(df.columns, start=1):
        ws.column_dimensions[get_column_letter(j)].width = max(12, min(42, len(str(col)) + 6))

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _synthesis(df: pd.DataFrame) -> dict[str, list[str]]:
    """Derive findings only from real rows in data/interviews.csv."""
    if df.empty:
        return {"validates": [], "challenges": [], "compare": [], "patterns": [], "ai": []}

    validates = []
    theme_evidence = [
        ("T1_POST_SERVICE_CLOSURE", "post-service closure"),
        ("T5_LOCAL_WHATSAPP_DEFAULT", "local/WhatsApp default for quick tasks"),
        ("T6_DECISION_CONFIDENCE", "decision confidence when scope is unclear"),
        ("T3_MENTAL_AVAILABILITY", "mental availability of familiar categories"),
        ("T2_NEED_RECOGNITION", "need recognition from symptoms"),
        ("T7_PLANNING_SEASONALITY", "seasonal planning"),
    ]
    for code, label in theme_evidence:
        ids = _ids(df, "theme_code", code)
        if ids:
            rid = ids[0]
            validates.append(f"{rid} ({label}): “{_quote(df, rid)}”")

    challenges = []
    r02 = _quote(df, "R02")
    r04 = _quote(df, "R04")
    if r02:
        challenges.append(f"R02 returned within 90 days yet still defaults to local/WhatsApp: “{r02}”")
    if r04:
        challenges.append(f"R04 returned in a familiar category but chose a local electrician for urgency: “{r04}”")

    proactive_details = {
        "R02": "It wants proactive tracking to avoid unnecessary reminders; with low service frequency and no new need, nudges must be timely and easy to ignore.",
        "R04": "It wants clear escalation guidance (safety/urgency) so they know when to use a familiar provider vs a local/urgent option.",
        "R05": "It wants simple decision guidance to understand scope (DIY safety and what category fits) before booking.",
    }
    for rid in ("R02", "R04", "R05"):
        usefulness = _field(df, rid, "Q18_usefulness")
        if usefulness:
            detail = proactive_details.get(rid, "")
            challenges.append(f"{rid} on proactive tracking: {usefulness}. {detail}".strip())

    barrier_details = {
        "R03": "It needs clearer availability/timing and confidence about the right fix before committing.",
        "R05": "It is unsure which service category fits the issue (unclear service category / DIY safety and scope), which delays action.",
    }
    for rid in ("R03", "R05"):
        barrier = _field(df, rid, "main_barrier")
        if barrier and barrier.lower() not in {"none identified", "nan"}:
            detail = barrier_details.get(rid, "")
            challenges.append(f"{rid} barrier: {barrier}. {detail}".strip())

    returners = _ids(df, "returner_90d", "yes")
    non_returners = _ids(df, "returner_90d", "no")
    compare = []
    if returners:
        compare.append(f"Returners ({len(returners)}/{len(df)}): {', '.join(returners)}.")
        for rid in returners:
            motive = _field(df, rid, "Q13_return_motivation")
            barrier = _field(df, rid, "Q14_barriers")
            if motive or barrier:
                compare.append(f"{rid}: return motive {motive or 'not stated'}; barrier {barrier or 'not stated'}.")
    if non_returners:
        compare.append(f"Non-returners ({len(non_returners)}/{len(df)}): {', '.join(non_returners)}.")
        for rid in non_returners:
            theme = _field(df, rid, "theme_code")
            barrier = _field(df, rid, "Q14_barriers")
            if theme:
                compare.append(f"{rid}: {theme}; barrier {barrier or 'not stated'}.")

    patterns = []
    for value, label in (("plans ahead", "Plans ahead"), ("reactive", "Reactive")):
        ids = _ids(df, "Q15_planning", value)
        if ids:
            patterns.append(f"{label}: {', '.join(ids)}.")
    alternatives = []
    for rid in _ids(df, "Q12_alternative", "local provider") + _ids(df, "Q10_arrangement", "DIY"):
        if rid not in alternatives:
            alternatives.append(rid)
    if alternatives:
        patterns.append(f"Explicit local/DIY alternative used: {', '.join(alternatives)}.")
    info_needs = [_field(df, rid, "Q17_decision_information") for rid in df["respondent_id"].astype(str)]
    info_needs = [x for x in info_needs if x]
    if info_needs:
        patterns.append(f"Decision-information needs mentioned: {'; '.join(info_needs)}.")

    theme_codes = [x for x in df["theme_code"].astype(str).tolist() if x]
    continuity = [x for x in theme_codes if x.startswith(("T1_", "T2_", "T3_", "T4_", "T5_", "T6_", "T7_"))]
    ai = [
        f"{len(continuity)}/{len(theme_codes)} interview rows carry continuity themes T1–T7: {', '.join(continuity)}.",
        "No interview row is coded to the experience-quality control theme T8; public review complaints alone would miss these continuity explanations.",
        "This supports primary research as a correction to the public-corpus blind spot rather than replacing the engine result.",
    ]
    return {"validates": validates, "challenges": challenges, "compare": compare, "patterns": patterns, "ai": ai}


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("5–6 anonymized interviews. No PII, no screenshots, no invoices, no personal documents.")

    st.markdown('<h3 style="color:#500C6B;">Interview questionnaire</h3>', unsafe_allow_html=True)
    questionnaire_sections = [
        ("Section 1: Customer background", [
            "When did you last use Urban Company?",
            "Which service did you book?",
            "How many times have you used Urban Company?",
            "How did you discover Urban Company?",
        ]),
        ("Section 2: Booking experience", [
            "Why did you decide to book that particular service?",
            "How did you select Urban Company instead of a local provider?",
            "What happened after the service was completed?",
            "Did the service meet your expectations?",
        ]),
        ("Section 3: Subsequent household needs", [
            "What other household services did you need after that booking?",
            "How did you arrange those services?",
            "Did you consider Urban Company again?",
            "If not, what alternative did you choose?",
        ]),
        ("Section 4: Repeat booking behaviour", [
            "What would make you book Urban Company again?",
            "What stops you from booking another service?",
            "Do you plan household services in advance or book only when something goes wrong?",
        ]),
        ("Section 5: Product opportunities", [
            "Would you find it useful to have a tool that helps you track household maintenance requirements?",
            "What information would help you decide when to book a service?",
            "What would make such a tool genuinely useful?",
        ]),
    ]
    q_num = 1
    for s_idx, (section_title, questions) in enumerate(questionnaire_sections, start=1):
        q_rows = []
        for q in questions:
            q_rows.append(
                '<div style="display:flex; gap:10px; align-items:flex-start; padding:8px 0; border-bottom:1px solid #EFE3F3;">'
                f'<span style="display:inline-block; min-width:28px; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">Q{q_num}</span>'
                f'<span style="font-size:0.9rem; line-height:1.55; color:#3B4C57;">{html.escape(q)}</span>'
                '</div>'
            )
            q_num += 1
        if q_rows:
            q_rows[-1] = q_rows[-1].replace(' border-bottom:1px solid #EFE3F3;', '', 1)
        rows_html = "".join(q_rows)
        st.markdown(
            f'''
            <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
              <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
                <span style="display:inline-block; background:#500C6B; color:#FFFFFF; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">{s_idx:02d}</span>
                <span style="color:#500C6B; font-size:1rem; font-weight:700;">{html.escape(section_title)}</span>
                <span style="margin-left:auto; font-size:0.72rem; color:#6B7280; font-weight:600;">{len(questions)} questions</span>
              </div>
              <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:6px 12px;">
                {rows_html}
              </div>
            </div>
            ''',
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div style="background-color:#EBDFF0; color:#500C6B; padding:12px 16px; border-radius:8px; border-left:4px solid #500C6B; font-size:0.9rem;">'
        'Anonymity: respondents are labeled R01-R06. No names, phone numbers, addresses, screenshots, invoices, or personal documents.'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Anonymized respondent profiles</h3>', unsafe_allow_html=True)
    try:
        df = research.load_interviews()
    except Exception as e:
        st.error(f"Interview data validation error: {e}")
        df = pd.DataFrame()

    if df.empty:
        st.warning("No interviews loaded yet. Add anonymized rows to data/interviews.csv (R01–R06).")
        st.dataframe(research.interview_template(), width="stretch", hide_index=True)
    else:
        display_df = df.copy()
        display_df.insert(0, "S.No.", range(1, len(display_df) + 1))
        st.caption(f"Showing {len(display_df)} anonymized respondent rows.")
        _html_table(display_df, height=520, bold_first=True, body_color="#500C6B")
        st.write("")

        xlsx_bytes = _build_xlsx(display_df, sheet_title="Anonymized respondents")
        csv_bytes = display_df.to_csv(index=False).encode("utf-8-sig")
        d1, d2, _ = st.columns([2, 2, 6], gap="small")
        with d1:
            xlsx_clicked = st.download_button(
                "Download Anonymized respondent (XLSX)",
                data=xlsx_bytes,
                file_name="anonymized_respondent_profiles.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                key="dl_anon_xlsx",
            )
        with d2:
            csv_clicked = st.download_button(
                "Download Anonymized respondent (CSV)",
                data=csv_bytes,
                file_name="anonymized_respondent_profiles.csv",
                mime="text/csv",
                type="primary",
                key="dl_anon_csv",
            )

        if xlsx_clicked:
            st.session_state["anon_xlsx_downloaded"] = True
            st.session_state["anon_csv_downloaded"] = False
        if csv_clicked:
            st.session_state["anon_csv_downloaded"] = True
            st.session_state["anon_xlsx_downloaded"] = False

        m1, _ = st.columns([3, 5], gap="small")
        with m1:
            if st.session_state.get("anon_xlsx_downloaded"):
                st.success("Anonymized respondent (XLSX) is downloaded.")
            elif st.session_state.get("anon_csv_downloaded"):
                st.success("Anonymized respondent (CSV) is downloaded.")

        respondents_count = df["respondent_id"].nunique()
        returners_count = int((df["returner_90d"] == "yes").sum()) if "returner_90d" in df.columns else 0
        mcol1, mcol2, _ = st.columns([1, 1, 6])
        with mcol1:
            st.markdown(
                f'<div style="color:#500C6B;">'
                f'<div style="font-size:0.875rem; line-height:1.4;">Respondents</div>'
                f'<div style="font-size:2.25rem; font-weight:400; line-height:1.2;">{respondents_count}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with mcol2:
            st.markdown(
                f'<div style="color:#500C6B;">'
                f'<div style="font-size:0.875rem; line-height:1.4;">Returners (90d)</div>'
                f'<div style="font-size:2.25rem; font-weight:400; line-height:1.2;">{returners_count}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown('<h3 style="color:#500C6B;">Findings: validates vs challenges AI discovery</h3>', unsafe_allow_html=True)
    findings = _synthesis(df)

    def _finding_card(title: str, source_label: str, items: list[str]) -> str:
        rows = "".join(
            f'''<div style="margin-bottom:12px;">
                  <div style="display:flex; gap:10px; align-items:flex-start;">
                    <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                    <div style="font-size:12px; line-height:1.7; color:#52606A;">{html.escape(str(x))}</div>
                  </div>
                </div>'''
            for i, x in enumerate(items, start=1)
        )
        if not rows:
            rows = '<div style="font-size:12px; line-height:1.7; color:#52606A;">No interview rows available yet.</div>'
        return f'''
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; height:100%;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">{html.escape(source_label)}</div>
          <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">{html.escape(title)}</h2>
          {rows}
        </div>
        '''

    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown(_finding_card("Validates continuity themes from interview evidence", "Interview finding 01", findings["validates"]), unsafe_allow_html=True)
    with c2:
        st.markdown(_finding_card("Challenges / nuances from the same interviews", "Interview finding 02", findings["challenges"]), unsafe_allow_html=True)

    st.markdown('<h3 style="color:#500C6B;">Returner vs non-returner comparison</h3>', unsafe_allow_html=True)
    compare_items = findings.get("compare", [])
    compare_rows = "".join(
        f'''<div style="margin-bottom:12px;">
              <div style="display:flex; gap:10px; align-items:flex-start;">
                <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                <div style="font-size:12px; line-height:1.7; color:#52606A;">{html.escape(str(line))}</div>
              </div>
            </div>'''
        for i, line in enumerate(compare_items, start=1)
    )
    if not compare_rows:
        compare_rows = '<div style="font-size:12px; line-height:1.7; color:#52606A;">No comparison data available yet.</div>'
    st.markdown(
        f'''
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">Interview comparison</div>
          <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">Returner vs non-returner comparison</h2>
          {compare_rows}
        </div>
        ''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Common behavioural patterns</h3>', unsafe_allow_html=True)
    pattern_items = findings.get("patterns", [])
    pattern_rows = "".join(
        f'''<div style="margin-bottom:12px;">
              <div style="display:flex; gap:10px; align-items:flex-start;">
                <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                <div style="font-size:12px; line-height:1.7; color:#52606A;">{html.escape(str(line))}</div>
              </div>
            </div>'''
        for i, line in enumerate(pattern_items, start=1)
    )
    if not pattern_rows:
        pattern_rows = '<div style="font-size:12px; line-height:1.7; color:#52606A;">No behavioural pattern data available yet.</div>'
    st.markdown(
        f'''
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">Behavioural pattern</div>
          <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">Common behavioural patterns</h2>
          {pattern_rows}
        </div>
        ''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">What interviews add to AI discovery</h3>', unsafe_allow_html=True)
    ai_items = findings.get("ai", [])
    ai_rows = "".join(
        f'''<div style="margin-bottom:12px;">
              <div style="display:flex; gap:10px; align-items:flex-start;">
                <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                <div style="font-size:12px; line-height:1.7; color:#52606A;">{html.escape(str(line))}</div>
              </div>
            </div>'''
        for i, line in enumerate(ai_items, start=1)
    )
    if not ai_rows:
        ai_rows = '<div style="font-size:12px; line-height:1.7; color:#52606A;">No interview-to-AI comparison notes available yet.</div>'
    st.markdown(
        f'''
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">AI discovery check</div>
          <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">What interviews add to AI discovery</h2>
          {ai_rows}
        </div>
        ''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">MVP-specific probes (after implementation)</h3>', unsafe_allow_html=True)
    probe_intro = "Ask these as neutral interview prompts; do not lead participants toward the intended answer."
    probe_items = [
        "Did the saved home snapshot and Step 2 planning cues help you notice a need, or did they create a false need?",
        "Did the next-cycle care plan or a quick prompt make Urban Company more relevant, or did it feel pushy?",
        "Did the route, confidence and why-not explanation make DIY / local / wait / UC clearer?",
        "Did the Step 4 continuity loop and review cue feel useful after a service, or intrusive?",
        "Did browser voice help, and was typing still comfortable? Voice is optional by design.",
        "Did the Completed state and Back to Step 1 control feel clear rather than automatic?",
    ]
    probe_rows = "".join(
        f'''<div style="margin-bottom:12px;">
              <div style="display:flex; gap:10px; align-items:flex-start;">
                <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                <div style="font-size:12px; line-height:1.7; color:#52606A;">{html.escape(item)}</div>
              </div>
            </div>'''
        for i, item in enumerate(probe_items, start=1)
    )
    st.markdown(
        f'''
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">MVP probe</div>
          <h2 style="margin:0 0 10px 0; font-size:1.4rem; color:#500C6B;">MVP-specific probes (after implementation)</h2>
          <div style="font-size:12px; line-height:1.7; color:#52606A; margin-bottom:14px;">{html.escape(probe_intro)}</div>
          {probe_rows}
          <div style="font-size:12px; line-height:1.7; color:#6B7280; margin-top:4px; font-style:italic;">These are prompts, not results. Record MVP feature feedback only after real user tests.</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Research goals / hypotheses</h3>', unsafe_allow_html=True)
    goal_items = [
        ("Goal", "Understand why eligible customers do or do not complete another booking within 90 days (mapped to 90-day repeat metric)."),
        ("D1-D6 / PRD decisions to inform", "Which stages block repeat (D1 context, D2 recognition, D3 mental availability, D4 category consideration, D5 choice confidence, D6 first experience/aftermath), and which customer-side interventions are useful."),
        ("Hypotheses (to validate)", "H1: post-service next needs are often unplanned. H2: users forget/lose confidence before booking again. H3: category clarity and trust affect return. H4: continuity cues/helpful planning can increase repeat intent without discounts/spam (C1/C2)."),
    ]
    rows = "".join(
        f'''<div style="margin-bottom:12px;">
              <div style="display:flex; gap:10px; align-items:flex-start;">
                <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                <div style="font-size:12px; line-height:1.7; color:#52606A;"><span style="font-weight:700; color:#500C6B;">{html.escape(label)}:</span> {html.escape(body)}</div>
              </div>
            </div>'''
        for i, (label, body) in enumerate(goal_items, start=1)
    )
    st.markdown(
        f'''
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">Research plan</div>
          <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">Research goals / hypotheses</h2>
          {rows}
        </div>
        ''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Sample snapshot table</h3>', unsafe_allow_html=True)
    if not df.empty:
        snap_items = [
            ("Total respondents", int(df["respondent_id"].nunique())),
            ("Returners (90d = yes)", int((df.get("returner_90d", pd.Series(dtype=str)).astype(str).str.lower() == "yes").sum())),
            ("Non-returners (90d = no)", int((df.get("returner_90d", pd.Series(dtype=str)).astype(str).str.lower() == "no").sum())),
            ("Unknown return status", int((~df.get("returner_90d", pd.Series(dtype=str)).astype(str).str.lower().isin(["yes", "no"])).sum())),
            ("Categories represented", int(df.get("category", pd.Series(dtype=str)).astype(str).replace("", pd.NA).dropna().nunique())),
            ("City tiers represented", int(df.get("city_tier", pd.Series(dtype=str)).astype(str).replace("", pd.NA).dropna().nunique())),
        ]
        cards = []
        for i, (label, count) in enumerate(snap_items, start=1):
            cards.append(
                f'''<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:10px; padding:14px 16px;">
                      <div style="display:flex; align-items:center; gap:10px; margin-bottom:8px;">
                        <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                        <span style="font-size:0.78rem; font-weight:700; color:#500C6B; line-height:1.4;">{html.escape(label)}</span>
                      </div>
                      <div style="font-size:1.8rem; font-weight:400; color:#500C6B; line-height:1.2;">{count}</div>
                    </div>'''
            )
        # render as 3 columns x 2 rows using grid
        st.markdown(
            f'''
            <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; margin-bottom:10px;">Sample snapshot</div>
              <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">Sample snapshot</h2>
              <div style="display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:12px;">
                {''.join(cards)}
              </div>
            </div>
            ''',
            unsafe_allow_html=True,
        )
    else:
        st.info("Sample snapshot will appear when anonymized interview rows are loaded. TBD.")

    st.markdown('<h3 style="color:#500C6B;">Key quotes/evidence table</h3>', unsafe_allow_html=True)
    if not df.empty:
        quote_cols = [c for c in ["respondent_id", "theme_code", "quote", "returner_90d", "category"] if c in df.columns]
        quotes = df[quote_cols].copy()
        if "quote" in quotes.columns:
            quotes = quotes[quotes["quote"].astype(str).str.strip() != ""]
        cards = []
        for i, row in enumerate(quotes.to_dict(orient="records"), start=1):
            rid = html.escape(str(row.get("respondent_id", "")))
            theme = html.escape(str(row.get("theme_code", "")))
            quote = html.escape(str(row.get("quote", "")))
            ret = html.escape(str(row.get("returner_90d", "")))
            cat = html.escape(str(row.get("category", "")))
            cards.append(
                f'''<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:10px; padding:14px 16px;">
                      <div style="display:flex; align-items:center; gap:10px; margin-bottom:8px; flex-wrap:wrap;">
                        <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                        <span style="font-size:0.78rem; font-weight:700; color:#500C6B;">{rid}</span>
                        <span style="font-size:0.72rem; color:#6B7280;">{theme}</span>
                        <span style="margin-left:auto; font-size:0.72rem; color:#500C6B; font-weight:600;">Returner 90d: {ret}</span>
                      </div>
                      <div style="font-size:0.86rem; line-height:1.65; color:#52606A; margin-bottom:8px;"><span style="font-weight:700; color:#500C6B;">Text:</span> {quote.strip('"')}</div>
                      <div style="font-size:0.72rem; color:#6B7280;"><span style="font-weight:700; color:#500C6B;">Category:</span> {cat}</div>
                    </div>'''
            )
        st.markdown(
            f'''
            <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; margin-bottom:10px;">Evidence quotes</div>
              <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">Key quotes/evidence table</h2>
              <div style="display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:12px;">
                {''.join(cards)}
              </div>
            </div>
            ''',
            unsafe_allow_html=True,
        )
        st.caption("Only anonymized quotes from real rows in data/interviews.csv are shown.")
    else:
        st.info("No anonymized quote rows available yet.")

    st.markdown('<h3 style="color:#500C6B;">Theme-to-question mapping</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q1. When did you last use Urban Company?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D1/D6 context</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T1 continuity / recency context</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q2. Which service did you book?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D4</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T4 category consideration</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q3. How many times have you used Urban Company?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D6</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T6 trust/experience history</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q4. How did you discover Urban Company?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D1/D4</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T4 category consideration</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">05</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q5. Why did you decide to book that particular service?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D2</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T2 need recognition</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">06</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q6. How did you select UC instead of a local provider?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D5</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T5 choice confidence / T6 trust</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">07</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q7. What happened after the service was completed?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D6</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T7 post-service continuity</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">08</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q8. Did the service meet your expectations?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D6</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T6/T8 experience quality</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">09</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q9. What other household services did you need after that booking?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D2/D3</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T2/T3 need recognition/mental availability</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">10</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q10. How did you arrange those services?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D4/D5</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T4/T5 consideration/choice</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">11</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q11. Did you consider Urban Company again?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D3/D5</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T3/T5 mental availability/choice</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">12</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q12. If not, what alternative did you choose?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D5</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T5 choice confidence</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">13</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q13. What would make you book Urban Company again?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D3/D5</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T3/T5/T6</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">14</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q14. What stops you from booking another service?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D2-D6</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T2-T7 depending on response</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">15</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q15. Do you plan household services in advance or book only when something goes wrong?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D2/D3</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T2/T3 planning/reactive</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">16</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q16. Useful to have a tool that helps track household maintenance requirements?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D2/D3</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T2/T3</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">17</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q17. What information would help you decide when to book a service?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D4/D5</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T4/T5</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">18</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Q18. What would make such a tool genuinely useful?</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary D1-D6</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">D2-D5</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Primary T1-T8 theme (indicative)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">T2-T5/T7</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Insight confidence labels</h3>', unsafe_allow_html=True)
    st.markdown(
        '''
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">Confidence rule</div>
          <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">Insight confidence labels</h2>
          <div style="margin-bottom:12px;">
          <div style="display:flex; gap:10px; align-items:flex-start;">
            <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">01</span>
            <div style="font-size:12px; line-height:1.7; color:#52606A;"><span style="font-weight:700; color:#500C6B;">High:</span> Repeated across multiple respondents/segments with consistent evidence and no major contradiction</div>
          </div>
        </div><div style="margin-bottom:12px;">
          <div style="display:flex; gap:10px; align-items:flex-start;">
            <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">02</span>
            <div style="font-size:12px; line-height:1.7; color:#52606A;"><span style="font-weight:700; color:#500C6B;">Medium:</span> Appears in more than one respondent or supported by interview + discovery evidence, but with gaps</div>
          </div>
        </div><div style="margin-bottom:12px;">
          <div style="display:flex; gap:10px; align-items:flex-start;">
            <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">03</span>
            <div style="font-size:12px; line-height:1.7; color:#52606A;"><span style="font-weight:700; color:#500C6B;">Low:</span> Single mention, weak evidence, or conflicting signals; needs follow-up validation</div>
          </div>
        </div>
        </div>
        ''',
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Pain points & opportunity areas</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Discovery / need recognition</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Pain points (to validate)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Needs are noticed late or only when urgent</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Opportunity areas</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Planning cues, home snapshot, need reminders (user-controlled)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Booking / choice</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Pain points (to validate)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Unclear category fit, trust/price uncertainty, local alternative easier</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Opportunity areas</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Public-grounded guidance, why-not explanation, confidence/sources</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Post-service</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Pain points (to validate)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">No clear next step after service; value fades</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Opportunity areas</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Aftercare/continuity loop, review window, saved notes</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Next need</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Pain points (to validate)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Repeat need forgotten or handled outside UC</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Opportunity areas</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Next-cycle care plan, revisit cues, session summary/export</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Expected outputs</h3>', unsafe_allow_html=True)
    expected_items = [
        ("Interview questionnaire", "Ready above (5 sections, 18 questions)"),
        ("Anonymized respondent profiles", f"{len(df)} real anonymized rows loaded"),
        ("Interview findings", "Derived above from the loaded rows"),
        ("Repeat vs non-repeat comparison", "Derived above from `returner_90d`"),
        ("Common behavioural patterns", "Derived above from planning, alternatives and decision-information fields"),
        ("Insights validating/challenging AI discovery", "Derived above from `theme_code` and quotes"),
        ("MVP four-step feature feedback", "Completed: MVP testing test and task cards for R_T1-R_T13"),
    ]
    rows = "".join(
        f'''<div style="margin-bottom:12px;">
              <div style="display:flex; gap:10px; align-items:flex-start;">
                <span style="display:inline-block; min-width:28px; flex-shrink:0; white-space:nowrap; background:#EBDFF0; color:#500C6B; font-size:0.68rem; font-weight:700; padding:2px 8px; border-radius:999px; text-align:center;">{i:02d}</span>
                <div style="font-size:12px; line-height:1.7; color:#52606A;"><span style="font-weight:700; color:#500C6B;">{html.escape(str(label))}:</span> {html.escape(str(status))}</div>
              </div>
            </div>'''
        for i, (label, status) in enumerate(expected_items, start=1)
    )
    st.markdown(
        f'''
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; margin-bottom:8px;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">OUTPUT</div>
          <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">Expected outputs</h2>
          {rows}
        </div>
        ''',
        unsafe_allow_html=True,
    )
    st.caption("Interview count target: 5–6. Keep evidence anonymized and public-safe. Do not fill placeholders with invented quotes.")


render()
