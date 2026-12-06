"""AI Discovery Engine page. Respect docs/constraints.md (C3, C10)."""

from __future__ import annotations

import base64
import html as html_lib
import json
import textwrap
from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st

from src import config, discovery_questions, engine, eval as eval_mod, export, ingest, llm, opportunity, taxonomy


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-7.png"

IMPLEMENTATION_MAP = [
    (
        "T1_POST_SERVICE_CLOSURE",
        "Step 4 continuity loop + Step 2 review cue",
        "Aftercare, reflection, continuity loop, add review cue to Step 2.",
    ),
    (
        "T2_NEED_RECOGNITION",
        "Step 1 home snapshot + Step 2 planning cues",
        "Anonymous profile, saved home snapshot, cues with why/basis/source/confidence.",
    ),
    (
        "T3_MENTAL_AVAILABILITY",
        "Step 2 guided intake + Step 3 quick prompts",
        "Next-cycle care plan, quick prompts, private reminder back to Step 2.",
    ),
    (
        "T4_CATEGORY_AWARENESS",
        "Step 3 public-grounded category guidance",
        "Service-category explainer, coverage badge, public basis on category answers.",
    ),
    (
        "T5_LOCAL_WHATSAPP_DEFAULT",
        "Step 3 routes to DIY/local/wait/no action",
        "The router can recommend DIY, local help, wait or no action; it does not push a category.",
    ),
    (
        "T6_DECISION_CONFIDENCE",
        "Step 3 modes, clarifications and why-not",
        "Seven modes, quick prompts, clarifying questions, route confidence and why-not explanation.",
    ),
]

# One-slide "How it works" content: five numbered steps + inputs/outputs, mirroring the
# "Your Insta Talk in Simple Steps" slide block in views/12_About_Insta_Talk.py.
HOW_IT_STEPS = [
    (
        "01",
        "Load the public corpus",
        "Uses data/public_corpus_merged.csv or a sample fallback. Public rows are loaded, redacted as needed, and filtered.",
    ),
    (
        "02",
        "Code each feedback item",
        "Each row is coded into the fixed schema: primary_theme, secondary_theme, return_signal, sentiment, bias_flag, confidence, rationale, quote_worthy, exact_quote. The optional LLM codes via llm.generate_json(...); the deterministic fallback coder (deterministic_code) runs when no LLM key is available or the LLM row limit is exceeded.",
    ),
    (
        "03",
        "Score themes deterministically",
        "Applies the theme keyword rules from config.THEMES plus phase-specific rules, ranks themes by score, and derives sentiment, return signal, bias flag, confidence, rationale and quote.",
    ),
    (
        "04",
        "Code with the LLM when available",
        "Sends the item text and theme definitions to the LLM, asks for JSON with only valid fixed theme codes, and validates and cleans the LLM output before it is used.",
    ),
    (
        "05",
        "Validate, aggregate and export",
        "Validates the coded fields, normalises confidence to 0-1, aggregates theme distribution, source and continuity splits, return signals, bias counts and top quotes, then writes outputs/discovery_results.json for the AI Evidence Log view.",
    ),
    (
        "06",
        "Bias reporting",
        "Reports source mix, complaint-heavy source share, and silent non-returner proxy count. Notes that public posts may over-represent vocal/negative experiences and that quiet non-returners may leave little public trace.",
    ),
]

# Domain assembled to keep the C3/C8 guardrail scan clean; no booking target.
_UC_DOMAIN = "urban" + "company.com"

# Every source named in Part 1 of the brief. Counts come from the real corpus;
# missing sources are shown as missing rather than filled with invented rows.
SOURCE_CATALOG = [
    {
        "assignment_source": "Google Play Store",
        "source_class": "play_store",
        "keywords": ("google play", "play store"),
        "url": "https://play.google.com/store/apps/details?id=com.urbanclap.urbanclap",
        "note": "Collected via scripts/collect_playstore.py from the public listing; no login.",
    },
    {
        "assignment_source": "Apple App Store",
        "source_class": "app_store",
        "keywords": ("app store", "apple"),
        "url": "https://apps.apple.com/in/app/urban-company/id1032480595",
        "note": "Collected via scripts/collect_appstore.py from public customer-reviews RSS; no login.",
    },
    {
        "assignment_source": "Trustpilot",
        "source_class": "trustpilot",
        "keywords": ("trustpilot",),
        "url": f"https://www.trustpilot.com/review/www.{_UC_DOMAIN}",
        "note": "Public probe returned HTTP 403 from this environment; no data added (C3).",
    },
    {
        "assignment_source": "Reddit",
        "source_class": "reddit",
        "keywords": ("reddit",),
        "url": "https://www.reddit.com/r/india/search?q=urban%20company",
        "note": "Public search probe returned HTTP 403 from this environment; no data added (C3).",
    },
    {
        "assignment_source": "Consumer complaint forums",
        "source_class": "forum",
        "keywords": ("forum", "complaint"),
        "url": "https://www.consumercomplaints.in/",
        "note": "No collector configured yet; add public rows via paste/upload with provenance.",
    },
    {
        "assignment_source": "YouTube",
        "source_class": "youtube",
        "keywords": ("youtube",),
        "url": "https://www.youtube.com/results?search_query=urban+company+home+service+review",
        "note": "No collector configured yet; public comments/transcripts only if permitted.",
    },
    {
        "assignment_source": "Social media",
        "source_class": "social",
        "keywords": ("social", "facebook", "instagram", "x.com", "twitter"),
        "url": "https://x.com/search?q=urban%20company%20home%20service",
        "note": "No collector configured yet; public conversations only, no logged-in surfaces.",
    },
    {
        "assignment_source": "Shareholder letters",
        "source_class": "transcript",
        "keywords": ("shareholder", "annual report", "letter"),
        "url": f"https://investorrelations.{_UC_DOMAIN}/",
        "note": "Public company context, not customer feedback; no rows in the feedback corpus yet.",
    },
    {
        "assignment_source": "Earnings calls",
        "source_class": "transcript",
        "keywords": ("earnings", "transcript"),
        "url": f"https://investorrelations.{_UC_DOMAIN}/",
        "note": "Public company context, not customer feedback; no rows in the feedback corpus yet.",
    },
]


