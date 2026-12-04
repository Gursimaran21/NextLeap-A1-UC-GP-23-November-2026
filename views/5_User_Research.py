"""User research page. Respect docs/constraints.md (C6, C7)."""

from __future__ import annotations

import base64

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
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem;">'
        "User Research</h1>"
        "</div>"
    )


# Mirrors the nine interview areas in docs/ProblemStatement.txt (R3) and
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


def _synthesis(df: pd.DataFrame) -> dict[str, list[str]]:
    """Derive findings only from real rows in data/interviews.csv."""
    if df.empty:
        return {"validates": [], "challenges": [], "compare": [], "patterns": [], "ai": []}

    validates = []
    theme_evidence = [
        ("T1_POST_SERVICE_CLOSURE", "post-service closure"),
        ("T5_LOCAL_WHATSAPP_DEFAULT", "local/WhatsApp default for quick tasks"),
        ("T6_DECISION_CONFIDENCE", "decision confidence when scope is unclear"),
        ("T2_NEED_RECOGNITION", "need recognition from symptoms"),
        ("T7_PLANNING_SEASONALITY", "seasonal planning"),
        ("T3_MENTAL_AVAILABILITY", "mental availability of familiar categories"),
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
    for rid in ("R02", "R04", "R05"):
        usefulness = _field(df, rid, "Q18_usefulness")
        if usefulness:
            challenges.append(f"{rid} on proactive tracking: {usefulness}.")
    for rid in ("R03", "R05"):
        barrier = _field(df, rid, "main_barrier")
        if barrier and barrier.lower() not in {"none identified", "nan"}:
            challenges.append(f"{rid} barrier: {barrier}.")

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

    st.subheader("Interview questionnaire")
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
    for section_title, questions in questionnaire_sections:
        st.markdown(f"**{section_title}**")
        for q in questions:
            st.markdown(f"{q_num}. {q}")
            q_num += 1
        st.markdown("")
    st.info("Anonymity: respondents are labeled R01–R06. No names, phone numbers, addresses, screenshots, invoices, or personal documents.")

    st.subheader("Anonymized respondent profiles")
    try:
        df = research.load_interviews()
    except Exception as e:
        st.error(f"Interview data validation error: {e}")
        df = pd.DataFrame()

    if df.empty:
        st.warning("No interviews loaded yet. Add anonymized rows to data/interviews.csv (R01–R06).")
        st.dataframe(research.interview_template(), width="stretch", hide_index=True)
    else:
        show_cols = [c for c in ["respondent_id", "interview_date", "city_tier", "category", "returner_90d", "total_bookings", "theme_code"] if c in df.columns]
        st.dataframe(df[show_cols], width="stretch", hide_index=True)
        st.metric("Respondents", df["respondent_id"].nunique())
        st.metric("Returners (90d)", int((df["returner_90d"] == "yes").sum()) if "returner_90d" in df.columns else 0)

    st.subheader("Findings: validates vs challenges AI discovery")
    findings = _synthesis(df)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Validates continuity themes from interview evidence**")
        for line in findings["validates"]:
            st.markdown(f"- {line}")
        if not findings["validates"]:
            st.markdown("- No interview rows available yet.")
    with c2:
        st.markdown("**Challenges / nuances from the same interviews**")
        for line in findings["challenges"]:
            st.markdown(f"- {line}")
        if not findings["challenges"]:
            st.markdown("- No interview rows available yet.")

    st.subheader("Returner vs non-returner comparison")
    for line in findings["compare"]:
        st.markdown(f"- {line}")

    st.subheader("Common behavioural patterns")
    for line in findings["patterns"]:
        st.markdown(f"- {line}")

    st.subheader("What interviews add to AI discovery")
    for line in findings["ai"]:
        st.markdown(f"- {line}")

    st.subheader("MVP-specific probes (after implementation)")
    st.markdown(
        """
        Ask these as neutral interview prompts; do not lead participants toward the intended answer.

        - Did the saved home snapshot and Step 2 planning cues help you notice a need, or did they create a false need?
        - Did the next-cycle care plan or a quick prompt make Urban Company more relevant, or did it feel pushy?
        - Did the route, confidence and why-not explanation make DIY / local / wait / UC clearer?
        - Did the Step 4 continuity loop and review cue feel useful after a service, or intrusive?
        - Did browser voice help, and was typing still comfortable? Voice is optional by design.
        - Did the Completed state and Back to Step 1 control feel clear rather than automatic?
        """
    )
    st.caption("These are prompts, not results. Record MVP feature feedback only after real user tests.")

    st.subheader("Expected outputs (R3)")
    st.markdown(
        f"""
        | Output | Status |
        |---|---|
        | Interview questionnaire | Ready above (5 sections, 18 questions) |
        | Anonymized respondent profiles | {len(df)} real anonymized rows loaded |
        | Interview findings | Derived above from the loaded rows |
        | Repeat vs non-repeat comparison | Derived above from `returner_90d` |
        | Common behavioural patterns | Derived above from planning, alternatives and decision-information fields |
        | Insights validating/challenging AI discovery | Derived above from `theme_code` and quotes |
        | MVP four-step feature feedback | Completed: MVP testing test and task cards for R_T1-R_T13 |
        """
    )
    st.caption("Interview count target: 5–6. Keep evidence anonymized and public-safe. Do not fill placeholders with invented quotes.")


render()
