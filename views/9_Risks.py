"""Risks, limitations and mitigations page. Respect docs/constraints.md."""

from __future__ import annotations

import base64
import io
import html

import pandas as pd
import streamlit as st

from src import config


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-14.png"


def _header_html() -> str:
    """Inline the HCA-LOGO-14 mark beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Home Care Assistant logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "Risks &amp; Limitations</h1>"
        "</div>"
    )


def _risk_table() -> pd.DataFrame:
    """Risk register grounded to project constraints (C1-C10), D2-D5, and MVP artifacts."""
    return pd.DataFrame([
        {
            "risk": "Public corpus bias over-represents complaints (T8-heavy signal)",
            "likelihood": "High", "severity": "High", "impact": "High",
            "mitigation": "Use bias report + continuity-vs-experience split (T6/T7/T8), keep source links/access dates, and validate with 5?6 interviews (C6).",
            "early_warning": "T8/complaint themes dominate while interviews show continuity/planning blockers (D2/D3).",
            "label": "Evidence", "color": "#E08A00",
        },
        {
            "risk": "Silent non-returners are missing from public data",
            "likelihood": "High", "severity": "High", "impact": "High",
            "mitigation": "State limitation explicitly; recruit both returners and non-returners within 90 days (C6) across multiple categories.",
            "early_warning": "Findings rely mostly on public posts/reviews and too few no-repeat interview cases.",
            "label": "Evidence", "color": "#E08A00",
        },
        {
            "risk": "Fabricated or weak evidence slips into deliverables",
            "likelihood": "Medium", "severity": "High", "impact": "High",
            "mitigation": "No-fabrication rule; use public-source log (C3), hand-labelled golden set, QA checks, and mark unknowns as TBD.",
            "early_warning": "Unsourced claims, missing labels/tests, or placeholder/TBD content presented as measured fact.",
            "label": "Integrity", "color": "#B00020",
        },
        {
            "risk": "Incorrect or unnecessary AI route/recommendation",
            "likelihood": "Medium", "severity": "High", "impact": "High",
            "mitigation": "Deterministic routing, golden-task audit, tool-choice checks, no-action routes, and confidence/clarifying-question fallback.",
            "early_warning": "UC route shown for vague/no-need cases; audit mismatch or false-urgency rises.",
            "label": "AI quality", "color": "#B00020",
        },
        {
            "risk": "Incomplete, stale, or misread public information",
            "likelihood": "Medium", "severity": "Medium", "impact": "Medium",
            "mitigation": "Use only permitted public sources (C3); show source links/access dates; keep planning cues non-UC-specific and confidence-labelled.",
            "early_warning": "Unsourced/stale reference content or users treating a planning cue as a confirmed service requirement.",
            "label": "Evidence", "color": "#E08A00",
        },
        {
            "risk": "MVP nudges unnecessary bookings (violates C1/C2 intent)",
            "likelihood": "Medium", "severity": "High", "impact": "High",
            "mitigation": "No discounts/spam/urgency (C1), no booking/account actions (C2), non-UC routes (DIY/local/wait/immediate-help), and anti-nudge guardrails.",
            "early_warning": "Booking-intent CTA/copy appears, UC is recommended by default, or feedback says 'pushy/not needed'.",
            "label": "Trust", "color": "#E08A00",
        },
        {
            "risk": "Low adoption or poor user experience in the 4-step flow",
            "likelihood": "Medium", "severity": "Medium", "impact": "Medium",
            "mitigation": "Keep flow short (calendar ? decision ? routine check ? reflection); run 5?6 task-based tests (MVP test script) and iterate on friction.",
            "early_warning": "Users drop before Step 3/4, skip save/check actions, or report confusion in decision support.",
            "label": "Adoption", "color": "#2C6EAA",
        },
        {
            "risk": "Over-reliance on AI over evidence/manual review",
            "likelihood": "Medium", "severity": "Medium", "impact": "Medium",
            "mitigation": "Deterministic fallback, transparent rationale/basis, human-labelled golden set, and QA/manual review before accepting outputs.",
            "early_warning": "AI output accepted without checking source, trace, or interview evidence.",
            "label": "Process", "color": "#2C6EAA",
        },
        {
            "risk": "PII leakage in corpus, interviews, logs, or exports (C3/C7)",
            "likelihood": "Low", "severity": "High", "impact": "High",
            "mitigation": "No PII collection (C7), PII redaction/schema validation, QA scan, and anonymous IDs (R01?R06) only.",
            "early_warning": "Phone/address/email/invoice/screenshot fields appear in data, logs, exports, or feedback.",
            "label": "Privacy", "color": "#B00020",
        },
        {
            "risk": "Streamlit Cloud ephemeral storage loses local artifacts",
            "likelihood": "Medium", "severity": "Medium", "impact": "Medium",
            "mitigation": "Use in-memory downloads, regenerate from source scripts/data, and commit final deliverables/outputs needed for demo.",
            "early_warning": "Generated files disappear after redeploy/restart or demo uses stale/missing outputs.",
            "label": "Delivery", "color": "#2C6EAA",
        },
        {
            "risk": "Category/city/household differences weaken the target segment",
            "likelihood": "Medium", "severity": "Medium", "impact": "Medium",
            "mitigation": "Vary category, city tier, household type, and booking frequency in interviews (C6); keep claims scoped to observed segments.",
            "early_warning": "Evidence comes from one category/city only or contradictions appear across segments.",
            "label": "Segment", "color": "#2C6EAA",
        },
        {
            "risk": "Browser voice transcript misrecognises the need",
            "likelihood": "Medium", "severity": "Medium", "impact": "Medium",
            "mitigation": "Show transcript for edit before use, keep typing available, and never route from raw voice without confirmation.",
            "early_warning": "Users frequently correct voice input, abandon after misrecognition, or wrong route is selected.",
            "label": "Implementation", "color": "#2C6EAA",
        },
        {
            "risk": "Local snapshots/exports are mistaken for saved account records",
            "likelihood": "Medium", "severity": "Medium", "impact": "Medium",
            "mitigation": "Label artifacts as session-only/local export; no upload/account linkage (C2/C3); clear XLSX/CSV/PDF download messages.",
            "early_warning": "Users expect saved history after refresh/login or ask where data is stored.",
            "label": "Implementation", "color": "#2C6EAA",
        },
        {
            "risk": "Grounded planning cues are mistaken for external validation",
            "likelihood": "Medium", "severity": "Medium", "impact": "Medium",
            "mitigation": "Show why/basis/source/confidence, keep routing deterministic/local, and avoid claims of confirmed service need or LLM-backed diagnosis.",
            "early_warning": "Users treat a cue as a confirmed UC requirement or ask for certainty the system cannot support.",
            "label": "AI quality", "color": "#B00020",
        },
        {
            "risk": "Completed state feels like a forced redirect or booking push",
            "likelihood": "Low", "severity": "High", "impact": "High",
            "mitigation": "Keep Step 4 as explicit Completed state with Back to Step 1 only; no auto-redirect, no booking CTA, no account action (C2).",
            "early_warning": "Users report being pushed to book/continue or expect automatic next action after completion.",
            "label": "Trust", "color": "#E08A00",
        },
    ])


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("Risks, likelihood, severity, mitigations, and early-warning signals. Color + label (not color-only).")

    df = _risk_table()
    cards = []
    for i, (_, r) in enumerate(df.iterrows(), start=1):
        color = str(r["color"])
        label = html.escape(str(r["label"]))
        risk = html.escape(str(r["risk"]))
        likelihood = html.escape(str(r["likelihood"]))
        severity = html.escape(str(r["severity"]))
        impact = html.escape(str(r["impact"]))
        mitigation = html.escape(str(r["mitigation"]))
        early = html.escape(str(r["early_warning"]))
        cards.append(f'''
<div style="border:1px solid #E6D9EA; border-radius:12px; background:#FFFFFF; margin-bottom:10px; overflow:hidden;">
<div style="display:flex; align-items:center; justify-content:space-between; gap:12px; padding:12px 14px; background:#FAF6FC; border-bottom:1px solid #EFE3F3; border-left:6px solid {color};">
<div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
<span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span>
<span style="font-size:0.9rem;font-weight:700;color:#500C6B;line-height:1.4;">{risk}</span>
</div>
<span style="display:inline-block;background:{color};color:#FFFFFF;font-size:0.64rem;padding:3px 10px;border-radius:999px;font-weight:700;white-space:nowrap;">{label}</span>
</div>
<div style="padding:12px 14px;">
<div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
<span style="background:#EBDFF0;color:#500C6B;font-size:0.68rem;padding:3px 9px;border-radius:999px;font-weight:700;">Likelihood: {likelihood}</span>
<span style="background:#EBDFF0;color:#500C6B;font-size:0.68rem;padding:3px 9px;border-radius:999px;font-weight:700;">Severity: {severity}</span>
<span style="background:#EBDFF0;color:#500C6B;font-size:0.68rem;padding:3px 9px;border-radius:999px;font-weight:700;">Impact: {impact}</span>
</div>
<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
<div style="background:#FAF6FC;border:1px solid #EFE3F3;border-radius:8px;padding:10px 12px;">
<div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.05em;font-weight:700;color:#500C6B;margin-bottom:4px;">Mitigation</div>
<div style="font-size:0.8rem;line-height:1.55;color:#3B4C57;">{mitigation}</div>
</div>
<div style="background:#FAF6FC;border:1px solid #EFE3F3;border-radius:8px;padding:10px 12px;">
<div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.05em;font-weight:700;color:#500C6B;margin-bottom:4px;">Early-warning signal</div>
<div style="font-size:0.8rem;line-height:1.55;color:#3B4C57;">{early}</div>
</div>
</div>
</div>
</div>''')
    st.markdown("".join(cards), unsafe_allow_html=True)

    st.markdown('<h3 style="color:#500C6B;">Risk register (table)</h3>', unsafe_allow_html=True)
    reg = df.drop(columns=["color"]).copy()
    reg.insert(0, "S.No.", range(1, len(reg) + 1))

    header = "".join(
        f'<th style="background:#EBDFF0;color:#500C6B;text-align:left;padding:10px 10px;border:1px solid #D9C7E2;font-weight:700;">{html.escape(str(c))}</th>'
        for c in reg.columns
    )
    rows = []
    for _, row in reg.iterrows():
        tds = []
        for i, c in enumerate(reg.columns):
            weight = "700" if i == 0 else "400"
            tds.append(
                f'<td style="padding:9px 10px;border:1px solid #E6D9EA;color:#500C6B;font-weight:{weight};vertical-align:top;line-height:1.5;">{html.escape(str(row[c]))}</td>'
            )
        rows.append(f"<tr>{''.join(tds)}</tr>")
    st.markdown(
        f'<div style="overflow-x:auto; margin-bottom:10px;"><table style="width:100%; border-collapse:collapse; font-size:0.83rem; min-width:1100px;"><thead><tr>{header}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>',
        unsafe_allow_html=True,
    )

    def _build_risk_xlsx(dataframe: pd.DataFrame) -> bytes:
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            dataframe.to_excel(writer, index=False, sheet_name="Risk register")
            ws = writer.sheets["Risk register"]
            from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
            header_font = Font(color="500C6B", bold=True)
            header_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
            data_fill = PatternFill(fill_type="solid", fgColor="EFE3F3")
            side = Side(style="thin", color="500C6B")
            border = Border(left=side, right=side, top=side, bottom=side)
            for cell in ws[1]:
                cell.font = header_font
                cell.fill = header_fill
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)
            for row in ws.iter_rows(min_row=2):
                for idx, cell in enumerate(row, start=1):
                    cell.font = Font(color="500C6B", bold=(idx == 1))
                    cell.fill = data_fill
                    cell.border = border
                    cell.alignment = Alignment(vertical="top", wrap_text=True)
            for col in ws.columns:
                max_len = max((len(str(c.value)) if c.value else 0) for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 2, 12), 42)
        return buf.getvalue()

    st.markdown(
        '''
        <style>
        div[data-testid="stDownloadButton"] > button {
            background-color: #500C6B !important;
            color: #FFFFFF !important;
            border: 1px solid #500C6B !important;
        }
        div[data-testid="stDownloadButton"] > button:hover,
        div[data-testid="stDownloadButton"] > button:focus {
            background-color: #500C6B !important;
            color: #FFFFFF !important;
            border: 1px solid #500C6B !important;
        }
        </style>
        ''',
        unsafe_allow_html=True,
    )

    @st.fragment
    def _risk_downloads() -> None:
        left, _ = st.columns([3.1, 6.9])
        with left:
            c1, c2 = st.columns(2, gap="small")
        with c1:
            xlsx_clicked = st.download_button(
                "Download Risk register (XLSX)",
                data=_build_risk_xlsx(reg),
                file_name="risk_register.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_risk_register_xlsx",
            )
        with c2:
            csv_clicked = st.download_button(
                "Download Risk register (CSV)",
                data=reg.to_csv(index=False).encode("utf-8"),
                file_name="risk_register.csv",
                mime="text/csv",
                key="dl_risk_register_csv",
            )
        msg_col, _ = st.columns([4, 6])
        with msg_col:
            if xlsx_clicked:
                st.success("Risk register (XLSX) is downloaded.")
            elif csv_clicked:
                st.success("Risk register (CSV) is downloaded.")

    _risk_downloads()

    # ---------- helper ----------
    def _card_section(title: str, inner_html: str, subtitle: str = "") -> None:
        sub = f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57; margin-bottom:10px;">{subtitle}</div>' if subtitle else ""
        st.markdown(f'<h3 style="color:#500C6B;">{title}</h3>', unsafe_allow_html=True)
        st.markdown(
            '<div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">'
            + sub + inner_html + '</div>',
            unsafe_allow_html=True,
        )

    def _mini_card(title: str, body: str, badge: str = "") -> str:
        b = f'<span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;margin-left:6px;">{badge}</span>' if badge else ""
        return (
            '<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">'
            f'<div style="font-size:0.84rem;font-weight:700;color:#500C6B; margin-bottom:6px;">{title}{b}</div>'
            f'<div style="font-size:0.8rem; line-height:1.55; color:#3B4C57;">{body}</div></div>'
        )

    # 1) Top 3-5 priority risks
    _card_section(
        "Top 3–5 priority risks (watchlist)",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("1. Incorrect/unnecessary AI recommendations", "<b style='color:#500C6B;'>Why priority:</b> Direct trust/safety harm; can create false urgency or wrong action.<br><b style='color:#500C6B;'>Watch now:</b> bad-route rate, no-need respect, golden-task mismatches.", "P1")
        + _mini_card("2. MVP nudges unnecessary bookings / trust harm", "<b style='color:#500C6B;'>Why priority:</b> Conflicts with C1/C2 and project goal (useful continuity, not push).<br><b style='color:#500C6B;'>Watch now:</b> non-UC route share, pushy feedback, no-booking CTA compliance.", "P1")
        + _mini_card("3. Public corpus bias / silent non-returners", "<b style='color:#500C6B;'>Why priority:</b> Can make the problem framing wrong before pilot.<br><b style='color:#500C6B;'>Watch now:</b> T8 dominance, interview contradiction, missing non-returner evidence.", "P1")
        + _mini_card("4. PII leakage / privacy boundary break (C3)", "<b style='color:#500C6B;'>Why priority:</b> High-severity trust/legal risk even if likelihood is low.<br><b style='color:#500C6B;'>Watch now:</b> QA PII scan hits, free-text fields, export/log contents.", "P1")
        + _mini_card("5. Fabricated/weak evidence", "<b style='color:#500C6B;'>Why priority:</b> Invalidates submission credibility and decisions.<br><b style='color:#500C6B;'>Watch now:</b> unsourced claims, missing labels/tests, placeholder leakage.", "P2")
        + '</div>',
        "Priority based on user-trust harm, C1/C2/C3 impact, and decision validity (not just likelihood)."
    )

    # 2) Risk-to-metric mapping
    _card_section(
        "Risk-to-metric mapping (top risks)",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Incorrect/unnecessary AI recommendations", "<b style='color:#500C6B;'>Metric/threshold:</b> bad-route/false-urgency rate <b>&gt;10%</b> or any unsafe case = alert; tool accuracy/route accuracy from golden audit tracked per run.<br><b style='color:#500C6B;'>Source:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/audit_results.json</span>", "Guardrail")
        + _mini_card("Nudges unnecessary bookings / no-need disrespect", "<b style='color:#500C6B;'>Metric/threshold:</b> no-need respect <b>&lt;90%</b> = tighten rules; non-UC route share should remain meaningful (not near-100% UC).<br><b style='color:#500C6B;'>Source:</b> audit + <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>mvp_feedback.jsonl</span>", "Guardrail")
        + _mini_card("Low trust / poor usefulness", "<b style='color:#500C6B;'>Metric/threshold:</b> negative trend in “useful/matched real need” feedback or repeated “pushy” feedback = pause copy/flow.<br><b style='color:#500C6B;'>Source:</b> MVP feedback + session notes.", "Trust")
        + _mini_card("Public corpus bias / silent non-returners", "<b style='color:#500C6B;'>Metric/threshold:</b> T8 dominance or complaint-share far above interview signal = evidence warning; non-returner interview count &lt;2 = limitation remains open.<br><b style='color:#500C6B;'>Source:</b> discovery results + interview notes.", "Evidence")
        + _mini_card("PII leakage (C3)", "<b style='color:#500C6B;'>Metric/threshold:</b> any QA PII scan hit in logs/exports/free text = <b>block/review immediately</b>.<br><b style='color:#500C6B;'>Source:</b> QA checks, log/export review.", "Privacy")
        + _mini_card("Low adoption / UX friction", "<b style='color:#500C6B;'>Metric/threshold:</b> calendar engagement &lt;40% pilot target or drop-off before Step 3 in tests = iterate flow.<br><b style='color:#500C6B;'>Source:</b> session events + usability tests.", "Adoption")
        + '</div>',
        "Thresholds are MVP guardrails (directional where noted); final pilot thresholds TBD with real data."
    )

    # 3) Severity x likelihood matrix
    matrix_html = '''
<div style="display:grid; grid-template-columns:140px 1fr 1fr 1fr; gap:10px; align-items:stretch;">
  <div></div>
  <div style="text-align:center;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.05em;font-weight:700;color:#500C6B;">Low severity</div>
  <div style="text-align:center;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.05em;font-weight:700;color:#500C6B;">Medium severity</div>
  <div style="text-align:center;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.05em;font-weight:700;color:#500C6B;">High severity</div>

  <div style="display:flex;align-items:center;font-size:0.78rem;font-weight:700;color:#500C6B;">High likelihood</div>
  <div style="background:#FAF6FC;border:1px solid #EFE3F3;border-radius:8px;padding:12px;min-height:72px;color:#6B7280;font-size:0.8rem;line-height:1.5;">No current mapped risk</div>
  <div style="background:#FFF7E6;border:1px solid #F3E2B8;border-radius:8px;padding:12px;min-height:72px;color:#7A4A00;font-size:0.8rem;line-height:1.5;">No current mapped risk</div>
  <div style="background:#FBE9EE;border:1px solid #F2C9D3;border-radius:8px;padding:12px;min-height:72px;color:#7A1F2B;font-size:0.8rem;line-height:1.5;">Public corpus bias silent non-returners</div>

  <div style="display:flex;align-items:center;font-size:0.78rem;font-weight:700;color:#500C6B;">Medium likelihood</div>
  <div style="background:#FAF6FC;border:1px solid #EFE3F3;border-radius:8px;padding:12px;min-height:72px;color:#6B7280;font-size:0.8rem;line-height:1.5;">No current mapped risk</div>
  <div style="background:#FFF7E6;border:1px solid #F3E2B8;border-radius:8px;padding:12px;min-height:72px;color:#7A4A00;font-size:0.8rem;line-height:1.5;">Outdated info; Low adoption; Over-reliance on AI; Ephemeral storage; Category/city differences; Voice misrecognition; Snapshot/export confusion</div>
  <div style="background:#FBE9EE;border:1px solid #F2C9D3;border-radius:8px;padding:12px;min-height:72px;color:#7A1F2B;font-size:0.8rem;line-height:1.5;">Fabricated/weak evidence; Incorrect/unnecessary AI route; MVP nudges unnecessary bookings (C1/C2); Grounded planning cues mistaken for validation</div>

  <div style="display:flex;align-items:center;font-size:0.78rem;font-weight:700;color:#500C6B;">Low likelihood</div>
  <div style="background:#FAF6FC;border:1px solid #EFE3F3;border-radius:8px;padding:12px;min-height:72px;color:#6B7280;font-size:0.8rem;line-height:1.5;">No current mapped risk</div>
  <div style="background:#FAF6FC;border:1px solid #EFE3F3;border-radius:8px;padding:12px;min-height:72px;color:#6B7280;font-size:0.8rem;line-height:1.5;">No current mapped risk</div>
  <div style="background:#FFF7E6;border:1px solid #F3E2B8;border-radius:8px;padding:12px;min-height:72px;color:#7A4A00;font-size:0.8rem;line-height:1.5;">PII leakage (C3/C7); Completed state feels like forced redirect/push (C2)</div>
</div>
<div style="display:flex; gap:14px; flex-wrap:wrap; margin-top:10px; font-size:0.75rem; color:#3B4C57;">
  <span><span style="display:inline-block;width:10px;height:10px;background:#FBE9EE;border:1px solid #F2C9D3;border-radius:2px;margin-right:6px;"></span>Priority watch</span>
  <span><span style="display:inline-block;width:10px;height:10px;background:#FFF7E6;border:1px solid #F3E2B8;border-radius:2px;margin-right:6px;"></span>Monitor / mitigate</span>
  <span><span style="display:inline-block;width:10px;height:10px;background:#FAF6FC;border:1px solid #EFE3F3;border-radius:2px;margin-right:6px;"></span>Lower priority</span>
</div>
'''
    _card_section("Severity × likelihood matrix (visual)", matrix_html, "Simple prioritization view (not a statistical model). High-severity items are monitored even when likelihood is low.")

    # 4) Pre-mortem / failure scenarios
    _card_section(
        "Pre-mortem / failure scenarios",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Useful but no return", "Users like the calendar/checklist once but don’t revisit. <b style='color:#500C6B;'>Signal:</b> low continuity-loop reuse / repeat session rate. <b style='color:#500C6B;'>Response:</b> improve re-entry cue, simplify Step 2/4.")
        + _mini_card("Voice misrecognition causes wrong route", "Browser transcript mishears service/urgency and routes incorrectly. <b style='color:#500C6B;'>Signal:</b> users edit transcript often or abandon after voice. <b style='color:#500C6B;'>Response:</b> keep edit-before-route, show typed fallback.")
        + _mini_card("Users treat cues as service confirmation", "A planning cue is interpreted as “UC says I need this now”. <b style='color:#500C6B;'>Signal:</b> trust feedback confusion, unnecessary bookings. <b style='color:#500C6B;'>Response:</b> strengthen “basis/confidence/not a diagnosis” copy.")
        + _mini_card("Bias drives wrong problem focus", "Public complaints push T8/quality narrative while real blocker is continuity/forgetfulness. <b style='color:#500C6B;'>Signal:</b> interview contradiction. <b style='color:#500C6B;'>Response:</b> reweight evidence, keep limitation visible.")
        + _mini_card("Pilot feels pushy", "Users perceive reminders/follow-up as sales nudges. <b style='color:#500C6B;'>Signal:</b> “felt pushy/not needed” feedback. <b style='color:#500C6B;'>Response:</b> pause prompts, remove urgency cues, reinforce opt-in.")
        + _mini_card("Demo breaks / stale outputs", "Missing JSON/log/export or environment mismatch on demo day. <b style='color:#500C6B;'>Signal:</b> app errors, missing artifacts. <b style='color:#500C6B;'>Response:</b> regenerate from source, use committed outputs, fallback screenshots.")
        + '</div>'
    )


    # 5) Limitation vs risk split
    _card_section(
        "Limitation vs risk split",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Known limitations (true now)", "? Public corpus is review/complaint-biased; silent non-returners are under-observed.<br>? No causal proof of 90-day repeat lift (proxy signals only).<br>? Deterministic audit = system self-check, not real-user performance.<br>? No PII/account linkage (C3) limits longitudinal measurement.<br>? Small samples (interviews/tests/audit) can be noisy.", "Observed")
        + _mini_card("Future risks (may happen later)", "? Wrong/noisy routing causes false urgency or missed need.<br>? Users perceive flow as pushy/salesy.<br>? Voice/transcript errors cause wrong action.<br>? PII accidentally enters logs/exports.<br>? Stale outputs/docs drift create demo or decision errors.", "Potential")
        + '</div>'
    )

    # 6) Confidence/evidence strength per risk
    conf_rows = [
        ("Public corpus bias over-represents complaints (T8-heavy signal)","Observed"),
        ("Silent non-returners are missing from public data","Observed"),
        ("Fabricated or weak evidence slips into deliverables","Assumed"),
        ("Incorrect or unnecessary AI route/recommendation","Observed"),
        ("Incomplete, stale, or misread public information","Assumed"),
        ("MVP nudges unnecessary bookings (violates C1/C2 intent)","Assumed"),
        ("Low adoption or poor user experience in the 4-step flow","Assumed"),
        ("Over-reliance on AI over evidence/manual review","Assumed"),
        ("PII leakage in corpus, interviews, logs, or exports (C3/C7)","Assumed"),
        ("Streamlit Cloud ephemeral storage loses local artifacts","Observed"),
        ("Category/city/household differences weaken the target segment","Assumed"),
        ("Browser voice transcript misrecognises the need","Assumed"),
        ("Local snapshots/exports are mistaken for saved account records","Assumed"),
        ("Grounded planning cues are mistaken for external validation","Assumed"),
        ("Completed state feels like a forced redirect or booking push","Assumed"),
    ]
    conf_cards = []
    for i,(risk,conf) in enumerate(conf_rows, start=1):
        conf_cards.append(
            '<div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px; display:flex; justify-content:space-between; gap:10px; align-items:flex-start;">'
            f'<div style="font-size:0.8rem; line-height:1.5; color:#3B4C57;"><span style="color:#500C6B;font-weight:700;">{i:02d}.</span> {risk}</div>'
            f'<span style="display:inline-block;background:#EBDFF0;color:#500C6B;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;white-space:nowrap;">{conf}</span>'
            '</div>'
        )
    _card_section("Confidence / evidence strength per risk", '<div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">' + ''.join(conf_cards) + '</div>',
                  "Observed = seen in current artifacts/tests; Assumed = plausible but not yet measured in pilot; TBD = unknown.")

    # 7) Risk interdependencies
    _card_section(
        "Risk interdependencies",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Evidence chain", "Public corpus bias + silent non-returners ? wrong problem framing ? weak AI rules ? incorrect/unnecessary recommendations.")
        + _mini_card("Trust chain", "Incorrect AI recommendations / false urgency ? ?felt pushy? feedback ? trust drop ? low adoption / no repeat use.")
        + _mini_card("Measurement chain", "Missing events / schema drift / broken trace coverage ? unreliable metrics ? false confidence in decisions.")
        + _mini_card("Delivery chain", "Ephemeral storage / stale outputs / docs drift ? demo mismatch ? fabricated-or-weak-evidence perception.")
        + '</div>'
    )

    # 8) Detection source + leading/lagging
    _card_section(
        "Detection source by risk & leading/lagging indicators",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("AI quality / wrong route", "<b style='color:#500C6B;'>Source:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/audit_results.json</span>, <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>tool_trace.jsonl</span>.<br><b style='color:#500C6B;'>Speed:</b> per run / same day.<br><b style='color:#500C6B;'>Leading:</b> mismatch rate. <b style='color:#500C6B;'>Lagging:</b> trust complaints.")
        + _mini_card("Trust / pushiness / no-need", "<b style='color:#500C6B;'>Source:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>mvp_feedback.jsonl</span>, usability notes.<br><b style='color:#500C6B;'>Speed:</b> per session / test round.<br><b style='color:#500C6B;'>Leading:</b> no-need respect, non-UC share. <b style='color:#500C6B;'>Lagging:</b> drop-off/non-return.")
        + _mini_card("Evidence bias / weak evidence", "<b style='color:#500C6B;'>Source:</b> discovery results, interview notes, QA checks.<br><b style='color:#500C6B;'>Speed:</b> per review cycle.<br><b style='color:#500C6B;'>Leading:</b> T8 dominance, missing segments. <b style='color:#500C6B;'>Lagging:</b> wrong prioritization.")
        + _mini_card("Privacy / data quality / delivery", "<b style='color:#500C6B;'>Source:</b> QA PII scan, schema checks, app logs, export checks.<br><b style='color:#500C6B;'>Speed:</b> immediate to same day.<br><b style='color:#500C6B;'>Leading:</b> missing/duplicate events. <b style='color:#500C6B;'>Lagging:</b> broken demo/report.")
        + '</div>'
    )

    # 9) Prevent/Detect/Respond + safe fallback + kill-switch
    _card_section(
        "Prevent / Detect / Respond controls, safe fallback & kill-switch",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Prevent", "No-booking CTA; no discounts/spam/urgency copy (C1/C2); no PII capture (C3); typed fallback; source/confidence labels; deterministic routing rules.")
        + _mini_card("Detect", "Golden-task audit, tool traces, MVP feedback, QA PII/schema checks, interview contradiction checks, manual review before accepting outputs.")
        + _mini_card("Respond", "Pause affected flow/copy, tighten rules, re-run audit, mark claim as TBD/limitation, regenerate outputs from source, rollback to safe fallback.")
        + _mini_card("Safe fallback behavior (when uncertain)", "Ask a clarifying question or return <b>WAIT_AND_WATCH / NO_ACTION / DIY / local help</b> as appropriate. Never force UC booking. Never infer from missing PII.")
        + _mini_card("Kill-switch criteria (pilot)", "Any PII leak; any unsafe/medical-like instruction; bad-route/false-urgency &gt;10% or repeated unsafe case; repeated ?pushy/unnecessary? feedback; broken trace/logging that prevents measurement.", "Hard stop")
        + '</div>'
    )

    # 10) User-impact view
    _card_section(
        "User-impact view (trust/harm vs project/delivery impact)",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("User harm / trust impact", "Wrong recommendation, false urgency, unnecessary booking nudge, confusing voice transcript, privacy leak, unsafe/overconfident guidance. <b style='color:#500C6B;'>Priority:</b> highest (C1/C2/C3/safety).")
        + _mini_card("Project / delivery impact", "Stale outputs, ephemeral storage loss, docs drift, demo failure, missing evidence, noisy metrics. <b style='color:#500C6B;'>Priority:</b> high for credibility, but fix without adding user harm.")
        + '</div>'
    )

    # 11) Test coverage map
    _card_section(
        "Test coverage map",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Covered now", "AI routing/tool choice: golden-task deterministic audit (<span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/audit_results.json</span>).<br>Basic UI/flow: manual smoke tests.<br>Evidence presence: repo artifacts/QA checks.")
        + _mini_card("Partially covered", "Usability/adoption: 3-user test plan walkthroughs (R_T1?R_T3) completed; broader pilot pending.<br>Trust/no-need: scenario checks + feedback fields, but small sample.")
        + _mini_card("Not covered yet (TBD)", "Real-user longitudinal return behavior, real 90-day repeat impact, large-sample voice transcript accuracy, cross-city/category performance at scale.")
        + _mini_card("Next tests to add", "Pilot usability sessions (5?6), no-need scenario tests, voice-edit-before-route tests, PII/log schema checks before each readout.")
        + '</div>'
    )

    # 12) Pilot go/no-go + release readiness
    _card_section(
        "Pilot go/no-go checklist & release-readiness",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Go / No-go checklist", "? No PII in logs/exports/screens. <b style='color:#500C6B;'>(Pass/Fail)</b><br>? No-booking CTA / no urgency copy confirmed. <b style='color:#500C6B;'>(Pass/Fail)</b><br>? Golden audit reviewed; unsafe/bad-route cases fixed. <b style='color:#500C6B;'>(Pass/Fail)</b><br>? Trace/logging working for key events. <b style='color:#500C6B;'>(Pass/Fail)</b><br>? Fallback path (typed/no-action) works. <b style='color:#500C6B;'>(Pass/Fail)</b>")
        + _mini_card("Release-readiness by category", "Evidence: <b>TBD/Pass</b> (corpus + interviews documented).<br>AI: <b>Pass (deterministic audit)</b> / real-user TBD.<br>Trust: <b>Partial</b> (guardrails present; pilot feedback TBD).<br>Privacy: <b>Pass (design)</b> / verify before pilot.<br>Delivery: <b>Partial</b> (regenerate-from-source ready; cloud ephemeral risk).")
        + '</div>'
    )

    # 13) Decision log / risk acceptance
    _card_section(
        "Decision log / risk acceptance",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Accepted for MVP (with controls)", "Ephemeral storage risk (mitigated by regenerate/download).<br>Small-sample/noisy evidence (labeled as proxy/TBD).<br>Browser voice variability (typed fallback + transcript edit).")
        + _mini_card("Must be mitigated before wider pilot", "Any PII leakage path.<br>Unsafe/false-urgency routing.<br>Pushy booking/urgency copy.<br>Missing trace/logging for measured metrics.")
        + _mini_card("Needs evidence before decision", "Real repeat impact (90-day).<br>Adoption/return behavior beyond 3-user walkthroughs.<br>Category/city differences.", "TBD")
        + '</div>'
    )

    # 14) Response SLA / escalation path
    _card_section(
        "Response SLA / escalation path",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("High severity (PII, unsafe advice, false urgency)", "<b style='color:#500C6B;'>Immediate:</b> same day / before next test session. Pause affected flow. <b style='color:#500C6B;'>Escalate to:</b> project owner + reviewer (TBD names).")
        + _mini_card("Medium severity (UX confusion, stale output, metric noise)", "<b style='color:#500C6B;'>Response:</b> within 1?2 days or before next demo/readout. <b style='color:#500C6B;'>Escalate to:</b> feature owner (TBD).")
        + _mini_card("Low severity (copy/UI polish)", "<b style='color:#500C6B;'>Response:</b> next iteration backlog. <b style='color:#500C6B;'>Escalate to:</b> not required; track in change log.")
        + '</div>',
        "SLA is a lightweight MVP operating rule; owners are TBD."
    )

    # 15) Communication plan + ethical/safety boundaries + accessibility
    _card_section(
        "Communication plan, ethical/safety boundaries & accessibility",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("In-product communication plan", "Show source + confidence + ?why/basis? for planning cues. Label session-only/local snapshots. No booking CTA. Use plain-language disclaimers and next-step options (DIY/local/wait/UC).")
        + _mini_card("Ethical/safety boundary risks", "Risk: accidental medical/financial/legal advice or unsafe urgency framing.<br><b style='color:#500C6B;'>Hard stop:</b> do not diagnose/prescribe; for safety/urgent symptoms suggest immediate local professional help/emergency route as appropriate; avoid certainty.")
        + _mini_card("Accessibility/comprehension risk", "Users may misunderstand labels/routes/captions or voice transcript. <b style='color:#500C6B;'>Mitigation:</b> plain labels, editable transcript, typed fallback, visible ?session-only?/confidence notes, short stepwise flow.")
        + '</div>'
    )

    # 16) Data quality / recovery / external deps / drift / versioning / demo-day / manual / localization / sampling / false confidence / legal wording
    _card_section(
        "Operational & quality risks (data, delivery, process)",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Data-quality risks specific to metrics", "Missing events, duplicate logs, schema drift, broken trace coverage. <b style='color:#500C6B;'>Control:</b> schema checks, dedupe by event ID, trace-coverage check before readout.")
        + _mini_card("Recovery/restore plan", "If local exports/snapshots/logs are lost/corrupted (ephemeral cloud): regenerate from source scripts/data, use committed outputs, re-export XLSX/CSV/PDF; keep source-of-truth in repo.")
        + _mini_card("External dependency risks", "Browser speech API availability/permissions, Streamlit/platform/runtime issues, source links going stale/unavailable. <b style='color:#500C6B;'>Fallback:</b> typed input, local run, cached/source snapshots.")
        + _mini_card("Documentation drift risk", "PRD/metrics/UI claims get out of sync. <b style='color:#500C6B;'>Control:</b> single source-of-truth check against <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>src/config.py</span>, constraints, and audit outputs before demo.")
        + _mini_card("Versioning/audit-trail risk for outputs", "Unclear which run produced which JSON/log/export. <b style='color:#500C6B;'>Control:</b> timestamps in outputs, commit final artifacts, keep run notes/change log.")
        + _mini_card("Demo-day failure risks", "Missing files, broken deploy, stale outputs, env differences. <b style='color:#500C6B;'>Fallback:</b> local run, committed artifacts, screenshots/PDF backup, regenerate script.")
        + _mini_card("Dependency on manual process risk", "If manual QA/review is skipped under time pressure, bad copy/data can ship. <b style='color:#500C6B;'>Control:</b> minimum go/no-go checklist before pilot/demo.")
        + _mini_card("Localization/language risk", "Mixed Hindi/English inputs or transcript/term mismatch may reduce routing clarity. <b style='color:#500C6B;'>Control:</b> show transcript for edit, typed fallback, simple language, clarify when uncertain.")
        + _mini_card("Sampling/recruitment bias in MVP testing", "Test users too similar to team/network can overstate usability. <b style='color:#500C6B;'>Control:</b> vary category/city tier/household/booking frequency; include non-returners.")
        + _mini_card("?False confidence? reporting risk", "Polished metrics/charts may over-imply certainty. <b style='color:#500C6B;'>Control:</b> label proxy/TBD/observed-vs-assumed; show denominators and limitations.")
        + _mini_card("Legal/compliance wording review risk", "Disclaimers/copy may be inconsistent (not legal advice). <b style='color:#500C6B;'>Control:</b> consistent ?not medical/legal/financial advice?, no-booking/no-urgency language review before pilot.")
        + '</div>'
    )

    # 17) Unknowns / open questions
    _card_section(
        "Unknowns / open questions",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("Real repeat impact", "Will continuity support improve 90-day repeat completion? <b style='color:#500C6B;'>Evidence needed:</b> cohort experiment/readout with real data (TBD).")
        + _mini_card("Non-returner behavior", "Why do silent non-returners not come back? <b style='color:#500C6B;'>Evidence needed:</b> interviews with non-returners across categories/cities.")
        + _mini_card("Voice vs typed adoption", "Will voice reduce effort or add confusion? <b style='color:#500C6B;'>Evidence needed:</b> pilot usage + correction/abandon rates.")
        + _mini_card("Threshold calibration", "What are the right guardrail thresholds for pilot scale? <b style='color:#500C6B;'>Evidence needed:</b> first pilot baseline + denominators.")
        + '</div>'
    )

    # 18) Post-pilot learning plan
    _card_section(
        "Post-pilot learning plan",
        '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">'
        + _mini_card("What to collect", "Tool traces, feedback (useful/real-need/pushy), task completion, drop-off step, voice edit/abandon rate, no-need outcomes, audit reruns.")
        + _mini_card("How to retire/confirm risks", "Re-run golden audit after rule/copy changes; compare pre/post guardrails; review interview + feedback themes; mark each risk Observed/Reduced/Accepted with evidence.")
        + _mini_card("Decision after pilot", "Scale / iterate / pivot / stop per guardrails. Do not claim repeat lift without cohort data.", "Decision rule")
        + '</div>'
    )

    # 19) Change log
    _card_section(
        "Change log (lightweight)",
        '<div style="display:grid; grid-template-columns:1fr; gap:8px;">'
        + _mini_card("2026-05 ? Risks page expanded", "Added risk-to-metric mapping, pre-mortem scenarios, severity?likelihood matrix, watchlist, unknowns, decision log, user-impact view, go/no-go checklist, interdependencies, detection/controls, test coverage, SLA, communication/safety, operational risks, post-pilot learning plan. Existing 15 risk cards unchanged.")
        + '</div>'
    )



render()