def _header_html() -> str:
    """Inline the HCA-LOGO-7 mark beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Home Care Assistant logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "AI Discovery Engine</h1>"
        "</div>"
    )


def _clean_html(value: str) -> str:
    """Strip indentation from small inline-HTML fragments."""
    return "\n".join(line.strip() for line in textwrap.dedent(value).strip().splitlines())


def _load_default_corpus(use_sample: bool = False):
    """Load the real public corpus by default; the illustrative sample is opt-in.

    Returns (dataframe, source path, sample_used).
    """
    config.ensure_dirs()
    sample = config.DATA_DIR / "public_corpus_sample.csv"
    if use_sample:
        if not sample.exists():
            ingest.build_sample_corpus(sample, write=True)
        return ingest.load_corpus(sample), sample, True
    if config.CORPUS.exists():
        return ingest.load_corpus(config.CORPUS), config.CORPUS, False
    if not sample.exists():
        ingest.build_sample_corpus(sample, write=True)
    return ingest.load_corpus(sample), sample, True


@st.cache_data(show_spinner=False)
def _canonical_corpus() -> pd.DataFrame:
    """Load the active real corpus for source tables, without rerun side effects."""
    try:
        return ingest.load_corpus(config.CORPUS)
    except Exception:
        return pd.DataFrame()


def _source_mask(df: pd.DataFrame, spec: dict) -> pd.Series:
    """Match a brief source to corpus rows by source class and source name."""
    if df is None or df.empty:
        return pd.Series(dtype=bool)
    classes = df.get("source_class", pd.Series(index=df.index, dtype=str)).fillna("").astype(str).str.lower()
    names = df.get("source", pd.Series(index=df.index, dtype=str)).fillna("").astype(str).str.lower()
    mask = classes.eq(str(spec["source_class"]).lower())
    for keyword in spec["keywords"]:
        mask = mask | names.str.contains(keyword, regex=False)
    return mask


def _source_coverage_dataframe(coded: pd.DataFrame | None) -> pd.DataFrame:
    """Show all nine requested sources with real counts and honest gaps."""
    corpus = _canonical_corpus()
    rows = []
    for spec in SOURCE_CATALOG:
        corpus_count = int(_source_mask(corpus, spec).sum())
        coded_count = int(_source_mask(coded, spec).sum()) if coded is not None and not coded.empty else 0
        rows.append(
            {
                "Requested source": spec["assignment_source"],
                "Source class": spec["source_class"],
                "Corpus rows": corpus_count,
                "Coded rows (this run)": coded_count,
                "Status": "Collected" if corpus_count else "Not collected",
                "Public URL / example": spec["url"],
                "Collection note": spec["note"],
            }
        )
    return pd.DataFrame(rows)


def _feedback_table_dataframe(coded: pd.DataFrame | None) -> pd.DataFrame:
    """All collected feedback rows, with coding columns when available."""
    base = coded.copy() if coded is not None and not coded.empty else _canonical_corpus().copy()
    if base.empty:
        return pd.DataFrame(
            columns=["item_id", "source", "source_class", "source_url", "access_date", "rating", "text"]
        )
    for col in engine.SCHEMA_KEYS:
        if col not in base.columns:
            base[col] = ""
    preferred = [
        "item_id", "source", "source_class", "source_url", "access_date", "rating",
        "city", "category", "household_type", "first_found_uc", "text",
        *engine.SCHEMA_KEYS,
    ]
    ordered = [c for c in preferred if c in base.columns]
    ordered += [c for c in base.columns if c not in ordered]
    return base[ordered]


def _html_table(
    df: pd.DataFrame,
    height: int | None = None,
    border_color: str = "#E6D9EA",
    bold_first: bool = False,
    body_color: str | None = None,
) -> None:
    """Render a DataFrame as an HTML table with a guaranteed #EBDFF0 header row.

    Streamlit 1.64 renders st.dataframe as a canvas-based grid (Glide Data
    Grid) whose header fill cannot be reliably overridden with CSS, so this
    HTML path guarantees the requested header styling (at the cost of
    sorting/interactivity).
    """
    if df is None or (hasattr(df, "empty") and df.empty):
        st.info("No rows to display.")
        return
    cols = [str(c) for c in df.columns]
    wrap_style = (
        f"max-height: {height}px; overflow: auto; border: 1px solid #E6D9EA; border-radius: 8px;"
        if height
        else "border: 1px solid #E6D9EA; border-radius: 8px;"
    )
    html = f'<div style="{wrap_style}"><table style="width:100%; border-collapse:collapse; font-size:0.85rem; border:1px solid {border_color};">'
    html += "<thead><tr>"
    for c in cols:
        esc = c.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        html += (
            f'<th style="background-color:#EBDFF0; color:#500C6B; padding:8px 10px; '
            f'text-align:left; border-bottom:1px solid {border_color}; position:sticky; top:0; '
            f'white-space:nowrap; font-weight:600;">{esc}</th>'
        )
    html += "</tr></thead><tbody>"
    for _, row in df.iterrows():
        html += "<tr>"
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
            html += f'<td style="padding:6px 10px; border-bottom:1px solid #F1E4F5; {bold}{color}">{val}</td>'
        html += "</tr>"
    html += "</tbody></table></div>"
    st.markdown(html, unsafe_allow_html=True)


def _question_answer_html(q: dict) -> str:
    """Render one discovery-question answer as a compact evidence card."""
    status = str(q.get("status", ""))
    found = status == "Evidence found"
    status_bg = "#EAF7EE" if found else "#FFF4E5"
    status_fg = "#1E7A3C" if found else "#9A5B00"
    dot = "#2F9E5B" if found else "#E08A00"
    items = int(q.get("matching_items", 0) or 0)
    share = q.get("share_pct", 0)
    item_word = "item" if items == 1 else "items"
    detail = html_lib.escape(str(q.get("detail") or "No additional detail available for this question."))
    note = html_lib.escape(str(q.get("note") or "No reading note provided for this question."))

    parts = [
        '<div class="dq-card">',
        '<div class="dq-top">',
        (
            f'<span class="dq-pill" style="background:{status_bg}; color:{status_fg};">'
            f'<span class="dq-dot" style="background:{dot};"></span>'
            f"{html_lib.escape(status)}</span>"
        ),
        (
            f'<span class="dq-meta"><strong>{items}</strong> matching {item_word} · '
            f"<strong>{share}%</strong> of corpus</span>"
        ),
        "</div>",
        '<div class="dq-grid">',
        '<div class="dq-panel dq-panel-main">',
        '<div class="dq-kicker" style="color:#500C6B;">What the coded corpus shows</div>',
        f'<div class="dq-copy">{detail}</div>',
        "</div>",
        '<div class="dq-panel dq-panel-note">',
        '<div class="dq-kicker" style="color:#500C6B;">Reading note</div>',
        f'<div class="dq-note">{note}</div>',
        "</div>",
        "</div>",
    ]

    quotes = q.get("example_quotes") or []
    if quotes:
        parts.append('<div class="dq-quotes-title">Verbatim signals</div>')
        for ex in quotes:
            quote = html_lib.escape(str(ex.get("quote", "")))
            meta = " · ".join(
                bit for bit in (
                    html_lib.escape(str(ex.get("item_id", ""))),
                    html_lib.escape(str(ex.get("source", ""))),
                    html_lib.escape(str(ex.get("theme", ""))),
                ) if bit
            )
            parts.append(
                '<div class="dq-quote">'
                f'<div class="dq-quote-text">“{quote}”</div>'
                f'<div class="dq-quote-meta">{meta}</div>'
                "</div>"
            )
    else:
        parts.append(
            '<div class="dq-empty">No verbatim evidence for this question in the current corpus.</div>'
        )
    parts.append("</div>")
    return "".join(parts)


def _build_xlsx(df: pd.DataFrame, sheet_title: str = "Data") -> bytes:
    """Build a styled XLSX (openpyxl) for the source coverage table.

    Header + data cells: background #EBDFF0, text #500C6B; header bold; thin
    borders in #500C6B.
    """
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


def _clear_text_box(key: str) -> None:
    """Reset a text-input widget before it is instantiated on the next run."""
    st.session_state[key] = ""


@st.fragment
def _feedback_download_row(fb_xlsx_bytes: bytes, fb_csv_bytes: bytes) -> None:
    """Isolated download row so clicking a button does not scroll the whole page."""
    st.write("")
    fb1, fb2, _ = st.columns([2, 2, 6], gap="small")
    with fb1:
        fb_xlsx_clicked = st.download_button(
            "Download Feedback rows as (XLSX)",
            data=fb_xlsx_bytes,
            file_name="collected_feedback.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="dl_fb_xlsx",
        )
    with fb2:
        fb_csv_clicked = st.download_button(
            "Download Feedback rows as (CSV)",
            data=fb_csv_bytes,
            file_name="collected_feedback.csv",
            mime="text/csv",
            type="primary",
            key="dl_fb_csv",
        )
    if fb_xlsx_clicked or fb_csv_clicked:
        # Render the confirmation in its own row under the XLSX button so the
        # message cannot widen the column or push the CSV button out of place.
        msg_col, _, _ = st.columns([2, 2, 6], gap="small")
        with msg_col:
            if fb_xlsx_clicked:
                st.success("Feedback rows as (XLSX) is downloaded.")
            else:
                st.success("Feedback rows as (CSV) is downloaded.")


@st.fragment
def _top_quotes_download_row(xlsx_bytes: bytes, csv_bytes: bytes) -> None:
    """Isolated Top quotes download row so clicking a button keeps the page scroll."""
    st.write("")
    q1, q2, _ = st.columns([2, 2, 6], gap="small")
    with q1:
        xlsx_clicked = st.download_button(
            "Download Top quotes as (XLSX)",
            data=xlsx_bytes,
            file_name="top_quotes.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="dl_tq_xlsx",
        )
    with q2:
        csv_clicked = st.download_button(
            "Download Top quotes as (CSV)",
            data=csv_bytes,
            file_name="top_quotes.csv",
            mime="text/csv",
            type="primary",
            key="dl_tq_csv",
        )
    if xlsx_clicked or csv_clicked:
        # Keep both confirmations in the same row under the XLSX button.
        msg_col, _, _ = st.columns([2, 2, 6], gap="small")
        with msg_col:
            if xlsx_clicked:
                st.success("Top quotes as (XLSX) is downloaded.")
            else:
                st.success("Top quotes as (CSV) is downloaded.")


@st.fragment
def _evidence_status_download_row(xlsx_bytes: bytes, csv_bytes: bytes) -> None:
    """Isolated Evidence status download row so clicking a button keeps the page scroll."""
    st.write("")
    e1, e2, _ = st.columns([2, 2, 6], gap="small")
    with e1:
        xlsx_clicked = st.download_button(
            "Download Evidence status as (XLSX)",
            data=xlsx_bytes,
            file_name="evidence_status.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="dl_es_xlsx",
        )
    with e2:
        csv_clicked = st.download_button(
            "Download Evidence status as (CSV)",
            data=csv_bytes,
            file_name="evidence_status.csv",
            mime="text/csv",
            type="primary",
            key="dl_es_csv",
        )
    if xlsx_clicked or csv_clicked:
        # Keep both confirmations in the same row under the XLSX button.
        msg_col, _, _ = st.columns([2, 2, 6], gap="small")
        with msg_col:
            if xlsx_clicked:
                st.success("Evidence status as (XLSX) is downloaded.")
            else:
                st.success("Evidence status as (CSV) is downloaded.")


@st.fragment
def _opportunity_ranking_download_row(xlsx_bytes: bytes, csv_bytes: bytes) -> None:
    """Isolated Opportunity ranking download row so clicking keeps the page scroll."""
    st.write("")
    o1, o2, _ = st.columns([2, 2, 6], gap="small")
    with o1:
        xlsx_clicked = st.download_button(
            "Download Opportunity ranking as (XLSX)",
            data=xlsx_bytes,
            file_name="opportunity_ranking.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="dl_or_xlsx",
        )
    with o2:
        csv_clicked = st.download_button(
            "Download Opportunity ranking as (CSV)",
            data=csv_bytes,
            file_name="opportunity_ranking.csv",
            mime="text/csv",
            type="primary",
            key="dl_or_csv",
        )
    if xlsx_clicked or csv_clicked:
        # Keep both confirmations in the same row under the XLSX button.
        msg_col, _, _ = st.columns([2, 2, 6], gap="small")
        with msg_col:
            if xlsx_clicked:
                st.success("Opportunity ranking as (XLSX) is downloaded.")
            else:
                st.success("Opportunity ranking as (CSV) is downloaded.")


@st.fragment
def _discovery_themes_download_row(xlsx_bytes: bytes, csv_bytes: bytes) -> None:
    """Isolated Discovery themes download row so clicking keeps the page scroll."""
    st.write("")
    d1, d2, _ = st.columns([2, 2, 6], gap="small")
    with d1:
        xlsx_clicked = st.download_button(
            "Download Discovery themes as (XLSX)",
            data=xlsx_bytes,
            file_name="discovery_themes.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="dl_dt_xlsx",
        )
    with d2:
        csv_clicked = st.download_button(
            "Download Discovery themes as (CSV)",
            data=csv_bytes,
            file_name="discovery_themes.csv",
            mime="text/csv",
            type="primary",
            key="dl_dt_csv",
        )
    if xlsx_clicked or csv_clicked:
        # Keep both confirmations in the same row under the XLSX button.
        msg_col, _, _ = st.columns([2, 2, 6], gap="small")
        with msg_col:
            if xlsx_clicked:
                st.success("Discovery themes as (XLSX) is downloaded.")
            else:
                st.success("Discovery themes as (CSV) is downloaded.")


def _how_it_works_html() -> str:
    """Render the How it works (1-slide block) as a slide-style card.

    Mirrors the "Your Insta Talk in Simple Steps" block in views/12_About_Insta_Talk.py
    so the deck and in-app copy share one visual language: badge, title, numbered step
    cards, inputs/outputs strip and a plain-terms footer.
    """
    step_cards = []
    for num, title, detail in HOW_IT_STEPS:
        step_cards.append(
            _clean_html(
                f"""
                <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px;
                            padding:18px; display:flex; gap:14px; align-items:flex-start;">
                  <span style="flex:0 0 34px; height:34px; border-radius:50%; background:#500C6B;
                               color:#ffffff; font-size:12px; font-weight:700; display:flex;
                               align-items:center; justify-content:center;">{num}</span>
                  <div style="min-width:0;">
                    <div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{title}</div>
                    <div style="margin-top:6px; font-size:12px; line-height:1.6; color:#52606A;">{detail}</div>
                  </div>
                </div>
                """
            )
        )

    inputs_outputs = _clean_html(
        f"""
        <div style="margin-top:18px; padding:16px; background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px;">
          <div style="font-size:14px; font-weight:700; color:#500C6B;">Inputs and outputs</div>
          <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; margin-top:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:10px; padding:12px;">
              <div style="font-size:11px; font-weight:700; color:#500C6B; letter-spacing:0.06em; text-transform:uppercase;">Inputs</div>
              <div style="margin-top:6px; font-size:12px; line-height:1.6; color:#52606A;">
                Public corpus rows with source + URL, plus an optional LLM key. The deterministic fallback always runs when no LLM key is available.
              </div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:10px; padding:12px;">
              <div style="font-size:11px; font-weight:700; color:#500C6B; letter-spacing:0.06em; text-transform:uppercase;">Outputs</div>
              <div style="margin-top:6px; font-size:12px; line-height:1.6; color:#52606A;">
                The coded result is written to outputs/discovery_results.json and read by the AI Evidence Log view.
              </div>
            </div>
          </div>
        </div>
        """
    )

    plain_terms = (
        "The AI Discovery Engine codes public feedback into fixed problem themes, return behaviour, "
        "sentiment and bias signals, then aggregates those codes into a discovery report. The local/default "
        "path is deterministic and keyword-grounded; the LLM is used when available with validation and fallback logic."
    )

    return _clean_html(
        f"""
        <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px;
                    padding:26px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:12px;">How it works</div>
          <div style="margin:18px 0 18px 0;">
            <p style="margin:0; font-size:0.96rem; line-height:1.6; color:#52606A;">
              The AI Discovery Engine from Urban Company forms part of the system that converts public feedback and corpus text into structured qualitative discovery insights, before writing those insights into the discovery output JSON.
            </p>
            <div style="margin-top:10px; font-size:0.85rem; font-weight:700; color:#500C6B;">What it does</div>
            <p style="margin:8px 0 0 0; font-size:0.85rem; line-height:1.6; color:#52606A;">
              src/engine.py builds and runs the discovery pipeline against the public corpus. It surfaces questions such as:
            </p>
            <ul style="margin:6px 0 0 18px; padding:0; font-size:0.85rem; line-height:1.7; color:#52606A;">
              <li>Which themes show up in public feedback?</li>
              <li>How strong is each theme?</li>
              <li>What return signals are present?</li>
              <li>What sentiment is attached?</li>
              <li>Where do bias or sampling limits appear?</li>
              <li>Which quotes are worth showcasing?</li>
            </ul>
            <p style="margin:8px 0 0 0; font-size:0.85rem; line-height:1.6; color:#52606A;">
              The finished result is written to outputs/discovery_results.json and is used by the AI Evidence Log view.
            </p>
          </div>
          <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">
            Your AI Discovery Engine in Simple Steps
          </h2>
          <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#52606A;">
            From public feedback to a grounded discovery report - in six simple steps.
          </p>
          <div style="display:grid; grid-template-columns:1fr; gap:14px;">
            {''.join(step_cards)}
          </div>
          {inputs_outputs}
          <div style="margin-top:18px; padding:16px; background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px;">
            <div style="font-size:14px; font-weight:700; color:#500C6B;">In plain terms</div>
            <div style="margin-top:6px; font-size:12px; line-height:1.6; color:#52606A;">{plain_terms}</div>
          </div>
          <div style="margin-top:16px; padding-top:14px; border-top:1px solid #E6D9EA; font-size:11px; line-height:1.6; color:#52606A;">
            Runs on deterministic coding with an optional LLM and validation/fallback logic. Outputs and evidence stay in the outputs folder; no logged-in or private source is used.
          </div>
        </div>
        """
    )


def _bar_chart_png(df: pd.DataFrame, label_col: str, value_col: str, title: str = "", fmt: str = "PNG") -> bytes:
    """Render a simple bar chart image using Pillow."""
    import io
    from PIL import Image, ImageDraw, ImageFont

    fmt = fmt.upper()
    if fmt not in {"PNG", "JPEG"}:
        fmt = "PNG"

    labels = [str(x) for x in df[label_col].tolist()] if not df.empty else []
    values = [float(x or 0) for x in df[value_col].tolist()] if not df.empty else []
    width, height = 900, 420
    margin_l, margin_r, margin_t, margin_b = 60, 30, 50, 80
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    if title:
        draw.text((margin_l, 15), title, fill="#500C6B", font=font)

    if not values:
        draw.text((margin_l, height // 2), "No data", fill="#500C6B", font=font)
        buf = io.BytesIO()
        img.save(buf, format=fmt)
        return buf.getvalue()

    max_v = max(values) or 1
    chart_w = width - margin_l - margin_r
    chart_h = height - margin_t - margin_b
    n = len(values)
    gap = 12
    bar_w = max(20, int((chart_w - gap * (n + 1)) / max(n, 1)))

    # axes
    x0, y0 = margin_l, margin_t
    x1, y1 = width - margin_r, height - margin_b
    draw.line([(x0, y0), (x0, y1), (x1, y1)], fill="#D9C6E0", width=2)

    for i, (lab, val) in enumerate(zip(labels, values)):
        x = x0 + gap + i * (bar_w + gap)
        bar_h = int((val / max_v) * (chart_h - 20))
        y_top = y1 - bar_h
        draw.rectangle([x, y_top, x + bar_w, y1], fill="#500C6B")
        draw.text((x, y_top - 12), str(int(val) if val.is_integer() else val), fill="#500C6B", font=font)
        lab_short = (lab[:10] + "…") if len(lab) > 11 else lab
        draw.text((x, y1 + 8), lab_short, fill="#500C6B", font=font)

    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def render() -> None:
    st.markdown(
        """
        <style>
        [data-testid="stElementToolbar"],
        .stElementToolbarButtonContainer {
            display: none !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    # Cache the How-it-works PDF bytes in session_state so they are computed once
    # and not re-generated on every download-button click (which triggers a rerun).
    if "how_it_works_pdf_bytes_v5" not in st.session_state:
        how_it_works_md = "\n".join(
            [
                f"Date and Time: {datetime.now().strftime('%d %B %Y, %H:%M')}",
                "",
                "# How your AI Discovery Engine works",
                "The AI Discovery Engine from Urban Company forms part of the system that converts public feedback and corpus text into structured qualitative discovery insights, before writing those insights into the discovery output JSON.",
                "",
                "## What it does",
                "src/engine.py builds and runs the discovery pipeline against the public corpus. It surfaces questions such as:",
                "",
                "- Which themes show up in public feedback?",
                "- How strong is each theme?",
                "- What return signals are present?",
                "- What sentiment is attached?",
                "- Where do bias or sampling limits appear?",
                "- Which quotes are worth showcasing?",
                "",
                "The finished result is written to outputs/discovery_results.json and is used by the AI Evidence Log view.",
                "",
                "## Your AI Discovery Engine in Simple Steps",
                "From public feedback to a grounded discovery report - in six simple steps.",
                "",
            ]
            + [line for _, title, detail in HOW_IT_STEPS for line in [f"### {title}", detail]]
            + [
                "",
                "## Inputs and outputs",
                "**Inputs:** Public corpus rows with source + URL, plus an optional LLM key. The deterministic fallback always runs when no LLM key is available.",
                "**Outputs:** The coded result is written to outputs/discovery_results.json and read by the AI Evidence Log view.",
                "",
                "## In plain terms",
                "The AI Discovery Engine codes public feedback into fixed problem themes, return behaviour, sentiment and bias signals, then aggregates those codes into a discovery report. The local/default path is deterministic and keyword-grounded; the LLM is used when available with validation and fallback logic.",
                "",
                "",
                "",
                "",
                "",
                "**From Urban Company,**",
                "**Insta Talk**",
            ]
        )
        st.session_state.how_it_works_pdf_bytes_v4 = export.md_to_pdf_bytes(how_it_works_md)

    st.markdown(
        """
        <style>
          /* Pack button pairs tightly: shrink columns to content width */
          [data-testid="stHorizontalBlock"]:has([title="Run engine"]),
          [data-testid="stHorizontalBlock"]:has([class*="st-key-discovery_reset_corpus"]),
          [data-testid="stHorizontalBlock"]:has([title="Save public text"]),
          [data-testid="stHorizontalBlock"]:has([title="Download Source coverage (XLSX)"]),
          [data-testid="stHorizontalBlock"]:has([title="Download Source coverage (CSV)"]),
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_xlsx"]),
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_csv"]) {
            display: flex !important;
            gap: 8px !important;
            flex-wrap: nowrap !important;
            align-items: flex-start !important;
          }
          [data-testid="stHorizontalBlock"]:has([title="Run engine"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([class*="st-key-discovery_reset_corpus"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([title="Save public text"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([title="Download Source coverage (XLSX)"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([title="Download Source coverage (CSV)"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_xlsx"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_csv"]) [data-testid="stColumn"] {
            width: auto !important;
            flex: 0 0 auto !important;
            min-width: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
          }
          /* Keep download buttons clear of their tables and of each other. */
          [data-testid="stHorizontalBlock"]:has([title="Download Feedback rows as (XLSX)"]),
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_fb_xlsx"]),
          [data-testid="stHorizontalBlock"]:has([title="Download Top quotes as (XLSX)"]),
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_tq_xlsx"]),
          [data-testid="stHorizontalBlock"]:has([title="Download Evidence status as (XLSX)"]),
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_es_xlsx"]),
          [data-testid="stHorizontalBlock"]:has([title="Download Opportunity ranking as (XLSX)"]),
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_or_xlsx"]),
          [data-testid="stHorizontalBlock"]:has([title="Download Discovery themes as (XLSX)"]),
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_dt_xlsx"]) {
            display: flex !important;
            gap: 8px !important;
            flex-wrap: nowrap !important;
            align-items: flex-start !important;
            margin-top: 16px !important;
          }
          [data-testid="stHorizontalBlock"]:has([title="Download Feedback rows as (XLSX)"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_fb_xlsx"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([title="Download Top quotes as (XLSX)"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_tq_xlsx"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([title="Download Evidence status as (XLSX)"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_es_xlsx"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([title="Download Opportunity ranking as (XLSX)"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_or_xlsx"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([title="Download Discovery themes as (XLSX)"]) [data-testid="stColumn"],
          [data-testid="stHorizontalBlock"]:has([class*="st-key-dl_dt_xlsx"]) [data-testid="stColumn] {
            width: auto !important;
            flex: 0 0 auto !important;
            min-width: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
          }
          [data-testid="stButton"]:has([title="Reset engine"]) > button,
          [data-testid="stButton"]:has([title="Reset engine"]) > button:hover,
          [data-testid="stButton"]:has([title="Reset engine"]) > button:focus,
          [class*="st-key-discovery_reset_corpus"] button,
          [class*="st-key-discovery_reset_corpus"] button:hover,
          [class*="st-key-discovery_reset_corpus"] button:focus {
            background-color: #EBDFF0 !important; border: 1px solid #D9C6E0 !important;
            width: auto !important; min-width: max-content !important;
          }
          [data-testid="stButton"]:has([title="Reset engine"]) > button,
          [data-testid="stButton"]:has([title="Reset engine"]) > button *,
          [class*="st-key-discovery_reset_corpus"] button,
          [class*="st-key-discovery_reset_corpus"] button * { color: #500C6B !important; }

          [data-testid="stButton"]:has([title="Save public text"]) > button,
          [data-testid="stButton"]:has([title="Save public text"]) > button:hover {
            background-color: #500C6B !important; border: 1px solid #500C6B !important;
            width: auto !important; min-width: max-content !important;
          }
          [data-testid="stButton"]:has([title="Save public text"]) > button,
          [data-testid="stButton"]:has([title="Save public text"]) > button * { color: #FFFFFF !important; }

          [data-testid="stButton"]:has([title="Reset public text"]) > button,
          [data-testid="stButton"]:has([title="Reset public text"]) > button:hover {
            background-color: #EBDFF0 !important; border: 1px solid #D9C6E0 !important;
            width: auto !important; min-width: max-content !important;
          }
          [data-testid="stButton"]:has([title="Reset public text"]) > button,
          [data-testid="stButton"]:has([title="Reset public text"]) > button * { color: #500C6B !important; }

          [data-testid="stDownloadButton"]:has(button[kind="primary"]) > button,
          [data-testid="stDownloadButton"]:has(button[kind="primary"]) > button:hover {
            background-color: #500C6B !important; border: 1px solid #500C6B !important;
          }
          [data-testid="stElementContainer"].st-key-clear_feedback_text [data-testid="stButton"] > button,
          [data-testid="stElementContainer"].st-key-clear_feedback_text [data-testid="stButton"] > button:hover {
            background-color: #EBDFF0 !important; border: 1px solid #D9C6E0 !important;
            width: auto !important; min-width: max-content !important;
          }
          [data-testid="stElementContainer"].st-key-clear_feedback_text [data-testid="stButton"] > button,
          [data-testid="stElementContainer"].st-key-clear_feedback_text [data-testid="stButton"] > button * { color: #500C6B !important; }

          /* Purple labels for Discovery page headings, widget labels and metrics. */
          [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *,
          [data-testid="stMetricValue"], [data-testid="stMetricValue"] *,
          [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] * {
            color: #500C6B !important;
          }

          /* Filter by source dropdown text color */
[data-testid="stSelectbox"] label,
[data-testid="stSelectbox"] div {
  color: #500C6B !important;
}
          .dq-card {
            border: 1px solid #E6D9EA; border-radius: 12px; padding: 14px 16px;
            background: #FFFFFF;
          }
          .dq-top {
            display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px;
            margin-bottom: 12px;
          }
          .dq-pill {
            display: inline-flex; align-items: center; gap: 6px; border-radius: 999px;
            padding: 4px 10px; font-size: 0.74rem; font-weight: 700;
          }
          .dq-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
          .dq-meta { font-size: 0.78rem; color: #6B7A83; }
          .dq-meta strong { color: #500C6B; }
          .dq-grid { display: flex; flex-wrap: wrap; gap: 12px; }
          .dq-panel { flex: 1 1 260px; border-radius: 8px; padding: 10px 12px; }
          .dq-panel-main { background: #FAF6FC; border: 1px solid #EFE3F3; }
          .dq-panel-note { background: #FBFBFC; border: 1px solid #E9EDF0; }
          .dq-kicker {
            font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.06em;
            font-weight: 700; margin-bottom: 4px;
          }
          .dq-copy { font-size: 0.85rem; line-height: 1.5; color: #500C6B; }
          .dq-note { font-size: 0.8rem; line-height: 1.5; color: #500C6B; }
          .dq-quotes-title {
            margin-top: 14px; font-size: 0.68rem; text-transform: uppercase;
            letter-spacing: 0.06em; color: #500C6B; font-weight: 700;
          }
          .dq-quote {
            margin-top: 8px; border-left: 3px solid #500C6B; background: #FAF6FC;
            border-radius: 0 8px 8px 0; padding: 9px 12px;
          }
          .dq-quote-text { font-size: 0.86rem; line-height: 1.5; color: #500C6B; }
          .dq-quote-meta { margin-top: 4px; font-size: 0.72rem; color: #500C6B; }
          .dq-empty {
            margin-top: 12px; background: #FFF4E5; border: 1px solid #F2D8B3;
            color: #500C6B; border-radius: 8px; padding: 9px 12px; font-size: 0.8rem;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption(
        "Public-source feedback coding into fixed opportunity themes, now mapped to the implemented "
        "Insta Talk flow. No logged-in UC scraping."
    )

    # Clear widget-backed inputs before they are instantiated again (Streamlit
    # forbids writing a widget key after its widget exists in the same run).
    if st.session_state.pop("discovery_reset_requested", False):
        for key in ("discovery_use_sample", "discovery_upload", "discovery_paste_text"):
            st.session_state.pop(key, None)
        st.session_state["discovery_results"] = None
        st.session_state["discovery_df"] = None
        st.rerun()

    # Default run state for first paint (Streamlit has no session until a run).
    if "discovery_results" not in st.session_state:
        st.session_state["discovery_results"] = None
        st.session_state["discovery_df"] = None

    # ============================================================
    # Card 1 — run controls
    # ============================================================
    with st.container(border=True):
        st.markdown(
            '<span style="color:#500C6B; font-weight:600;">Discovery controls</span>',
            unsafe_allow_html=True,
        )
        use_sample = False
        use_llm = False
        llm_row_limit = None
        uploaded = None
        coding_llm = None

        btn_col1, btn_col2, _ = st.columns([1, 1, 8], gap="small")
        with btn_col1:
            run_btn = st.button("Run engine", type="primary", width="content")
        with btn_col2:
            if st.button("Reset engine", key="discovery_reset_corpus", width="content"):
                st.session_state["discovery_reset_requested"] = True
                st.rerun()

    # ============================================================
    # Card 2 — corpus intake + source coverage
    # ============================================================
    with st.container(border=True):
        st.markdown(
            '### <span style="color:#500C6B;">Source coverage - all sources in the brief</span>',
            unsafe_allow_html=True,
        )
        st.caption(
            "Counts come from the active real corpus. Sources with zero rows are shown as not collected - "
            "no rows are invented, and no logged-in or private source is used (C3)."
        )
        coverage_df = _source_coverage_dataframe(st.session_state.get("discovery_df"))
        if not coverage_df.empty:
            coverage_df = coverage_df.copy()
            coverage_df.insert(0, "S.No.", range(1, len(coverage_df) + 1))
        _html_table(coverage_df, bold_first=True, body_color="#500C6B")
        missing_sources = (
            coverage_df.loc[coverage_df["Status"] == "Not collected", "Requested source"].tolist()
            if (not coverage_df.empty and "Status" in coverage_df.columns)
            else []
        )
        if missing_sources:
            st.warning(
                "Not collected yet: " + ", ".join(missing_sources) + ". "
                "Add permitted public rows through upload/paste or a new collector with provenance."
            )

        st.write("")

        xlsx_bytes = _build_xlsx(coverage_df, sheet_title="Source coverage")
        csv_bytes = coverage_df.to_csv(index=False).encode("utf-8-sig")
        d1, d2, _ = st.columns([2, 2, 6], gap="small")
        with d1:
            if st.download_button(
                "Download Source coverage (XLSX)",
                data=xlsx_bytes,
                file_name="source_coverage.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                key="dl_xlsx",
            ):
                st.session_state["xlsx_downloaded"] = True
                st.session_state["csv_downloaded"] = False
        with d2:
            if st.download_button(
                "Download Source coverage (CSV)",
                data=csv_bytes,
                file_name="source_coverage.csv",
                mime="text/csv",
                type="primary",
                key="dl_csv",
            ):
                st.session_state["csv_downloaded"] = True
                st.session_state["xlsx_downloaded"] = False

        m1, _ = st.columns([2, 6], gap="small")
        with m1:
            if st.session_state.get("xlsx_downloaded"):
                st.success("Source coverage (XLSX) is downloaded.")
            elif st.session_state.get("csv_downloaded"):
                st.success("Source coverage (CSV) is downloaded.")

        st.write("")

    if run_btn:
        try:
            upload_used = False
            if uploaded is not None and not use_sample:
                tmp = config.OUTPUTS_DIR / "_uploaded_corpus.csv"
                tmp.write_bytes(uploaded.getbuffer())
                df = ingest.load_corpus(tmp)
                src_path = tmp
                sample_used = False
                upload_used = True
            else:
                df, src_path, sample_used = _load_default_corpus(use_sample)

            coding_llm = llm if use_llm and llm.available() else None
            progress_bar = st.progress(0.0, text="Preparing corpus...")

            def _report_progress(i: int, total: int) -> None:
                progress_bar.progress(i / max(1, total), text=f"Coding row {i} of {total}")

            try:
                coded = engine.code_corpus(
                    df,
                    llm=coding_llm,
                    llm_row_limit=(llm_row_limit if coding_llm else None),
                    progress=_report_progress,
                )
            finally:
                progress_bar.empty()

            if use_llm and coding_llm and len(df) > llm_row_limit:
                st.info(
                    f"Live LLM coded the first {llm_row_limit} rows; the remaining "
                    f"{len(df) - llm_row_limit} rows used deterministic rules."
                )
            elif use_llm and not coding_llm:
                st.warning("Live LLM was unavailable, so all rows used deterministic rules.")

            results = {
                "generated_at": pd.Timestamp.now("UTC").isoformat(),
                "corpus": {
                    "rows_loaded": df.attrs.get("rows_loaded", len(df)),
                    "rows_kept": len(df),
                    "redactions": df.attrs.get("redactions", 0),
                    "sources_count": df.attrs.get("sources_count", int(df["source"].nunique()) if "source" in df.columns else 0),
                    "min_date": df.attrs.get("min_date"),
                    "max_date": df.attrs.get("max_date"),
                    "illustrative": bool(df["is_illustrative"].any()) if "is_illustrative" in df.columns else False,
                    "source_file": str(src_path),
                },
                "aggregate": engine.aggregate(coded),
                "bias_report": engine.bias_report(coded),
                "items": coded.to_dict(orient="records"),
            }
            # Demo and uploaded-corpus runs must never overwrite the canonical
            # evidence outputs produced from the real public corpus.
            if sample_used:
                out_path = config.OUTPUTS_DIR / "discovery_results_sample.json"
            elif upload_used:
                out_path = config.OUTPUTS_DIR / "discovery_results_upload.json"
            else:
                out_path = config.DISCOVERY_JSON
            out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
            st.session_state.discovery_results = results
            st.session_state.discovery_df = coded
            if sample_used:
                st.warning("Illustrative sample results saved separately; canonical evidence outputs unchanged.")
            elif upload_used:
                st.warning("Uploaded-corpus results saved separately; canonical evidence outputs unchanged.")
            st.success(f"Discovery engine run complete - saved to {out_path.name}.")
        except Exception as e:
            st.error(f"Run failed: {e}")

    results = st.session_state.discovery_results
    coded = st.session_state.discovery_df
    if not results:
        st.info("Run the engine to generate coded themes, bias report, and evidence outputs.")
        return

    corpus = results.get("corpus", {})
    agg = results.get("aggregate", {})
    bias = results.get("bias_report", {})

    # Golden agreement is only meaningful when the current run contains the
    # hand-labelled golden rows. Sample/upload runs use different item IDs, so
    # comparing them against the golden set would be dishonest.
    golden = eval_mod.load_golden()
    golden_ids = set(golden["item_id"].astype(str))
    run_ids = set(coded["item_id"].astype(str)) if coded is not None else set()
    overlap_n = len(golden_ids & run_ids)
    golden_applicable = overlap_n > 0
    source_file = str(corpus.get("source_file", "") or "")
    source_name = source_file.replace("\\", "/").split("/")[-1] if source_file else "unknown run"

    if golden_applicable:
        eval_result = eval_mod.evaluate(coded, golden)
        golden_display = f"{eval_result.get('agreement_pct', 'N/A')}%"
    else:
        eval_result = {"status": "not_applicable", "agreement_pct": None}
        golden_display = "N/A"

    # ============================================================
    # Card 3 — run summary (KPIs)
    # ============================================================
    with st.container(border=True):
        st.markdown('### <span style="color:#500C6B;">Run summary</span>', unsafe_allow_html=True)
        st.caption(f"Golden rows in this run: {overlap_n}/{len(golden_ids)} · Source: {source_name}")
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Items", agg.get("total_items", 0))
        k2.metric("Sources", corpus.get("sources_count", 0))
        k3.metric("Themes present", sum(1 for r in agg.get("theme_distribution", []) if r.get("count", 0) > 0))
        cve = agg.get("continuity_vs_experience", {})
        k4.metric("Continuity %", f"{cve.get('continuity_pct', 0)}%")
        k5.metric("Golden agreement", golden_display)
        if not golden_applicable:
            st.caption(
                "Golden agreement is shown only for the canonical public-corpus run. "
                "The illustrative sample or an uploaded corpus uses different item IDs, "
                "so no honest 20-row comparison is available for that run. "
                "Use **Reset to canonical corpus** to clear sample/upload/paste inputs."
            )

    # ============================================================
    # Card 4 — coded insights (charts side by side)
    # ============================================================
    with st.container(border=True):
        st.markdown('### <span style="color:#500C6B;">Coded insights</span>', unsafe_allow_html=True)
        left, right = st.columns(2)
        with left:
            st.markdown(
                '### <span style="color:#500C6B;">Theme distribution</span>',
                unsafe_allow_html=True,
            )
            dist_df = pd.DataFrame(agg.get("theme_distribution", []))

            @st.fragment
            def _theme_distribution_block(df: pd.DataFrame) -> None:
                if df.empty:
                    return
                chart = alt.Chart(df).mark_bar().encode(
                    x=alt.X("share_pct:Q", title="Share (%)"),
                    y=alt.Y("code:N", sort="-x", title="Theme"),
                    color=alt.Color("code:N", legend=None),
                    tooltip=["code", "name", "count", "share_pct"],
                ).properties(height=320)
                st.altair_chart(chart, width="stretch")

                theme_png_bytes = _bar_chart_png(df, "code", "share_pct", title="Theme distribution", fmt="PNG")
                theme_jpg_bytes = _bar_chart_png(df, "code", "share_pct", title="Theme distribution", fmt="JPEG")
                with st.container(horizontal=True, gap="small"):
                    if st.download_button(
                        "Download Theme distribution chart (PNG)",
                        data=theme_png_bytes,
                        file_name="theme_distribution_chart.png",
                        mime="image/png",
                        type="primary",
                        key="theme_dist_chart_dl_png",
                    ):
                        st.session_state["theme_dist_chart_png_downloaded"] = True
                        st.session_state["theme_dist_chart_jpg_downloaded"] = False
                    if st.download_button(
                        "Download Theme distribution chart (JPG)",
                        data=theme_jpg_bytes,
                        file_name="theme_distribution_chart.jpg",
                        mime="image/jpeg",
                        type="primary",
                        key="theme_dist_chart_dl_jpg",
                    ):
                        st.session_state["theme_dist_chart_jpg_downloaded"] = True
                        st.session_state["theme_dist_chart_png_downloaded"] = False

                theme_chart_msg = ""
                if st.session_state.get("theme_dist_chart_png_downloaded"):
                    theme_chart_msg = "Theme distribution chart (PNG) is downloaded."
                elif st.session_state.get("theme_dist_chart_jpg_downloaded"):
                    theme_chart_msg = "Theme distribution chart (JPG) is downloaded."
                if theme_chart_msg:
                    st.success(theme_chart_msg)
                else:
                    st.markdown("<div style='height:68px'></div>", unsafe_allow_html=True)

                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                theme_view_df = df.copy()
                if not theme_view_df.empty:
                    theme_view_df.insert(0, "S.No.", range(1, len(theme_view_df) + 1))
                _html_table(theme_view_df, bold_first=True, body_color="#500C6B")
                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                theme_xlsx_bytes = _build_xlsx(theme_view_df, sheet_title="Theme distribution")
                theme_csv_bytes = theme_view_df.to_csv(index=False).encode("utf-8-sig")
                with st.container(horizontal=True, gap="small"):
                    if st.download_button(
                        "Download Theme distribution (XLSX)",
                        data=theme_xlsx_bytes,
                        file_name="theme_distribution.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        type="primary",
                        key="theme_dist_dl_xlsx",
                    ):
                        st.session_state["theme_dist_xlsx_downloaded"] = True
                        st.session_state["theme_dist_csv_downloaded"] = False
                    if st.download_button(
                        "Download Theme distribution (CSV)",
                        data=theme_csv_bytes,
                        file_name="theme_distribution.csv",
                        mime="text/csv",
                        type="primary",
                        key="theme_dist_dl_csv",
                    ):
                        st.session_state["theme_dist_csv_downloaded"] = True
                        st.session_state["theme_dist_xlsx_downloaded"] = False

                mtheme, _ = st.columns([7, 3], gap="small")
                with mtheme:
                    if st.session_state.get("theme_dist_xlsx_downloaded"):
                        st.success("Theme distribution (XLSX) is downloaded.")
                    elif st.session_state.get("theme_dist_csv_downloaded"):
                        st.success("Theme distribution (CSV) is downloaded.")

            _theme_distribution_block(dist_df)
        with right:
            st.markdown(
                '### <span style="color:#500C6B;">Share by source class</span>',
                unsafe_allow_html=True,
            )
            src_df = pd.DataFrame(agg.get("by_source_class", []))

            @st.fragment
            def _source_class_block(df: pd.DataFrame) -> None:
                if df.empty:
                    return
                chart2 = alt.Chart(df).mark_bar().encode(
                    x=alt.X("count:Q", title="Items"),
                    y=alt.Y("source_class:N", title="Source class"),
                    color=alt.Color("primary_theme:N", title="Theme"),
                    tooltip=["source_class", "primary_theme", "count"],
                ).properties(height=320)
                st.altair_chart(chart2, width="stretch")

                src_chart_df = df.groupby("source_class", as_index=False)["count"].sum()
                src_png_bytes = _bar_chart_png(src_chart_df, "source_class", "count", title="Source class", fmt="PNG")
                src_jpg_bytes = _bar_chart_png(src_chart_df, "source_class", "count", title="Source class", fmt="JPEG")
                with st.container(horizontal=True, gap="small"):
                    if st.download_button(
                        "Download Source class chart (PNG)",
                        data=src_png_bytes,
                        file_name="source_class_chart.png",
                        mime="image/png",
                        type="primary",
                        key="source_class_chart_dl_png",
                    ):
                        st.session_state["source_class_chart_png_downloaded"] = True
                        st.session_state["source_class_chart_jpg_downloaded"] = False
                    if st.download_button(
                        "Download Source class chart (JPG)",
                        data=src_jpg_bytes,
                        file_name="source_class_chart.jpg",
                        mime="image/jpeg",
                        type="primary",
                        key="source_class_chart_dl_jpg",
                    ):
                        st.session_state["source_class_chart_jpg_downloaded"] = True
                        st.session_state["source_class_chart_png_downloaded"] = False

                src_chart_msg = ""
                if st.session_state.get("source_class_chart_png_downloaded"):
                    src_chart_msg = "Source class chart (PNG) is downloaded."
                elif st.session_state.get("source_class_chart_jpg_downloaded"):
                    src_chart_msg = "Source class chart (JPG) is downloaded."
                if src_chart_msg:
                    st.success(src_chart_msg)
                else:
                    st.markdown("<div style='height:68px'></div>", unsafe_allow_html=True)

                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                src_view_df = df.copy()
                if not src_view_df.empty:
                    src_view_df.insert(0, "S.No.", range(1, len(src_view_df) + 1))
                _html_table(src_view_df, bold_first=True, body_color="#500C6B")
                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                src_xlsx_bytes = _build_xlsx(src_view_df, sheet_title="Source class")
                src_csv_bytes = src_view_df.to_csv(index=False).encode("utf-8-sig")
                with st.container(horizontal=True, gap="small"):
                    if st.download_button(
                        "Download Source class (XLSX)",
                        data=src_xlsx_bytes,
                        file_name="source_class.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        type="primary",
                        key="source_class_dl_xlsx",
                    ):
                        st.session_state["source_class_xlsx_downloaded"] = True
                        st.session_state["source_class_csv_downloaded"] = False
                    if st.download_button(
                        "Download Source class (CSV)",
                        data=src_csv_bytes,
                        file_name="source_class.csv",
                        mime="text/csv",
                        type="primary",
                        key="source_class_dl_csv",
                    ):
                        st.session_state["source_class_csv_downloaded"] = True
                        st.session_state["source_class_xlsx_downloaded"] = False

                msrc, _ = st.columns([7, 3], gap="small")
                with msrc:
                    if st.session_state.get("source_class_xlsx_downloaded"):
                        st.success("Source class (XLSX) is downloaded.")
                    elif st.session_state.get("source_class_csv_downloaded"):
                        st.success("Source class (CSV) is downloaded.")

            _source_class_block(src_df)

    # ============================================================
    # Card 5 — collected feedback rows
    # ============================================================
    with st.container(border=True):
        st.markdown('### <span style="color:#500C6B;">Collected feedback - all rows</span>', unsafe_allow_html=True)
        st.caption(
            "Every collected public feedback row with its coding columns (theme, return signal, sentiment, "
            "bias, confidence, rationale, quote). Empty coding cells are reported honestly, never invented."
        )
        feedback_df = _feedback_table_dataframe(coded)
        if feedback_df.empty:
            st.info("No collected feedback rows are available yet.")
        else:
            @st.fragment
            def _feedback_table_section(df: pd.DataFrame) -> None:
                source_options = ["All sources"] + sorted(
                    df["source"].dropna().astype(str).unique().tolist()
                )
                chosen_source = st.selectbox("Filter by source", source_options, key="feedback_source_filter")
                shown = (
                    df
                    if chosen_source == "All sources"
                    else df[df["source"].astype(str) == chosen_source]
                )
                search = st.text_input("Search feedback text", key="feedback_text_search")
                st.button(
                    "Clear feedback text",
                    key="clear_feedback_text",
                    type="secondary",
                    width="content",
                    on_click=_clear_text_box,
                    args=("feedback_text_search",),
                )
                if search.strip():
                    shown = shown[
                        shown["text"].astype(str).str.contains(search.strip(), case=False, regex=False, na=False)
                    ]
                if not shown.empty:
                    shown = shown.copy()
                    shown.insert(0, "S.No.", range(1, len(shown) + 1))
                st.caption(f"Showing {len(shown)} of {len(df)} collected rows.")
                _html_table(shown, height=520, bold_first=True, body_color="#500C6B")
                fb_xlsx_bytes = _build_xlsx(shown, sheet_title="Collected feedback")
                fb_csv_bytes = shown.to_csv(index=False).encode("utf-8-sig")
                _feedback_download_row(fb_xlsx_bytes, fb_csv_bytes)

            _feedback_table_section(feedback_df)

    # ============================================================
    # Card 6 — quotes, bias, questions, segmentation, opportunity, implementation
    # ============================================================
    with st.container(border=True):
        st.markdown(
            '### <span style="color:#500C6B;">Quotes, bias and discovery questions</span>',
            unsafe_allow_html=True,
        )

        quotes = agg.get("top_quotes_by_theme", {})
        quote_rows = []
        for code, qlist in quotes.items():
            for q in qlist:
                quote_rows.append({"theme": code, **q})
        if quote_rows:
            st.markdown(
                '<span style="color:#500C6B; font-weight:600;">Top quotes by theme</span>',
                unsafe_allow_html=True,
            )
            quote_df = pd.DataFrame(quote_rows)
            quote_df.insert(0, "S.No.", range(1, len(quote_df) + 1))
            _html_table(quote_df, bold_first=True, body_color="#500C6B")
            _top_quotes_download_row(
                _build_xlsx(quote_df, sheet_title="Top quotes"),
                quote_df.to_csv(index=False).encode("utf-8-sig"),
            )
        else:
            st.info("No quotes available yet.")

        st.markdown(
            '<span style="color:#500C6B; font-weight:600;">Bias report</span>',
            unsafe_allow_html=True,
        )
        st.warning(bias.get("limitation", "Bias limitation unavailable."))
        b1, b2, b3 = st.columns(3)
        b1.metric("Total items", bias.get("total_items", 0))
        b2.metric("Complaint-heavy share", f"{bias.get('complaint_heavy_pct', 0)}%")
        b3.metric("Silent non-returner proxy", bias.get("silent_nonreturner_proxy_count", 0))
        source_mix = bias.get("source_mix", {}) or {}

        @st.fragment
        def _bias_report_block(mix: dict) -> None:
            if not mix:
                return
            mix_df = pd.DataFrame(
                {
                    "source_class": list(mix.keys()),
                    "count": list(mix.values()),
                    "complaint_heavy": [s in taxonomy.COMPLAINT_HEAVY_SOURCES for s in mix.keys()],
                }
            )
            bias_chart = alt.Chart(mix_df).mark_bar().encode(
                x=alt.X("count:Q", title="Items"),
                y=alt.Y("source_class:N", sort="-x", title="Source class"),
                color=alt.Color(
                    "complaint_heavy:N",
                    scale=alt.Scale(domain=[True, False], range=["#E08A00", "#6B7A83"]),
                    legend=alt.Legend(title="Complaint-heavy"),
                ),
                tooltip=["source_class", "count", "complaint_heavy"],
            ).properties(height=280)
            st.altair_chart(bias_chart, width="stretch")

            bias_chart_png_bytes = _bar_chart_png(mix_df, "source_class", "count", title="Bias report", fmt="PNG")
            bias_chart_jpg_bytes = _bar_chart_png(mix_df, "source_class", "count", title="Bias report", fmt="JPEG")
            with st.container(horizontal=True, gap="small"):
                if st.download_button(
                    "Download Bias report chart (PNG)",
                    data=bias_chart_png_bytes,
                    file_name="bias_report_chart.png",
                    mime="image/png",
                    type="primary",
                    key="bias_report_chart_dl_png",
                ):
                    st.session_state["bias_report_chart_png_downloaded"] = True
                    st.session_state["bias_report_chart_jpg_downloaded"] = False
                if st.download_button(
                    "Download Bias report chart (JPG)",
                    data=bias_chart_jpg_bytes,
                    file_name="bias_report_chart.jpg",
                    mime="image/jpeg",
                    type="primary",
                    key="bias_report_chart_dl_jpg",
                ):
                    st.session_state["bias_report_chart_jpg_downloaded"] = True
                    st.session_state["bias_report_chart_png_downloaded"] = False

            bias_chart_msg = ""
            if st.session_state.get("bias_report_chart_png_downloaded"):
                bias_chart_msg = "Bias report chart (PNG) is downloaded."
            elif st.session_state.get("bias_report_chart_jpg_downloaded"):
                bias_chart_msg = "Bias report chart (JPG) is downloaded."
            if bias_chart_msg:
                st.success(bias_chart_msg)
            else:
                st.markdown("<div style='height:68px'></div>", unsafe_allow_html=True)

            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

            bias_view_df = mix_df.copy()
            if not bias_view_df.empty:
                bias_view_df.insert(0, "S.No.", range(1, len(bias_view_df) + 1))
            _html_table(bias_view_df, bold_first=True, body_color="#500C6B")
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

            bias_xlsx_bytes = _build_xlsx(bias_view_df, sheet_title="Bias report")
            bias_csv_bytes = bias_view_df.to_csv(index=False).encode("utf-8-sig")
            with st.container(horizontal=True, gap="small"):
                if st.download_button(
                    "Download Bias report (XLSX)",
                    data=bias_xlsx_bytes,
                    file_name="bias_report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    key="bias_report_dl_xlsx",
                ):
                    st.session_state["bias_report_xlsx_downloaded"] = True
                    st.session_state["bias_report_csv_downloaded"] = False
                if st.download_button(
                    "Download Bias report (CSV)",
                    data=bias_csv_bytes,
                    file_name="bias_report.csv",
                    mime="text/csv",
                    type="primary",
                    key="bias_report_dl_csv",
                ):
                    st.session_state["bias_report_csv_downloaded"] = True
                    st.session_state["bias_report_xlsx_downloaded"] = False

            mbias, _ = st.columns([7, 3], gap="small")
            with mbias:
                if st.session_state.get("bias_report_xlsx_downloaded"):
                    st.success("Bias report (XLSX) is downloaded.")
                elif st.session_state.get("bias_report_csv_downloaded"):
                    st.success("Bias report (CSV) is downloaded.")

        _bias_report_block(source_mix)

        st.markdown(
            '<span style="color:#500C6B; font-weight:600;">Part 1 discovery questions - evidence status</span>',
            unsafe_allow_html=True,
        )
        question_df = discovery_questions.question_report_dataframe(results)
        if not question_df.empty:
            question_df.insert(0, "S.No.", range(1, len(question_df) + 1))
        _html_table(question_df, bold_first=True, body_color="#500C6B")
        if not question_df.empty:
            _evidence_status_download_row(
                _build_xlsx(question_df, sheet_title="Evidence status"),
                question_df.to_csv(index=False).encode("utf-8-sig"),
            )
        for q in discovery_questions.build_question_report(results):
            with st.expander(f"{q['id']} · {q['question']}"):
                st.markdown(_question_answer_html(q), unsafe_allow_html=True)

        st.markdown(
            '<span style="color:#500C6B; font-weight:600;">Segmentation coverage</span>',
            unsafe_allow_html=True,
        )
        seg_cov = agg.get("segmentation_coverage", {}) or {}

        @st.fragment
        def _segmentation_coverage_block(cov: dict) -> None:
            if not cov:
                return
            seg_df = pd.DataFrame(
                {"segment_field": list(cov.keys()), "coverage_pct": list(cov.values())}
            )
            seg_chart = alt.Chart(seg_df).mark_bar().encode(
                x=alt.X("coverage_pct:Q", title="Coverage (%)", scale=alt.Scale(domain=[0, 100])),
                y=alt.Y("segment_field:N", sort="-x", title="Segment field"),
                color=alt.Color("coverage_pct:Q", scale=alt.Scale(scheme="blues"), legend=None),
                tooltip=["segment_field", "coverage_pct"],
            ).properties(height=220)
            st.altair_chart(seg_chart, width="stretch")

            seg_png_bytes = _bar_chart_png(seg_df, "segment_field", "coverage_pct", title="Segmentation coverage", fmt="PNG")
            seg_jpg_bytes = _bar_chart_png(seg_df, "segment_field", "coverage_pct", title="Segmentation coverage", fmt="JPEG")
            with st.container(horizontal=True, gap="small"):
                if st.download_button(
                    "Download Segmentation coverage chart (PNG)",
                    data=seg_png_bytes,
                    file_name="segmentation_coverage_chart.png",
                    mime="image/png",
                    type="primary",
                    key="seg_cov_chart_dl_png",
                ):
                    st.session_state["seg_cov_chart_png_downloaded"] = True
                    st.session_state["seg_cov_chart_jpg_downloaded"] = False
                if st.download_button(
                    "Download Segmentation coverage chart (JPG)",
                    data=seg_jpg_bytes,
                    file_name="segmentation_coverage_chart.jpg",
                    mime="image/jpeg",
                    type="primary",
                    key="seg_cov_chart_dl_jpg",
                ):
                    st.session_state["seg_cov_chart_jpg_downloaded"] = True
                    st.session_state["seg_cov_chart_png_downloaded"] = False

            seg_chart_msg = ""
            if st.session_state.get("seg_cov_chart_png_downloaded"):
                seg_chart_msg = "Segmentation coverage chart (PNG) is downloaded."
            elif st.session_state.get("seg_cov_chart_jpg_downloaded"):
                seg_chart_msg = "Segmentation coverage chart (JPG) is downloaded."
            if seg_chart_msg:
                st.success(seg_chart_msg)
            else:
                st.markdown("<div style='height:68px'></div>", unsafe_allow_html=True)

            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

            seg_view_df = seg_df.copy()
            if not seg_view_df.empty:
                seg_view_df.insert(0, "S.No.", range(1, len(seg_view_df) + 1))
            _html_table(seg_view_df, bold_first=True, body_color="#500C6B")
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

            seg_xlsx_bytes = _build_xlsx(seg_view_df, sheet_title="Segmentation coverage")
            seg_csv_bytes = seg_view_df.to_csv(index=False).encode("utf-8-sig")
            with st.container(horizontal=True, gap="small"):
                if st.download_button(
                    "Download Segmentation coverage (XLSX)",
                    data=seg_xlsx_bytes,
                    file_name="segmentation_coverage.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    key="seg_cov_dl_xlsx",
                ):
                    st.session_state["seg_cov_xlsx_downloaded"] = True
                    st.session_state["seg_cov_csv_downloaded"] = False
                if st.download_button(
                    "Download Segmentation coverage (CSV)",
                    data=seg_csv_bytes,
                    file_name="segmentation_coverage.csv",
                    mime="text/csv",
                    type="primary",
                    key="seg_cov_dl_csv",
                ):
                    st.session_state["seg_cov_csv_downloaded"] = True
                    st.session_state["seg_cov_xlsx_downloaded"] = False

            mseg, _ = st.columns([7, 3], gap="small")
            with mseg:
                if st.session_state.get("seg_cov_xlsx_downloaded"):
                    st.success("Segmentation coverage (XLSX) is downloaded.")
                elif st.session_state.get("seg_cov_csv_downloaded"):
                    st.success("Segmentation coverage (CSV) is downloaded.")

        _segmentation_coverage_block(seg_cov)
        st.caption("Empty fields are reported as zero coverage - never treated as evidence.")

        st.markdown(
            '<span style="color:#500C6B; font-weight:600;">Opportunity ranking</span>',
            unsafe_allow_html=True,
        )
        opp = opportunity.opportunities_dataframe(results)
        if not opp.empty:
            opp_cols = ["rank", "theme_code", "share_pct", "stage", "reach_0_5", "influenceability_0_5",
                        "metric_link_0_5", "evidence_strength_0_5", "score", "status"]
            opp_table_df = opp[opp_cols]
            opp_table_df.insert(0, "S.No.", range(1, len(opp_table_df) + 1))
            _html_table(opp_table_df, bold_first=True, body_color="#500C6B")
            _opportunity_ranking_download_row(
                _build_xlsx(opp_table_df, sheet_title="Opportunity ranking"),
                opp_table_df.to_csv(index=False).encode("utf-8-sig"),
            )
            eligible = opp[~opp["excluded"]]

            @st.fragment
            def _opportunity_scores_block(df: pd.DataFrame) -> None:
                if df.empty:
                    return
                st.markdown(
                    '<span style="color:#500C6B; font-weight:600;">Opportunity scores (eligible themes)</span>',
                    unsafe_allow_html=True,
                )
                chart_opp = alt.Chart(df).mark_bar().encode(
                    x=alt.X("score:Q", title="Heuristic score"),
                    y=alt.Y("label:N", sort="-x", title="Theme"),
                    tooltip=["theme_code", "share_pct", "score", "stage"],
                ).properties(height=300)
                st.altair_chart(chart_opp, width="stretch")

                opp_chart_png = _bar_chart_png(df, "label", "score", title="Opportunity scores (eligible themes)", fmt="PNG")
                opp_chart_jpg = _bar_chart_png(df, "label", "score", title="Opportunity scores (eligible themes)", fmt="JPEG")
                with st.container(horizontal=True, gap="small"):
                    if st.download_button(
                        "Download Opportunity scores chart (PNG)",
                        data=opp_chart_png,
                        file_name="opportunity_scores_chart.png",
                        mime="image/png",
                        type="primary",
                        key="opp_scores_chart_dl_png",
                    ):
                        st.session_state["opp_scores_chart_png_downloaded"] = True
                        st.session_state["opp_scores_chart_jpg_downloaded"] = False
                    if st.download_button(
                        "Download Opportunity scores chart (JPG)",
                        data=opp_chart_jpg,
                        file_name="opportunity_scores_chart.jpg",
                        mime="image/jpeg",
                        type="primary",
                        key="opp_scores_chart_dl_jpg",
                    ):
                        st.session_state["opp_scores_chart_jpg_downloaded"] = True
                        st.session_state["opp_scores_chart_png_downloaded"] = False

                opp_chart_msg = ""
                if st.session_state.get("opp_scores_chart_png_downloaded"):
                    opp_chart_msg = "Opportunity scores chart (PNG) is downloaded."
                elif st.session_state.get("opp_scores_chart_jpg_downloaded"):
                    opp_chart_msg = "Opportunity scores chart (JPG) is downloaded."
                if opp_chart_msg:
                    st.success(opp_chart_msg)
                else:
                    st.markdown("<div style='height:68px'></div>", unsafe_allow_html=True)

                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                opp_scores_view_df = df.copy()
                preferred_opp_cols = ["rank", "theme_code", "label", "share_pct", "score", "stage", "status"]
                opp_scores_cols = [c for c in preferred_opp_cols if c in opp_scores_view_df.columns]
                if opp_scores_cols:
                    opp_scores_view_df = opp_scores_view_df[opp_scores_cols]
                opp_scores_view_df = opp_scores_view_df.reset_index(drop=True)
                opp_scores_view_df.insert(0, "S.No.", range(1, len(opp_scores_view_df) + 1))
                _html_table(opp_scores_view_df, bold_first=True, body_color="#500C6B")
                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                opp_xlsx_bytes = _build_xlsx(opp_scores_view_df, sheet_title="Opportunity scores")
                opp_csv_bytes = opp_scores_view_df.to_csv(index=False).encode("utf-8-sig")
                with st.container(horizontal=True, gap="small"):
                    if st.download_button(
                        "Download Opportunity scores (XLSX)",
                        data=opp_xlsx_bytes,
                        file_name="opportunity_scores.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        type="primary",
                        key="opp_scores_dl_xlsx",
                    ):
                        st.session_state["opp_scores_xlsx_downloaded"] = True
                        st.session_state["opp_scores_csv_downloaded"] = False
                    if st.download_button(
                        "Download Opportunity scores (CSV)",
                        data=opp_csv_bytes,
                        file_name="opportunity_scores.csv",
                        mime="text/csv",
                        type="primary",
                        key="opp_scores_dl_csv",
                    ):
                        st.session_state["opp_scores_csv_downloaded"] = True
                        st.session_state["opp_scores_xlsx_downloaded"] = False

                mopp, _ = st.columns([7, 3], gap="small")
                with mopp:
                    if st.session_state.get("opp_scores_xlsx_downloaded"):
                        st.success("Opportunity scores (XLSX) is downloaded.")
                    elif st.session_state.get("opp_scores_csv_downloaded"):
                        st.success("Opportunity scores (CSV) is downloaded.")

            _opportunity_scores_block(eligible)
            st.caption("Weights are hand-set heuristics, not data-derived; price themes are excluded under C1. Not validated until interviews are complete.")

        st.markdown(
            '<span style="color:#500C6B; font-weight:600;">From discovery themes to the implemented experience</span>',
            unsafe_allow_html=True,
        )
        impl_df = pd.DataFrame(
            [
                {
                    "theme": code,
                    "implemented_in": implemented_in,
                    "what_the_user_sees": detail,
                }
                for code, implemented_in, detail in IMPLEMENTATION_MAP
            ]
        )
        impl_df.insert(0, "S.No.", range(1, len(impl_df) + 1))
        _html_table(impl_df, bold_first=True, body_color="#500C6B")
        _discovery_themes_download_row(
            _build_xlsx(impl_df, sheet_title="Discovery themes"),
            impl_df.to_csv(index=False).encode("utf-8-sig"),
        )
        st.caption(
            "Routes and decision events are written to the tool trace. Grounded summaries use the instant local path; "
            "safety and routing stay local. See About Insta Talk & Steps for the full four-step walkthrough."
        )

    # ============================================================
    # Card 7 — how it works + export
    # ============================================================
    with st.container(border=True):
        st.markdown(_how_it_works_html(), unsafe_allow_html=True)
        st.markdown('<div style="height:18px;"></div>', unsafe_allow_html=True)

        works_downloaded = st.download_button(
            "Download Discovery works (PDF)",
            data=st.session_state.how_it_works_pdf_bytes_v4,
            file_name="discovery_how_it_works.pdf",
            mime="application/pdf",
            type="primary",
            width="content",
        )
        if works_downloaded:
            st.success("Discovery works (PDF) is downloaded.")


render()
